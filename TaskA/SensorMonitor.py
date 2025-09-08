
#!/usr/bin/env python3
import os, json, time, sqlite3, threading, traceback
from datetime import datetime

# -------------------- Paths --------------------
HOME = os.path.expanduser("~")
DB_PATH = os.path.join(HOME, "piot-a1", "envirotrack.db")
CFG_PATH = os.path.join(HOME, "piot-a1", "TaskA", "enviro_config.json")

# -------------------- Config -------------------
with open(CFG_PATH, "r") as f:
    cfg = json.load(f)

POLL_SECS   = float(cfg.get("poll_seconds", 10))
SWAP_SECS   = float(cfg.get("display_swap_seconds", 5))

# --- DB init
conn = sqlite3.connect(DB_PATH, check_same_thread=False)
cur = conn.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS sensor_data (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ts TEXT,
  temperature REAL, humidity REAL, pressure REAL,
  pitch REAL, roll REAL, yaw REAL,
  temp_status TEXT, humidity_status TEXT, pressure_status TEXT, orient_status TEXT
);
""")
conn.commit()

# -------------------- Sense HAT ----------------
sense = None
try:
    from sense_hat import SenseHat
    sense = SenseHat()
    sense.low_light = True
    sense.clear()
    print("[init] Sense HAT OK")
except Exception as e:
    print("[init] Sense HAT init failed:", e)
    print("[init] DB/table created; sensor reads will be skipped until Sense HAT works.")

# -------------------- Status helpers -----------
def classify(val, lo, hi):
    if val < lo: return "Low"
    if val > hi: return "High"
    return "Comfortable"

def orientation_status(pitch, roll, yaw):
    o = cfg["orientation"]
    ok = (o["pitch"]["min"] <= pitch <= o["pitch"]["max"] and
          o["roll"]["min"]  <= roll  <= o["roll"]["max"]  and
          o["yaw"]["min"]   <= yaw   <= o["yaw"]["max"])
    return "Aligned" if ok else "Tilted"

COL = {  # LED colors
    "Comfortable": (0,255,0),    # green
    "Low":         (0,0,255),    # blue
    "High":        (255,0,0),    # red
    "Aligned":     (0,255,0),    # green
    "Tilted":      (255,165,0)   # amber
}

# -------------------- Shared state -------------
paused = False
stop_flag = False
latest = {}
lock = threading.Lock()
frame_idx = 0

# -------------------- Threads ------------------
def joystick_loop():
    """Middle press toggles pause/resume."""
    global paused
    if sense is None:  # no joystick without Sense HAT
        return
    print("[joystick] ready: middle=toggle pause")
    while not stop_flag:
        try:
            for e in sense.stick.get_events():
                if e.action == "pressed" and e.direction == "middle":
                    paused = not paused
                    print("[joystick] paused =", paused)
        except Exception:
            pass
        time.sleep(0.05)

def poll_loop():
    """Poll sensors and write to SQLite."""
    print("[poll] started; DB:", DB_PATH)
    while not stop_flag:
        start = time.time()
        try:
            if paused or sense is None:
                # still keep loop cadence
                time.sleep(max(0.0, POLL_SECS - (time.time() - start)))
                continue

            t = sense.get_temperature() + float(cfg["temperature"]["calibration_offset"])
            h = sense.get_humidity()
            p = sense.get_pressure()
            o = sense.get_orientation()  # dict with 'pitch','roll','yaw'
            pitch, roll, yaw = o["pitch"], o["roll"], o["yaw"]

            t_stat = classify(t, cfg["temperature"]["min"], cfg["temperature"]["max"])
            h_stat = classify(h, cfg["humidity"]["min"],    cfg["humidity"]["max"])
            p_stat = classify(p, cfg["pressure"]["min"],    cfg["pressure"]["max"])
            o_stat = orientation_status(pitch, roll, yaw)

            row = {
                "ts": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "t": t, "h": h, "p": p,
                "pitch": pitch, "roll": roll, "yaw": yaw,
                "t_stat": t_stat, "h_stat": h_stat, "p_stat": p_stat, "o_stat": o_stat
            }
            with lock:
                latest = row  # local var shadows; keep explicit
            # save latest in shared dict safely
            with lock:
                globals()["latest"] = row

            cur.execute("""INSERT INTO sensor_data
                (ts, temperature, humidity, pressure, pitch, roll, yaw,
                 temp_status, humidity_status, pressure_status, orient_status)
                VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                (row["ts"], row["t"], row["h"], row["p"],
                 row["pitch"], row["roll"], row["yaw"],
                 row["t_stat"], row["h_stat"], row["p_stat"], row["o_stat"]))
            conn.commit()

            # heartbeat
            print(f"[poll] {row['ts']}  "
                  f"T={row['t']:.1f}({row['t_stat']})  "
                  f"H={row['h']:.0f}({row['h_stat']})  "
                  f"P={row['p']:.0f}({row['p_stat']})  "
                  f"O={row['o_stat']}")

        except Exception:
            print("[poll] ERROR:\n", traceback.format_exc())

        # keep cadence
        elapsed = time.time() - start
        time.sleep(max(0.0, POLL_SECS - elapsed))

def display_loop():
    """Cycle T/H/P/Orientation on LED with color-coded status."""
    if sense is None:
        return
    names = ("T","H","P","O")
    global frame_idx
    while not stop_flag:
        if paused:
            time.sleep(0.1)
            continue
        with lock:
            row = dict(latest) if latest else None
        if not row:
            time.sleep(0.2)
            continue

        k = names[frame_idx % 4]
        if k == "T":
            msg, color = f"T:{row['t']:.1f}C", COL.get(row["t_stat"], (255,255,255))
        elif k == "H":
            msg, color = f"H:{row['h']:.0f}%",  COL.get(row["h_stat"], (255,255,255))
        elif k == "P":
            msg, color = f"P:{row['p']:.0f}",   COL.get(row["p_stat"], (255,255,255))
        else:
            msg, color = (f"P:{row['pitch']:.0f} R:{row['roll']:.0f} Y:{row['yaw']:.0f}",
                          COL.get(row["o_stat"], (255,255,255)))

        try:
            sense.show_message(msg, text_colour=color, back_colour=(0,0,0), scroll_speed=0.06)
        except Exception:
            pass

        frame_idx += 1
        time.sleep(SWAP_SECS)

# -------------------- Main ---------------------
if __name__ == "__main__":
    try:
        threading.Thread(target=poll_loop,     daemon=True).start()
        threading.Thread(target=display_loop,  daemon=True).start()
        threading.Thread(target=joystick_loop, daemon=True).start()
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    finally:
        stop_flag = True
        try:
            if sense: sense.clear()
        except Exception:
            pass
        conn.close()
        print("[main] stopped")
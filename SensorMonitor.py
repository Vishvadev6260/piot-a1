
import os, json, time, sqlite3, threading, traceback
from datetime import datetime
from sense_hat import SenseHat

# ---- Paths (DB is ALWAYS ~/piot-a1/envirotrack.db)
HOME = os.path.expanduser("~")
DB_PATH = os.path.join(HOME, "piot-a1", "envirotrack.db")
CFG_PATH = os.path.join(HOME, "piot-a1", "TaskA", "enviro_config.json")

# ---- Load config (fail loud with message)
with open(CFG_PATH, "r") as f:
    cfg = json.load(f)

sense = SenseHat()
sense.low_light = True
sense.clear()

# ---- DB init
conn = sqlite3.connect(DB_PATH, check_same_thread=False)
cur = conn.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS sensor_data (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ts TEXT,
  temperature REAL, humidity REAL, pressure REAL,
  pitch REAL, roll REAL, yaw REAL,
  temp_status TEXT, humidity_status TEXT, pressure_status TEXT, orient_status TEXT
)
""")
conn.commit()

paused = False
stop_flag = False
latest = {}
lock = threading.Lock()

def classify(val, lo, hi):
    if val < lo: return "Low"
    if val > hi: return "High"
    return "Comfortable"

def orientation_status(p, r, y):
    o = cfg["orientation"]
    ok = (o["pitch"]["min"] <= p <= o["pitch"]["max"] and
          o["roll"]["min"]  <= r <= o["roll"]["max"] and
          o["yaw"]["min"]   <= y <= o["yaw"]["max"])
    return "Aligned" if ok else "Tilted"

def poll_loop():
    print("[poll] started; writing to", DB_PATH)
    while not stop_flag:
        try:
            t = sense.get_temperature() + cfg["temperature"]["calibration_offset"]
            h = sense.get_humidity()
            p = sense.get_pressure()
            o = sense.get_orientation()
            pitch, roll, yaw = o["pitch"], o["roll"], o["yaw"]

            t_stat = classify(t, cfg["temperature"]["min"], cfg["temperature"]["max"])
            h_stat = classify(h, cfg["humidity"]["min"], cfg["humidity"]["max"])
            p_stat = classify(p, cfg["pressure"]["min"], cfg["pressure"]["max"])
            o_stat = orientation_status(pitch, roll, yaw)

            row = {
                "ts": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "t": t, "h": h, "p": p,
                "pitch": pitch, "roll": roll, "yaw": yaw,
                "t_stat": t_stat, "h_stat": h_stat, "p_stat": p_stat, "o_stat": o_stat
            }

            with lock:
                latest.clear(); latest.update(row)

            cur.execute("""INSERT INTO sensor_data
              (ts, temperature, humidity, pressure, pitch, roll, yaw,
               temp_status, humidity_status, pressure_status, orient_status)
              VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
              (row["ts"], row["t"], row["h"], row["p"], row["pitch"], row["roll"], row["yaw"],
               row["t_stat"], row["h_stat"], row["p_stat"], row["o_stat"]))
            conn.commit()

            # heartbeat so you see activity in terminal
            print(f"[poll] {row['ts']} T={row['t']:.1f} H={row['h']:.0f}% P={row['p']:.0f} "
                  f"({row['t_stat']},{row['h_stat']},{row['p_stat']},{row['o_stat']})")

        except Exception:
            print("[poll] ERROR:\n", traceback.format_exc())

        time.sleep(cfg.get("poll_seconds", 10))

# (optional) simple LED ticker so you see something on the matrix
def display_loop():
    names = ["T","H","P","O"]
    i = 0
    while not stop_flag:
        if latest:
            k = names[i % 4]
            if k == "T":
                msg = f"T:{latest['t']:.1f}C"
            elif k == "H":
                msg = f"H:{latest['h']:.0f}%"
            elif k == "P":
                msg = f"P:{latest['p']:.0f}"
            else:
                msg = f"P:{latest['pitch']:.0f} R:{latest['roll']:.0f} Y:{latest['yaw']:.0f}"
            try:
                sense.show_message(msg, scroll_speed=0.06, text_colour=(255,255,255), back_colour=(0,0,0))
            except Exception:
                # if LED fails (e.g., headless service at boot), just skip
                pass
            i += 1
        time.sleep(cfg.get("display_swap_seconds", 5))

if __name__ == "__main__":
    try:
        threading.Thread(target=poll_loop, daemon=True).start()
        threading.Thread(target=display_loop, daemon=True).start()
        # keep process alive
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    finally:
        stop_flag = True
        sense.clear()
        conn.close()
        print("[main] stopped")
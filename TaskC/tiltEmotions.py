from sense_hat import SenseHat
import time

# Initialize Sense HAT
sense = SenseHat()

# Define colors for each mood
green = (0, 255, 0)  # Happy
red = (255, 0, 0)    # Sad
blue = (0, 0, 255)   # Confused
yellow = (255, 255, 0)  # Angry
white = (255, 255, 255)  # Neutral

# Global variable to track time
last_input_time = time.time()

# Normalize the roll angle to stay between -180 and 180 degrees
def normalize_roll(roll):
    if roll > 180:
        roll -= 360  # Normalize roll to be between -180 and 180 degrees
    return roll

# Normalize pitch to stay between -90 and 90 degrees
def normalize_pitch(pitch):
    if pitch > 90:
        pitch -= 180  # Normalize pitch to be between -90 and 90 degrees
    elif pitch < -90:
        pitch += 180  # Normalize pitch to be between -90 and 90 degrees
    return pitch

# Joystick event handling
def joystick_event():
    global last_input_time
    for event in sense.stick.get_events():
        if event.action == "pressed":
            if event.direction == "up":
                # Move to the next emoji
                sense.show_message("Next Mood", text_colour=green)
            elif event.direction == "down":
                # Move to the previous emoji
                sense.show_message("Previous Mood", text_colour=red)
            elif event.direction == "middle":
                # Pause or reset the display
                sense.clear()
                print("Display cleared. Resetting mood.")
            last_input_time = time.time()  # Reset the timer

# Function to update the mood based on tilt
def update_mood(pitch, roll, yaw):
    global last_input_time
    roll = normalize_roll(roll)
    pitch = normalize_pitch(pitch)

    print(f"Pitch: {pitch}, Roll: {roll}, Yaw: {yaw}")  # Debug: print current values

    # Adjusted mood detection thresholds for more flexibility
    if pitch < -35:  # Forward tilt (MoodEmo1) - Increased threshold to avoid small tilts
        sense.show_message("Mood: Happy", text_colour=green)
        print("Current mood: Happy")  # Debugging line
    elif pitch > 35:  # Backward tilt (MoodEmo2) - Increased threshold to avoid small tilts
        sense.show_message("Mood: Sad", text_colour=red)
        print("Current mood: Sad")  # Debugging line
    elif roll < -35:  # Left tilt (MoodEmo3) - Increased threshold to avoid small tilts
        sense.show_message("Mood: Confused", text_colour=blue)
        print("Current mood: Confused")  # Debugging line
    elif roll > 35:  # Right tilt (MoodEmo4) - Increased threshold to avoid small tilts
        sense.show_message("Mood: Angry", text_colour=yellow)
        print("Current mood: Angry")  # Debugging line
    else:
        sense.show_message("Mood: Neutral", text_colour=white)  # Flat position
        print("Current mood: Neutral")  # Debugging line

    last_input_time = time.time()  # Reset the timer on tilt input

# Sleep mode detection: clear the screen after a period of inactivity
def check_timeout():
    global last_input_time
    # Check for inactivity (no tilt or joystick action) for 20 seconds
    if time.time() - last_input_time > 20:  # If inactive for more than 20 seconds
        sense.clear()
        print(f"No activity for 20 seconds, going to sleep mode. Last input time: {last_input_time}")
    else:
        print(f"Last input time: {last_input_time}, Sleep mode not triggered.")  # Debugging line

# Main loop to get tilt input and handle joystick events
def tilt_loop():
    while True:
        # Get orientation values (pitch, roll, yaw)
        orientation = sense.get_orientation()
        pitch = orientation['pitch']
        roll = orientation['roll']
        yaw = orientation['yaw']

        # Update mood based on tilt and joystick events
        update_mood(pitch, roll, yaw)  # Update mood based on tilt angles
        joystick_event()  # Check for joystick input
        check_timeout()  # Check if the device is idle for too long
        
        time.sleep(0.1)  # Small delay to avoid CPU overload

# Run the program
tilt_loop()

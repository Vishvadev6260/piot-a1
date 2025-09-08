from sense_hat import SenseHat
import time

# Initialize Sense HAT
sense = SenseHat()

# Define colors for each mood
green = (0, 255, 0)
red = (255, 0, 0)
blue = (0, 0, 255)
yellow = (255, 255, 0)
white = (255, 255, 255)

# Define threshold values for tilt angles (for each mood)
tilt_threshold = {
    "MoodEmo1": {"pitch": 10, "roll": 10, "yaw": 10},  # Forward tilt
    "MoodEmo2": {"pitch": -10, "roll": -10, "yaw": -10},  # Backward tilt
    "MoodEmo3": {"pitch": 10, "roll": -10, "yaw": 10},  # Left tilt
    "MoodEmo4": {"pitch": -10, "roll": 10, "yaw": -10},  # Right tilt
    "MoodEmo5": {"pitch": 0, "roll": 0, "yaw": 0},  # Flat
}

# Function to update the mood based on tilt
def update_mood(pitch, roll, yaw):
    if abs(pitch) > tilt_threshold["MoodEmo1"]["pitch"]:
        sense.show_message("Mood: Happy", text_colour=green)
    elif abs(pitch) > tilt_threshold["MoodEmo2"]["pitch"]:
        sense.show_message("Mood: Sad", text_colour=red)
    elif abs(roll) > tilt_threshold["MoodEmo3"]["roll"]:
        sense.show_message("Mood: Confused", text_colour=blue)
    elif abs(roll) > tilt_threshold["MoodEmo4"]["roll"]:
        sense.show_message("Mood: Angry", text_colour=yellow)
    else:
        sense.show_message("Mood: Neutral", text_colour=white)

# Main loop to get tilt input
def tilt_loop():
    while True:
        orientation = sense.get_orientation()
        pitch = orientation['pitch']
        roll = orientation['roll']
        yaw = orientation['yaw']

        update_mood(pitch, roll, yaw)  # Update mood based on tilt angles
        time.sleep(0.1)

# Run the program
tilt_loop()

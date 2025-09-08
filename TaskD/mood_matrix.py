from sense_hat import SenseHat
import time

# Initialize SenseHat
sense = SenseHat()

# Default value for x
x = 4

# Function to display the value of x on the LED matrix
def display_value():
    sense.clear()
    # Create a string with the value of x to display
    sense.show_message(f"x = {x}", text_colour=(255, 255, 255), back_colour=(0, 0, 0))

# Function to handle joystick events
def joystick_event():
    global x
    for event in sense.stick.get_events():
        if event.action == "pressed":
            if event.direction == "up":
                x += 1
                display_value()
            elif event.direction == "down":
                x -= 1
                display_value()
            elif event.direction == "left":
                x = x ** 2  # Square the value
                display_value()
            elif event.direction == "right":
                if x >= 0:
                    x = int(x ** 0.5)  # Square root of the value
                else:
                    sense.show_message("Error: Negative Value")
            elif event.direction == "middle":
                x = 4  # Reset x to default value
                display_value()

# Main loop
def main():
    display_value()
    
    while True:
        joystick_event()
        time.sleep(0.1)  # Add a small delay to avoid overwhelming the system

if __name__ == "__main__":
    main()

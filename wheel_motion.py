"""Lesson 1: predict wheel motion, assuming ideal rolling without slipping."""

from math import degrees
from math import pi
# Change these three values to try a different movement.
left_speed = -10       # cm/s; negative means backward
right_speed = 10       # cm/s
duration = 0.942         # seconds

# This matches the robot in the wheel demo.
wheel_spacing = 12    # cm between the left and right wheels

target_angle = pi / 2  # 90 degrees, expressed in radians
turn_rate = (right_speed - left_speed) / wheel_spacing
duration = target_angle / turn_rate

# The average wheel speed gives the speed of the robot's centre.
centre_speed = (left_speed + right_speed) / 2
centre_travel = centre_speed * duration

# The wheel-speed difference determines how quickly the robot turns.
turn_rate = (right_speed - left_speed) / wheel_spacing  # radians/second
turn_angle = degrees(turn_rate * duration)

print(f"Centre speed: {centre_speed:.2f} cm/s")
print(f"Signed travel along the centre's path: {centre_travel:.2f} cm")
print(f"Turn angle: {turn_angle:.2f} degrees")
print("Positive turn = left; negative turn = right.")

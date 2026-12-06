from math import degrees
from math import cos, sin, radians


def move_forward(position, speed, duration):
    return position + speed * duration


def update_heading(heading, turn_rate, duration):
    if turn_rate == 0:
        return heading
    else:
        return heading + turn_rate * duration


def centre_speed(left_speed, right_speed):
    return (left_speed + right_speed) / 2


def turn_rate(left_speed, right_speed, wheel_spacing):
    turn_rate_calculations = (right_speed - left_speed) / wheel_spacing
    return degrees(turn_rate_calculations)


def heading_after_move(heading, left_speed, right_speed, wheel_spacing, duration):
    turn_rate_calculations = turn_rate(left_speed, right_speed, wheel_spacing)
    result = update_heading(heading, turn_rate_calculations, duration)
    return result


def move_at_heading(x, y, heading, speed, duration):
    x_speed = speed * cos(radians(heading))
    y_speed = speed * sin(radians(heading))
    final_x = move_forward(x, x_speed, duration)
    final_y = move_forward(y, y_speed, duration)
    return final_x, final_y


def robot_step(x, y, heading, left_speed, right_speed, wheel_spacing, dt):
    speed = centre_speed(left_speed, right_speed)
    new_x, new_y = move_at_heading(x, y, heading, speed, dt)
    new_heading = heading_after_move(heading, left_speed, right_speed, wheel_spacing, dt)
    return new_x, new_y, new_heading


def front_distance(robot_x, wall_x):
    return wall_x - robot_x

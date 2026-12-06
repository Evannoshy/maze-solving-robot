from math import degrees
from math import cos, sin, radians
from time import sleep
from controller import choose_wheel_speeds
import turtle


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


def run_simulation():
    screen = turtle.Screen()
    screen.setup(760, 400)
    screen.title("Robot practice - stop before the wall")
    screen.tracer(0)

    robot = turtle.Turtle()
    robot.shape("classic")

    x, y, heading = 0, 0, 0
    wall_x = 60
    dt = 0.02

    wall = turtle.Turtle()
    wall.hideturtle()
    wall.penup()
    wall.goto(wall_x * 5, -100)
    wall.pendown()
    wall.goto(wall_x * 5, 100)
    screen.update()

    for step in range(200):
        distance = front_distance(x, wall_x)
        left_speed, right_speed = choose_wheel_speeds(distance)

        if left_speed == 0 and right_speed == 0:
            break

        x, y, heading = robot_step(
            x, y, heading, left_speed, right_speed, 12, dt
        )

        robot.goto(x * 5, y * 5)
        robot.setheading(heading)
        screen.update()
        sleep(dt)

    print("Final position:", x)
    print("Gap to wall:", front_distance(x, wall_x))
    turtle.done()


# This runs the animation when you run this file directly.
if __name__ == "__main__":
    run_simulation()

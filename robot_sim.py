from time import sleep
from practice import robot_step, turn_rate
import turtle


def run_simulation():
    wheel_spacing = 12
    cell_length = 30
    dt = 0.02
    pixels_per_cm = 4

    turn_rate_calculations = turn_rate(-10, 10, wheel_spacing)
    quarter_turn_time = 90 / turn_rate_calculations

    moves = [
        (20, 20, cell_length / 20),
        (-10, 10, quarter_turn_time),
        (20, 20, cell_length / 20),
    ]

    screen = turtle.Screen()
    screen.setup(640, 480)
    screen.title("Robot simulation - forward, left, forward")
    screen.tracer(0)

    grid = turtle.Turtle()
    grid.hideturtle()
    grid.color("lightgray")

    cell_pixels = cell_length * pixels_per_cm
    for coordinate in range(-240, 241, cell_pixels):
        grid.penup()
        grid.goto(coordinate, -240)
        grid.pendown()
        grid.goto(coordinate, 240)
        grid.penup()
        grid.goto(-300, coordinate)
        grid.pendown()
        grid.goto(300, coordinate)

    robot = turtle.Turtle()
    robot.shape("classic")
    robot.color("royalblue")
    robot.shapesize(1.8)
    robot.pensize(3)
    robot.setheading(90)

    label = turtle.Turtle()
    label.hideturtle()
    label.penup()
    label.goto(-290, -210)

    x, y, heading = 0, 0, 90

    for left_speed, right_speed, duration in moves:
        elapsed = 0

        while elapsed < duration:
            step_duration = min(dt, duration - elapsed)
            x, y, heading = robot_step(
                x, y, heading, left_speed, right_speed, wheel_spacing, step_duration
            )
            elapsed = elapsed + step_duration

            robot.goto(x * pixels_per_cm, y * pixels_per_cm)
            robot.setheading(heading)
            label.clear()
            label.write(f"Left wheel: {left_speed} cm/s | Right wheel: {right_speed} cm/s")
            screen.update()
            sleep(step_duration)

    print("Final position:", x, y)
    print("Final heading:", heading)
    turtle.done()


if __name__ == "__main__":
    run_simulation()

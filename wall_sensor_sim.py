from time import sleep
from controller import choose_wheel_speeds
from practice import centre_speed, move_forward
import turtle


def read_front_sensor(robot_x, wall_x, robot_half_length):
    robot_front = robot_x + robot_half_length
    distance = wall_x - robot_front

    if distance < 0:
        return 0
    else:
        return distance


def move_robot(robot_x, left_speed, right_speed, dt):
    if left_speed != right_speed:
        raise ValueError("Use equal wheel speeds for this straight-line example.")

    speed = centre_speed(left_speed, right_speed)
    new_x = move_forward(robot_x, speed, dt)
    return new_x


def run_simulation():
    wall_x = 40
    robot_half_length = 6
    robot_x = -40
    dt = 0.025
    pixels_per_cm = 5

    screen = turtle.Screen()
    screen.setup(760, 400)
    screen.title("Wall sensor simulation")
    screen.tracer(0)

    wall = turtle.Turtle()
    wall.hideturtle()
    wall.penup()
    wall.goto(wall_x * pixels_per_cm, -110)
    wall.pensize(5)
    wall.pendown()
    wall.goto(wall_x * pixels_per_cm, 110)
    wall.penup()
    wall.goto(wall_x * pixels_per_cm - 15, 120)
    wall.write("Wall")

    robot = turtle.Turtle()
    robot.shape("square")
    robot.shapesize(robot_half_length * 2 * pixels_per_cm / 20)
    robot.color("royalblue")
    robot.penup()

    pointer = turtle.Turtle()
    pointer.shape("classic")
    pointer.color("white")
    pointer.shapesize(1.5)
    pointer.penup()

    sensor_line = turtle.Turtle()
    sensor_line.hideturtle()
    sensor_line.color("darkorange")
    sensor_line.pensize(2)

    reading = turtle.Turtle()
    reading.hideturtle()
    reading.penup()
    reading.goto(-345, 150)

    status = turtle.Turtle()
    status.hideturtle()
    status.penup()
    status.goto(-345, -160)
    message = "Simulation reached its step limit."

    for step in range(400):
        distance = read_front_sensor(robot_x, wall_x, robot_half_length)
        left_speed, right_speed = choose_wheel_speeds(distance)

        robot.goto(robot_x * pixels_per_cm, 0)
        pointer.goto(robot_x * pixels_per_cm, 0)
        sensor_line.clear()
        sensor_line.penup()
        sensor_line.goto((robot_x + robot_half_length) * pixels_per_cm, 0)
        sensor_line.pendown()
        sensor_line.goto(wall_x * pixels_per_cm, 0)

        reading.clear()
        reading.write(f"Front sensor: {distance:.1f} cm | Left: {left_speed} cm/s | Right: {right_speed} cm/s")
        screen.update()

        if distance == 0:
            message = "The robot reached the wall."
            break
        elif left_speed == 0 and right_speed == 0:
            message = f"The robot stopped {distance:.1f} cm before the wall."
            break
        else:
            robot_x = move_robot(robot_x, left_speed, right_speed, dt)
            sleep(dt)

    status.write(message)
    screen.update()
    print(message)
    turtle.done()


if __name__ == "__main__":
    run_simulation()

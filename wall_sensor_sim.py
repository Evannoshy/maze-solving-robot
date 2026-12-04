from controller import choose_wheel_speeds

WALL_X = 40
ROBOT_HALF_LENGTH = 6
START_X = -40
DT = 0.025  # 40 updates per second.
SCALE = 5   # Pixels per centimetre.


def read_front_sensor(robot_x):
    """Gap from the front of a right-facing robot to the wall."""
    robot_front = robot_x + ROBOT_HALF_LENGTH
    return max(0.0, WALL_X - robot_front)


def move_robot(robot_x, left_speed, right_speed, dt):
    """This first sensor lesson only drives straight toward one wall."""
    if left_speed != right_speed:
        raise ValueError("This lesson needs equal wheel speeds to drive straight.")
    centre_speed = (left_speed + right_speed) / 2
    return robot_x + centre_speed * dt


def main():
    import turtle

    screen = turtle.Screen()
    screen.setup(width=760, height=400)
    screen.title("Robot lesson 3 - your controller and a front sensor")
    screen.tracer(0)

    wall = turtle.Turtle(visible=False)
    wall.penup()
    wall.goto(WALL_X * SCALE, -110)
    wall.pensize(5)
    wall.pendown()
    wall.goto(WALL_X * SCALE, 110)
    wall.penup()
    wall.goto(WALL_X * SCALE - 15, 120)
    wall.write("Wall")

    robot = turtle.Turtle(shape="square")
    robot.shapesize(ROBOT_HALF_LENGTH * 2 * SCALE / 20)
    robot.color("royalblue")
    robot.penup()

    pointer = turtle.Turtle(shape="classic")
    pointer.penup()
    pointer.color("white")
    pointer.shapesize(1.5)

    ray = turtle.Turtle(visible=False)
    ray.color("darkorange")
    ray.pensize(2)

    reading = turtle.Turtle(visible=False)
    reading.penup()
    reading.goto(-345, 150)

    status = turtle.Turtle(visible=False)
    status.penup()
    status.goto(-345, -160)

    robot_x = START_X

    def tick():
        nonlocal robot_x

        # The key loop: SENSE -> DECIDE -> MOVE.
        distance = read_front_sensor(robot_x)
        left_speed, right_speed = choose_wheel_speeds(distance)

        robot.goto(robot_x * SCALE, 0)
        pointer.goto(robot_x * SCALE, 0)
        ray.clear()
        ray.penup()
        ray.goto((robot_x + ROBOT_HALF_LENGTH) * SCALE, 0)
        ray.pendown()
        ray.goto(WALL_X * SCALE, 0)
        reading.clear()
        reading.write(f"Front sensor: {distance:.1f} cm   |   Left wheel: {left_speed} cm/s   |   Right wheel: {right_speed} cm/s")

        if distance <= 0:
            message = "Collision: the robot reached the wall. Close the window to finish."
            finished = True
        elif left_speed == 0 and right_speed == 0:
            message = f"Your controller stopped the robot {distance:.1f} cm before the wall. Close the window to finish."
            finished = True
        else:
            message = "Orange line = simulated front distance sensor. Robot faces right."
            finished = False

        status.clear()
        status.write(message)
        screen.update()

        if finished:
            print(message)
            return
        robot_x = move_robot(robot_x, left_speed, right_speed, DT)
        screen.ontimer(tick, round(DT * 1000))

    tick()
    screen.mainloop()


if __name__ == "__main__":
    main()

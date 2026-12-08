import sys
from tkinter import TclError
from environment import read_sensors, get_state, room_step
from learning import train_navigation, choose_best_navigation_action
from time import sleep
from controller import choose_learned_wheel_speeds
from learning import train
from robot import robot_step, front_distance
import turtle

def run_simulation():
    q_table = train(1000)

    screen = turtle.Screen()
    screen.setup(760, 400)
    screen.title("Robot practice - stop before the wall")
    screen.tracer(0)

    robot = turtle.Turtle()
    robot.shape("classic")

    x, y, heading = 0, 0, 0
    wall_x = 60
    dt = 0.1

    wall = turtle.Turtle()
    wall.hideturtle()
    wall.penup()
    wall.goto(wall_x * 5, -100)
    wall.pendown()
    wall.goto(wall_x * 5, 100)
    screen.update()

    for step in range(200):
        distance = front_distance(x, wall_x)
        left_speed, right_speed = choose_learned_wheel_speeds(q_table, distance)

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


def run_navigation_simulation():
    print("Training the room-navigation controller...")
    q_table = train_navigation(3000)

    room_size = 60
    pixels_per_cm = 5
    x, y, heading = 30, 30, 0
    forward_distance = 0
    turns = 0
    collision = False

    screen = turtle.Screen()
    screen.setup(760, 500)
    screen.title("Learned room navigation")
    screen.tracer(0)

    wall = turtle.Turtle()
    wall.hideturtle()
    wall.pensize(3)
    wall.penup()
    wall.goto(-room_size / 2 * pixels_per_cm, -room_size / 2 * pixels_per_cm)
    wall.pendown()
    for corner_x, corner_y in [(60, 0), (60, 60), (0, 60), (0, 0)]:
        wall.goto(
            (corner_x - room_size / 2) * pixels_per_cm,
            (corner_y - room_size / 2) * pixels_per_cm
        )

    robot = turtle.Turtle()
    robot.shape("classic")
    robot.color("royalblue")
    robot.pensize(2)
    robot.penup()
    robot.goto((x - room_size / 2) * pixels_per_cm, (y - room_size / 2) * pixels_per_cm)
    robot.pendown()

    label = turtle.Turtle()
    label.hideturtle()
    label.penup()
    label.goto(-340, 205)

    status = turtle.Turtle()
    status.hideturtle()
    status.penup()
    status.goto(-340, -215)

    for step in range(200):
        sensors = read_sensors(x, y, heading, room_size)
        state = get_state(sensors)
        action = choose_best_navigation_action(q_table, state)
        new_x, new_y, new_heading, collision = room_step(x, y, heading, action, room_size)

        label.clear()
        label.write(
            f"Front: {sensors['front']} cm | Left: {sensors['left']} cm | "
            f"Right: {sensors['right']} cm | Action: {action}"
        )

        if collision:
            break
        elif action == "forward":
            forward_distance = forward_distance + 2
        else:
            turns = turns + 1

        x, y, heading = new_x, new_y, new_heading
        robot.goto((x - room_size / 2) * pixels_per_cm, (y - room_size / 2) * pixels_per_cm)
        robot.setheading(heading)

        status.clear()
        status.write(f"Step: {step + 1}/200 | Travelled: {forward_distance} cm | Turns: {turns}")
        screen.update()
        sleep(0.05)

    if collision:
        message = "Collision detected; the episode ended."
    else:
        message = "Finished 200 actions. Close the window to finish."
    status.clear()
    status.write(message)
    screen.update()
    print(message)
    print("Forward distance:", forward_distance, "cm")
    print("Turns:", turns)
    turtle.done()


if __name__ == "__main__":
    try:
        if "--navigation" in sys.argv:
            run_navigation_simulation()
        elif "--wall" in sys.argv:
            run_simulation()
        else:
            from maze_viewer import main as run_maze_viewer
            run_maze_viewer(sys.argv[1:])
    except turtle.Terminator:
        print("Animation window closed.")
    except TclError as error:
        message = str(error).lower()
        if "invalid command name" in message or "destroyed" in message:
            print("Animation window closed.")
        else:
            raise

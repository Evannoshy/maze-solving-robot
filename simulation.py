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


if __name__ == "__main__":
    run_simulation()

from math import cos, sin, pi, degrees

WHEEL_SPACING = 12
CELL_LENGTH = 30
TICK = 0.02  
PIXELS_PER_CM = 4

quarter_turn_time = (pi / 2) / ((10 - (-10)) / WHEEL_SPACING)

MOVES = [
    (20, 20, CELL_LENGTH / 20),       # Forward one cell.
    (-10, 10, quarter_turn_time),     # Spin left by 90 degrees.
    (20, 20, CELL_LENGTH / 20),       # Forward one more cell.
]


def update_position(x, y, heading, left_speed, right_speed, dt):
    centre_speed = (left_speed + right_speed) / 2
    turn_rate = (right_speed - left_speed) / WHEEL_SPACING

    # The heading determines how forward travel splits into x and y.
    x = x + centre_speed * cos(heading) * dt
    y = y + centre_speed * sin(heading) * dt
    heading = heading + turn_rate * dt
    return x, y, heading


def main():
    import turtle

    screen = turtle.Screen()
    screen.title("Robot lesson 2 - one cell, left turn, one cell")
    screen.setup(width=640, height=480)
    screen.tracer(0)

    grid = turtle.Turtle(visible=False)
    grid.speed(0)
    grid.color("lightgray")
    cell_pixels = CELL_LENGTH * PIXELS_PER_CM
    for coordinate in range(-240, 241, cell_pixels):
        grid.penup()
        grid.goto(coordinate, -240)
        grid.pendown()
        grid.goto(coordinate, 240)
        grid.penup()
        grid.goto(-300, coordinate)
        grid.pendown()
        grid.goto(300, coordinate)

    robot = turtle.Turtle(shape="classic")
    robot.color("royalblue")
    robot.shapesize(1.8)
    robot.pensize(3)
    robot.setheading(90)

    label = turtle.Turtle(visible=False)
    label.penup()
    label.goto(-290, -210)

    x, y, heading = 0.0, 0.0, pi / 2
    move_index, elapsed = 0, 0.0

    def tick():
        nonlocal x, y, heading, move_index, elapsed
        if move_index == len(MOVES):
            screen.title("Finished - close the window to return to your terminal")
            print(f"Finished at x={x:.1f} cm, y={y:.1f} cm, heading={degrees(heading):.1f} degrees")
            return

        left_speed, right_speed, duration = MOVES[move_index]
        dt = min(TICK, duration - elapsed)
        x, y, heading = update_position(x, y, heading, left_speed, right_speed, dt)
        elapsed += dt

        robot.goto(x * PIXELS_PER_CM, y * PIXELS_PER_CM)
        robot.setheading(degrees(heading))
        label.clear()
        label.write(f"Move {move_index + 1}/3 | Left {left_speed:+} cm/s | Right {right_speed:+} cm/s | 1 cell = 30 cm")
        screen.update()

        if elapsed >= duration - 1e-9:
            move_index += 1
            elapsed = 0.0
        screen.ontimer(tick, round(TICK * 1000))

    tick()
    screen.mainloop()


if __name__ == "__main__":
    main()

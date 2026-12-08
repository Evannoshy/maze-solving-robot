import argparse
import secrets
from pathlib import Path
from time import sleep
from tkinter import TclError
import turtle

from maze import create_maze, shortest_path
from maze_learning import default_model_path, load_or_train_maze_model
from solver import solve_maze


def screen_position(x, y, rows, cols, cell_size):
    screen_x = (x + 0.5 - cols / 2) * cell_size
    screen_y = (y + 0.5 - rows / 2) * cell_size
    return screen_x, screen_y


def draw_wall(pen, start_x, start_y, end_x, end_y):
    pen.penup()
    pen.goto(start_x, start_y)
    pen.pendown()
    pen.goto(end_x, end_y)


def draw_maze(maze, cell_size):
    pen = turtle.Turtle()
    pen.hideturtle()
    pen.pensize(2)
    for (x, y), walls in maze["walls"].items():
        left = (x - maze["cols"] / 2) * cell_size
        bottom = (y - maze["rows"] / 2) * cell_size
        right = left + cell_size
        top = bottom + cell_size
        if walls[0]:
            draw_wall(pen, right, bottom, right, top)
        if walls[90]:
            draw_wall(pen, left, top, right, top)
        if walls[180]:
            draw_wall(pen, left, bottom, left, top)
        if walls[270]:
            draw_wall(pen, left, bottom, right, bottom)


def animate_maze(maze, result, delay=0.4):
    screen = turtle.Screen()
    screen.setup(900, 760)
    screen.title("2D maze solver - " + result["mode"])
    screen.tracer(0)
    screen.onkey(screen.bye, "Escape")
    screen.listen()

    rows = maze["rows"]
    cols = maze["cols"]
    cell_size = min(600 / cols, 520 / rows, 70)
    draw_maze(maze, cell_size)

    start_marker = turtle.Turtle()
    start_marker.shape("circle")
    start_marker.color("seagreen")
    start_marker.shapesize(0.5)
    start_marker.penup()
    start_x, start_y = maze["start"]
    screen_x, screen_y = screen_position(start_x, start_y, rows, cols, cell_size)
    start_marker.goto(screen_x, screen_y)

    goal_marker = turtle.Turtle()
    goal_marker.shape("square")
    goal_marker.color("goldenrod")
    goal_marker.shapesize(0.7)
    goal_marker.penup()
    goal_x, goal_y = maze["goal"]
    screen_x, screen_y = screen_position(goal_x, goal_y, rows, cols, cell_size)
    goal_marker.goto(screen_x, screen_y)

    robot = turtle.Turtle()
    robot.shape("classic")
    robot.color("royalblue")
    robot.shapesize(max(0.4, min(1.2, cell_size / 35)))
    robot.pensize(3)
    robot.penup()
    first_pose = result["trajectory"][0]
    screen_x, screen_y = screen_position(first_pose["x"], first_pose["y"], rows, cols, cell_size)
    robot.goto(screen_x, screen_y)
    robot.setheading(first_pose["heading"])
    robot.pendown()

    heading_label = turtle.Turtle()
    heading_label.hideturtle()
    heading_label.penup()
    heading_label.goto(-420, 330)
    heading_label.write(f"Maze: {cols} x {rows} | Seed: {maze['seed']} | Mode: {result['mode']}")

    status = turtle.Turtle()
    status.hideturtle()
    status.penup()
    status.goto(-420, -320)
    status.write("Green: start | Gold: goal | Blue: explore | Orange: memory backtrack | Esc: close")

    detail = turtle.Turtle()
    detail.hideturtle()
    detail.penup()
    detail.goto(-420, -345)
    screen.update()

    for move_number in range(1, len(result["trajectory"])):
        pose = result["trajectory"][move_number]
        if pose["source"] == "memory backtrack":
            robot.pencolor("darkorange")
        else:
            robot.pencolor("royalblue")
        robot.setheading(pose["heading"])
        detail.clear()
        detail.write(f"Move: {move_number} | Action: {pose['action']} | Decision: {pose['source']}")

        previous_pose = result["trajectory"][move_number - 1]
        start_x, start_y = screen_position(previous_pose["x"], previous_pose["y"], rows, cols, cell_size)
        end_x, end_y = screen_position(pose["x"], pose["y"], rows, cols, cell_size)
        if delay == 0:
            frames = 1
        else:
            frames = 10

        for frame in range(1, frames + 1):
            progress = frame / frames
            screen_x = start_x + (end_x - start_x) * progress
            screen_y = start_y + (end_y - start_y) * progress
            robot.goto(screen_x, screen_y)
            screen.update()
            sleep(delay / frames)

    detail.clear()
    detail.write(
        f"{result['reason']} | Cell moves: {result['moves']} | "
        f"Backtracks: {result['backtracks']} | Collisions: {result['collisions']}"
    )
    screen.update()
    turtle.done()


def main(arguments=None):
    parser = argparse.ArgumentParser(description="Run the learned-ranking 2D maze solver.")
    parser.add_argument("--maze", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--size", type=int, default=7)
    parser.add_argument("--seed", type=int, default=None, help="Omit for a fresh maze, or supply a seed to replay a layout.")
    parser.add_argument("--start", type=int, nargs=2, metavar=("X", "Y"))
    parser.add_argument("--goal", type=int, nargs=2, metavar=("X", "Y"))
    parser.add_argument("--heading", type=int, choices=[0, 90, 180, 270], default=0)
    parser.add_argument("--model", type=Path, default=default_model_path())
    parser.add_argument("--mode", choices=["learned_memory", "learned", "memory", "goal_memory"], default="learned_memory")
    parser.add_argument("--max-moves", type=int)
    parser.add_argument("--delay", type=float, default=0.4, help="Seconds per cell move; the default is 0.4.")
    parser.add_argument("--headless", action="store_true")
    args = parser.parse_args(arguments)
    if args.size < 2 or args.delay < 0:
        parser.error("Use a maze size of at least two and a non-negative delay.")
    if args.max_moves is not None and args.max_moves < 0:
        parser.error("The move limit cannot be negative.")

    if args.seed is None:
        maze_seed = 1000000 + secrets.randbelow(2000000000)
    else:
        maze_seed = args.seed

    q_table, training = load_or_train_maze_model(args.model)
    maze = create_maze(args.size, args.size, maze_seed)
    if args.start is not None:
        maze["start"] = tuple(args.start)
    if args.goal is not None:
        maze["goal"] = tuple(args.goal)
    try:
        result = solve_maze(maze, q_table, args.mode, args.max_moves, heading=args.heading)
    except ValueError as error:
        parser.error(str(error))
    oracle_moves = len(shortest_path(maze, maze["start"], maze["goal"])) - 1
    print("Maze seed:", maze_seed)
    print("Mode:", result["mode"])
    print("Model training grid:", training.get("rows"), "x", training.get("cols"))
    print("Result:", result["reason"])
    print("Cell moves:", result["moves"], "| Shortest route with the full map:", oracle_moves)
    print("Memory backtracks:", result["backtracks"], "| Collisions:", result["collisions"])

    if not args.headless:
        try:
            animate_maze(maze, result, args.delay)
        except turtle.Terminator:
            print("Animation window closed.")
        except TclError as error:
            message = str(error).lower()
            if "invalid command name" in message or "destroyed" in message:
                print("Animation window closed.")
            else:
                raise
    return result


if __name__ == "__main__":
    main()

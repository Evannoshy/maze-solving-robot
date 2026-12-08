"""Export real solver trajectories as GIF and MP4 demo clips.

Optional tools: python -m pip install -r requirements-demo.txt
"""

import argparse
import json
from math import cos, radians, sin
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from maze import create_maze
from maze_learning import default_model_path, load_or_train_maze_model
from solver import solve_maze


WIDTH = 800
HEIGHT = 760
BLUE = "#2563eb"
ORANGE = "#d97706"
INK = "#172033"


def load_font(size):
    font_path = Path("C:/Windows/Fonts/segoeui.ttf")
    if font_path.exists():
        return ImageFont.truetype(str(font_path), size)
    else:
        return ImageFont.load_default(size=size)


def cell_position(x, y, maze):
    cell_size = min(504 / maze["cols"], 504 / maze["rows"])
    left = (WIDTH - maze["cols"] * cell_size) / 2
    top = 122
    screen_x = left + (x + 0.5) * cell_size
    screen_y = top + (maze["rows"] - y - 0.5) * cell_size
    return screen_x, screen_y


def draw_background(maze):
    frame = Image.new("RGB", (WIDTH, HEIGHT), "#ffffff")
    draw = ImageDraw.Draw(frame)
    draw.text((32, 20), "Maze-solving robot", fill=INK, font=load_font(28))
    subtitle = "Q-learning corridor ranking + exploration memory"
    draw.text((32, 61), subtitle, fill="#475569", font=load_font(18))
    settings = str(maze["cols"]) + " x " + str(maze["rows"]) + " maze | Seed " + str(maze["seed"]) + " | 0.4 seconds / cell"
    draw.text((32, 89), settings, fill="#475569", font=load_font(16))
    cell_size = min(504 / maze["cols"], 504 / maze["rows"])
    for (x, y), walls in maze["walls"].items():
        centre_x, centre_y = cell_position(x, y, maze)
        left = centre_x - cell_size / 2
        right = centre_x + cell_size / 2
        top = centre_y - cell_size / 2
        bottom = centre_y + cell_size / 2
        if walls[0]:
            draw.line((right, bottom, right, top), fill=INK, width=3)
        if walls[90]:
            draw.line((left, top, right, top), fill=INK, width=3)
        if walls[180]:
            draw.line((left, bottom, left, top), fill=INK, width=3)
        if walls[270]:
            draw.line((left, bottom, right, bottom), fill=INK, width=3)
    for label, cell, color in [("S", maze["start"], "#15803d"), ("G", maze["goal"], "#b77900")]:
        x, y = cell_position(cell[0], cell[1], maze)
        draw.ellipse((x - 12, y - 12, x + 12, y + 12), fill=color)
        draw.text((x, y - 1), label, fill="white", font=load_font(15), anchor="mm")
    draw.text((32, 692), "Green: start   Gold: goal", fill="#475569", font=load_font(16))
    draw.text((32, 720), "Blue: exploration", fill=BLUE, font=load_font(16))
    draw.text((232, 720), "Orange: memory backtracking", fill=ORANGE, font=load_font(16))
    return frame


def draw_frame(background, maze, result, move_number, progress):
    frame = background.copy()
    draw = ImageDraw.Draw(frame)
    trajectory = result["trajectory"]
    for number in range(1, move_number + 1):
        previous = trajectory[number - 1]
        pose = trajectory[number]
        start_x, start_y = cell_position(previous["x"], previous["y"], maze)
        end_x, end_y = cell_position(pose["x"], pose["y"], maze)
        if number == move_number:
            end_x = start_x + (end_x - start_x) * progress
            end_y = start_y + (end_y - start_y) * progress
        if pose["source"] == "memory backtrack":
            color = ORANGE
        else:
            color = BLUE
        draw.line((start_x, start_y, end_x, end_y), fill=color, width=5)
    pose = trajectory[move_number]
    robot_x, robot_y = cell_position(pose["x"], pose["y"], maze)
    if move_number > 0:
        previous = trajectory[move_number - 1]
        start_x, start_y = cell_position(previous["x"], previous["y"], maze)
        robot_x = start_x + (robot_x - start_x) * progress
        robot_y = start_y + (robot_y - start_y) * progress
    points = []
    for angle, radius in [(0, 14), (140, 11), (220, 11)]:
        direction = radians(pose["heading"] + angle)
        points.append((robot_x + cos(direction) * radius, robot_y - sin(direction) * radius))
    draw.polygon(points, fill=BLUE, outline="white", width=2)
    if move_number == result["moves"] and progress == 1:
        message = "Goal reached | " + str(result["moves"]) + " moves | " + str(result["backtracks"]) + " backtracks | " + str(result["collisions"]) + " collisions"
    elif move_number == 0:
        message = "Starting at S. Find the goal at G."
    else:
        message = "Move " + str(move_number) + " / " + str(result["moves"]) + " | " + pose["action"] + " | " + pose["source"]
    draw.text((32, 650), message, fill=INK, font=load_font(18))
    return frame


def export_demo(size, seed, output_dir):
    q_table, training = load_or_train_maze_model(default_model_path())
    maze = create_maze(size, size, seed)
    result = solve_maze(maze, q_table)
    if not result["success"]:
        raise ValueError("The demo run did not reach the goal.")
    output_dir.mkdir(parents=True, exist_ok=True)
    stem = output_dir / ("maze-" + str(size) + "x" + str(size) + "-seed-" + str(seed))
    background = draw_background(maze)
    fps = 20
    writer = imageio_ffmpeg.write_frames(str(stem.with_suffix(".mp4")), (WIDTH, HEIGHT), fps=fps, codec="libx264", pix_fmt_out="yuv420p", macro_block_size=1, output_params=["-movflags", "+faststart", "-crf", "23"], ffmpeg_log_level="error")
    writer.send(None)
    gif_frames = []
    durations = []
    try:
        first_frame = draw_frame(background, maze, result, 0, 0)
        gif_frames.append(first_frame.quantize(colors=128))
        durations.append(1000)
        for number in range(fps):
            writer.send(first_frame.tobytes())
        for move_number in range(1, len(result["trajectory"])):
            for frame_number in range(1, 9):
                frame = draw_frame(background, maze, result, move_number, frame_number / 8)
                writer.send(frame.tobytes())
                if frame_number % 2 == 0:
                    gif_frames.append(frame.quantize(colors=128))
                    durations.append(100)
        for number in range(fps * 2):
            writer.send(frame.tobytes())
        durations[-1] = durations[-1] + 2000
    finally:
        writer.close()
    gif_frames[0].save(stem.with_suffix(".gif"), save_all=True, append_images=gif_frames[1:], duration=durations, loop=0, optimize=True, disposal=1)
    frame.save(stem.with_suffix(".png"))
    metadata = {
        "size": size,
        "seed": seed,
        "mode": result["mode"],
        "seconds_per_cell": 0.4,
        "duration_seconds": round(3 + result["moves"] * 0.4, 1),
        "moves": result["moves"],
        "backtracks": result["backtracks"],
        "collisions": result["collisions"],
        "success": result["success"]
    }
    stem.with_suffix(".json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(metadata))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--size", type=int, default=7)
    parser.add_argument("--seed", type=int, default=7001)
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parents[1] / "docs" / "media")
    args = parser.parse_args()
    if args.size < 2:
        parser.error("The maze size must be at least two.")
    export_demo(args.size, args.seed, args.output)


if __name__ == "__main__":
    main()

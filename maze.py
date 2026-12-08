import random
import hashlib
import json
from collections import deque

from environment import forward_position, turn_heading


def relative_heading(heading, action):
    if action == "forward":
        return heading
    elif action == "left":
        return turn_heading(heading, "left")
    elif action == "right":
        return turn_heading(heading, "right")
    elif action == "back":
        return (heading + 180) % 360
    else:
        raise ValueError("Action must be forward, left, right, or back.")


def create_maze(rows, cols, seed):
    if rows < 1 or cols < 1:
        raise ValueError("A maze needs at least one row and column.")

    generator = random.Random(seed)
    walls = {}
    for x in range(cols):
        for y in range(rows):
            walls[(x, y)] = {0: True, 90: True, 180: True, 270: True}

    generation_start = (generator.randrange(cols), generator.randrange(rows))
    stack = [generation_start]
    visited = {generation_start}
    while stack:
        x, y = stack[-1]
        choices = []
        for heading in [0, 90, 180, 270]:
            new_x, new_y = forward_position(x, y, heading, 1)
            if 0 <= new_x < cols and 0 <= new_y < rows:
                if (new_x, new_y) not in visited:
                    choices.append((heading, new_x, new_y))

        if not choices:
            stack.pop()
        else:
            heading, new_x, new_y = generator.choice(choices)
            walls[(x, y)][heading] = False
            walls[(new_x, new_y)][(heading + 180) % 360] = False
            visited.add((new_x, new_y))
            stack.append((new_x, new_y))

    maze = {
        "rows": rows,
        "cols": cols,
        "seed": seed,
        "walls": walls,
        "start": (0, 0),
        "goal": (cols - 1, rows - 1)
    }
    return maze


def validate_pose(maze, x, y, heading):
    if (x, y) not in maze["walls"]:
        raise ValueError("Robot position is outside the maze.")
    if heading not in [0, 90, 180, 270]:
        raise ValueError("Heading must be 0, 90, 180, or 270 degrees.")


def maze_signature(maze):
    cells = []
    for cell in sorted(maze["walls"]):
        walls = maze["walls"][cell]
        cells.append([cell[0], cell[1], walls[0], walls[90], walls[180], walls[270]])
    layout = {"rows": maze["rows"], "cols": maze["cols"], "cells": cells}
    data = json.dumps(layout, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def maze_sensors(maze, x, y, heading, max_range=3):
    validate_pose(maze, x, y, heading)
    if max_range < 1:
        raise ValueError("Sensor range must be at least one cell.")
    sensors = {}
    for action in ["forward", "left", "right", "back"]:
        direction = relative_heading(heading, action)
        sensor_x, sensor_y = x, y
        distance = 0
        while distance < max_range and not maze["walls"][(sensor_x, sensor_y)][direction]:
            sensor_x, sensor_y = forward_position(sensor_x, sensor_y, direction, 1)
            distance = distance + 1
        sensors[action] = distance
    return sensors


def goal_offset(x, y, goal_x, goal_y):
    horizontal_offset = goal_x - x
    vertical_offset = goal_y - y
    return horizontal_offset, vertical_offset


def relative_goal_offset(x, y, heading, goal_x, goal_y):
    horizontal_offset, vertical_offset = goal_offset(x, y, goal_x, goal_y)
    if heading == 0:
        forward_offset = horizontal_offset
        left_offset = vertical_offset
    elif heading == 90:
        forward_offset = vertical_offset
        left_offset = -horizontal_offset
    elif heading == 180:
        forward_offset = -horizontal_offset
        left_offset = -vertical_offset
    elif heading == 270:
        forward_offset = -vertical_offset
        left_offset = horizontal_offset
    else:
        raise ValueError("Heading must be 0, 90, 180, or 270 degrees.")
    return forward_offset, left_offset


def direction_sign(offset):
    if offset > 0:
        return 1
    elif offset < 0:
        return -1
    else:
        return 0


def maze_state(sensors, x, y, heading, goal_x, goal_y):
    forward_offset, left_offset = relative_goal_offset(x, y, heading, goal_x, goal_y)
    state = (
        sensors["forward"] > 0,
        sensors["left"] > 0,
        sensors["right"] > 0,
        sensors["back"] > 0,
        direction_sign(forward_offset),
        direction_sign(left_offset)
    )
    return state


def open_actions(sensors):
    actions = []
    for action in ["forward", "left", "right", "back"]:
        if sensors[action] > 0:
            actions.append(action)
    return actions


def maze_step(maze, x, y, heading, action):
    validate_pose(maze, x, y, heading)
    movement_heading = relative_heading(heading, action)
    if maze["walls"][(x, y)][movement_heading]:
        return x, y, heading, True
    else:
        new_x, new_y = forward_position(x, y, movement_heading, 1)
        return new_x, new_y, movement_heading, False


def goal_distance(x, y, goal_x, goal_y):
    distance = abs(goal_x - x) + abs(goal_y - y)
    return distance


def reached_goal(x, y, goal_x, goal_y):
    return x == goal_x and y == goal_y


def heading_to_neighbor(x, y, new_x, new_y):
    for heading in [0, 90, 180, 270]:
        candidate = forward_position(x, y, heading, 1)
        if candidate == (new_x, new_y):
            return heading
    raise ValueError("The target cell is not an immediate neighbor.")


def action_to_neighbor(x, y, heading, new_x, new_y):
    target_heading = heading_to_neighbor(x, y, new_x, new_y)
    for action in ["forward", "left", "right", "back"]:
        if relative_heading(heading, action) == target_heading:
            return action
    raise ValueError("Could not turn toward the target cell.")


def shortest_path(maze, start, goal):
    # Full-map BFS is an evaluation oracle, never an input to the learned agent.
    if start not in maze["walls"] or goal not in maze["walls"]:
        raise ValueError("Start and goal must be maze cells.")
    queue = deque([start])
    parents = {start: None}

    while queue:
        x, y = queue.popleft()
        if (x, y) == goal:
            break
        for heading in [0, 90, 180, 270]:
            if not maze["walls"][(x, y)][heading]:
                new_cell = forward_position(x, y, heading, 1)
                if new_cell not in parents:
                    parents[new_cell] = (x, y)
                    queue.append(new_cell)

    if goal not in parents:
        return []
    path = []
    cell = goal
    while cell is not None:
        path.append(cell)
        cell = parents[cell]
    path.reverse()
    return path

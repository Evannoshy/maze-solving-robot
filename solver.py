from environment import forward_position
from maze import (
    action_to_neighbor, goal_distance, maze_sensors, maze_state,
    maze_step, open_actions, relative_heading, validate_pose
)
from maze_learning import choose_best_maze_action


def observe_maze(maze, x, y, heading, goal):
    sensors = maze_sensors(maze, x, y, heading)
    state = maze_state(sensors, x, y, heading, goal[0], goal[1])
    observation = {
        "x": x,
        "y": y,
        "heading": heading,
        "goal": goal,
        "sensors": sensors,
        "state": state
    }
    return observation


def choose_memory_action(observation, q_table, visited, stack, mode):
    # This decision function receives local observations and memory, not the wall map.
    x = observation["x"]
    y = observation["y"]
    heading = observation["heading"]
    actions = open_actions(observation["sensors"])
    unvisited_actions = []

    for action in actions:
        direction = relative_heading(heading, action)
        new_cell = forward_position(x, y, direction, 1)
        if new_cell not in visited:
            unvisited_actions.append(action)

    if unvisited_actions:
        if mode == "learned_memory":
            action = choose_best_maze_action(q_table, observation["state"], unvisited_actions)
            return action, "learned ranking"
        elif mode == "memory":
            return unvisited_actions[0], "fixed-order exploration"
        else:
            goal_x, goal_y = observation["goal"]
            best_action = unvisited_actions[0]
            best_distance = None
            for action in unvisited_actions:
                direction = relative_heading(heading, action)
                new_x, new_y = forward_position(x, y, direction, 1)
                distance = goal_distance(new_x, new_y, goal_x, goal_y)
                if best_distance is None or distance < best_distance:
                    best_action = action
                    best_distance = distance
            return best_action, "goal-distance exploration"

    if len(stack) > 1:
        parent_x, parent_y = stack[-2]
        action = action_to_neighbor(x, y, heading, parent_x, parent_y)
        return action, "memory backtrack"
    else:
        return None, "exploration exhausted"


def solve_maze(maze, q_table, mode="learned_memory", max_moves=None, start=None, goal=None, heading=0):
    if mode not in ["learned_memory", "learned", "memory", "goal_memory"]:
        raise ValueError("Unknown solver mode.")
    if start is None:
        start = maze["start"]
    if goal is None:
        goal = maze["goal"]
    x, y = start
    validate_pose(maze, x, y, heading)
    if goal not in maze["walls"]:
        raise ValueError("Goal is outside the maze.")
    if max_moves is None:
        max_moves = max(1, 4 * len(maze["walls"]))
    if max_moves < 0:
        raise ValueError("The move limit cannot be negative.")

    visited = {start}
    stack = [start]
    moves = 0
    collisions = 0
    backtracks = 0
    finished = start == goal
    reason = "goal reached" if finished else "move limit"
    trajectory = [{"x": x, "y": y, "heading": heading, "action": None, "source": "start"}]

    for move in range(max_moves):
        if finished:
            break
        observation = observe_maze(maze, x, y, heading, goal)
        if mode == "learned":
            action = choose_best_maze_action(q_table, observation["state"], open_actions(observation["sensors"]))
            source = "learned ranking"
        else:
            action, source = choose_memory_action(observation, q_table, visited, stack, mode)

        if action is None:
            reason = "exploration exhausted"
            break

        new_x, new_y, new_heading, collision = maze_step(maze, x, y, heading, action)
        moves = moves + 1
        if collision:
            collisions = collisions + 1
            reason = "collision"
            break

        x, y, heading = new_x, new_y, new_heading
        if mode != "learned":
            if source == "memory backtrack":
                stack.pop()
                backtracks = backtracks + 1
            else:
                visited.add((x, y))
                stack.append((x, y))

        trajectory.append({"x": x, "y": y, "heading": heading, "action": action, "source": source})
        if (x, y) == goal:
            finished = True
            reason = "goal reached"

    if mode == "learned":
        for item in trajectory:
            visited.add((item["x"], item["y"]))

    result = {
        "mode": mode,
        "success": finished,
        "reason": reason,
        "moves": moves,
        "collisions": collisions,
        "backtracks": backtracks,
        "visited_cells": len(visited),
        "trajectory": trajectory
    }
    return result

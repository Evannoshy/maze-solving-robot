import argparse
import json
import math
import random
from itertools import product
from pathlib import Path

from learning import update_score
from maze import create_maze, goal_distance, maze_sensors, maze_signature, maze_state, maze_step, open_actions


def create_maze_q_table():
    q_table = {}
    combinations = product(
        [False, True], [False, True], [False, True], [False, True],
        [-1, 0, 1], [-1, 0, 1]
    )
    for state in combinations:
        q_table[state] = {"forward": 0.0, "left": 0.0, "right": 0.0, "back": 0.0}
    return q_table


def choose_best_maze_action(q_table, state, actions):
    if not actions:
        return None
    scores = q_table[state]
    best_action = actions[0]
    for action in actions:
        if scores[action] > scores[best_action]:
            best_action = action
    return best_action


def choose_maze_training_action(q_table, state, actions, epsilon, generator):
    if generator.random() < epsilon:
        return generator.choice(actions)
    else:
        return choose_best_maze_action(q_table, state, actions)


def maze_reward(x, y, new_x, new_y, goal_x, goal_y, collision):
    if collision:
        return -10
    elif (new_x, new_y) == (goal_x, goal_y):
        return 10
    else:
        old_distance = goal_distance(x, y, goal_x, goal_y)
        new_distance = goal_distance(new_x, new_y, goal_x, goal_y)
        progress = old_distance - new_distance
        reward = -0.1 + 0.25 * progress
        return reward


def train_maze(episodes=10000, rows=5, cols=5, seed=42, pool_size=128, base_seed=1000):
    if episodes < 1 or pool_size < 1 or rows * cols < 2:
        raise ValueError("Use positive episodes and pool size, and at least two maze cells.")

    generator = random.Random(seed)
    q_table = create_maze_q_table()
    mazes = []
    training_layouts = []
    for maze_number in range(pool_size):
        maze = create_maze(rows, cols, base_seed + maze_number)
        mazes.append(maze)
        training_layouts.append(maze_signature(maze))

    goals_reached = 0
    collisions = 0
    timeouts = 0
    max_moves = rows * cols * 4

    for episode in range(episodes):
        maze = generator.choice(mazes)
        cells = list(maze["walls"])
        x, y = generator.choice(cells)
        goal_x, goal_y = generator.choice(cells)
        while (goal_x, goal_y) == (x, y):
            goal_x, goal_y = generator.choice(cells)
        heading = generator.choice([0, 90, 180, 270])
        epsilon = 0.6 - 0.5 * episode / max(1, episodes - 1)
        finished = False

        for move in range(max_moves):
            sensors = maze_sensors(maze, x, y, heading)
            state = maze_state(sensors, x, y, heading, goal_x, goal_y)
            actions = open_actions(sensors)
            action = choose_maze_training_action(q_table, state, actions, epsilon, generator)

            new_x, new_y, new_heading, collision = maze_step(maze, x, y, heading, action)
            reward = maze_reward(x, y, new_x, new_y, goal_x, goal_y, collision)
            at_goal = (new_x, new_y) == (goal_x, goal_y)

            if collision or at_goal:
                target = reward
            else:
                new_sensors = maze_sensors(maze, new_x, new_y, new_heading)
                new_state = maze_state(new_sensors, new_x, new_y, new_heading, goal_x, goal_y)
                new_actions = open_actions(new_sensors)
                best_next_action = choose_best_maze_action(q_table, new_state, new_actions)
                target = reward + 0.95 * q_table[new_state][best_next_action]

            current_score = q_table[state][action]
            q_table[state][action] = update_score(current_score, target, 0.1)
            x, y, heading = new_x, new_y, new_heading

            if collision:
                collisions = collisions + 1
                finished = True
                break
            elif at_goal:
                goals_reached = goals_reached + 1
                finished = True
                break

        if not finished:
            timeouts = timeouts + 1

    training = {
        "episodes": episodes,
        "rows": rows,
        "cols": cols,
        "seed": seed,
        "pool_size": pool_size,
        "maze_seed_start": base_seed,
        "maze_seed_end": base_seed + pool_size - 1,
        "training_layout_signatures": training_layouts,
        "generator_version": 1,
        "reward_version": "goal_progress_v1",
        "max_moves": max_moves,
        "goals_reached": goals_reached,
        "collisions": collisions,
        "timeouts": timeouts,
        "learning_rate": 0.1,
        "discount_factor": 0.95,
        "final_epsilon": 0.1
    }
    return q_table, training


def state_feature_names():
    return ["front_open", "left_open", "right_open", "back_open", "goal_forward_sign", "goal_left_sign"]


def default_model_path():
    path = Path(__file__).resolve().parent / "models" / "maze_q_table.json"
    return path


def save_maze_model(q_table, training, path):
    path = Path(path)
    entries = []
    for state, scores in q_table.items():
        entries.append({"state": list(state), "scores": dict(scores)})
    model = {
        "schema_version": 1,
        "state_features": state_feature_names(),
        "actions": ["forward", "left", "right", "back"],
        "training": dict(training),
        "q_table": entries
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_suffix(path.suffix + ".tmp")
    temporary_path.write_text(json.dumps(model, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    temporary_path.replace(path)


def load_maze_model(path):
    path = Path(path)
    model = json.loads(path.read_text(encoding="utf-8"))
    if model.get("schema_version") != 1 or model.get("state_features") != state_feature_names():
        raise ValueError("This model uses an unsupported state format. Train a new maze model.")
    actions = ["forward", "left", "right", "back"]
    if model.get("actions") != actions:
        raise ValueError("The model has an unsupported action list.")

    q_table = {}
    for entry in model["q_table"]:
        state_values = entry["state"]
        if len(state_values) != 6:
            raise ValueError("Each model state needs six values.")
        for value in state_values[:4]:
            if type(value) is not bool:
                raise ValueError("The first four state values must be booleans.")
        for value in state_values[4:]:
            if type(value) is not int or value not in [-1, 0, 1]:
                raise ValueError("Goal-direction state values must be -1, 0, or 1.")
        state = tuple(state_values)
        if state in q_table:
            raise ValueError("The model contains duplicate states.")
        scores = entry["scores"]
        if set(scores) != set(actions):
            raise ValueError("The model has missing or unknown action scores.")
        checked_scores = {}
        for action in actions:
            score = scores[action]
            if type(score) not in [int, float] or not math.isfinite(score):
                raise ValueError("Action scores must be finite numbers.")
            checked_scores[action] = float(score)
        q_table[state] = checked_scores

    if set(q_table) != set(create_maze_q_table()):
        raise ValueError("The model is missing required states.")
    return q_table, model.get("training", {})


def load_or_train_maze_model(path=None):
    if path is None:
        path = default_model_path()
    path = Path(path)
    if path.exists():
        q_table, training = load_maze_model(path)
    else:
        print("Training the 5 x 5 maze action-ranking model...")
        q_table, training = train_maze()
        save_maze_model(q_table, training, path)
        print("Saved maze model:", path)
    return q_table, training


def main():
    parser = argparse.ArgumentParser(description="Train local, goal-conditioned maze action scores.")
    parser.add_argument("--maze", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--episodes", type=int, default=10000)
    parser.add_argument("--rows", type=int, default=5)
    parser.add_argument("--cols", type=int, default=5)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--pool-size", type=int, default=128)
    parser.add_argument("--base-seed", type=int, default=1000)
    parser.add_argument("--model", type=Path, default=default_model_path())
    args = parser.parse_args()
    if args.episodes < 1 or args.pool_size < 1 or args.rows < 1 or args.cols < 1 or args.rows * args.cols < 2:
        parser.error("Use positive episodes, dimensions, and pool size, with at least two cells.")

    q_table, training = train_maze(
        args.episodes, args.rows, args.cols, args.seed, args.pool_size, args.base_seed
    )
    save_maze_model(q_table, training, args.model)
    print("Saved maze model:", args.model)
    print("Training goals reached:", training["goals_reached"], "/", training["episodes"])
    print("Training timeouts:", training["timeouts"])
    print("This model ranks local actions. Backtracking memory is a separate solver component.")


if __name__ == "__main__":
    main()

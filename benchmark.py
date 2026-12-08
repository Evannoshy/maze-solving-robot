import argparse
import json
import random
from pathlib import Path

from maze import create_maze, maze_signature, shortest_path
from maze_learning import default_model_path, load_or_train_maze_model
from solver import solve_maze


def benchmark_size(q_table, size, count, first_seed, training_layouts=None):
    if training_layouts is None:
        training_layouts = set()
    modes = ["learned_memory", "learned", "memory", "goal_memory"]
    totals = {}
    for mode in modes:
        totals[mode] = {
            "episodes": count, "successes": 0, "collisions": 0,
            "timeouts": 0, "successful_moves": 0, "total_moves": 0,
            "backtracks": 0, "successful_shortest_moves": 0
        }

    for number in range(count):
        maze = create_maze(size, size, first_seed + number)
        if maze_signature(maze) in training_layouts:
            raise ValueError("A test maze duplicates a training layout. Choose different test seeds.")
        generator = random.Random(first_seed + number)
        cells = list(maze["walls"])
        maze["start"] = generator.choice(cells)
        maze["goal"] = generator.choice(cells)
        while maze["goal"] == maze["start"]:
            maze["goal"] = generator.choice(cells)
        heading = generator.choice([0, 90, 180, 270])
        oracle_moves = len(shortest_path(maze, maze["start"], maze["goal"])) - 1
        for mode in modes:
            result = solve_maze(maze, q_table, mode, heading=heading)
            values = totals[mode]
            values["collisions"] = values["collisions"] + result["collisions"]
            values["total_moves"] = values["total_moves"] + result["moves"]
            values["backtracks"] = values["backtracks"] + result["backtracks"]
            if result["success"]:
                values["successes"] = values["successes"] + 1
                values["successful_moves"] = values["successful_moves"] + result["moves"]
                values["successful_shortest_moves"] = values["successful_shortest_moves"] + oracle_moves
            elif result["reason"] == "move limit":
                values["timeouts"] = values["timeouts"] + 1

    reports = []
    for mode in modes:
        values = totals[mode]
        successes = values["successes"]
        report = {
            "size": size,
            "mode": mode,
            "episodes": count,
            "successes": successes,
            "success_percentage": successes / count * 100,
            "collisions": values["collisions"],
            "timeouts": values["timeouts"],
            "average_moves_all": values["total_moves"] / count,
            "average_backtracks": values["backtracks"] / count,
            "average_moves_successful": None,
            "average_shortest_moves_successful": None,
            "path_efficiency_successful": None
        }
        if successes:
            report["average_moves_successful"] = values["successful_moves"] / successes
            report["average_shortest_moves_successful"] = values["successful_shortest_moves"] / successes
            report["path_efficiency_successful"] = values["successful_shortest_moves"] / max(1, values["successful_moves"])
        reports.append(report)
    return reports


def run_benchmark(q_table, training, sizes, count, first_seed):
    if count < 1:
        raise ValueError("Use a positive test count.")
    for size in sizes:
        if size < 2:
            raise ValueError("Use maze sizes of at least two.")
    training_start = training.get("maze_seed_start")
    training_end = training.get("maze_seed_end")
    if training_start is not None and training_end is not None:
        if first_seed <= training_end and first_seed + count - 1 >= training_start:
            raise ValueError("Test seeds overlap the model's training maze seeds.")

    reports = []
    training_layouts = set(training.get("training_layout_signatures", []))
    for size in sizes:
        reports.extend(benchmark_size(q_table, size, count, first_seed, training_layouts))
    report = {
        "test_seed_start": first_seed,
        "test_seed_end": first_seed + count - 1,
        "training": dict(training),
        "max_moves": "4 times the number of cells",
        "starting_poses": "Deterministic random distinct start and goal cells, and a random heading per maze.",
        "notes": [
            "Learned-memory ranks unvisited corridors with Q-values; explicit DFS memory handles backtracking.",
            "Learned-only has no visited-cell or path memory.",
            "Memory and goal-memory are conventional exploration baselines.",
            "All modes filter blocked corridors using local sensors.",
            "Full-map BFS supplies only the shortest-path evaluation oracle."
        ],
        "results": reports
    }
    return report


def main():
    parser = argparse.ArgumentParser(description="Evaluate maze solving on seeds excluded from training.")
    parser.add_argument("--model", type=Path, default=default_model_path())
    parser.add_argument("--sizes", type=int, nargs="+", default=[5, 7, 10])
    parser.add_argument("--count", type=int, default=100)
    parser.add_argument("--seed", type=int, default=100000)
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parent / "results" / "benchmark.json")
    args = parser.parse_args()
    if args.count < 1:
        parser.error("Use a positive test count.")
    for size in args.sizes:
        if size < 2:
            parser.error("Use maze sizes of at least two.")

    q_table, training = load_or_train_maze_model(args.model)
    try:
        report = run_benchmark(q_table, training, args.sizes, args.count, args.seed)
    except ValueError as error:
        parser.error(str(error))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    print("Size | Mode           | Solved | Mean moves | Collisions")
    for result in report["results"]:
        print(
            f"{result['size']:>4} | {result['mode']:<14} | "
            f"{result['successes']:>3}/{result['episodes']:<3} | "
            f"{result['average_moves_all']:>10.1f} | {result['collisions']}"
        )
    print("Saved benchmark:", args.output)
    print("Explicit memory makes the connected-maze search complete; learned rankings choose its exploration order.")


if __name__ == "__main__":
    main()

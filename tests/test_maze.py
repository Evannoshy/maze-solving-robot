import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from benchmark import run_benchmark
from maze import (
    create_maze, maze_sensors, maze_state, maze_step, open_actions,
    relative_goal_offset, relative_heading, shortest_path, maze_signature
)
from maze_learning import (
    create_maze_q_table, choose_best_maze_action, load_maze_model,
    maze_reward, save_maze_model, train_maze
)
from maze_viewer import animate_maze, screen_position
from solver import choose_memory_action, observe_maze, solve_maze


class MazeEnvironmentTests(unittest.TestCase):
    def test_generation_is_repeatable_and_seeded(self):
        first = create_maze(5, 7, 10)
        self.assertEqual(first, create_maze(5, 7, 10))
        self.assertNotEqual(first["walls"], create_maze(5, 7, 11)["walls"])

    def test_walls_are_symmetric_closed_at_boundary_and_connected(self):
        maze = create_maze(5, 7, 13)
        passages = 0
        for (x, y), walls in maze["walls"].items():
            for heading, blocked in walls.items():
                if not blocked:
                    new_x, new_y, _, collision = maze_step(maze, x, y, heading, "forward")
                    self.assertFalse(collision)
                    self.assertFalse(maze["walls"][(new_x, new_y)][(heading + 180) % 360])
                    passages += 1
                elif heading == 0 and x == 6:
                    self.assertTrue(blocked)
            self.assertTrue(shortest_path(maze, (0, 0), (x, y)))
        self.assertEqual(passages // 2, 34)
        for x in range(7):
            self.assertTrue(maze["walls"][(x, 0)][270])
            self.assertTrue(maze["walls"][(x, 4)][90])
        for y in range(5):
            self.assertTrue(maze["walls"][(0, y)][180])
            self.assertTrue(maze["walls"][(6, y)][0])

    def test_sensors_are_local_and_range_limited(self):
        maze = create_maze(1, 8, 0)
        self.assertEqual(maze_sensors(maze, 0, 0, 0), {"forward": 3, "left": 0, "right": 0, "back": 0})
        self.assertEqual(open_actions(maze_sensors(maze, 0, 0, 0)), ["forward"])
        self.assertEqual(maze_sensors(maze, 0, 0, 180)["back"], 3)
        with self.assertRaises(ValueError):
            maze_sensors(maze, 0, 0, 0, max_range=0)

    def test_blocked_action_does_not_move_or_turn(self):
        maze = create_maze(1, 2, 3)
        self.assertEqual(maze_step(maze, 0, 0, 90, "forward"), (0, 0, 90, True))
        self.assertEqual(maze_step(maze, 0, 0, 90, "right"), (1, 0, 0, False))
        self.assertEqual(relative_heading(0, "back"), 180)

    def test_goal_direction_rotates_with_robot(self):
        expected = {0: (2, 1), 90: (1, -2), 180: (-2, -1), 270: (-1, 2)}
        for heading, offsets in expected.items():
            self.assertEqual(relative_goal_offset(2, 2, heading, 4, 3), offsets)
        sensors = {"forward": 1, "left": 0, "right": 1, "back": 0}
        self.assertEqual(maze_state(sensors, 2, 2, 90, 4, 3), (True, False, True, False, 1, -1))

    def test_invalid_geometry_inputs(self):
        with self.assertRaises(ValueError):
            create_maze(0, 4, 1)
        with self.assertRaises(ValueError):
            maze_step(create_maze(2, 2, 1), 0, 0, 45, "forward")
        with self.assertRaises(ValueError):
            relative_heading(0, "teleport")


class MazeLearningTests(unittest.TestCase):
    def test_table_has_goal_conditioned_states_and_independent_rows(self):
        table = create_maze_q_table()
        self.assertEqual(len(table), 144)
        states = list(table)
        table[states[0]]["left"] = 2
        self.assertEqual(table[states[1]]["left"], 0)

    def test_action_selection_respects_sensor_mask(self):
        table = create_maze_q_table()
        state = next(iter(table))
        table[state]["forward"] = 100
        table[state]["left"] = 1
        self.assertEqual(choose_best_maze_action(table, state, ["left", "back"]), "left")
        self.assertIsNone(choose_best_maze_action(table, state, []))

    def test_rewards_and_terminal_priority(self):
        self.assertEqual(maze_reward(0, 0, 1, 0, 1, 0, True), -10)
        self.assertEqual(maze_reward(0, 0, 1, 0, 1, 0, False), 10)
        self.assertAlmostEqual(maze_reward(0, 0, 1, 0, 2, 0, False), 0.15)
        self.assertAlmostEqual(maze_reward(1, 0, 0, 0, 2, 0, False), -0.35)

    def test_training_is_reproducible_and_updates_values(self):
        first, first_info = train_maze(100, 3, 3, 7, 8, 500)
        second, second_info = train_maze(100, 3, 3, 7, 8, 500)
        self.assertEqual(first, second)
        self.assertEqual(first_info, second_info)
        self.assertNotEqual(first, create_maze_q_table())
        self.assertEqual(first_info["goals_reached"] + first_info["timeouts"] + first_info["collisions"], 100)

    def test_model_round_trip_and_validation(self):
        table, training = train_maze(50, 3, 3, 9, 4, 500)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "model.json"
            save_maze_model(table, training, path)
            loaded, loaded_info = load_maze_model(path)
            self.assertEqual(loaded, table)
            self.assertEqual(loaded_info, training)
            model = json.loads(path.read_text())
            model["q_table"][0]["scores"]["forward"] = "not a number"
            path.write_text(json.dumps(model))
            with self.assertRaises(ValueError):
                load_maze_model(path)


class MemorySolverTests(unittest.TestCase):
    def test_unseen_sizes_solve_within_depth_first_bound(self):
        table = create_maze_q_table()
        backtracks = 0
        for size in [2, 3, 5, 7, 10]:
            for seed in range(90000, 90010):
                maze = create_maze(size, size, seed)
                result = solve_maze(maze, table)
                self.assertTrue(result["success"])
                self.assertEqual(result["collisions"], 0)
                self.assertLessEqual(result["moves"], 2 * (size * size - 1))
                self.assertEqual((result["trajectory"][-1]["x"], result["trajectory"][-1]["y"]), maze["goal"])
                backtracks += result["backtracks"]
        self.assertGreater(backtracks, 0)

    def test_each_recorded_move_is_adjacent_and_open(self):
        maze = create_maze(7, 7, 90010)
        result = solve_maze(maze, create_maze_q_table())
        for old, new in zip(result["trajectory"], result["trajectory"][1:]):
            expected = maze_step(maze, old["x"], old["y"], old["heading"], new["action"])
            self.assertEqual(expected, (new["x"], new["y"], new["heading"], False))

    def test_memory_decision_needs_no_wall_map(self):
        table = create_maze_q_table()
        observation = {
            "x": 0, "y": 0, "heading": 0, "goal": (1, 1),
            "sensors": {"forward": 1, "left": 1, "right": 0, "back": 0},
            "state": (True, True, False, False, 1, 1)
        }
        action, source = choose_memory_action(observation, table, {(0, 0)}, [(0, 0)], "learned_memory")
        self.assertIn(action, ["forward", "left"])
        self.assertEqual(source, "learned ranking")

    def test_start_at_goal_and_move_limit(self):
        maze = create_maze(1, 1, 0)
        result = solve_maze(maze, create_maze_q_table())
        self.assertTrue(result["success"])
        self.assertEqual(result["moves"], 0)
        result = solve_maze(create_maze(3, 3, 0), create_maze_q_table(), max_moves=0)
        self.assertFalse(result["success"])
        self.assertEqual(result["reason"], "move limit")

    def test_cycle_and_unreachable_goal_terminate(self):
        maze = create_maze(3, 3, 5)
        for (x, y), walls in maze["walls"].items():
            walls[0] = x == 2
            walls[90] = y == 2
            walls[180] = x == 0
            walls[270] = y == 0
        result = solve_maze(maze, create_maze_q_table())
        self.assertTrue(result["success"])
        for walls in maze["walls"].values():
            for heading in walls:
                walls[heading] = True
        result = solve_maze(maze, create_maze_q_table())
        self.assertFalse(result["success"])
        self.assertEqual(result["reason"], "exploration exhausted")

    def test_evaluation_does_not_update_model(self):
        table = create_maze_q_table()
        before = copy.deepcopy(table)
        solve_maze(create_maze(7, 7, 5), table)
        self.assertEqual(table, before)

    def test_test_seeds_must_not_overlap_training(self):
        training = {"maze_seed_start": 1000, "maze_seed_end": 1127}
        with self.assertRaises(ValueError):
            run_benchmark(create_maze_q_table(), training, [5], 10, 1100)

    def test_different_seed_cannot_hide_training_layout_overlap(self):
        maze = create_maze(5, 5, 100000)
        training = {"training_layout_signatures": [maze_signature(maze)]}
        with self.assertRaises(ValueError):
            run_benchmark(create_maze_q_table(), training, [5], 1, 100000)


class MazeViewerTests(unittest.TestCase):
    def test_cell_centres_fit_the_display(self):
        self.assertEqual(screen_position(0, 0, 5, 5, 50), (-100, -100))
        self.assertEqual(screen_position(4, 4, 5, 5, 50), (100, 100))

    def test_animation_replays_the_validated_trajectory(self):
        class Drawing:
            instances = []
            def __init__(self):
                self.x, self.y = 0, 0
                self.positions = []
                Drawing.instances.append(self)
            def goto(self, x, y):
                self.x, self.y = x, y
                self.positions.append((x, y))
            def __getattr__(self, name):
                if name in ["hideturtle", "pensize", "penup", "pendown", "shape", "color", "shapesize", "setheading", "pencolor", "write", "clear"]:
                    return lambda *args, **kwargs: None
                raise AttributeError(name)
        class Screen:
            def setup(self, *args): pass
            def title(self, *args): pass
            def tracer(self, *args): pass
            def onkey(self, *args): pass
            def listen(self): pass
            def bye(self): pass
            def update(self): pass
        maze = create_maze(5, 5, 90000)
        result = solve_maze(maze, create_maze_q_table())
        with patch("maze_viewer.turtle.Turtle", Drawing), patch("maze_viewer.turtle.Screen", Screen), patch("maze_viewer.turtle.done"), patch("maze_viewer.sleep"):
            animate_maze(maze, result, 0)
        robot = Drawing.instances[3]
        self.assertEqual(len(robot.positions), len(result["trajectory"]))
        expected = screen_position(4, 4, 5, 5, 70)
        self.assertEqual((robot.x, robot.y), expected)


if __name__ == "__main__":
    unittest.main()

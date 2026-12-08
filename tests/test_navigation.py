import copy
import random
import unittest
from unittest.mock import patch

from environment import (
    front_distance_in_room, read_sensors, get_state,
    turn_heading, forward_position, hits_wall, room_step
)
from learning import (
    create_navigation_q_table, choose_best_navigation_action,
    choose_navigation_action, navigation_reward,
    calculate_navigation_target, train_navigation,
    evaluate_navigation, evaluate_navigation_suite, train, evaluate
)


class EnvironmentTests(unittest.TestCase):
    def test_directional_sensors(self):
        expected = {
            0: {"front": 40, "left": 25, "right": 35},
            90: {"front": 25, "left": 20, "right": 40},
            180: {"front": 20, "left": 35, "right": 25},
            270: {"front": 35, "left": 40, "right": 20}
        }
        for heading, readings in expected.items():
            with self.subTest(heading=heading):
                self.assertEqual(read_sensors(20, 35, heading, 60), readings)

    def test_sensor_threshold(self):
        self.assertEqual(get_state({"front": 10, "left": 11, "right": 0}), (False, True, False))

    def test_heading_wrap(self):
        self.assertEqual(turn_heading(0, "right"), 270)
        self.assertEqual(turn_heading(270, "left"), 0)
        self.assertEqual(turn_heading(90, "forward"), 90)

    def test_invalid_direction_is_rejected(self):
        with self.assertRaises(ValueError):
            front_distance_in_room(20, 35, 45, 60)
        with self.assertRaises(ValueError):
            forward_position(20, 35, 45, 2)
        with self.assertRaises(ValueError):
            turn_heading(0, "stop")

    def test_forward_directions(self):
        expected = {0: (22, 35), 90: (20, 37), 180: (18, 35), 270: (20, 33)}
        for heading, position in expected.items():
            self.assertEqual(forward_position(20, 35, heading, 2), position)

    def test_wall_boundaries(self):
        self.assertFalse(hits_wall(20, 35, 60))
        for x, y in [(0, 35), (60, 35), (20, 0), (20, 60), (-1, 20), (20, 61)]:
            self.assertTrue(hits_wall(x, y, 60))

    def test_room_actions_and_blocked_movement(self):
        self.assertEqual(room_step(20, 35, 0, "forward", 60), (22, 35, 0, False))
        self.assertEqual(room_step(20, 35, 0, "left", 60), (20, 35, 90, False))
        self.assertEqual(room_step(20, 35, 0, "right", 60), (20, 35, 270, False))
        self.assertEqual(room_step(59, 35, 0, "forward", 60), (59, 35, 0, True))
        self.assertEqual(room_step(1, 35, 180, "forward", 60), (1, 35, 180, True))


class NavigationTests(unittest.TestCase):
    def test_state_scores_are_independent(self):
        table = create_navigation_q_table()
        self.assertEqual(len(table), 8)
        table[(False, True, False)]["left"] = 5
        self.assertEqual(table[(True, True, True)]["left"], 0)

    def test_best_action_and_ties(self):
        table = create_navigation_q_table()
        state = (False, True, True)
        self.assertEqual(choose_best_navigation_action(table, state), "forward")
        table[state]["left"] = 5
        table[state]["right"] = 5
        self.assertEqual(choose_best_navigation_action(table, state), "left")
        table[state]["right"] = 6
        self.assertEqual(choose_best_navigation_action(table, state), "right")

    def test_exploration_and_greedy_selection(self):
        table = create_navigation_q_table()
        state = (False, True, True)
        table[state]["left"] = 5
        with patch("learning.random.random", return_value=0.5):
            self.assertEqual(choose_navigation_action(table, state, 0), "left")
        with patch("learning.random.random", return_value=0), patch("learning.random.choice", return_value="right"):
            self.assertEqual(choose_navigation_action(table, state, 1), "right")

    def test_rewards(self):
        self.assertEqual(navigation_reward("forward", True), -100)
        self.assertEqual(navigation_reward("forward", False), 1)
        self.assertEqual(navigation_reward("left", False), -0.1)

    def test_target_includes_all_actions(self):
        table = create_navigation_q_table()
        state = (False, True, True)
        table[state]["right"] = 5
        self.assertEqual(calculate_navigation_target(table, state, 1, False, 0.9), 5.5)
        self.assertEqual(calculate_navigation_target({}, None, -100, True, 0.9), -100)

    def test_turning_in_place_is_visible_in_metrics(self):
        table = create_navigation_q_table()
        for state in table:
            table[state]["left"] = 1
        result = evaluate_navigation(table, 30, 30, 0)
        self.assertFalse(result["collision"])
        self.assertEqual(result["forward_distance"], 0)
        self.assertEqual(result["turns"], 100)


class TrainingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        previous_random_state = random.getstate()
        random.seed(0)
        cls.table = train_navigation(3000)
        random.setstate(previous_random_state)

    def test_training_improves_movement_and_collision_avoidance(self):
        before = evaluate_navigation_suite(create_navigation_q_table())
        after = evaluate_navigation_suite(self.table)
        self.assertEqual(before["collisions"], before["episodes"])
        self.assertEqual(after["episodes"], 196)
        self.assertEqual(after["collisions"], 0)
        self.assertGreater(after["average_forward_distance"], 100)

    def test_evaluation_does_not_modify_scores(self):
        before = copy.deepcopy(self.table)
        evaluate_navigation(self.table, 30, 30, 0, max_steps=200)
        self.assertEqual(self.table, before)

    def test_original_wall_stopping_still_works(self):
        previous_random_state = random.getstate()
        random.seed(0)
        table = train(1000)
        random.setstate(previous_random_state)
        self.assertEqual(evaluate(table, 30), 10)
        self.assertEqual(evaluate(table, 31), 9)


if __name__ == "__main__":
    unittest.main()

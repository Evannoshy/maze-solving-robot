# Maze Solving Robot

A Python learning project working toward a maze-solving robot simulation.

The current simulations cover differential-drive motion, turning, simple front-distance sensing, and stopping before a single wall. Maze navigation and reinforcement learning are future milestones.

## Run the project

Use Python with Tkinter support. The project currently uses only Python's standard library; there are no additional packages to install.

In PowerShell, open the project folder and create a local environment:

```powershell
python -m venv .venv
```

Run the step-by-step implementation:

```powershell
.\.venv\Scripts\python.exe .\practice.py
```

An animation window opens. Let the simulation finish and print its results before closing the window.

## Files

| File | Purpose |
| --- | --- |
| `practice.py` | Movement functions and the main wall-stopping animation. The other examples reuse these functions. |
| `controller.py` | The original rule-based controller: move forward above 10 cm, otherwise stop. |
| `ml_practice.py` | Reinforcement-learning exercises: rewards, training steps, a Q-table, action selection, score updates, and targets. |
| `wheel_motion.py` | Calculates centre travel, turn duration, and turning angle using the movement functions. |
| `robot_sim.py` | Animates forward movement, a left turn, and another forward movement with ordinary loops. |
| `wall_sensor_sim.py` | A wall-sensor example that measures from the robot's front rather than its centre. |

Run another example by replacing `practice.py` in the command with its filename.

Headings and turn rates use degrees and degrees per second. The trigonometry inside `move_at_heading` converts degrees to radians when needed. Distances use centimetres and durations use seconds.

Each animation is inside a `run_simulation` function. The `if __name__ == "__main__"` line runs it when the file is launched directly. Importing a movement function for a training exercise does not open an animation window.

## Next: reinforcement learning

The first learning task will be a small Q-learning controller for moving toward a wall and stopping. It will receive a distance reading, choose between moving and stopping, and receive a reward. The existing controller will remain the rule-based baseline for comparison.

The reward function, training step, Q-table, action selection, score update, and target calculation are implemented in `ml_practice.py`. The next exercise is connecting one experience to a Q-table update; the full training loop is still to come.

## Progress

- [x] Calculate straight motion and heading changes.
- [x] Combine wheel speeds into two-dimensional motion.
- [x] Animate a robot with Python Turtle.
- [x] Sense a single wall and choose wheel speeds from its distance.
- [x] Reuse movement functions without starting an animation.
- [x] Define rewards and a small training environment.
- [x] Implement the Q-learning helper functions.
- [ ] Connect experience to a Q-table update and build the training loop.
- [ ] Train a Q-learning controller and compare it with the existing controller.
- [ ] Extend sensing to different headings and multiple walls.
- [ ] Build and navigate a maze.
- [ ] Add more realistic physics and control.

The `.venv` and `__pycache__` folders are generated locally and are excluded from version control.

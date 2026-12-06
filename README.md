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
.\.venv\Scripts\python.exe .\simulation.py
```

An animation window opens. Let the simulation finish and print its results before closing the window.

## Files

| File | Purpose |
| --- | --- |
| `robot.py` | Movement, heading, wheel-speed, and distance calculations. |
| `simulation.py` | The main wall-stopping animation, using the movement functions. Run this to watch the robot. |
| `controller.py` | The original rule-based controller: move forward above 10 cm, otherwise stop. |
| `learning.py` | Your reinforcement-learning helpers: rewards, training steps, Q-table, action selection, score updates, and targets. |
| `archive/` | The three earlier demonstrations, kept for reference. |

The main folder contains the code we will continue building on. The earlier examples are available from the project folder with these commands:

```powershell
.\.venv\Scripts\python.exe -m archive.robot_sim
.\.venv\Scripts\python.exe -m archive.wall_sensor_sim
.\.venv\Scripts\python.exe -m archive.wheel_motion
```

Headings and turn rates use degrees and degrees per second. The trigonometry inside `move_at_heading` converts degrees to radians when needed. Distances use centimetres and durations use seconds.

The main animation in `simulation.py` is inside a `run_simulation` function. The `if __name__ == "__main__"` line runs it when the file is launched directly. Importing movement functions from `robot.py` or ML helpers from `learning.py` does not open an animation window.

## Next: reinforcement learning

The first learning task will be a small Q-learning controller for moving toward a wall and stopping. It will receive a distance reading, choose between moving and stopping, and receive a reward. The existing controller will remain the rule-based baseline for comparison.

The reward function, training step, Q-table, action selection, score update, and target calculation are implemented in `learning.py`. The next exercise is connecting one experience to a Q-table update; the full training loop is still to come.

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

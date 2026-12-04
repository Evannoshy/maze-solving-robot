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
| `practice.py` | Main step-by-step implementation: motion functions, a simulated wall sensor, and a Turtle animation. |
| `controller.py` | Chooses forward wheel speeds or stops based on the distance reading. |
| `wheel_motion.py` | Calculates centre travel and turning angle from wheel speeds. |
| `robot_sim.py` | Animates a predefined sequence of forward movements and a turn. |
| `wall_sensor_sim.py` | A separate wall-sensor example that includes the robot's front offset. |

Run another example by replacing `practice.py` in the command with its filename.

## Progress

- [x] Calculate straight motion and heading changes.
- [x] Combine wheel speeds into two-dimensional motion.
- [x] Animate a robot with Python Turtle.
- [x] Sense a single wall and choose wheel speeds from its distance.
- [ ] Extend sensing to different headings and multiple walls.
- [ ] Build and navigate a maze.
- [ ] Add more realistic physics and control.
- [ ] Explore reinforcement learning and compare it with a rule-based navigator.

The `.venv` and `__pycache__` folders are generated locally and are excluded from version control.

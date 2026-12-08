# Maze Solving Robot - 2D

A working 2D maze-solving simulation built with small Python functions, dictionaries, explicit conditions, and ordinary loops.

The main solver combines **Q-learning action rankings with explicit exploration/backtracking memory**. It knows the goal coordinate and its ideal simulated cell pose. Its action selector receives local corridor readings and memory, not the global wall map.

## Learning report

[Read my learning journey (PDF)](docs/learning-report.pdf): a first-person account of what I tried, where I got stuck, and what I learned while building the simulation. It follows the progression from wheel motion and Python dictionaries to Q-learning, maze exploration, and questioning what the learned algorithm actually contributes. The 51-page black-and-white report includes nine diagrams from real project data, with all 86 functions and 37 tests explained in reference appendices. It documents revision `27b4c23` and includes fixed source links.

## Demo clips

These are rendered replays of complete runs from the included model, at 0.4 seconds per cell. They use the same maze generator and solver as the interactive simulation; no moves have been removed. Blue shows exploration and orange shows memory backtracking.

**Maze 7001:** 32 moves, 3 backtracks, no collisions (15.8 seconds, including the opening and final pauses).

![Maze solver exploring and backtracking to the goal](docs/media/maze-7x7-seed-7001.gif)

[Download the MP4](docs/media/maze-7x7-seed-7001.mp4)

<details>
<summary>Another maze with more backtracking</summary>

**Maze 7004:** 38 moves, 12 backtracks, no collisions (18.2 seconds).

![A different maze with more memory backtracking](docs/media/maze-7x7-seed-7004.gif)

[Download the MP4](docs/media/maze-7x7-seed-7004.mp4)

</details>

To replay these layouts in the interactive window, run `simulation.py --seed 7001` or `simulation.py --seed 7004` with the project Python environment. Normal runs without a seed still generate fresh random mazes.

## Run the maze solver

Open `simulation.py` in VS Code and press **Run Python File**, or run this command from the project folder in PowerShell:

```powershell
.\.venv\Scripts\python.exe .\simulation.py
```

Each normal launch opens a fresh randomly generated 7 x 7 maze. You do not need to change any code or retrain the model between runs. The optional `--maze` flag still works, but the maze is now the default animation.

The robot moves smoothly at **0.4 seconds per cell** so its decisions are easier to follow. Green marks the start, gold marks the goal, blue is exploration, and orange is memory-driven backtracking. The status text shows the current action and decision source. Press Esc or close the window to finish. The entire maze is drawn for the viewer; the controller still receives only local observations.

A saved model is included in `models/maze_q_table.json`. If it is missing, the first launch trains and saves a replacement automatically. Later launches load it without retraining.

### Change the speed

`--delay` is the number of seconds per cell move. A larger value makes the robot slower:

```powershell
# Slower: 0.8 seconds per cell
.\.venv\Scripts\python.exe .\simulation.py --delay 0.8

# Faster: 0.1 seconds per cell
.\.venv\Scripts\python.exe .\simulation.py --delay 0.1
```

### Replay a maze or change its size

The maze seed is printed in the terminal and shown in the window. To replay a layout, use the same `--seed` and `--size`. Omitting `--seed` generates a fresh maze on the next launch.

```powershell
# Fresh random 10 x 10 maze
.\.venv\Scripts\python.exe .\simulation.py --size 10

# Repeat this specific 7 x 7 layout
.\.venv\Scripts\python.exe .\simulation.py --size 7 --seed 7001

# Choose a start cell, goal cell, and initial heading
.\.venv\Scripts\python.exe .\simulation.py --size 7 --seed 7001 --start 2 3 --goal 6 6 --heading 90
```

Maze coordinates are zero-based cells, with x increasing right and y increasing up. Each maze action turns toward a chosen corridor and advances one cell. This is an ideal 2D cell-motion model; the room examples retain their centimetre-based movement calculations.

## Run without opening a window

```powershell
.\.venv\Scripts\python.exe .\simulation.py --maze --headless --size 7 --seed 7001
```

The command prints the seed, outcome, cell moves, backtracks, and collisions without drawing or waiting for animation. `--max-moves 200` sets a custom action budget; by default it is four times the number of cells.

## What learning does, and what memory does

The Q-table has 144 possible states. A state contains:

1. Whether the front, left, right, and back corridors are open.
2. Whether the goal is ahead, behind, or aligned with the robot.
3. Whether the goal is to the left, right, or aligned with the robot.

Range readings are limited to three cells. Goal direction comes from the known goal coordinate and ideal simulated pose. No global wall layout is passed into the ranking function.

Q-learning updates scores for `forward`, `left`, `right`, and `back`. The reward is +10 for reaching the goal, -10 for a collision, and otherwise a -0.1 movement cost plus 0.25 times the reduction in Manhattan distance to the goal.

The default `learned_memory` solver uses those scores to rank **unvisited** open corridors. A visited-cell set and path stack handle dead ends and prevent endless loops. If no unvisited corridor remains, the solver returns to the parent cell. For a connected maze and a sufficient move budget, that exhaustive search supplies completeness; the Q-table controls the exploration order.

The compact local state cannot uniquely identify every place in an arbitrary maze. Accordingly, the pure learned policy can still loop or time out. The benchmark reports that mode separately rather than attributing memory/search success to learning alone.

Blocked directions are filtered using local sensors before a move. Zero wall collisions in these modes is therefore partly a property of the movement guard, not a standalone measure of learning quality.

Compare modes on the same maze by keeping the size and seed fixed:

```powershell
.\.venv\Scripts\python.exe .\simulation.py --size 7 --seed 7001 --mode learned_memory
.\.venv\Scripts\python.exe .\simulation.py --size 7 --seed 7001 --mode learned
.\.venv\Scripts\python.exe .\simulation.py --size 7 --seed 7001 --mode memory
.\.venv\Scripts\python.exe .\simulation.py --size 7 --seed 7001 --mode goal_memory
```

| Mode | Corridor order | Backtracking memory |
| --- | --- | --- |
| `learned_memory` | Learned Q-values | Yes |
| `learned` | Learned Q-values | No |
| `memory` | Fixed forward/left/right/back order | Yes |
| `goal_memory` | Nearest-to-goal neighbor first | Yes |

The two conventional memory modes are baselines. A stronger goal-distance heuristic may outperform the learned ordering; the report includes it for an honest comparison.

## Train and save a model

```powershell
.\.venv\Scripts\python.exe .\learning.py --maze --episodes 10000 --seed 42
```

Equivalently, run `maze_learning.py` directly. The default training pool contains 128 generated 5 x 5 mazes with seeds 1000 through 1127. Starts, goals, and headings vary during training. Exploration decreases from 0.6 to 0.1. Episodes stop on reaching the goal, collision, or the move limit.

The JSON model includes Q-values, feature names, training settings, and fingerprints of the training layouts. It is validated when loaded. Training with the same settings and seeds is repeatable.

## Evaluate unseen mazes

```powershell
.\.venv\Scripts\python.exe .\benchmark.py --count 100 --sizes 5 7 10 --seed 100000
```

This tests 100 seed cases per size, with identical starts, goals, headings, and budgets across all four modes. It rejects overlapping training/test seed ranges and test layouts that duplicate training layouts. The 5 x 5-trained model is reused on 7 x 7 and 10 x 10 mazes without retraining.

Results are saved to `results/benchmark.json`, including failures and timeouts, average moves over **all** attempts, successful-path efficiency, collisions, and backtracks. The included report records the checked model's actual results.

A full-map BFS computes an ideal shortest route for evaluation only. It is an oracle with more information than the agent; its route is never used to train or steer the solver.

## File guide

| File | Purpose |
| --- | --- |
| `simulation.py` | Main entry point: a fresh random maze by default; `--wall` and `--navigation` open the earlier demos. |
| `maze.py` | Maze generation, local sensors, goal-aware states, movement, and the shortest-path evaluation oracle. |
| `maze_learning.py` | Maze Q-learning, rewards, model validation, and JSON save/load. |
| `solver.py` | Learned corridor ranking plus explicit exploration/backtracking memory. |
| `maze_viewer.py` | Draws and replays the solver's validated actions. |
| `benchmark.py` | Held-out evaluation and baseline comparisons. |
| `tools/export_demo.py` | Exports complete solver runs as GIF and MP4 demo clips. |
| `docs/media/` | Demo clips, final frames, and their run summaries. |
| `learning.py` | Your original wall-stopping and room-navigation learners. |
| `environment.py` | Your original room sensors, movement, and collisions. |
| `robot.py`, `controller.py` | The earlier wheel calculations and stopping controllers. |
| `tests/` | Repeatable checks for both the earlier work and the maze solver. |
| `models/`, `results/` | Saved Q-table and benchmark report. |
| `archive/` | Earlier demonstrations kept for reference. |

## Export your own demo clips

The simulation itself uses Python's standard library. Exporting GIF and MP4 files needs two optional packages:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-demo.txt
.\.venv\Scripts\python.exe .\tools\export_demo.py --size 7 --seed 7001
.\.venv\Scripts\python.exe .\tools\export_demo.py --size 7 --seed 7004
```

The exporter saves a looping GIF, an H.264 MP4, a final-frame PNG, and a JSON summary in `docs/media/`. It renders the actual solver trajectory without opening or recording your desktop. Use `--output <folder>` to save elsewhere. The MP4 files can also be uploaded to a LinkedIn post.

## Earlier examples

```powershell
.\.venv\Scripts\python.exe .\learning.py
.\.venv\Scripts\python.exe .\simulation.py --wall
.\.venv\Scripts\python.exe .\learning.py --navigation
.\.venv\Scripts\python.exe .\simulation.py --navigation
.\.venv\Scripts\python.exe -m archive.robot_sim
```

## Setup and checks

The project uses Python's standard library. Python with Tkinter is required for the animations. On a fresh machine with Python installed, create an environment:

```powershell
python -m venv .venv
```

Run the checks:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The suite covers geometry, sensor rotation, goal features, action masking, collision handling, learning updates, saved models, backtracking, cycles, move limits, held-out data, and animation wiring. Importing a module does not start training or open a window.

## Completed 2D scope

- [x] Learned wall stopping and room boundary avoidance.
- [x] Procedural connected mazes with internal walls and destinations.
- [x] Goal-aware Q-learning and saved model loading.
- [x] Explicit exploration memory and dead-end backtracking.
- [x] Fresh random maze on each normal run, with fixed-seed replay.
- [x] Smooth 2D animation with adjustable speed, maze size, start, goal, and solver mode.
- [x] Unseen-seed/layout evaluation and conventional baselines.
- [x] Tests and reproducible run instructions.

The point robot has exact cell localization and deterministic moves. Recurrent neural policies, noisy localization, physical wheel/PID control, 3D MuJoCo simulation, and embedded hardware are future stages, outside this 2D milestone.

Local `.venv`, caches, temporary files, and recovery copies in `.backups/` are excluded from Git.

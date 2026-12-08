# Maze-solving robot

This started with a Python turtle moving towards a wall. I built it up into a 2D maze simulation while learning Python and Q-learning after CS1101S.

The current solver uses depth-first exploration with backtracking. A Q-table helps choose which unexplored corridor to try first. The robot keeps a visited-cell set and a stack so it can leave dead ends and continue searching.

## What I learned

[Read my learning report (PDF)](docs/learning-report.pdf)

I wrote about the parts I got stuck on, including dictionaries, return values, training loops, and understanding what the learning algorithm actually contributes. The report follows the project from the early exercises to the maze solver, with diagrams from actual runs. The function notes and tests are in the appendices.

## Demo

Blue is exploration. Orange is backtracking. This complete run takes 32 moves, including 3 backtracks, at 0.4 seconds per cell.

![A complete run through maze 7001](docs/media/maze-7x7-seed-7001.gif)

[MP4 version](docs/media/maze-7x7-seed-7001.mp4)

<details>
<summary>A different maze with more backtracking</summary>

Seed 7004 takes 38 moves, including 12 backtracks.

![A run through maze 7004](docs/media/maze-7x7-seed-7004.gif)

[MP4 version](docs/media/maze-7x7-seed-7004.mp4)

</details>

Both clips replay the solver's recorded moves from start to goal. They can be reproduced with the seeds shown above.

## Run it

Python with Tkinter is required. The simulation uses the standard library, so there are no packages to install for a normal run.

From the project folder in Windows PowerShell:

```powershell
# Create the environment once
python -m venv .venv

# Start the simulation
.\.venv\Scripts\python.exe .\simulation.py
```

In VS Code, open `simulation.py` and use **Run Python File**.

Each launch generates a random 7 x 7 maze. The saved Q-table is reused between runs. If `models/maze_q_table.json` is missing, the program trains and saves a replacement.

The robot moves at 0.4 seconds per cell. Green marks the start and gold marks the goal. The text below the maze shows the action and whether it came from the learned scores or backtracking. Press Esc or close the window to finish.

### Change the run

```powershell
# Slow it down further
.\.venv\Scripts\python.exe .\simulation.py --delay 0.8

# Generate a larger maze
.\.venv\Scripts\python.exe .\simulation.py --size 10

# Replay a particular layout
.\.venv\Scripts\python.exe .\simulation.py --size 7 --seed 7001

# Set the starting pose and goal
.\.venv\Scripts\python.exe .\simulation.py --seed 7001 --start 2 3 --goal 6 6 --heading 90

# Print the result without opening a window
.\.venv\Scripts\python.exe .\simulation.py --seed 7001 --headless
```

A larger `--delay` means slower movement. The seed is printed in the terminal and shown in the window. Keep the same size and seed to repeat a layout, or leave out the seed for a fresh run. `--max-moves 200` changes the action limit; the default is four times the number of cells.

Coordinates start at `(0, 0)` in the bottom-left cell. x increases right and y increases up. Headings are 0, 90, 180, and 270 degrees. Each maze action turns towards a corridor and advances one cell.

## How it chooses a route

At each cell, the default solver:

1. Reads the open directions around the robot.
2. Removes directions leading to cells it has already visited.
3. Uses the Q-values to choose among the remaining directions.
4. Returns to the parent cell on its stack when there are no new directions to explore.

The Q-table has 144 states. Each state records four open/blocked directions and two goal directions: ahead, behind, or aligned; and left, right, or aligned. Sensor readings reach up to three cells, but the table keeps just the open/blocked part.

The simulation gives the robot exact coordinates and a known goal. The decision helper receives local readings and route memory. The window draws the whole map so a person can follow the run.

BFS calculates a shortest route from the full map for comparison. That route is never passed into the controller. Given a complete map and equal move costs, BFS would be enough to find a shortest path. The current solver explores as it goes, and its route can include substantial backtracking.

### Compare the four modes

| Mode | Which direction comes first? | Uses exploration memory? |
| --- | --- | --- |
| `learned_memory` | Highest Q-value among unvisited open neighbors | Yes |
| `learned` | Highest Q-value among all open neighbors | No |
| `memory` | Fixed forward, left, right, back order | Yes |
| `goal_memory` | Unvisited neighbor closest to the goal by Manhattan distance | Yes |

Keep the seed and size fixed when comparing them:

```powershell
.\.venv\Scripts\python.exe .\simulation.py --seed 7001 --mode learned_memory
.\.venv\Scripts\python.exe .\simulation.py --seed 7001 --mode learned
.\.venv\Scripts\python.exe .\simulation.py --seed 7001 --mode memory
.\.venv\Scripts\python.exe .\simulation.py --seed 7001 --mode goal_memory
```

## Results

The saved benchmark runs 100 cases at each size. Every mode gets the same layouts, starting poses, goals, and action limits. The table was trained on 5 x 5 mazes and reused at the larger sizes.

| Maze size | Learned + memory | Learned alone | Fixed order + memory | Goal distance + memory |
| --- | --- | --- | --- | --- |
| 5 x 5 | 100/100 | 47/100 | 100/100 | 100/100 |
| 7 x 7 | 100/100 | 28/100 | 100/100 | 100/100 |
| 10 x 10 | 100/100 | 13/100 | 100/100 | 100/100 |

Memory is doing much of the work here. Different junctions can share the same Q-state, so the learned-only policy can keep repeating itself. With enough moves, the memory-based search visits the reachable cells and can find the goal even with an untrained table.

The learned ordering uses fewer average moves than the fixed-order version in this benchmark. The simple goal-distance heuristic does better on 5 x 5 and 7 x 7; the learned ordering is slightly better on 10 x 10. For example, the 7 x 7 averages are 22.2 moves for learned + memory, 30.5 for fixed order + memory, and 20.0 for goal distance + memory.

All modes filter blocked actions before moving. Their zero-collision results therefore include the effect of that programmed check.

The full results, including failures, timeouts, and route lengths, are in [results/benchmark.json](results/benchmark.json). Mean move counts include failed attempts. The benchmark rejects training seed overlap and identical training wall layouts.

To repeat the benchmark:

```powershell
.\.venv\Scripts\python.exe .\benchmark.py --count 100 --sizes 5 7 10 --seed 100000
```

This is still an ideal simulation: there is no sensor noise, wheel slip, or uncertainty about position. The final maze actions use cell moves rather than the earlier wheel-motion calculations. Physical motor control and 3D simulation would need further work.

## Train the table again

```powershell
.\.venv\Scripts\python.exe .\maze_learning.py --episodes 10000 --seed 42
```

The defaults use 128 generated 5 x 5 layouts with seeds 1000-1127. Starts, goals, and headings vary, and exploration falls from 0.6 to 0.1. Training rewards reaching the goal and making Manhattan-distance progress, with a small cost per move.

The model file stores scores, feature names, training settings, and layout fingerprints. It is checked when loaded. Training replaces the model file, and benchmarking replaces its output report, so keep a copy before experimenting if you want to preserve the included results.

## Files

| File | What it does |
| --- | --- |
| `simulation.py` | Starts the maze or one of the earlier demos |
| `maze.py` | Generates walls, reads sensors, moves between cells, and calculates the BFS reference |
| `maze_learning.py` | Trains, saves, and loads the maze Q-table |
| `solver.py` | Chooses actions and keeps the visited set and path stack |
| `maze_viewer.py` | Draws the maze and replays the route |
| `benchmark.py` | Runs the four modes on matching test cases |
| `robot.py`, `controller.py` | Wheel calculations and stopping controllers |
| `environment.py`, `learning.py` | Earlier room and wall-stopping exercises |
| `tests/` | Checks for geometry, learning, saved models, and exploration |
| `archive/` | Earlier animations and wheel exercises |
| `tools/export_demo.py` | Exports GIF and MP4 clips |
| `models/`, `results/`, `docs/` | Saved table, benchmark data, report, and clips |

## Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

There are 37 tests covering the earlier exercises and the maze solver, including backtracking, cycles, blocked moves, model loading, and keeping training layouts out of evaluation. The [test workflow](https://github.com/Evannoshy/maze-solving-robot/actions/workflows/tests.yml) runs them on Windows and Linux, along with a saved headless maze case, on each pull request and push to main.

## Earlier demos

```powershell
.\.venv\Scripts\python.exe .\simulation.py --wall
.\.venv\Scripts\python.exe .\simulation.py --navigation
.\.venv\Scripts\python.exe -m archive.robot_sim
```

The original stopping and room learners can be run with `learning.py` and `learning.py --navigation`.

## Export a clip

The exporter needs two optional packages:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-demo.txt
.\.venv\Scripts\python.exe .\tools\export_demo.py --seed 7001
```

It saves a GIF, MP4, final PNG, and JSON summary to `docs/media/`. Use `--output <folder>` to choose another location.

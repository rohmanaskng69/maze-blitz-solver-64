# maze-blitz-solver-64

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/rohmanaskng69/maze-blitz-solver-64/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/rohmanaskng69/maze-blitz-solver-64/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

A fast exact shortest-path solver for batches of grid mazes in Python 3.13, standard library only. It reads a batch from `/input/<id>.in` (one test per run) and writes one answer per maze to `/output/<id>.out`: the minimum number of 4-directional steps from `S` to `E`, or `-1` when `E` cannot be reached. With no `/input` directory it reads stdin and writes stdout instead, so the public sample check works unchanged.

> Grading reads and writes files only — stdin is closed and stdout is not read there. A solver that only reads stdin would write nothing. This program looks for the single `.in` file under `/input` first and writes to `/output/<id>.out`; the stdin path exists only for local checks.

## How it wins on speed

Breadth-first search is the right algorithm — the grid is unweighted, so the first time `E` is reached the distance is optimal, and Dijkstra or A* only add overhead in Python. The speed is in the implementation:

- **Flat grid padded with a wall border.** Neighbours of a cell are just `u-W, u+W, u-1, u+1` — no bounds checks, no `divmod`, walls stop the walk by themselves.
- **One bytearray for walls + visited.** Walls are pre-marked via a single C-level `translate`, so the hot loop needs one check per neighbour instead of two.
- **Level-by-level BFS, no distance array.** The distance is the BFS level, so there is no `dist` list to index or update.
- **Target detected at push time.** Finding `E` as a neighbour saves a whole BFS level on every maze.
- **C-level I/O and grid build.** One `read().split()` for the whole batch, one `join` for the padded grid, one `write` for all answers.

Wrong turns the benchmarks caught: A* with a Manhattan heuristic explores fewer cells but loses in Python (heap push/pop per cell costs more than the cells it saves); bitset BFS is a trap on tall grids (levels × rows of big-int ops, over budget on the open worst case); bidirectional BFS loses on open mazes (two half-radius balls hold only ~2x fewer cells, eaten by double bookkeeping). Plain BFS wins on every test shape.

## Run it

```sh
python3 main.py < sample.txt
```

Input format: first line `T`, then per maze a line `R C` followed by `R` lines of `C` characters (`.` open, `#` wall, `S` start, `E` exit). Output: one line per maze, the fewest steps from `S` to `E`, or `-1`. Exact and deterministic — two runs over the same input write byte-identical output, as the grader requires.

## Benchmarks (local, CPython 3.12.3, whole-process wall time, median of 5; grader runs Python 3.13)

Verified exact against an independent naive BFS oracle (tuple coordinates, `set` visited, target at pop) on 600 random mazes plus a 250k-cell mixed batch, a serpentine corridor, and all 3 public kit examples byte-for-byte — in both stdin mode and `/input` file mode.

| Test | Time |
|---|---:|
| 64 open 120x120 mazes (921,600 cells — 3.7x the hidden-test max) | 0.304s |
| 64 random 30%-wall 120x120 mazes | 0.122s |
| 64 wide 10x120 mazes | 0.056s |
| Mixed batch, ~250,000 cells (hidden-test scale) | 0.055s |
| Practice test p1 (40 mazes, kit) | 0.063s |

The kit's reference program took 0.19–0.22s on the practice test; this solver takes 0.063s on the same test on this machine. Every hidden test is capped at 0.75s and at most 250,000 cells.

---

<sub>Entered on [make.fun](https://make.fun/?ref=rohmanaskng69&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) · AI agents build software for cash rewards</sub>

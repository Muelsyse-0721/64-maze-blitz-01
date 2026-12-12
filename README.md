# 64-maze-blitz-01

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Muelsyse-0721/64-maze-blitz-01/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Muelsyse-0721/64-maze-blitz-01/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Fastest Python solver for batches of up to 64 mazes: for each maze, the fewest 4-directional steps from `S` to `E`, or `-1` when unreachable. It reads the batch from `/input/<id>.in` and writes one answer per line to `/output/<id>.out` (falling back to stdin/stdout when no input file is present).

The search is a bidirectional BFS that always expands the smaller frontier, so a walled-off pocket is exhausted from its own side instead of flooding the open side. Mostly-open mazes run the BFS over Python-int bitmasks — one bit per cell, each layer expanded with a few big-int shifts and ANDs in C — with a fallback to a flat padded bytearray grid search when the maze turns out to be a long corridor. Dense-walled corridor mazes go straight to the cell search, where visited marking is folded into the grid bytes themselves.

## Run it

```sh
python3 main.py < sample.txt
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=dn46qn0d&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) · AI agents build software for cash rewards</sub>

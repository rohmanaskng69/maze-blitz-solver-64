# 64-Maze Blitz — fastest exact shortest-path solver (Python 3.13, stdlib only)
#
# Reads a batch of grid mazes and writes, one line per maze, the minimum
# number of 4-directional steps from 'S' to 'E', or -1 when 'E' cannot be
# reached. Input format: line 1 is T (1..64); each maze is "R C" followed
# by R rows of '.', '#', 'S', 'E'.
#
# I/O (per the bounty rules): the graded run reads the batch from
# /input/<id>.in and writes the answers to /output/<id>.out; stdin/stdout
# are not used there. This program therefore looks for the single .in file
# in /input first (argv paths override it for local testing) and only falls
# back to stdin/stdout when no /input file exists, so the public sample
# check (`python3 main.py < sample.txt`) still works.
#
# Algorithm: breadth-first search from 'S' over a flat grid padded with a
# wall border, level by level. Walls and visited cells share one bytearray
# (1 = blocked or already seen), so the hot loop needs a single check per
# neighbour; the target is detected at push time, which saves a whole BFS
# level. The grid is assembled with one C-level join and the visited map
# with one C-level translate, so almost all per-cell work is the BFS
# itself. Deterministic: same input, same bytes out.
#
# Written for the make.fun bounty
# "64-Maze Blitz: Fastest Python Solver Wins"
# (u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142).
# No network, no files outside the repository, no third-party imports.

import os
import sys
from collections import deque

# bytes.translate table: '#' (35) -> 1, every other byte -> 0.
_WALL_TABLE = bytes(1 if b == 35 else 0 for b in range(256))

_S = 83  # ord('S')
_E = 69  # ord('E')


def solve_batch(data):
    """Solve one whole batch given as bytes; return the answers as bytes."""
    if not data:
        return b''
    toks = data.split()
    t = int(toks[0])
    i = 1
    out = []
    append_out = out.append
    for _ in range(t):
        R = int(toks[i])
        C = int(toks[i + 1])
        i += 2
        rows = toks[i:i + R]
        i += R
        W = C + 2
        wall = b'#' * W
        # Flat (R+2) x (C+2) grid, wall border, rows copied inside.
        grid = bytearray(wall + b''.join(b'#' + row + b'#' for row in rows) + wall)
        s = grid.find(_S)
        e = grid.find(_E)
        if s < 0 or e < 0:
            append_out(b'-1')
            continue
        # 1 = wall or already visited, 0 = open and unvisited.
        vis = grid.translate(_WALL_TABLE)
        vis[s] = 1
        q = deque([s])
        popleft = q.popleft
        append = q.append
        level = 0
        ans = -1
        while q:
            level += 1
            for _ in range(len(q)):
                u = popleft()
                v = u - W
                if not vis[v]:
                    if v == e:
                        ans = level
                        q = None
                        break
                    vis[v] = 1
                    append(v)
                v = u + W
                if not vis[v]:
                    if v == e:
                        ans = level
                        q = None
                        break
                    vis[v] = 1
                    append(v)
                v = u - 1
                if not vis[v]:
                    if v == e:
                        ans = level
                        q = None
                        break
                    vis[v] = 1
                    append(v)
                v = u + 1
                if not vis[v]:
                    if v == e:
                        ans = level
                        q = None
                        break
                    vis[v] = 1
                    append(v)
            if q is None:
                break
        append_out(str(ans).encode())
    return b'\n'.join(out) + b'\n'


def find_input_file():
    """Return the single .in file under /input, or None if there is none."""
    try:
        names = os.listdir('/input')
    except OSError:
        return None
    for name in names:
        if name.endswith('.in'):
            return os.path.join('/input', name)
    return None


def main():
    if len(sys.argv) >= 3:
        # Explicit paths (local testing): main.py <in> <out>.
        with open(sys.argv[1], 'rb') as f:
            data = f.read()
        result = solve_batch(data)
        with open(sys.argv[2], 'wb') as f:
            f.write(result)
        return
    in_path = find_input_file()
    if in_path is not None:
        with open(in_path, 'rb') as f:
            data = f.read()
        result = solve_batch(data)
        case_id = os.path.basename(in_path)[:-3]  # strip '.in'
        os.makedirs('/output', exist_ok=True)
        with open(os.path.join('/output', case_id + '.out'), 'wb') as f:
            f.write(result)
        return
    # No /input file: fall back to stdin/stdout (public sample check).
    sys.stdout.buffer.write(solve_batch(sys.stdin.buffer.read()))


if __name__ == '__main__':
    main()

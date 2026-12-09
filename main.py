"""64-Maze Blitz solver: single-bigint bitboard BFS.

Reads a batch of 2D grid mazes from stdin and prints one line per maze:
the minimum number of 4-directional steps from 'S' to 'E', or -1 when
unreachable.

Input format (line 1 is integer T, 1..64; then per maze 'R C' followed by
R lines of C characters: '.' open, '#' wall, 'S' start, 'E' exit).

Speed: the whole grid is packed into ONE Python int (one row per
(C+1)-bit field, the extra bit a guard that stops left/right shifts
leaking into the next row). One BFS layer is then a handful of bigint
shifts/ANDs over the entire grid instead of a Python-level loop over
cells, and a fully open maze is answered instantly by Manhattan
distance.
"""

import sys

# Bytes translation table: '#' -> '0', every other byte -> '1'.
_TR = bytes(48 if i == 35 else 49 for i in range(256))


def solve() -> None:
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    it = iter(data)
    t = int(next(it))
    out = []
    append = out.append
    tr = _TR
    for _ in range(t):
        r = int(next(it))
        c = int(next(it))
        rows = [next(it) for _ in range(r)]
        sr = sc = er = ec = -1
        walled = False
        for i, row in enumerate(rows):
            j = row.find(b"S")
            if j >= 0:
                sr, sc = i, j
            j = row.find(b"E")
            if j >= 0:
                er, ec = i, j
            if b"#" in row:
                walled = True
        if sr < 0 or er < 0:
            append("-1")
            continue
        if not walled:
            # No wall anywhere: the shortest path is Manhattan distance.
            append(str(abs(sr - er) + abs(sc - ec)))
            continue
        w = c + 1  # row stride: C bits + 1 guard bit
        open_mask = 0
        for i, row in enumerate(rows):
            open_mask |= int(row.translate(tr), 2) << (i * w)
        sbit = 1 << (sr * w + (c - 1 - sc))
        ebit = 1 << (er * w + (c - 1 - ec))
        # rem = open cells not visited yet; f is always a subset of rem,
        # so one XOR both marks the new layer visited and removes it.
        rem = open_mask ^ sbit
        f = sbit
        d = 0
        while f:
            if f & ebit:
                append(str(d))
                break
            d += 1
            f = ((f << 1) | (f >> 1) | (f << w) | (f >> w)) & rem
            rem ^= f
        else:
            append("-1")
    sys.stdout.write("\n".join(out))


if __name__ == "__main__":
    solve()

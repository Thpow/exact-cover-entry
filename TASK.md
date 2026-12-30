# Task: implement a fast exact-cover solver in Python — full spec provided

Write `main.py` in the repo root implementing EXACTLY the algorithm specified below — it is fully designed; your job is careful transcription to correct, working Python. Then test it against the examples, fix any bugs, and iterate until all examples pass. Use several write/edit/test cycles.

## I/O contract

- Input: the only file in `./input` (or `/input` if that directory exists — check `/input` first, else `./input`). Its name is `<id>.in`.
- Line 1: integer T. Then T instances. Each instance: line `R C`, then R lines; line i lists space-separated 0-based columns covered by row i (arbitrary order, rows may repeat).
- Output: write to `./output/<id>.out` (or `/output/<id>.out` matching where input came from; create the output directory if missing). One line per instance in input order: the lexicographically smallest exact cover as ascending space-separated row indices, or `-1` if none exists.

## Algorithm (implement exactly this)

```python
import sys, os
sys.setrecursionlimit(100000)

def solve_instance(rows, R, C):
    # rows: list of lists of column indices
    colmask = []
    for r in range(R):
        m = 0
        for c in rows[r]:
            m |= 1 << c
        colmask.append(m)
    full = (1 << C) - 1
    rows_for_col = [0] * C
    for r in range(R):
        for c in rows[r]:
            rows_for_col[c] |= 1 << r
    for c in range(C):
        if rows_for_col[c] == 0:
            return None
    # suffix union of columns coverable by rows r..R-1
    suff = [0] * (R + 1)
    for r in range(R - 1, -1, -1):
        suff[r] = suff[r + 1] | colmask[r]

    def rec(i, covered, chosen):
        if covered == full:
            return chosen
        if i == R:
            return None
        if (suff[i] | covered) != full:
            return None
        # per-column feasibility pruning
        mm = ~covered & full
        while mm:
            cbit = mm & -mm
            mm -= cbit
            c = cbit.bit_length() - 1
            cand = rows_for_col[c] & ~((1 << i) - 1)
            ok = False
            while cand:
                rbit = cand & -cand
                cand -= rbit
                r = rbit.bit_length() - 1
                if not (colmask[r] & covered):
                    ok = True
                    break
            if not ok:
                return None
        # try including row i first (lexicographic order), then excluding
        if not (colmask[i] & covered):
            res = rec(i + 1, covered | colmask[i], chosen + [i])
            if res is not None:
                return res
        return rec(i + 1, covered, chosen)

    return rec(0, 0, [])
```

This row-order include-first search returns the lexicographically smallest cover because covers including row i always sort before covers that exclude it (given the same decisions on earlier rows).

## Driver

```python
def main():
    indir = '/input' if os.path.isdir('/input') else './input'
    outdir = '/output' if os.path.isdir('/output') else './output'
    os.makedirs(outdir, exist_ok=True)
    fname = sorted(os.listdir(indir))[0]
    with open(os.path.join(indir, fname)) as f:
        tokens = f.read().split('\n')
    # parse carefully: first line T, then per instance 'R C' then R rows
    lines = [ln for ln in tokens]
    pos = 0
    T = int(lines[0]); pos = 1
    out_lines = []
    for _ in range(T):
        parts = lines[pos].split(); pos += 1
        R, C = int(parts[0]), int(parts[1])
        rows = []
        for r in range(R):
            rows.append([int(x) for x in lines[pos].split()])
            pos += 1
        res = solve_instance(rows, R, C)
        out_lines.append('-1' if res is None else ' '.join(str(x) for x in sorted(res)))
    outname = fname[:-3] + '.out' if fname.endswith('.in') else fname + '.out'
    with open(os.path.join(outdir, outname), 'w') as f:
        f.write('\n'.join(out_lines) + '\n')

if __name__ == '__main__':
    main()
```

## Test procedure (do it yourself, iterate until all pass)

```bash
cd <repo>
rm -rf input output; mkdir -p input output
cp /tmp/ec-kit/u-luna-dev-exact-exact-cover-benchmark-python-7f09e299-kit/examples/input/ex1-brief.in input/
python3 main.py
diff output/ex1-brief.out /tmp/ec-kit/u-luna-dev-exact-exact-cover-benchmark-python-7f09e299-kit/examples/reference/ex1-brief.out && echo PASS-ex1
```

Repeat for each of the 4 example files (d1-edges.in, ex1-brief.in, p1-practice.in, p2-hard.in), cleaning `input/` and `output/` between runs. Also run `time python3 main.py` on p2-hard.in — it must finish in well under 2 seconds. Fix bugs with edit actions and retest. When all 4 pass, finish with done.

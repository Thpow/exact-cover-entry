import sys, os
sys.setrecursionlimit(100000)

def solve_instance(rows, R, C):
    colmask = []
    for r in range(R):
        m = 0
        for c in rows[r]:
            m |= 1 << c
        colmask.append(m)
    full = (1 << C) - 1
    rows_for_col = [0] * (C + 1)
for r in range(R):
    for c in rows[r]:
        if c >= C:
            raise ValueError(f'Column index {c} out of range for C={C}')
        rows_for_col[c] |= 1 << r
    for r in range(R):
        for c in rows[r]:
            rows_for_col[c] |= 1 << r
    for c in range(C):
        if rows_for_col[c] == 0:
            return None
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
        if not (colmask[i] & covered):
            res = rec(i + 1, covered | colmask[i], chosen + [i])
            if res is not None:
                return res
        return rec(i + 1, covered, chosen)

    return rec(0, 0, [])


def main():
    indir = '/input' if os.path.isdir('/input') else './input'
    outdir = '/output' if os.path.isdir('/output') else './output'
    os.makedirs(outdir, exist_ok=True)
    fname = sorted(os.listdir(indir))[0]
    with open(os.path.join(indir, fname)) as f:
        tokens = f.read().split('\n')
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
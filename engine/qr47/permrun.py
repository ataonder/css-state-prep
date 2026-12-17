# AI-assisted: written by Claude (Anthropic) AI agents under human direction (Ata Önder). See README.md, "How this was made".
"""One engine run on QR47 with a random wire relabelling (changes tie-breaking only), optionally restarted
from the state reached after the first I reverse gates of an existing circuit ("tail re-solve").

permrun.py TAG --perm SEED --W 4000 --x 0.7 --threads 4 [--base F.gates --i 30] [--track 20000] [--extra "..."]
Writes runs/TAG.gates (full forward circuit, original wire labels) and appends one line to runs/summary.txt.
"""
import argparse, os, random, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
GEN = os.path.join(HERE, 'qr47.gen')  # generator matrix of rowspace(H_X) for the QR code, as written by prep.py
EXE = os.path.join(HERE, '..', 'build', 'cssprep')


def read_gen(path):
    toks = open(path).read().split()
    n, r = int(toks[0]), int(toks[1])
    rows = toks[2:2 + r]
    cols = [sum(1 << i for i in range(r) if rows[i][q] == '1') for q in range(n)]
    return n, r, cols


def read_gates(path):
    return [tuple(map(int, l.split())) for l in open(path) if l.strip()]


def zeros_after(cols, fwd):
    v = list(cols)
    for c, t in reversed(fwd):
        v[t] ^= v[c]
    return sum(1 for x in v if x == 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('tag'); ap.add_argument('--perm', type=int, default=0); ap.add_argument('--W', default='500')
    ap.add_argument('--x', default='0.7'); ap.add_argument('--threads', default='1'); ap.add_argument('--base', default=None)
    ap.add_argument('--i', type=int, default=0); ap.add_argument('--track', default='20000'); ap.add_argument('--extra', default='')
    ap.add_argument('--time', default='3000'); ap.add_argument('--shuffle', type=int, default=0)
    a = ap.parse_args()
    n, r, cols = read_gen(GEN)
    base = read_gates(a.base) if a.base else []
    if a.shuffle and base:                            # random linear extension of the commutation order of the reverse gate list
        R = list(reversed(base)); M = len(R); srng = random.Random(a.shuffle)
        preds = [[j for j in range(k) if R[j][0] == R[k][1] or R[j][1] == R[k][0]] for k in range(M)]
        done = [False] * M; order = []
        while len(order) < M:
            avail = [k for k in range(M) if not done[k] and all(done[j] for j in preds[k])]
            k = srng.choice(avail); done[k] = True; order.append(k)
        base = list(reversed([R[k] for k in order]))
        assert zeros_after(cols, base) == n - r
    N = len(base)
    kept = base[N - a.i:] if a.i > 0 else []          # last i forward gates = first i reverse gates
    v = list(cols)
    for c, t in reversed(kept):
        v[t] ^= v[c]
    rng = random.Random(a.perm)
    p = list(range(n))                                # new wire j carries old wire p[j]
    if a.perm:
        rng.shuffle(p)
    rundir = os.path.join(HERE, 'runs'); os.makedirs(rundir, exist_ok=True)
    gen = os.path.join(rundir, a.tag + '.gen'); out = os.path.join(rundir, a.tag + '.eng')
    with open(gen, 'w') as f:
        f.write(f'{n} {r}\n')
        for i in range(r):
            f.write(''.join('1' if (v[p[j]] >> i) & 1 else '0' for j in range(n)) + '\n')
    if os.path.exists(out):
        os.remove(out)
    cmd = [EXE, '-in', gen, '-out', out, '-mode', '1', '-L', '8', '-W', a.W, '-x', a.x, '-threads', a.threads, '-time', a.time]
    if int(a.track) > 0:
        cmd += ['-track', a.track]
    cmd += a.extra.split()
    t0 = time.time()
    pr = subprocess.run(cmd, capture_output=True, text=True)
    secs = time.time() - t0
    open(os.path.join(rundir, a.tag + '.log'), 'w').write(' '.join(cmd) + '\n' + pr.stdout + pr.stderr)
    desc = f'{a.tag} perm={a.perm} W={a.W} x={a.x} thr={a.threads} base={os.path.basename(a.base) if a.base else "-"} i={a.i} track={a.track} extra="{a.extra}"'
    if pr.returncode != 0 or not os.path.exists(out):
        line = f'{desc} : FAIL rc={pr.returncode} {secs:.0f}s'
    else:
        tail = [(p[c], p[t]) for c, t in read_gates(out)]
        full = tail + kept
        ok = zeros_after(cols, full) == n - r
        with open(os.path.join(rundir, a.tag + '.gates'), 'w') as f:
            f.write(''.join(f'{c} {t}\n' for c, t in full))
        line = f'{desc} : {len(full)} gates (tail {len(tail)} vs {N - a.i if a.base else "-"}) ok={ok} {secs:.0f}s'
    with open(os.path.join(rundir, 'summary.txt'), 'a') as f:
        f.write(line + '\n')
    print(line, flush=True)


if __name__ == '__main__':
    main()

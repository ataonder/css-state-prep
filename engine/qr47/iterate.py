# AI-assisted: written by Claude (Anthropic) AI agents under human direction (Ata Önder). See README.md, "How this was made".
"""Iterated tail re-solve: keep the best circuit in BEST.gates; each worker repeatedly takes the state after the
first i reverse gates of the current best circuit, runs the beam engine from there with randomised settings
(position i, x, beam width, wire relabelling) and replaces the best circuit when the total gets smaller.

iterate.py BEST.gates --workers 4 --until EPOCH [--imin 25] [--seed 1]
"""
import argparse, fcntl, os, random, shutil, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import permrun


def worker(a, wid):
    rng = random.Random(a.seed * 1000 + wid)
    n, r, cols = permrun.read_gen(permrun.GEN)
    k = 0
    while time.time() < a.until:
        base = permrun.read_gates(a.best)
        N = len(base)
        i = rng.randint(a.imin, min(a.imax, N - 12))
        x = rng.choice(['0.6', '0.65', '0.7', '0.7', '0.7', '0.75', '0.8'])
        W = rng.choice([2000, 4000, 4000, 8000]) if i >= 50 else rng.choice([1000, 2000, 4000])
        if a.Ws:
            W = int(rng.choice(a.Ws.split(',')))
        perm = rng.randint(1, 10 ** 6)
        left = a.until - time.time()
        if left < 20:
            break
        tag = f'it{a.seed}_{wid}_{k}'; k += 1
        snap = os.path.join(HERE, 'runs', tag + '.base'); shutil.copy(a.best, snap)
        if rng.random() < a.shake:   # plateau walk (same or smaller count, different circuit / gate order) before the re-solve
            subprocess.run([os.path.join(HERE, 'localopt'), '-gen', permrun.GEN, '-in', snap, '-out', snap + '2', '-seed', str(perm),
                            '-time', str(rng.choice([0.5, 1, 2, 4])), '-mmax', '6', '-cap', '50000'], capture_output=True, text=True)
            if os.path.exists(snap + '2'):
                os.replace(snap + '2', snap)
            N = len(permrun.read_gates(snap))
        subprocess.run([sys.executable, os.path.join(HERE, 'permrun.py'), tag, '--base', snap, '--i', str(i), '--W', str(W), '--x', x,
                        '--perm', str(perm), '--threads', '1', '--time', str(int(left))]
                       + (['--shuffle', str(perm)] if rng.random() < a.shuffle else []), capture_output=True, text=True)
        out = os.path.join(HERE, 'runs', tag + '.gates')
        if not os.path.exists(out):
            continue
        new = permrun.read_gates(out)
        if permrun.zeros_after(cols, new) != n - r:
            continue
        with open(a.best + '.lock', 'w') as lk:
            fcntl.flock(lk, fcntl.LOCK_EX)
            cur = permrun.read_gates(a.best)
            if len(new) < len(cur):
                shutil.copy(out, a.best + '.tmp'); os.replace(a.best + '.tmp', a.best)
                shutil.copy(out, os.path.join(HERE, f'best{len(new)}.gates'))
                print(f'[{time.strftime("%H:%M:%S")}] IMPROVED {len(cur)} -> {len(new)} ({tag}: base {N}, i={i}, x={x}, W={W})', flush=True)
        for ext in ('.gen', '.eng', '.base'):
            try: os.remove(os.path.join(HERE, 'runs', tag + ext))
            except OSError: pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('best'); ap.add_argument('--workers', type=int, default=4); ap.add_argument('--until', type=float, required=True)
    ap.add_argument('--imin', type=int, default=25); ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--shake', type=float, default=0.0); ap.add_argument('--shuffle', type=float, default=0.0)
    ap.add_argument('--imax', type=int, default=10 ** 6); ap.add_argument('--Ws', default='')
    a = ap.parse_args()
    a.best = os.path.abspath(a.best)
    pids = []
    for w in range(a.workers):
        pid = os.fork()
        if pid == 0:
            worker(a, w); os._exit(0)
        pids.append(pid)
    for pid in pids:
        os.waitpid(pid, 0)


if __name__ == '__main__':
    main()

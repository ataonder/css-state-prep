# AI-assisted: written by Claude (Anthropic) AI agents under human direction (Ata Önder). See README.md, "How this was made".
"""Local-improvement workers: repeatedly run localopt (window resynthesis + plateau walk) on the current best
circuit and replace it when the count drops.  Shares BEST.gates and its lock with iterate.py.

lo_worker.py BEST.gates --workers 4 --until EPOCH [--secs 45] [--seed 1]
"""
import argparse, fcntl, os, random, shutil, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import permrun


def worker(a, wid):
    rng = random.Random(a.seed * 7919 + wid)
    n, r, cols = permrun.read_gen(permrun.GEN)
    k = 0
    while time.time() + a.secs + 5 < a.until:
        tag = os.path.join(HERE, 'lo', f'w{a.seed}_{wid}_{k}'); k += 1
        shutil.copy(a.best, tag + '.in')
        N = len(permrun.read_gates(tag + '.in'))
        mmax = rng.choice([5, 6, 7, 8]); cap = rng.choice([50000, 300000, 1000000])
        subprocess.run([os.path.join(HERE, 'localopt'), '-gen', permrun.GEN, '-in', tag + '.in', '-out', tag + '.gates', '-seed', str(rng.randint(1, 10 ** 6)),
                        '-time', str(a.secs), '-mmax', str(mmax), '-cap', str(cap)], capture_output=True, text=True)
        new = permrun.read_gates(tag + '.gates') if os.path.exists(tag + '.gates') else None
        res = 'fail'
        if new is not None and permrun.zeros_after(cols, new) == n - r:
            res = str(len(new))
            with open(a.best + '.lock', 'w') as lk:
                fcntl.flock(lk, fcntl.LOCK_EX)
                cur = permrun.read_gates(a.best)
                if len(new) < len(cur):
                    shutil.copy(tag + '.gates', a.best + '.tmp'); os.replace(a.best + '.tmp', a.best)
                    shutil.copy(tag + '.gates', os.path.join(HERE, f'best{len(new)}.gates'))
                    print(f'[{time.strftime("%H:%M:%S")}] IMPROVED {len(cur)} -> {len(new)} (localopt from {N}, mmax={mmax}, cap={cap})', flush=True)
        with open(os.path.join(HERE, 'lo', 'summary.txt'), 'a') as f:
            f.write(f'{os.path.basename(tag)} from {N} mmax={mmax} cap={cap} secs={a.secs} : {res}\n')
        for ext in ('.in', '.gates'):
            try: os.remove(tag + ext)
            except OSError: pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('best'); ap.add_argument('--workers', type=int, default=4); ap.add_argument('--until', type=float, required=True)
    ap.add_argument('--secs', type=float, default=45); ap.add_argument('--seed', type=int, default=1)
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

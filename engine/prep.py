# AI-assisted: written by Claude (Anthropic) AI agents under human direction (Ata Önder). See README.md, "How this was made".
"""Driver: find a low-CNOT preparation circuit for a CSS code file with the beam engine, verify it, save it.

Usage:
  prep.py CODE.json [--state zero|plus] [--budget SEC] [--W 2000] [--x 0.6,0.65] [--side auto|primal|dual]
                    [--mode auto|0|1] [--L 6] [--seeds 1] [--sigma 0] [--lam 0] [--outdir ../results] [--tag NAME]

For every setting the engine (build/cssprep) is run once; the best verified circuit (fewest CNOTs, then
smallest depth) is written to OUTDIR/<code file name>[_plus].json.  Both checkers must pass.
"""
import argparse, json, os, random, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gf2
import verify_gf2, verify_stim


def schedule(gates, n, trials=300, seed=0):
    """Pack a gate sequence into layers of disjoint gates.

    Two CNOTs commute unless the control of one is the target of the other, so only those pairs keep
    their order.  Greedy earliest-fit with randomised priorities; returns the shallowest layering found.
    """
    N = len(gates)
    preds = [[] for _ in range(N)]
    last_c, last_t = {}, {}        # wire -> gates seen so far using it as control / as target
    for i, (c, t) in enumerate(gates):
        preds[i] = list(last_t.get(c, [])) + list(last_c.get(t, []))
        last_c.setdefault(c, []).append(i)
        last_t.setdefault(t, []).append(i)
    succs = [[] for _ in range(N)]
    for i in range(N):
        for p in preds[i]:
            succs[p].append(i)
    tail = [1] * N                 # longest chain starting at each gate
    for i in range(N - 1, -1, -1):
        for s in succs[i]:
            tail[i] = max(tail[i], 1 + tail[s])
    rng = random.Random(seed)
    best = None
    for trial in range(trials):
        noise = 0.0 if trial == 0 else rng.choice([0.5, 1.5, 3.0])
        prio = [tail[i] + noise * rng.random() for i in range(N)]
        indeg = [len(set(preds[i])) for i in range(N)]
        psets = [set(p) for p in preds]
        ssets = [set(s) for s in succs]
        ready = [i for i in range(N) if indeg[i] == 0]
        layer_of = [0] * N
        busy = []                  # busy[l] = set of wires used in layer l
        done = 0
        while ready:
            ready.sort(key=lambda i: -prio[i])
            i = ready.pop(0)
            c, t = gates[i]
            l = max((layer_of[p] + 1 for p in psets[i]), default=0)
            while l < len(busy) and (c in busy[l] or t in busy[l]):
                l += 1
            while len(busy) <= l:
                busy.append(set())
            busy[l].update((c, t))
            layer_of[i] = l
            done += 1
            for s in ssets[i]:
                indeg[s] -= 1
                if indeg[s] == 0:
                    ready.append(s)
        assert done == N
        depth = len(busy)
        if best is None or depth < best[0]:
            layers = [[] for _ in range(depth)]
            for i in sorted(range(N), key=lambda i: layer_of[i]):
                layers[layer_of[i]].append(list(gates[i]))
            best = (depth, layers)
    return best[1] if best else []


def plus_wires(G, n, gates):
    """Undo the circuit on the generator matrix; the wires that stay nonzero carry the Hadamards."""
    rows = list(G)
    for c, t in reversed(gates):
        rows = [x ^ (((x >> c) & 1) << t) for x in rows]
    support = 0
    for x in rows:
        support |= x
    return [q for q in range(n) if (support >> q) & 1]


def run_engine(G, n, opts, workdir, tag, timeout, seeds=None):
    r = len(G)
    os.makedirs(workdir, exist_ok=True)
    inp = os.path.join(workdir, tag + '.gen')
    out = os.path.join(workdir, tag + '.gates')
    with open(inp, 'w') as f:
        f.write(f'{n} {r}\n' + '\n'.join(gf2.row_to_str(x, n) for x in G) + '\n')
    if os.path.exists(out):
        os.remove(out)
    if seeds:
        sf = os.path.join(workdir, tag + '.seeds')
        with open(sf, 'w') as f:
            f.write('\n'.join(gf2.row_to_str(x, n) for x in seeds) + '\n')
        opts = list(opts) + ['-seedfile', sf]
    exe = os.path.join(HERE, 'build', 'cssprep_wide' if r > 64 else 'cssprep')
    cmd = [exe, '-in', inp, '-out', out, '-time', str(max(1, int(timeout)))] + [str(a) for a in opts]
    t0 = time.time()
    p = subprocess.run(cmd, capture_output=True, text=True)
    with open(os.path.join(workdir, tag + '.log'), 'w') as f:
        f.write(' '.join(cmd) + '\n' + p.stdout + p.stderr)
    if p.returncode != 0 or not os.path.exists(out):
        return None, time.time() - t0
    gates = [tuple(map(int, l.split())) for l in open(out) if l.strip()]
    return gates, time.time() - t0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('code'); ap.add_argument('--state', default='zero'); ap.add_argument('--budget', type=float, default=120)
    ap.add_argument('--W', default='2000'); ap.add_argument('--x', default='0.6'); ap.add_argument('--side', default='auto')
    ap.add_argument('--mode', default='auto'); ap.add_argument('--L', default='6'); ap.add_argument('--seeds', default='1')
    ap.add_argument('--sigma', default='0'); ap.add_argument('--lam', default='0'); ap.add_argument('--M', default='100')
    ap.add_argument('--threads', type=int, default=20); ap.add_argument('--outdir', default=os.path.join(HERE, '..', 'results'))
    ap.add_argument('--tag', default=None); ap.add_argument('--extra', default='')
    ap.add_argument('--seedchecks', type=int, default=-1, help='track the checks orthogonal to the searched space and their pair sums up to (max check weight + SEEDCHECKS); -1 = off')
    a = ap.parse_args()
    code = gf2.load_code(a.code)
    ok, msg, k = gf2.check_code(code)
    if not ok:
        print('CODE FILE PROBLEM:', msg); sys.exit(2)
    n = code['n']
    G = gf2.target_space(code, a.state)
    r = len(G)
    name = os.path.splitext(os.path.basename(a.code))[0] + ('' if a.state == 'zero' else '_plus')
    tag0 = a.tag or name
    sides = {'primal': G, 'dual': gf2.rref(gf2.nullspace(G, n), n)[0]}
    if a.side == 'auto':
        side_list = ['primal'] if r <= n - r else ['dual']
    else:
        side_list = a.side.split(',')
    print(f'{name}: n={n} k={k} r={r} (dual rank {n - r}), sides {side_list}', flush=True)
    t_start = time.time()
    best = None
    runs = []
    cfgs = [(side, W, x, L, seed, sigma, lam, mode) for W in a.W.split(',') for side in side_list for mode in a.mode.split(',')
            for L in a.L.split(',') for lam in a.lam.split(',') for sigma in a.sigma.split(',') for seed in a.seeds.split(',') for x in a.x.split(',')]
    for i, (side, W, x, L, seed, sigma, lam, mode) in enumerate(cfgs):
        left = a.budget - (time.time() - t_start)
        if left < 2:
            break
        opts = ['-W', W, '-x', x, '-L', L, '-seed', seed, '-sigma', sigma, '-lambda', lam, '-M', a.M, '-threads', a.threads] + a.extra.split()
        if mode != 'auto':
            opts += ['-mode', mode]
        seeds = None
        if a.seedchecks >= 0:        # light words of the orthogonal space: hz rows (primal side) or hx rows (dual side)
            rows = sorted(set(x for x in (code['hz'] if side == 'primal' else code['hx']) if x))
            lim = max(bin(x).count('1') for x in rows) + a.seedchecks
            seeds = set(rows)
            if a.seedchecks > 0:
                seeds |= {x ^ y for i1, x in enumerate(rows) for y in rows[:i1] if (x & y) and bin(x ^ y).count('1') <= lim}
            seeds = sorted(seeds)
        gates, secs = run_engine(sides[side], n, opts, os.path.join(HERE, 'work'), f'{tag0}_{i}', left, seeds)
        desc = f'side={side} W={W} x={x} L={L} seed={seed} sigma={sigma} lam={lam} mode={mode}'
        if gates is None:
            print(f'  [{secs:6.1f}s] {desc}: no circuit', flush=True)
            continue
        if side == 'dual':           # Lemma 6 of Gulebay: exchange control and target, H on the complement
            gates = [(t, c) for c, t in gates]
        plus = plus_wires(G, n, gates)
        layers = schedule(gates, n)
        res = {'code': os.path.basename(a.code), 'state': a.state, 'n': n, 'r': r, 'plus': plus, 'layers': layers,
               'cnot': len(gates), 'depth': len(layers)}
        ok1, m1 = verify_gf2.check(code['raw'], res)
        ok2, m2 = verify_stim.check(code['raw'], res) if ok1 else (False, 'skipped')
        print(f'  [{secs:6.1f}s] {desc}: {len(gates)} CNOT depth {len(layers)} gf2={ok1} stim={ok2}', flush=True)
        runs.append({'desc': desc, 'cnot': len(gates), 'depth': len(layers), 'seconds': round(secs, 1), 'ok': ok1 and ok2})
        if not (ok1 and ok2):
            print('    VERIFICATION FAILED:', m1, '|', m2, flush=True)
            continue
        if best is None or (res['cnot'], res['depth']) < (best['cnot'], best['depth']):
            res['checks'] = {'gf2': True, 'stim': True}
            res['seconds'] = round(time.time() - t_start, 1)
            res['method'] = 'reverse beam search (engine/cssprep.cpp), ' + desc
            best = res
    total = time.time() - t_start
    if best is None:
        print(f'{name}: NO VERIFIED CIRCUIT ({total:.0f}s)'); sys.exit(1)
    os.makedirs(a.outdir, exist_ok=True)
    path = os.path.join(a.outdir, name + '.json')
    old = json.load(open(path)) if os.path.exists(path) else None
    if old is None or (best['cnot'], best['depth']) < (old['cnot'], old['depth']):
        best['total_seconds'] = round(total + (old.get('total_seconds', 0) if old else 0), 1)
        json.dump(best, open(path, 'w'))
    elif old is not None:
        old['total_seconds'] = round(total + old.get('total_seconds', 0), 1)
        json.dump(old, open(path, 'w'))
    pub = code['raw'].get('published_best') or {}
    print(f'RESULT {name}: r={r} published={pub.get("cnot")} ours={best["cnot"]}/{best["depth"]} time={total:.0f}s  [{best["method"]}]', flush=True)


if __name__ == '__main__':
    main()

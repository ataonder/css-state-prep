# AI-assisted: written by Claude (Anthropic) AI agents under human direction (Ata Önder). See README.md, "How this was made".
"""Naive baseline for context: Gaussian elimination + fan-out.

Bring a generator matrix of S to reduced echelon form (pivot order randomised, best of TRIALS kept),
put H on the pivot wires and fan each row out from its pivot: sum(row weight - 1) CNOTs.
The circuit is checked with verify_gf2.  Usage: baseline.py CODE.json [zero|plus] [trials]
"""
import json, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gf2, verify_gf2


def baseline(code, state='zero', trials=200, seed=0):
    n = code['n']
    G = gf2.target_space(code, state)
    rng = random.Random(seed)
    best = None
    for trial in range(trials):
        order = list(range(n))
        if trial:
            rng.shuffle(order)
        rows, piv = list(G), []
        done = []
        for q in order:                      # reduced echelon form with pivots taken in this wire order
            p = next((i for i, x in enumerate(rows) if (x >> q) & 1), None)
            if p is None:
                continue
            x = rows.pop(p)
            rows = [y ^ x if (y >> q) & 1 else y for y in rows]
            done = [y ^ x if (y >> q) & 1 else y for y in done]
            done.append(x); piv.append(q)
        gates = [(p, t) for x, p in zip(done, piv) for t in range(n) if t != p and (x >> t) & 1]
        if best is None or len(gates) < len(best[1]):
            best = (piv, gates)
    piv, gates = best
    res = {'state': state, 'plus': piv, 'layers': [[list(g)] for g in gates], 'cnot': len(gates), 'depth': len(gates)}
    ok, msg = verify_gf2.check(code['raw'], res)
    assert ok, msg
    return len(gates)


if __name__ == '__main__':
    code = gf2.load_code(sys.argv[1])
    print(baseline(code, sys.argv[2] if len(sys.argv) > 2 else 'zero', int(sys.argv[3]) if len(sys.argv) > 3 else 200))

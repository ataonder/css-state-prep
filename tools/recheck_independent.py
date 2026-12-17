# AI-assisted: written by Claude (Anthropic) AI agents under human direction (Ata Önder). See README.md, "How this was made".
"""Third, independent re-check of every circuit in results/ (shares no code with engine/).

For each result it re-plays the circuit on the X-type generators (one per |+> wire; CNOT(c->t) copies bit c
into bit t), checks that every layer acts on disjoint wires, that the gate count and depth match the file,
and that the final row space equals rowspace(H_X) (|0_L>) or ker(H_Z) (|+_L>) of the code file.

    python tools/recheck_independent.py
"""
import glob, json, os, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')


def reduced_basis(rows):
    """Canonical reduced basis of the GF(2) span of integer bitmasks."""
    basis = {}
    for v in rows:
        while v:
            h = v.bit_length() - 1
            if h in basis:
                v ^= basis[h]
            else:
                basis[h] = v
                break
    keys = sorted(basis, reverse=True)
    for i, h in enumerate(keys):
        for h2 in keys[:i]:
            if basis[h2] >> h & 1:
                basis[h2] ^= basis[h]
    return tuple(basis[h] for h in keys)


def kernel(rows, n):
    R = list(reduced_basis(rows))
    piv = [x.bit_length() - 1 for x in R]
    out = []
    for f in range(n):
        if f in piv:
            continue
        v = 1 << f
        for x, p in zip(R, piv):
            if x >> f & 1:
                v |= 1 << p
        out.append(v)
    return out


def main():
    bad = 0
    for path in sorted(glob.glob(os.path.join(ROOT, 'results', '*.json'))):
        res = json.load(open(path))
        cpath = next((p for p in (os.path.join(ROOT, 'codes', res['code']),
                                  os.path.join(ROOT, 'engine', 'calib_codes', res['code'])) if os.path.exists(p)), None)
        n = res['n']
        X = [1 << q for q in res['plus']]
        count, disjoint = 0, True
        for layer in res['layers']:
            used = set()
            for c, t in layer:
                if c == t or c in used or t in used:
                    disjoint = False
                used |= {c, t}
                count += 1
                X = [x ^ ((x >> c & 1) << t) for x in X]
        got = reduced_basis(X)
        code = json.load(open(cpath))
        hx = [sum(1 << q for q, ch in enumerate(s) if ch == '1') for s in code['hx']]
        hz = [sum(1 << q for q, ch in enumerate(s) if ch == '1') for s in code['hz']]
        want = reduced_basis(kernel(hz, n)) if res.get('state') == 'plus' else reduced_basis(hx)
        ok = disjoint and count == res['cnot'] and len(res['layers']) == res['depth'] and got == want
        bad += not ok
        print(f"{'OK  ' if ok else 'FAIL'} {os.path.basename(path):40} n={n:3} cnot={count:4} depth={len(res['layers']):3}")
    print('ALL CHECKS PASSED' if not bad else f'{bad} FAILED')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()

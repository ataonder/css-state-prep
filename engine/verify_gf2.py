# AI-assisted: written by Claude (Anthropic) AI agents under human direction (Ata Önder). See README.md, "How this was made".
"""Independent GF(2) check of a preparation circuit (no code shared with the search or the driver).

Usage: verify_gf2.py CODE.json RESULT.json
The circuit is: H on result["plus"], then the CNOT layers result["layers"] (pairs [control, target]).
It prepares the uniform superposition over the row space of the X-generator matrix obtained by
propagating X_p (p in plus) through the CNOTs: CNOT(c->t) maps X_c -> X_c X_t.
Target space: rowspace(hx) for state "zero" (default), ker(hz) for state "plus".
Exit status 0 iff the circuit is correct and its stated cnot/depth agree with the layers.
"""
import json, sys


def echelon(vectors):
    """Canonical reduced basis of the span of integer bit-vectors (dict leading-bit -> vector)."""
    basis = {}
    for v in vectors:
        while v:
            h = v.bit_length() - 1
            if h not in basis:
                basis[h] = v
                break
            v ^= basis[h]
    # full reduction, so that equal spans give equal dicts
    for h in sorted(basis):
        for g in basis:
            if g != h and (basis[g] >> h) & 1:
                basis[g] ^= basis[h]
    return basis


def kernel(vectors, n):
    """Basis of the orthogonal complement, by elimination on the augmented matrix [A^T | I]."""
    cols = []                      # one entry per wire: (column of A as int over rows, unit vector)
    for q in range(n):
        col = sum(1 << i for i, v in enumerate(vectors) if (v >> q) & 1)
        cols.append([col, 1 << q])
    out, piv = [], {}
    for col, e in cols:
        while col:
            h = col.bit_length() - 1
            if h not in piv:
                piv[h] = (col, e)
                break
            col ^= piv[h][0]
            e ^= piv[h][1]
        if not col:
            out.append(e)
    return out


def check(code, res):
    n = code['n']
    to_int = lambda s: sum(1 << q for q, ch in enumerate(s) if ch == '1')
    hx = [to_int(s) for s in code['hx']]
    hz = [to_int(s) for s in code['hz']]
    target = hx if res.get('state', 'zero') == 'zero' else kernel(hz, n)
    plus = res['plus']
    if len(set(plus)) != len(plus) or any(not 0 <= p < n for p in plus):
        return False, 'bad plus set'
    gens = [1 << p for p in plus]                 # X-type generators, one per |+> wire
    count = 0
    for layer in res['layers']:
        used = set()
        for c, t in layer:
            if c == t or c in used or t in used or not (0 <= c < n and 0 <= t < n):
                return False, 'layer is not a set of disjoint gates'
            used.update((c, t))
            gens = [g ^ (((g >> c) & 1) << t) for g in gens]
            count += 1
    if count != res['cnot'] or len(res['layers']) != res['depth']:
        return False, 'stated cnot/depth do not match the layers'
    A, B = echelon(gens), echelon(target)
    if len(A) != len(plus):
        return False, 'generators became dependent'
    if A != B:
        return False, 'row space differs from the target'
    return True, f'ok: {count} CNOT, depth {len(res["layers"])}, rank {len(A)}'


if __name__ == '__main__':
    ok, msg = check(json.load(open(sys.argv[1])), json.load(open(sys.argv[2])))
    print(msg)
    sys.exit(0 if ok else 1)

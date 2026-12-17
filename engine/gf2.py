# AI-assisted: written by Claude (Anthropic) AI agents under human direction (Ata Önder). See README.md, "How this was made".
"""Small GF(2) helpers used by the driver. Vectors are Python ints; bit q of a row = wire q."""
import json


def row_from_str(s):
    """'1010' -> int with bit q set iff s[q] == '1' (character q is wire q)."""
    return sum(1 << q for q, ch in enumerate(s) if ch == '1')


def row_to_str(v, n):
    return ''.join('1' if (v >> q) & 1 else '0' for q in range(n))


def rref(rows, n):
    """Reduced row echelon form (pivots at the lowest wire index). Returns (rows, pivots)."""
    rows = [x for x in rows if x]
    out, piv = [], []
    for q in range(n):
        p = next((i for i, x in enumerate(rows) if (x >> q) & 1), None)
        if p is None:
            continue
        x = rows.pop(p)
        rows = [y ^ x if (y >> q) & 1 else y for y in rows]
        out = [y ^ x if (y >> q) & 1 else y for y in out]
        out.append(x)
        piv.append(q)
    return out, piv


def rank(rows, n):
    return len(rref(rows, n)[0])


def nullspace(rows, n):
    """Basis of {v : <row, v> = 0 for all rows}."""
    R, piv = rref(rows, n)
    pivset = set(piv)
    out = []
    for f in range(n):
        if f in pivset:
            continue
        v = 1 << f
        for x, p in zip(R, piv):
            if (x >> f) & 1:
                v |= 1 << p
        out.append(v)
    return out


def load_code(path):
    """Read a code file; returns dict with n, hx, hz as int rows plus the raw record."""
    d = json.load(open(path))
    n = d['n']
    for key in ('hx', 'hz'):
        for s in d[key]:
            if len(s) != n or set(s) - set('01'):
                raise ValueError(f'{path}: bad row in {key}')
    hx = [row_from_str(s) for s in d['hx']]
    hz = [row_from_str(s) for s in d['hz']]
    return {'n': n, 'hx': hx, 'hz': hz, 'raw': d}


def check_code(code):
    """Sanity checks on a code record. Returns (ok, message, k_computed)."""
    n, hx, hz = code['n'], code['hx'], code['hz']
    for a in hx:
        for b in hz:
            if bin(a & b).count('1') & 1:
                return False, 'hx and hz do not commute', None
    k = n - rank(hx, n) - rank(hz, n)
    kd = code['raw'].get('k')
    if kd is not None and kd != k:
        return False, f'k mismatch: file says {kd}, ranks give {k}', k
    return True, 'ok', k


def target_space(code, state):
    """Generator rows of S: rowspace(hx) for |0..0_L>, ker(hz) for |+..+_L>."""
    n = code['n']
    if state == 'zero':
        return rref(code['hx'], n)[0]
    if state == 'plus':
        return rref(nullspace(code['hz'], n), n)[0]
    raise ValueError(state)

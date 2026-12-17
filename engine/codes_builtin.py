# AI-assisted: written by Claude (Anthropic) AI agents under human direction (Ata Önder). See README.md, "How this was made".
"""Standard small CSS codes for calibration, written as JSON files into engine/calib_codes/.

Schema as in ../codes/: {"name","n","k","d","hx":[bitstrings],"hz":[bitstrings],"source",
"published_best":{"cnot","depth","ref"},"confidence","notes"}.  Character q of a bitstring is wire q.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REF = 'Gülebay, Zenodo 10.5281/zenodo.24938991 (Dec 2026), Tables 5 and 8'


def bits(rows):
    return [''.join(str(int(b)) for b in r) for r in rows]


def hamming(m):
    """m x (2^m - 1) matrix whose columns are all nonzero m-bit vectors."""
    n = (1 << m) - 1
    return [[(q + 1) >> i & 1 for q in range(n)] for i in range(m)]


def steane():
    H = bits(hamming(3))
    return dict(name='Steane [[7,1,3]]', n=7, k=1, d=3, hx=H, hz=H, opt=8)


def shor():
    hx = ['111111000', '000111111']
    hz = ['110000000', '011000000', '000110000', '000011000', '000000110', '000000011']
    return dict(name='Shor [[9,1,3]]', n=9, k=1, d=3, hx=hx, hz=hz, opt=8, opt_plus=6)


def rotated_surface(d):
    """Rotated surface code on a d x d grid, qubit (i,j) -> i*d+j. X faces where i+j is even."""
    n = d * d
    hx, hz = [], []

    def row(qs):
        v = [0] * n
        for (i, j) in qs:
            v[i * d + j] = 1
        return v
    for i in range(-1, d):
        for j in range(-1, d):
            qs = [(a, b) for a in (i, i + 1) for b in (j, j + 1) if 0 <= a < d and 0 <= b < d]
            if len(qs) == 4:
                (hx if (i + j) % 2 == 0 else hz).append(row(qs))
            elif len(qs) == 2:
                horizontal = i in (-1, d - 1)          # top/bottom boundary: X type; left/right: Z type
                if horizontal and (i + j) % 2 == 0:
                    hx.append(row(qs))
                if not horizontal and (i + j) % 2 == 1:
                    hz.append(row(qs))
    return dict(name=f'rotated surface [[{n},1,{d}]]', n=n, k=1, d=d, hx=bits(hx), hz=bits(hz),
                opt={3: 8, 5: 28}.get(d))


def hamming_css(m, opt):
    H = bits(hamming(m))
    n = (1 << m) - 1
    return dict(name=f'Hamming [[{n},{n - 2 * m},3]]', n=n, k=n - 2 * m, d=3, hx=H, hz=H, opt=opt)


def reed_muller15():
    """Tetrahedral [[15,1,3]]: X checks = degree-1 monomials, Z checks = monomials of degree 1 and 2."""
    H = hamming(4)
    hz = [r[:] for r in H]
    for i in range(4):
        for j in range(i + 1, 4):
            hz.append([a & b for a, b in zip(H[i], H[j])])
    return dict(name='Reed-Muller [[15,1,3]]', n=15, k=1, d=3, hx=bits(H), hz=bits(hz), opt=22, opt_plus=23)


def golay():
    """[[23,1,7]]: hx = hz = generator of the dual of the cyclic binary Golay code [23,12,7] with
    g(x) = 1 + x^2 + x^4 + x^5 + x^6 + x^10 + x^11 (the dual is its even-weight subcode [23,11,8])."""
    sys.path.insert(0, HERE)
    import gf2
    gen = [sum(1 << (e + j) for e in (0, 2, 4, 5, 6, 10, 11)) for j in range(12)]   # rows x^j g(x), bit q = wire q
    dual = gf2.nullspace(gen, 23)
    assert len(dual) == 11
    H = [gf2.row_to_str(v, 23) for v in dual]
    return dict(name='Golay [[23,1,7]]', n=23, k=1, d=7, hx=H, hz=H, opt=43, proven=False)


def all_codes():
    return {
        'steane_7_1_3': steane(), 'shor_9_1_3': shor(), 'surface_9_1_3': rotated_surface(3),
        'hamming_15_7_3': hamming_css(4, 22), 'reed_muller_15_1_3': reed_muller15(),
        'surface_25_1_5': rotated_surface(5), 'hamming_31_21_3': hamming_css(5, 52), 'golay_23_1_7': golay(),
    }


if __name__ == '__main__':
    out = os.path.join(HERE, 'calib_codes')
    os.makedirs(out, exist_ok=True)
    for key, c in all_codes().items():
        rec = dict(name=c['name'], n=c['n'], k=c['k'], d=c['d'], hx=c['hx'], hz=c['hz'],
                   source='constructed in engine/codes_builtin.py',
                   published_best={'cnot': c['opt'], 'depth': None, 'ref': REF},
                   confidence='high (standard construction)',
                   notes=('proven optimal in the H-then-CNOT model' if c.get('proven', True) else 'best known, not proven optimal')
                   + (f"; |+_L> optimum {c['opt_plus']}" if 'opt_plus' in c else ''))
        json.dump(rec, open(os.path.join(out, key + '.json'), 'w'), indent=1)
        print('wrote', key)

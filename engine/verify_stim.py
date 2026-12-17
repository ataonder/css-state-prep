# AI-assisted: written by Claude (Anthropic) AI agents under human direction (Ata Önder). See README.md, "How this was made".
"""Second, independent check with the Stim stabilizer simulator.

Usage: verify_stim.py CODE.json RESULT.json
Builds H on the |+> wires followed by the CX layers, then checks on the tableau simulator that
  - every row of the X-type target generators (hx for "zero", a basis of ker(hz) for "plus") and
  - every row of a basis of the orthogonal complement of that space, as a Z-type Pauli,
has expectation +1.  These are n independent stabilizers, so they determine the state.
"""
import json, sys
import numpy as np
import stim


def null_basis(A):
    """Basis of {v : A v = 0 mod 2} for a 0/1 numpy matrix A (rows x n)."""
    A = A.copy() % 2
    m, n = A.shape
    piv, r = [], 0
    for c in range(n):
        rows = np.nonzero(A[r:, c])[0]
        if len(rows) == 0:
            continue
        p = r + rows[0]
        A[[r, p]] = A[[p, r]]
        for i in range(m):
            if i != r and A[i, c]:
                A[i] ^= A[r]
        piv.append(c)
        r += 1
        if r == m:
            break
    free = [c for c in range(n) if c not in piv]
    out = np.zeros((len(free), n), dtype=np.uint8)
    for k, f in enumerate(free):
        out[k, f] = 1
        for i, p in enumerate(piv):
            if A[i, f]:
                out[k, p] = 1
    return out


def check(code, res):
    n = code['n']
    mat = lambda rows: np.array([[int(ch) for ch in s] for s in rows], dtype=np.uint8)
    hx, hz = mat(code['hx']), mat(code['hz'])
    xgen = hx if res.get('state', 'zero') == 'zero' else null_basis(hz)
    zgen = null_basis(xgen)
    circ = stim.Circuit()
    if res['plus']:
        circ.append('H', sorted(res['plus']))
    ncx = 0
    for layer in res['layers']:
        flat = [q for g in layer for q in g]
        if len(set(flat)) != len(flat):
            return False, 'layer is not disjoint'
        if flat:
            circ.append('CX', flat)
        circ.append('TICK')
        ncx += len(layer)
    if ncx != res['cnot'] or len(res['layers']) != res['depth']:
        return False, 'stated cnot/depth do not match'
    sim = stim.TableauSimulator()
    sim.set_num_qubits(n)
    sim.do(circ)
    for kind, gens in (('X', xgen), ('Z', zgen)):
        for row in gens:
            p = stim.PauliString(''.join(kind if b else '_' for b in row))
            if sim.peek_observable_expectation(p) != 1:
                return False, f'{kind}-type stabilizer has expectation != +1'
    return True, f'ok: {len(xgen)} X-type rows and {len(zgen)} Z-type rows have expectation +1'


if __name__ == '__main__':
    ok, msg = check(json.load(open(sys.argv[1])), json.load(open(sys.argv[2])))
    print(msg)
    sys.exit(0 if ok else 1)

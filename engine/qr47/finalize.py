# AI-assisted: written by Claude (Anthropic) AI agents under human direction (Ata Önder). See README.md, "How this was made".
"""Turn a forward gate list for QR47 into a result record (same schema as prep.py), verified by both checkers.

finalize.py GATES OUT.json "method text"
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ENG = os.path.join(HERE, '..')
sys.path.insert(0, ENG)
import gf2, prep, verify_gf2, verify_stim

CODE = os.path.join(ENG, '..', 'codes', 'n47_k1_d11_qr.json')


def build(gates_path, method, seconds=0.0, sched_trials=2000):
    code = gf2.load_code(CODE)
    n = code['n']
    G = gf2.target_space(code, 'zero')
    gates = [tuple(map(int, l.split())) for l in open(gates_path) if l.strip()]
    plus = prep.plus_wires(G, n, gates)
    layers = prep.schedule(gates, n, trials=sched_trials)
    res = {'code': 'n47_k1_d11_qr.json', 'state': 'zero', 'n': n, 'r': len(G), 'plus': plus, 'layers': layers,
           'cnot': len(gates), 'depth': len(layers)}
    ok1, m1 = verify_gf2.check(code['raw'], res)
    ok2, m2 = verify_stim.check(code['raw'], res)
    res['checks'] = {'gf2': bool(ok1), 'stim': bool(ok2)}
    res['seconds'] = seconds
    res['method'] = method
    return res, (ok1, m1, ok2, m2)


if __name__ == '__main__':
    res, chk = build(sys.argv[1], sys.argv[3] if len(sys.argv) > 3 else '')
    print('cnot', res['cnot'], 'depth', res['depth'], 'plus', len(res['plus']), 'gf2', chk[0], chk[1], 'stim', chk[2], chk[3])
    if chk[0] and chk[2]:
        json.dump(res, open(sys.argv[2], 'w'))
        print('wrote', sys.argv[2])
    else:
        sys.exit(1)

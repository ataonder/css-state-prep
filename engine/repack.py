# AI-assisted: written by Claude (Anthropic) AI agents under human direction (Ata Önder). See README.md, "How this was made".
"""Try harder to shorten the depth of every stored circuit (same gates, reordered among commuting ones).
A file is rewritten only if the new layering is shallower and passes both checkers again."""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gf2, verify_gf2, verify_stim
from prep import schedule

for path in sorted(glob.glob(os.path.join(HERE, '..', 'results', '*.json'))):
    res = json.load(open(path))
    cpath = next(p for p in (os.path.join(HERE, '..', 'codes', res['code']), os.path.join(HERE, 'calib_codes', res['code'])) if os.path.exists(p))
    raw = gf2.load_code(cpath)['raw']
    gates = [tuple(g) for layer in res['layers'] for g in layer]
    layers = schedule(gates, res['n'], trials=int(sys.argv[1]) if len(sys.argv) > 1 else 2000, seed=1)
    if len(layers) < res['depth']:
        new = dict(res, layers=layers, depth=len(layers))
        if verify_gf2.check(raw, new)[0] and verify_stim.check(raw, new)[0]:
            json.dump(new, open(path, 'w'))
            print(os.path.basename(path), res['depth'], '->', len(layers))

# AI-assisted: written by Claude (Anthropic) AI agents under human direction (Ata Önder). See README.md, "How this was made".
"""Re-verify every circuit in ../results/ with both checkers and write ../results/TABLE.md."""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gf2, verify_gf2, verify_stim, baseline

RES = os.path.join(HERE, '..', 'results')
# Published values that the code files do not carry in "published_best" (see the "ref"/"notes" fields there
# and Gulebay, Zenodo 10.5281/zenodo.24938991, Tables 5 and 8).  '*' = proven optimal in this model.
PROVEN = {'n7_k1_d3_steane', 'n9_k1_d3_shor', 'n9_k1_d3_surface', 'n12_k2_d4_carbon', 'n15_k1_d3_reedmuller', 'n15_k7_d3_hamming',
          'n17_k1_d5_color488', 'n19_k1_d5_color666', 'n25_k1_d5_surface', 'n31_k21_d3_hamming'}
OVERRIDE = {('n108_k8_d10_bb', 'zero'): (252, '252 (Gulebay); 402 (Peham)'), ('n108_k8_d10_bb', 'plus'): (252, '252 (Gulebay); 378 (Peham)'),
            ('n15_k1_d3_reedmuller', 'plus'): (23, '23*'), ('n9_k1_d3_shor', 'plus'): (6, '6*'), ('n12_k2_d4_carbon', 'plus'): (16, '16*'),
            ('golay_23_1_7', 'zero'): (43, '43 (depth 6; 45 at depth 5), not proven')}
rows = []
NOTES = """
Notes

- `*` = proven optimal in this model (Gulebay, Theorem 1 / Table 5). The search never returned fewer gates than a proven optimum.
- r is the rank of the prepared space: rank(H_X) for |0_L>, n - rank(H_Z) for |+_L>.
- Search time is the total wall-clock time of all driver runs for that row (20 threads), not the time of the best run.
- Published depths, where given, are from sources that also count CZ/CY gates and free single-qubit Cliffords; our depths
  come from repacking a count-optimised gate list and were not the search objective.
- Colour and bivariate-bicycle check matrices are reconstructions (see "confidence" in ../codes/*.json); the carbon code was
  rebuilt from a secondary description. A count for a reconstructed code is a statement about the matrix in the file.
- [[47,1,11]], surface [[49,1,7]] and colour [[49,1,9]]: no published count was found for a non-fault-tolerant preparation
  circuit; the baseline column gives context.
- Not done: the five codes of Doherty et al. ([[36,8,6]], [[42,12,5]], [[48,6,8]], [[64,12,8]], [[80,8,10]]) could not be
  identified from the paper (only n, k, d are given), so there are no code files and no rows for them.
"""
for path in sorted(glob.glob(os.path.join(RES, '*.json'))):
    res = json.load(open(path))
    cpath = next((p for p in (os.path.join(HERE, '..', 'codes', res['code']), os.path.join(HERE, 'calib_codes', res['code'])) if os.path.exists(p)), None)
    code = gf2.load_code(cpath)
    raw = code['raw']
    ok1, _ = verify_gf2.check(raw, res)
    ok2, _ = verify_stim.check(raw, res)
    pub = (raw.get('published_best') or {})
    state = res.get('state', 'zero')
    base = baseline.baseline(code, state, trials=100)
    key = (os.path.splitext(res['code'])[0], state)
    if key in OVERRIDE:
        pubnum, pubtxt = OVERRIDE[key]
    elif state == 'plus' or pub.get('cnot') is None:
        pubnum, pubtxt = None, 'none found'
    else:
        pubnum = pub['cnot']
        pubtxt = str(pubnum) + ('*' if key[0] in PROVEN else '') + (f" (depth {pub['depth']})" if pub.get('depth') else '')
    status = ('first' if state == 'zero' else '-') if pubnum is None else 'equal' if res['cnot'] == pubnum else f"{res['cnot'] - pubnum:+d}"
    assert not (pubnum is not None and '*' in pubtxt and res['cnot'] < pubnum), 'below a proven optimum: bug or different code'
    rows.append((raw['n'], raw['name'] + (' |+_L>' if state == 'plus' else ''), res['r'], pubtxt, f"{res['cnot']}/{res['depth']}", status, base,
                 'gf2+stim' if (ok1 and ok2) else 'FAILED', res.get('total_seconds', res.get('seconds')), os.path.basename(path)))
rows.sort()
with open(os.path.join(RES, 'TABLE.md'), 'w') as f:
    f.write('# CNOT counts of |0_L> preparation circuits (H layer, then CNOTs only)\n\n')
    f.write('ours = CNOT count / depth of the circuit in the JSON file; baseline = Gaussian elimination + fan-out '
            '(best of 100 random pivot orders); published = fewest two-qubit gates from the code file (count or count/depth). '
            'All numbers of ours are upper bounds found by search.\n\n')
    f.write('| code | r | published best | ours (cnot/depth) | vs published | baseline | verified | search time (s) | file |\n|---|---|---|---|---|---|---|---|---|\n')
    for n, name, r, pub, ours, status, base, ver, secs, fn in rows:
        f.write(f'| {name} | {r} | {pub} | {ours} | {status} | {base} | {ver} | {secs} | {fn} |\n')
    f.write(NOTES)
print(open(os.path.join(RES, 'TABLE.md')).read())

# cssprep: search for low-CNOT preparation circuits of CSS stabilizer states

## Problem and model

For a CSS code with X-check matrix `H_X` (rank `r`, `n` wires) the logical state `|0...0_L>` is the uniform
superposition over `S = rowspace(H_X)`. Circuit model ("Hadamard, then CNOT"): `r` wires start in `|+>`, the
other `n-r` in `|0>`, followed by CNOT gates between arbitrary pairs of wires. Tracking an `r x n` generator
matrix, `CNOT(c->t)` adds column `c` to column `t`; the circuit is correct iff the final row space is `S`.
`|+...+_L>` is the same problem for `S = ker(H_Z)`. The objective is the number of CNOTs; depth is reported
and reduced as a secondary goal. Everything found here is an upper bound, not a proof of optimality.

## Method

`cssprep.cpp` runs the circuit backwards: wire `q` carries column `v[q]` of a generator matrix, a reverse gate
`(c,t)` does `v[t] ^= v[c]`, and the goal is `n-r` zero columns. It is a level-synchronous beam search
(level = number of gates) with

* a potential that does not depend on the row basis or on the order of the wires:
  * mode 0 (exact, `r <= 16`): `log sum_{c in S} x^wt(c)` over all `2^r` words;
  * mode 1 (truncated, any `r`): `z log(1+y) + log sum y^wt(d)` over the words `d` of `S^perp` of weight at most
    `L-1` supported on the nonzero columns, with `y = (1-x)/(1+x)` and `z` the number of zero columns. By the
    MacWilliams identity this is the same function as mode 0 up to the truncation, and for `x ~ 0.6`
    (`y ~ 0.25`) the light words dominate. A word of `S^perp` of weight `w` is a set of `w` columns with sum
    zero (a zero column, two equal columns, a line, ...); all of them up to weight `L <= 8` are listed by a
    meet-in-the-middle pass over the subsets of at most `ceil(L/2)` columns, so the cost does not depend on `r`;
  * endgame: once at most `E` (default 12) zero columns remain to be made, all words of `S^perp` on the nonzero
    columns are listed, so the potential is exact there;
  * seed words: words of `S^perp` that are carried through the gates and counted whatever their weight. They
    give the potential a long-range part where the light-word list is empty. Either all words of `S^perp` up to
    a weight (`-track N`, at most `N` words, needs `n-r <= 30`; used for the quadratic-residue code, whose
    `S^perp` has minimum weight 11), or words supplied by the driver (`--seedchecks 0`: the checks of the
    other type; used for the bivariate bicycle codes, searched on the dual side so that the tracked words are
    the weight-6 X checks);
* one pass over the word list per state that yields the potential after each of the ~`n^2` possible gates;
* deduplication by a permutation-invariant key (per-wire histograms of the listed words by weight);
* optional depth limit / depth penalty (`-maxd`, `-lambda`); in our runs these cost gates, so the reported
  depths come from repacking the gate list (below), not from a depth-aware search.

`prep.py` is the driver: it reads a code file, builds a generator matrix of `S` (or of `S^perp`, using the
duality "exchange control and target, move the Hadamards to the other wires"), runs the engine for a list of
settings, repacks the gates into layers (CNOTs commute unless the control of one is the target of the other;
randomised earliest-fit), verifies with both checkers and writes the best circuit.

Credits. The weight-enumerator potential and the reverse beam search were first written as a Golay-specific
prototype in this project and then generalised here. The circuit model, the duality lemma (Lemma 6), the proven
optima used for calibration and the idea of counting zero/equal/collinear columns as the measure of progress are
from T. M. Gülebay, "State Preparation and Syndrome Extraction for Quantum Error Correction" (Zenodo,
doi:10.5281/zenodo.24938991, Dec 2026); no code from that work was used. See `../REFERENCES.md`.

## Build

    g++ -O3 -march=native -fopenmp -o build/cssprep cssprep.cpp
    g++ -O3 -march=native -fopenmp -DWIDE -o build/cssprep_wide cssprep.cpp     # r > 64
    python -m pip install numpy stim

## Run on a code file

Code files are JSON: `{"name","n","k","d","hx":[bitstrings],"hz":[bitstrings],...}`; character `q` of a
bitstring is wire `q`.

    python prep.py ../codes/n31_k1_d7_color488.json --W 2000 --x 0.6,0.7 --mode 1 --L 8 --budget 120
    python prep.py CODE.json --state plus ...          # |+_L> instead of |0_L>
    python prep.py CODE.json --side dual ...           # search on S^perp and convert

Options given as comma lists are tried in turn until the time budget is spent. `--mode auto` picks mode 0 for
`r <= 16`. Engine options that have no driver flag go through `--extra "-track 20000 -E 12"`.

Settings that produced the table (`../results/TABLE.md`; each result file records its own in `method`):

    colour / surface codes:  --mode 1 --L 8 --x 0.6..0.7 --W 1000..20000
    quadratic residue 47:    --mode 1 --L 8 --x 0.7 --W 4000.. --extra "-track 20000"
    bivariate bicycle:       --mode 1 --L 6 --x 0.6,0.7 --side dual --seedchecks 0 --W 100..3000
    small codes (r <= 16):   defaults (--mode auto), --W 300..30000 

The result goes to `../results/<code>.json`:
`{"code","state","n","r","plus":[...],"layers":[[[c,t],...],...],"cnot","depth","checks","seconds","method"}`.

The engine can be used alone: `build/cssprep -in gen.txt -out gates.txt -W 2000 -x 0.6`, where `gen.txt`
holds `n r` and then `r` rows of `n` characters; `gates.txt` gets the forward gate list, one `c t` per line.

## Verify a result

    python verify_gf2.py  CODE.json RESULT.json   # propagates the X generators, compares row spaces
    python verify_stim.py CODE.json RESULT.json   # Stim tableau: all X- and Z-type stabilizers have value +1
    python make_table.py                          # re-checks everything in ../results and rewrites TABLE.md

The two checkers share no code with each other, with the driver or with the search. `baseline.py` gives the
Gaussian-elimination + fan-out count for context. `codes_builtin.py` writes the small calibration codes to
`calib_codes/`.

## Limits

* Heuristic search: the counts are upper bounds. On the codes with proven optima it reproduces the optimum
  (see `../results/TABLE.md`), and it never went below one.
* Mode 0 needs `n <= 64`; mode 1 needs `r <= 64` (`r <= 128` with the wide build), `n <= 160`, `L <= 8`.
* The published numbers of some sources count CZ/CX/CY gates with free single-qubit Cliffords; the model
  here is the restricted one.

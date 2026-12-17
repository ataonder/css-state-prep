# css-state-prep

*Türkçe özet: [README.tr.md](README.tr.md)*

> **AI-use statement.** This is human-navigated AI science. The search engine, the code definitions, the
> circuits and this documentation were produced by Claude AI agents (Anthropic; Claude Fable 5.2 and
> Claude Sonnet 5.5, run in Claude Code) under the direction of Ata Önder, who chose the problem, set the
> scope and stopping rules, and decided what to publish. No part of it has been peer reviewed. Every
> circuit is checked by three independent programs in this repository, so you do not have to trust the
> agents or the author: see [Verify](#verify). Details are in [How this was made](#how-this-was-made).

A search tool for **low-CNOT-count circuits that prepare the logical zero state of a CSS quantum
error-correcting code**, together with 25 verified circuits for 18 codes from 7 to 144 qubits.

**What it found, in one paragraph.** It improves on no published CNOT count. On the ten small codes
whose optimum is proven it returns exactly the optimum, and never fewer gates. On seven larger codes it
arrives, by a different method, at the same counts as the best published ones, and on one it is three
gates worse. For three codes for which we found no published count it gives first upper bounds.

## The problem

For a CSS code with X-check matrix `H_X` of rank `r` on `n` qubits, the logical state `|0…0_L>` is the
uniform superposition over the row space of `H_X`.

Circuit model ("Hadamard, then CNOT"): `r` qubits start in `|+>`, the other `n − r` in `|0>`, followed
by CNOT gates between arbitrary pairs of qubits. There are no ancillas, no measurements and no other
gates. Tracking an `r × n` generator matrix, `CNOT(c→t)` adds column `c` to column `t`; the circuit is
correct exactly when the final row space is that of `H_X`. The objective is the number of CNOTs. Depth
is reported but was not optimised.

This is the model of Peham et al. [2] and Gülebay [1]. It is more restrictive than models that count
CZ/CX/CY gates with free single-qubit Cliffords (Doherty et al. [4], OQP entry A50 [13]), so a count
here is also valid there, but not the other way round.

## Results

Counts are CNOTs; `ours` is count/depth. `*` marks a count proven optimal in this model by Gülebay [1].
Every number of ours is an upper bound found by heuristic search. The full table, with search times and
a Gaussian-elimination baseline, is in [`results/TABLE.md`](results/TABLE.md).

| Code | Best published | Ours | |
|---|---|---|---|
| Steane [[7,1,3]] | 8* [1,7] | 8/3 | equal |
| Shor [[9,1,3]] | 8* [1,2] | 8/4 | equal |
| Rotated surface [[9,1,3]] | 8* [1,2] | 8/3 | equal |
| Carbon [[12,2,4]] | 16* [1,4] | 16/4 | equal |
| Tetrahedral / Reed–Muller [[15,1,3]] | 22* (23* for \|+_L>) [1,2] | 22/5 (23/5) | equal |
| Hamming [[15,7,3]] | 22* [1] | 22/5 | equal |
| Colour 4.8.8 [[17,1,5]] | 23* [1] | 23/4 | equal |
| Colour 6.6.6 [[19,1,5]] | 27* [1] | 27/5 | equal |
| Rotated surface [[25,1,5]] | 28* [1] | 28/5 | equal |
| Hamming [[31,21,3]] | 52* [1] | 52/7 | equal |
| Golay [[23,1,7]] | 43 at depth 6 [1,13] | 43/14 | equal count, worse depth |
| Colour 4.8.8 [[31,1,7]] | 45 [1] | 45/6 | equal |
| Colour 6.6.6 [[37,1,7]] | 57 [1] | 57/8 | equal |
| Bivariate bicycle [[72,12,6]] | 150 [1] | 150/17 | equal |
| Bivariate bicycle [[108,8,10]] | 252 [1] (402 [3]) | 255/35 | 3 more |
| Bivariate bicycle [[144,12,12]] | 330 [3] | 330/37 | equal |
| Quadratic-residue [[47,1,11]] | none found | 119/30 | first upper bound |
| Rotated surface [[49,1,7]] | none found | 60/9 | first upper bound |
| Colour 4.8.8 [[49,1,9]] | none found | 74/9 | first upper bound |

### How to read this

- **Nothing here beats a published count.** The value of the table is independent confirmation: a
  beam search guided by a weight-enumerator potential lands on the same numbers that Gülebay obtained
  with a different construction, including on codes where optimality is not proven.
- **"None found" means we did not find one**, after a brief literature scan (December 2026). It does
  not mean none exists. For those three codes the published numbers we know of are for fault-tolerant
  schemes with verification ancillas (e.g. SpiderCSS [15]), which are not comparable.
- **[[47,1,11]] is probably not optimal.** From scratch the engine gives 124–131 gates on this code
  depending on tie-breaking; 119 came from re-solving the tail of the best circuit and from local
  window resynthesis, and then held for 37 minutes of further search. There is no non-trivial lower
  bound. Treat it as "119, upper bound".
- **Depths are not competitive.** The search minimises gate count only; depths come from repacking
  commuting gates afterwards. For the Golay code the best known circuits have depth 5 or 6 [13].
- **The code is the matrix in the file.** The colour and bivariate-bicycle check matrices were
  reconstructed from published descriptions, and the carbon code from a secondary description; each
  file in `codes/` states its source and a `confidence` field. All files satisfy `H_X H_Z^T = 0` and
  give the stated `k`; distances were verified by brute force only up to 37 qubits (and for the
  [[47,1,11]] code). Agreement of our counts with the published ones suggests, but does not prove,
  that these are the same codes.
- **Not included:** the [[36,8,6]], [[42,12,5]], [[48,6,8]], [[64,12,8]] and [[80,8,10]] codes of
  Doherty et al. [4]. The paper gives only their parameters, so the codes could not be identified,
  and we did not substitute other codes with the same parameters.

## Method

The circuit is searched backwards. Each qubit carries a column of a generator matrix; a reverse gate
adds one column to another; the goal is `n − r` zero columns. A level-synchronous beam search (one
level per gate) is guided by the potential `log Σ_c x^wt(c)` over the codewords `c` of the current
code, which depends neither on the row basis nor on the order of the qubits. For small rank it is
evaluated exactly; for larger codes it is evaluated through the MacWilliams identity as a truncated
sum over light words of the dual code, with an exact endgame. States are deduplicated by a
permutation-invariant key. Details, options and limits: [`engine/README.md`](engine/README.md).

The model, the duality between `|0_L>` and `|+_L>` circuits, the proven optima used for calibration
and the idea of measuring progress by zero, equal and collinear columns are due to Gülebay [1]. No
code from that work, or from any other cited work, is included here.

## Use

Requirements: a C++ compiler with OpenMP (tested with g++), Python 3, `numpy` and `stim`.

    cd engine
    mkdir -p build
    g++ -O3 -march=native -fopenmp -o build/cssprep cssprep.cpp
    g++ -O3 -march=native -fopenmp -DWIDE -o build/cssprep_wide cssprep.cpp    # only for rank > 64
    python -m pip install numpy stim

    python prep.py ../codes/n31_k1_d7_color488.json --W 2000 --x 0.6,0.7 --mode 1 --L 8 --budget 120

A code file is JSON with `n`, `k`, `d`, `hx` and `hz` (lists of `0`/`1` strings; character `q` is
qubit `q`). A result file holds the `|+>` qubits, the CNOT layers as `[control, target]` pairs, the
count, the depth and the settings that produced it.

## Verify

Three programs check a circuit; they share no code with each other or with the search.

    python tools/recheck_independent.py                       # all results, pure Python, no dependencies
    python engine/verify_gf2.py  codes/CODE.json results/RESULT.json
    python engine/verify_stim.py codes/CODE.json results/RESULT.json     # Stim tableau simulator [11]
    python engine/make_table.py                               # re-checks everything, rewrites results/TABLE.md

`verify_gf2.py` and `recheck_independent.py` propagate the X-type generators through the circuit and
compare row spaces. `verify_stim.py` builds the circuit in Stim and checks that every X-type and
Z-type stabilizer of the target state has expectation +1.

## Layout

    codes/      18 code definitions (JSON), each with its source and a confidence note
    results/    25 verified circuits (JSON) and TABLE.md
    engine/     the search engine, driver, verifiers and calibration codes; engine/README.md
    engine/qr47 the local-improvement programs used for the [[47,1,11]] result
    tools/      the independent re-check

## How this was made

- **Direction (human).** Ata Önder chose the topic after a day of surveying open-problem catalogues,
  set compute limits and stopping rules, required the calibration gate and independent verification,
  and decided what to publish and how to describe it.
- **Engine and searches (AI).** Claude Fable 5.2 agents wrote the engine, ran the searches (about
  two hours on a 24-core workstation in total) and wrote the engine documentation.
- **Code definitions and references (AI).** Claude Sonnet 5.5 agents collected the code definitions
  and validated them, and checked every reference in [`REFERENCES.md`](REFERENCES.md) against its
  primary page.
- **Orchestration and checking (AI).** A Claude Fable 5.2 session planned the work, wrote the
  independent re-check and re-verified every circuit before release.
- **What was not done.** No human has read the C++ line by line. No lower bounds were computed. The
  literature scan was brief. Nothing here has been peer reviewed.

If you find an error, please open an issue; see [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Citing

If you use the circuits or the tool, please cite this repository (see [`CITATION.cff`](CITATION.cff))
and, for the model and the reference counts, Gülebay [1] and Peham et al. [2]. Numbered references
are in [`REFERENCES.md`](REFERENCES.md).

## Licence

MIT; see [`LICENSE`](LICENSE).

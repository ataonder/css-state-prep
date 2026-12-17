# Contributing

Contributions are welcome: corrections above all, then better circuits, more codes and improvements
to the engine. This project was built with AI agents under human direction and has not been peer
reviewed, so reports of errors are especially useful.

## Reporting an error

Open an issue and include, as far as it applies:

- the file concerned (`codes/…`, `results/…`, or the script);
- what you expected and what you observed, with the exact command and its output;
- for a circuit: which of the three checkers fails (see "Verify" in the README);
- for a code definition: the source that shows the matrix is not the code it is named after;
- for a reference or a published number: the page that shows the correct value.

A code file that turns out not to be the code it claims to be is a serious error, because every
count for it is then a statement about a different code. Such reports are handled first.

## Submitting a better circuit

A circuit is accepted when it passes all three checks and has fewer CNOTs than the one in `results/`
for the same code and state (or the same count and smaller depth).

1. Write the result as JSON with the same keys as the existing files: `code`, `state` (`zero` or
   `plus`), `n`, `r`, `plus`, `layers` (lists of `[control, target]`), `cnot`, `depth`, `method`.
2. Run

       python engine/verify_gf2.py  codes/CODE.json your_result.json
       python engine/verify_stim.py codes/CODE.json your_result.json
       python tools/recheck_independent.py        # after placing the file in results/

3. Regenerate the table with `python engine/make_table.py`.
4. In the pull request, say how the circuit was found (method, settings, compute) and whether AI
   tools were used.

Circuits in a different gate model (for example with CZ gates or free single-qubit Cliffords) are
outside the scope of the table; please say so if a result is of that kind.

## Adding a code

1. Add `codes/nN_kK_dD_name.json` with `name`, `n`, `k`, `d`, `hx`, `hz`, `source`,
   `published_best` (`cnot`, `depth`, `ref`; use `null` when unknown), `confidence` and `notes`.
2. The matrices must satisfy `H_X H_Z^T = 0` over GF(2) and give the stated `k`. State how the
   distance was verified, or that it was not.
3. `source` must let a reader reproduce the matrix: a construction, or a link to the authors' data.
   If the matrix is a reconstruction from a description, say so in `confidence`. Do not add a code
   that merely has the same parameters as a published one under that code's name.
4. If you give a published count, cite where it is stated, and check that it refers to the same
   state and a comparable gate model.

## Changing the engine

- Keep the calibration gate: on the codes whose optimum is proven (marked `*` in the results table)
  the engine must return the optimum and never fewer gates. A result below a proven optimum means a
  bug or a wrong code file. Please include the calibration run in the pull request.
- The verifiers must stay independent of the search code and of each other.
- Keep changes focused, and describe new options in `engine/README.md`.

## Use of AI tools

AI assistance is welcome and should be disclosed, in the pull request and, for new source files, in
a comment at the top of the file, as in the existing files. Whatever the tools, a contribution is
judged by whether its claims can be checked with the programs in this repository.

## Scope of claims

All counts here are upper bounds found by search. Please keep that wording: "best known" or "upper
bound", not "optimal", unless a proof is cited.

## Licence

By contributing you agree that your contribution is published under the MIT licence of this
repository.

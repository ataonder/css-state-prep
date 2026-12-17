# References

Each entry was checked on 17 December 2026 against a primary page (arXiv abstract page, Zenodo record,
Crossref record for the DOI, or the project's own repository), not written from memory. Where a detail
could not be verified this is stated.

**[1]** Tolga Mert Gülebay. "State Preparation and Syndrome Extraction for Quantum Error Correction: Exact
CNOT Counts for CSS States, Measurements on Superconducting Processors, and Schedules for Bivariate
Bicycle Codes." Zenodo preprint, v1.0 (7 December 2026). doi:[10.5281/zenodo.24938991](https://doi.org/10.5281/zenodo.24938991).
*Source of the circuit model, the duality lemma, the proven optima marked `*`, and most of the best
published counts in the results table (its Tables 5 and 8).*

**[2]** Tom Peham, Ludwig Schmid, Lucas Berent, Markus Müller, Robert Wille. "Automated Synthesis of
Fault-Tolerant State Preparation Circuits for Quantum Error-Correction Codes." PRX Quantum 6, 020330
(2025). doi:[10.1103/PRXQuantum.6.020330](https://doi.org/10.1103/PRXQuantum.6.020330). arXiv:2408.11894.
*The Hadamard-then-CNOT model and SAT-optimal counts for small codes.*

**[3]** Tom Peham, Matthew Steinberg, Robert Wille, Sascha Heußen. "Synthesis and Optimization of Encoding
Circuits for Fault-Tolerant Quantum Computation." arXiv:[2605.15266](https://arxiv.org/abs/2605.15266) (2026).
*Counts for the bivariate bicycle codes (402, 378 and 330).*

**[4]** Michael Doherty, Matteo Puviani, Jasmine Brewer, Gabriel Matos, David Amaro, Ben Criger, David T.
Stephen. "Fast stabilizer state preparation via AI-optimized graph decimation."
arXiv:[2603.17743](https://arxiv.org/abs/2603.17743) (2026).
*Table 1: two-qubit gate counts and depths for sixteen codes, in a less restrictive gate model.*

**[5]** Adam Paetznick, Ben W. Reichardt. "Fault-tolerant ancilla preparation and noise threshold lower
bounds for the 23-qubit Golay code." Quantum Information and Computation 12 (11&12), 1034–1080 (2012).
doi:[10.26421/QIC12.11-12-10](https://doi.org/10.26421/QIC12.11-12-10). arXiv:1106.2190.
*The original 57-CNOT Golay preparation circuit and the question of minimising it.*

**[6]** Harish Santhanalakshmi Ganesan. "A 44-gate, depth-6 Clifford circuit preparing the [[23,1,7]] Golay
logical zero: a new point on the CNOT-count/depth frontier." Zenodo preprint, v1.0 (20 October 2026).
doi:[10.5281/zenodo.23509367](https://doi.org/10.5281/zenodo.23509367). See also the same author's
"Infinity Machine: a self-improving AI agent for research," arXiv:[2610.35579](https://arxiv.org/abs/2610.35579)
(2026), Appendix A.4.

**[7]** Mark Webster, Stergios Koutsioumpas, Dan E. Browne. "Heuristic and Optimal Synthesis of CNOT and
Clifford Circuits." Quantum 10, 2212 (2026). doi:[10.22331/q-2026-09-21-2212](https://doi.org/10.22331/q-2026-09-21-2212).
arXiv:2503.14660. *Cited by [1] for the 8-CNOT Steane circuit; we did not check that claim in the paper itself.*

**[8]** Sergey Bravyi, Andrew W. Cross, Jay M. Gambetta, Dmitri Maslov, Patrick Rall, Theodore J. Yoder.
"High-threshold and low-overhead fault-tolerant quantum memory." Nature 627, 778–782 (2024).
doi:[10.1038/s41586-024-07107-7](https://doi.org/10.1038/s41586-024-07107-7). arXiv:2308.07915.
*The bivariate bicycle codes.*

**[9]** H. Bombin, M. A. Martin-Delgado. "Topological Quantum Distillation." Physical Review Letters 97,
180501 (2006). doi:[10.1103/PhysRevLett.97.180501](https://doi.org/10.1103/PhysRevLett.97.180501).
*Colour codes.*

**[10]** The CSS construction and the first codes:

- Peter W. Shor. "Scheme for reducing decoherence in quantum computer memory." Physical Review A 52,
  R2493–R2496 (1995). doi:[10.1103/PhysRevA.52.R2493](https://doi.org/10.1103/PhysRevA.52.R2493).
- A. R. Calderbank, Peter W. Shor. "Good quantum error-correcting codes exist." Physical Review A 54,
  1098–1105 (1996). doi:[10.1103/PhysRevA.54.1098](https://doi.org/10.1103/PhysRevA.54.1098). arXiv:quant-ph/9512032.
- A. M. Steane. "Error Correcting Codes in Quantum Theory." Physical Review Letters 77, 793–797 (1996).
  doi:[10.1103/PhysRevLett.77.793](https://doi.org/10.1103/PhysRevLett.77.793).
- A. M. Steane. "Multiple-particle interference and quantum error correction." Proceedings of the Royal
  Society of London A 452, 2551–2577 (1996). doi:[10.1098/rspa.1996.0136](https://doi.org/10.1098/rspa.1996.0136).
  *(The Crossref record lists no author; the attribution to Steane was not verified from that record.)*

**[11]** Craig Gidney. "Stim: a fast stabilizer circuit simulator." Quantum 5, 497 (2021).
doi:[10.22331/q-2021-07-06-497](https://doi.org/10.22331/q-2021-07-06-497). arXiv:2103.02202.
*Used by `engine/verify_stim.py`.*

**[12]** MQT QECC, Munich Quantum Toolkit, <https://github.com/munich-quantum-toolkit/qecc> (MIT licence).
The geometry of the 4.8.8 colour codes in `codes/` was re-implemented after reading
`square_octagon_color_code.py` (created by Peter-Jan Derks); no code was copied. The project asks to
cite: Robert Wille, Lucas Berent, Tobias Forster, Jagatheesan Kunasaikaran, Kevin Mato, Tom Peham, Nils
Quetschlich, Damian Rovara, Aaron Sander, Ludwig Schmid, Daniel Schönberger, Yannick Stade, Lukas
Burgholzer. "The MQT Handbook: A Summary of Design Automation Tools and Software for Quantum
Computing." IEEE International Conference on Quantum Software (QSW), 2024.
doi:10.1109/QSW62656.2024.00013 *(DOI taken from the project README, not fetched)*. arXiv:2405.17543.

**[13]** Jean-Philippe Bruneton (maintainer). "Open Problems in Quantum Mechanics for AI Agents" (Open
Quantum Problems), entry A50, "CNOT count and depth for preparing the Golay logical zero."
<https://openquantumproblems.com/p/A50>, accessed 17 December 2026. The Golay records referred to in
this repository are recorded there: 43 CNOTs in six layers and 45 in five (Gülebay,
[issue #100](https://github.com/jpbruneton/open_quantum_problems/issues/100)); four layers cannot
suffice (Anson Ye, [issue #140](https://github.com/jpbruneton/open_quantum_problems/issues/140), not
peer reviewed).

**[14]** Victor V. Albert, Philippe Faist (eds.). "The Error Correction Zoo."
<https://errorcorrectionzoo.org/>, 2026. arXiv:2606.11484. The stabilizers of the carbon code in `codes/`
were taken from <https://errorcorrectionzoo.org/c/carbon>, whose source is A. Paetznick, M. P. da Silva,
C. Ryan-Anderson, et al. (32 authors), "Demonstration of logical qubits and repeated error correction
with better-than-physical error rates," arXiv:[2404.02280](https://arxiv.org/abs/2404.02280) (2024).

**[15]** Boldizsár Poór, Andrey Boris Khesin, Sarah Meng Li, Benjamin Rodatz, John van de Wetering, Richie
Yeung. "SpiderCSS: Scalable Fault-Tolerant CSS State Preparation."
arXiv:[2610.03714](https://arxiv.org/abs/2610.03714) (2026).
*Used only to choose which 47- and 49-qubit codes to include; its fault-tolerant gate counts are not
comparable with the counts here.*

**[16]** A. M. Steane. "Simple quantum error-correcting codes." Physical Review A 54, 4741–4751 (1996).
doi:[10.1103/PhysRevA.54.4741](https://doi.org/10.1103/PhysRevA.54.4741). arXiv:quant-ph/9605021.
*The Golay [[23,1,7]] code and the quadratic-residue family. We did not find a checked source that
tabulates the [[47,1,11]] code explicitly: the matrix in `codes/n47_k1_d11_qr.json` is our own
construction, the CSS construction [10] applied to the binary quadratic-residue code of length 47 and
its even-weight subcode, with the distance confirmed by enumerating all codewords.*

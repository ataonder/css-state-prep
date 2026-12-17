# CNOT counts of |0_L> preparation circuits (H layer, then CNOTs only)

ours = CNOT count / depth of the circuit in the JSON file; baseline = Gaussian elimination + fan-out (best of 100 random pivot orders); published = fewest two-qubit gates from the code file (count or count/depth). All numbers of ours are upper bounds found by search.

| code | r | published best | ours (cnot/depth) | vs published | baseline | verified | search time (s) | file |
|---|---|---|---|---|---|---|---|---|
| Steane [[7,1,3]] | 3 | 8* | 8/3 | equal | 9 | gf2+stim | 0.1 | n7_k1_d3_steane.json |
| Shor [[9,1,3]] | 2 | 8* | 8/4 | equal | 10 | gf2+stim | 0.1 | n9_k1_d3_shor.json |
| Shor [[9,1,3]] |+_L> | 3 | 6* | 6/2 | equal | 6 | gf2+stim | 0.0 | n9_k1_d3_shor_plus.json |
| rotated surface code d=3 | 4 | 8* | 8/3 | equal | 8 | gf2+stim | 0.2 | n9_k1_d3_surface.json |
| Carbon [[12,2,4]] | 5 | 16* | 16/4 | equal | 21 | gf2+stim | 0.8 | n12_k2_d4_carbon.json |
| Carbon [[12,2,4]] |+_L> | 7 | 16* | 16/4 | equal | 21 | gf2+stim | 0.1 | n12_k2_d4_carbon_plus.json |
| Hamming [[15,7,3]] | 4 | 22* (depth 4) | 22/5 | equal | 28 | gf2+stim | 1.7 | n15_k7_d3_hamming.json |
| Quantum Reed-Muller / tetrahedral [[15,1,3]] | 4 | 22* | 22/5 | equal | 28 | gf2+stim | 1.6 | n15_k1_d3_reedmuller.json |
| Quantum Reed-Muller / tetrahedral [[15,1,3]] |+_L> | 5 | 23* | 23/5 | equal | 30 | gf2+stim | 2.7 | n15_k1_d3_reedmuller_plus.json |
| 4.8.8 triangular colour code d=5 | 8 | 23* (depth 4) | 23/4 | equal | 32 | gf2+stim | 3.2 | n17_k1_d5_color488.json |
| 6.6.6 hexagonal triangular colour code d=5 | 9 | 27* (depth 4) | 27/5 | equal | 39 | gf2+stim | 4.5 | n19_k1_d5_color666.json |
| Golay [[23,1,7]] | 11 | 43 (depth 6; 45 at depth 5), not proven | 43/14 | equal | 77 | gf2+stim | 19.8 | golay_23_1_7.json |
| rotated surface code d=5 | 12 | 28* | 28/5 | equal | 36 | gf2+stim | 15.3 | n25_k1_d5_surface.json |
| 4.8.8 triangular colour code d=7 | 15 | 45 | 45/6 | equal | 73 | gf2+stim | 190.6 | n31_k1_d7_color488.json |
| Hamming [[31,21,3]] | 5 | 52* | 52/7 | equal | 75 | gf2+stim | 9.3 | n31_k21_d3_hamming.json |
| 6.6.6 hexagonal triangular colour code d=7 | 18 | 57 | 57/8 | equal | 106 | gf2+stim | 172.3 | n37_k1_d7_color666.json |
| Quadratic-residue [[47,1,11]] | 23 | none found | 119/30 | first | 265 | gf2+stim | 4296.5 | n47_k1_d11_qr.json |
| 4.8.8 triangular colour code d=9 | 24 | none found | 74/9 | first | 140 | gf2+stim | 278.9 | n49_k1_d9_color488.json |
| rotated surface code d=7 | 24 | none found | 60/9 | first | 92 | gf2+stim | 62.6 | n49_k1_d7_surface.json |
| Bivariate bicycle [[72,12,6]] | 30 | 150 | 150/17 | equal | 378 | gf2+stim | 131.0 | n72_k12_d6_bb.json |
| Bivariate bicycle [[72,12,6]] |+_L> | 42 | none found | 150/19 | - | 360 | gf2+stim | 17.6 | n72_k12_d6_bb_plus.json |
| Bivariate bicycle [[108,8,10]] | 50 | 252 (Gulebay); 402 (Peham) | 255/35 | +3 | 956 | gf2+stim | 348.1 | n108_k8_d10_bb.json |
| Bivariate bicycle [[108,8,10]] |+_L> | 58 | 252 (Gulebay); 378 (Peham) | 255/44 | +3 | 922 | gf2+stim | 55.4 | n108_k8_d10_bb_plus.json |
| Bivariate bicycle [[144,12,12]] | 66 | 330 | 330/37 | equal | 1488 | gf2+stim | 119.6 | n144_k12_d12_bb.json |
| Bivariate bicycle [[144,12,12]] |+_L> | 78 | none found | 330/46 | - | 1464 | gf2+stim | 59.8 | n144_k12_d12_bb_plus.json |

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

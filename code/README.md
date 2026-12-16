# Programs for "How Much Coordination Can Finite Knowledge Guarantee?"

Python 3.11.0 with NumPy 2.4.2, SciPy 1.17.1 and matplotlib 3.11.0. Each program can be run from any folder
(`python code/<name>.py`; isolated mode, `python -I code/<name>.py`, also works): it finds the other programs and
the folders `results/` and `figures/` from its own location. Assertions must be enabled (do not use `python -O`):
the programs stop if a checked statement fails. All information structures are constructed from the primitives
of the paper; no data are read. Run times are wall times of one run on a desktop computer.

Sections, theorems, lemmas, tables and figures are those of the paper (theorems and lemmas are numbered
separately).

| Program | Time | Output | What it gives |
|---|---|---|---|
| `mass_bound.py` | 7 s | `results/lp_checks.csv` | the closed form M of Theorem 1, the loss L of equation (3), and the linear relaxation of Section 11. On the grid k = 1..5, t in {0.12, 0.20, 0.29, 0.33, 0.40, 0.49}, p in {0, t, 0.5, p* - 0.001, 1.998 t} (150 points) it solves 140 linear programs and compares their optima with M (largest difference 1.11e-16, tolerance 1e-8); at the other 10 points (t = 0.40 and 0.49 with p = 1.998 t) p exceeds p* = (1+t)/2, M = 0 by Theorem 1 (Lemma 5) and no linear program is solved. The csv has a column `method` for each point |
| `finite_constructions.py` (uses `mass_bound.py`) | 9 s | `results/constructions.csv` | 14 finite graphs of Lemmas 13 (supply trees and target path, t <= 1/2) and 14 (growing chain, t > 1/2), built in exact rational arithmetic; for each: positive weights, bipartite graph, witness inequalities at marked types, designated states in K^k E (by iterating the knowledge operator), deletion of every type, designated mass at most M. Includes the 45-state example of Section 9 (t = 2/3, p = 33/40, k = n = 10, mass 0.997953) and the 1,811-state graph quoted in Section 11 |
| `reproduce_all.py` (uses both) | 20 s | everything above, and `results/repeated_chains.csv`, `results/table1.csv`, `results/table1_rows.tex` (Table 1), `figures/frontiers.pdf` (Figure 1); the printed output is saved as `results/run_log.txt` | runs the two programs above; nine chains of Lemma 18 (k = 2, t in {1/5, 1/2, 2/3}, p = t/2, s = t - 1/n^2, n in {10, 50, 200}) in rational arithmetic, checking that every share lies in [p, t) and that the mass is at most M_R (no graph is built for these chains); the value (1-t)M/alpha = 0.18686 quoted under Table 1; the values of Table 1 and Figure 1 from the closed forms of Theorems 1 and 2 |

## Notes

- The linear relaxation is solved in floating point (SciPy, HiGHS). It assumes complete deletion, allows directed
  cycles and replaces strict inequalities by weak ones; it checks the mass formula and cannot certify finite
  implementation, mixed equilibrium behavior or the welfare step.
- The finite graphs and chains are instances of the constructions; the bounds themselves rest on the proofs in
  the paper.
- The figure uses two shades of different lightness, different line styles and markers, so that it can be read
  in grey print. It is written with embedded TrueType fonts. Its PDF metadata can differ between runs; the plotted
  values do not.

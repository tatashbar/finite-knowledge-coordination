# How Much Coordination Can Finite Knowledge Guarantee? Sharp Bounds on Welfare under Common Belief

Tohid Atashbar. Version 1.0, 16 December 2026. Not yet peer reviewed.
DOI: https://doi.org/10.5281/zenodo.25263271 (all versions). Version 1.0: https://doi.org/10.5281/zenodo.25263272

## What this is

A paper (`paper/finite_knowledge_coordination.pdf`, with its LaTeX source), the programs behind its numerical
checks, its table and its figure (`code/`), and their saved outputs (`results/`, `figures/`).

## Summary

Two players can choose a safe payoff t or undertake a project that pays one only if both participate and the
state lies in a favorable event E. The paper asks how much welfare can be lost in the best Bayesian equilibrium
when the players know E to depth k and hold it in common p-belief, on an evaluation event of prior probability at
least alpha, over all finite common-prior models.

- **Known sufficient conditions, shown to be sharp.** Efficient play is guaranteed at confidence (1+t)/2 under
  ordinary common belief and at confidence t under repeated common belief. These are known results (Monderer and
  Samet 1989, 1996; Morris 1999) applied to this game. The paper shows that both thresholds are sharp jointly with
  depth-k knowledge.
- **Exact failure mass.** Below the ordinary threshold, the supremum of the prior mass of deeply known, commonly
  believed states at which no equilibrium coordinates is one for t >= 1/2, and 2t/(a^k + (h-1)h^k) for t < 1/2, with
  a = (1-t)/t and h = max{1, (p-t)/t}. The confidence term (h-1)h^k is positive only for 2t < p < (1+t)/2.
  Under repeated belief the value is 2t/a^k for p < t and t < 1/2.
- **Conditional welfare.** For alpha < 1, the worst loss in the best equilibrium is
  (1-t) min{1, ((1-alpha)/alpha) M/(1-M)}; the full loss persists exactly when alpha <= M.
- **Method.** The upper bound adapts the per-type inequality (Lemma A) and the linear-programming dual bound
  (Lemmas C to E) of Kajii and Morris (1997b), and the constructions are versions of their two-player chain.
  The paper derives the exact constant for joint depth and common belief, matching finite constructions, and the
  welfare bound conditional on an event.

Limits. One fixed payoff matrix, in which safety pays the same against either action; finite common-prior models
with full support. The bounds are suprema over information structures that may change with k; they are approached
in the limit, not attained in general, and their lower bounds for intermediate losses use a disconnected
component with a state where viability is certain. Connected graphs, bounded likelihood ratios or a fixed number
of signals may change the frontier and are not treated. The welfare criterion lets the players select the best
equilibrium on an evaluation event known to the analyst and not announced to the players. The linear relaxation
is solved in floating point and cannot certify finite implementation, mixed equilibrium behavior or the welfare
step; the finite graphs are instances of the constructions. The paper has a section on its limits, and its last
section lists which statements are proved, which are checked by exact computation and which are only computed.

## How to run

Python 3.11.0 with NumPy 2.4.2, SciPy 1.17.1 and matplotlib 3.11.0 (`requirements.txt`). From any folder:

    python code/reproduce_all.py

This runs the other two programs and writes every output into `results/` and `figures/`; it takes about
20 seconds. `code/README.md` gives the output files, the run time and the statement of the paper that each program
supports. To rebuild the paper: `pdflatex finite_knowledge_coordination.tex`, three times, in `paper/`; the paper
reads its table from `results/` and its figure from `figures/`, and the reference list is written out in the
source, so no bibliography program is needed.

## How this work was carried out

The modeling work in this paper was carried out by the author with the use of two AI systems, Astra 6.3 (OpenAI)
and Claude Fable 5.2 (Anthropic), under the author's direction and step-by-step guidance; see the section of that
name in the paper. The author has read the statements of the results and followed the overall structure of the proofs, but has not checked every argument line by line. The line-by-line verification was delegated to a second AI system, Claude Fable 5.2, which checked the arguments separately and corrected them where needed. The author is responsible for the content and for any errors.

The views expressed are those of the author and do not necessarily represent the views of the IMF, its Executive
Board, or IMF management.

## Licence

Paper, saved outputs and text: CC BY 4.0. Programs: MIT License. See `LICENSE`.

## How to cite

Atashbar, T. (2026). *How Much Coordination Can Finite Knowledge Guarantee? Sharp Bounds on Welfare under Common Belief.* Version 1.0, 16 December 2026. https://doi.org/10.5281/zenodo.25263271 (all versions); https://github.com/tatashbar/finite-knowledge-coordination.

> This repository is part of the **experiments** I run in [my AI Studio](https://github.com/tatashbar/Economic-Modeling-Studio) using different AI models. I choose each problem, propose an approach, and guide the work step by step. I follow the main reasoning and decide whether to accept it, reject it, or suggest an alternative. I generally review the text and code at a high level, looking more closely when needed. So if you ask me about a specific detail later, I'll probably need to revisit it to refresh my memory. Any errors are mine. The results have not yet been peer reviewed.

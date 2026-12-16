#!/usr/bin/env python3
"""Recreate every computed result of the paper.

Runs the linear-relaxation comparison (mass_bound.py) and the 14 finite constructions
(finite_constructions.py), evaluates the nine repeated-belief chains of Theorem 2, writes the values of
Table 1 and Figure 1, and saves the printed output as results/run_log.txt. Outputs go to the folders
results/ and figures/ next to the folder of this program.
"""
import csv
import pathlib
import sys
from fractions import Fraction as F

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from mass_bound import mass_bound, worst_loss, run_lp_checks  # noqa: E402
from finite_constructions import run_constructions  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
RESULTS, FIGURES = ROOT / "results", ROOT / "figures"


def repeated_loss(k, t, p, alpha):
    """Supremum of the conditional loss under repeated common belief (Theorem 2)."""
    return 0 * t if p >= t else worst_loss(k, t, 0 * t, alpha)


def repeated_chain_mass(k, t, p, s, n):
    """Target mass of the chain of Lemma 18 (proof of Theorem 2): a central bad edge of weight 1 and two
    paths of n good edges with weights r, r^2, ..., r^n, where r = s/(1-s)."""
    assert 0 <= p <= s < t and n > k >= 1
    weights = [(s / (1 - s)) ** j for j in range(n + 1)]
    # Every type gives probability at least p to E (so the whole space is a repeated witness)
    # and less than t to participation by the next type outwards (so every type is deleted).
    assert all(p <= v / (u + v) < t for u, v in zip(weights, weights[1:]))
    return 2 * sum(weights[k + 1:]) / (1 + 2 * sum(weights[1:]))


def run_repeated_chains():
    lines = []
    with open(RESULTS / "repeated_chains.csv", "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["k", "t", "p", "s", "n", "target_mass", "closed_form_M_R"])
        for t in [F(1, 5), F(1, 2), F(2, 3)]:
            for n in [10, 50, 200]:
                s, p = t - F(1, n * n), t / 2
                m = repeated_chain_mass(2, t, p, s, n)
                upper = mass_bound(2, t, F(0))
                assert m <= upper and repeated_loss(2, t, t, F(1, 2)) == 0
                out.writerow([2, t, p, s, n, f"{float(m):.15g}", f"{float(upper):.15g}"])
    lines.append("9 repeated-belief chains evaluated (results/repeated_chains.csv)")
    return lines


TABLE = [(2, F(1, 5), F(1, 2), F(1, 10)), (5, F(2, 5), F(3, 5), F(1, 2)),
         (10, F(2, 3), F(33, 40), F(99, 100)), (10, F(2, 3), F(5, 6), F(99, 100))]


def cell(x):
    return str(int(x)) if x in (0, 1) else f"{float(x):.5f}"


def run_table():
    rows = []
    with open(RESULTS / "table1.csv", "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["k", "t", "p", "alpha", "M", "ordinary_loss", "repeated_loss"])
        for k, t, p, al in TABLE:
            vals = (mass_bound(k, t, p), worst_loss(k, t, p, al), repeated_loss(k, t, p, al))
            out.writerow([k, t, p, al, *[f"{float(v):.15g}" for v in vals]])
            frac = lambda x: f"${x.numerator}/{x.denominator}$"
            rows.append(f"{k} & {frac(t)} & {frac(p)} & {float(al):.2f} & "
                        + " & ".join(cell(v) for v in vals) + r" \\")
    with open(RESULTS / "table1_rows.tex", "w", newline="\n") as f:
        f.write("% written by code/reproduce_all.py\n")
        f.write("\\begin{tabular}{rrrrrrr}\n\\toprule\n")
        f.write("$k$ & $t$ & $p$ & $\\alpha$ & $M$ & $L$ & $L_R$\\\\\n\\midrule\n")
        f.write("\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n")
    k, t, p, al = TABLE[0]
    naive = (1 - t) * mass_bound(k, t, p) / al
    return ["Table 1 written (results/table1.csv, results/table1_rows.tex)",
            f"first row: (1-t) M / alpha = {float(naive):.5f} (division by alpha alone, for comparison with L)"]


def run_figure():
    """Figure 1. Two shades of different lightness, different line styles and markers, so that the
    curves can be told apart in grey print."""
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                         "pdf.fonttype": 42})
    dark, light = "#14324a", "#d07a2a"
    fig, axes = plt.subplots(1, 2, figsize=(7, 2.8), layout="constrained")
    ax = axes[0]
    xs = list(range(1, 11))
    for t, col, style, mk in [(.4, dark, "-", "o"), (.5, light, "--", "s")]:
        ax.plot(xs, [worst_loss(k, t, .6, .5) for k in xs], style, marker=mk, ms=4, lw=1.6,
                color=col, label=f"t = {t}")
    ax.set(xlabel="Knowledge depth k", ylabel="Worst conditional loss", title="A   Varying depth",
           ylim=(-.03, .66), xticks=[1, 2, 4, 6, 8, 10])
    ax.legend(frameon=False, loc="center right")
    ax = axes[1]
    for th, func, col, name, style in [(.6, worst_loss, dark, "Ordinary", "-"),
                                        (.2, repeated_loss, light, "Repeated", "--")]:
        xs = np.linspace(0, th, 500, endpoint=False)
        ys = [func(2, .2, x, .1) for x in xs]
        ax.plot([*xs, th], [*ys, ys[-1]], style, color=col, label=name, lw=2)
        ax.plot([th, .7], [0, 0], style, color=col, lw=2)
        ax.scatter(th, ys[-1], edgecolor=col, facecolor="white", zorder=4, s=28, linewidths=1.4)
        ax.scatter(th, 0, color=col, zorder=4, s=28)
    ax.set(xlabel="Confidence p", title="B   Varying confidence", ylim=(-.015, .25), xticks=[0, .2, .4, .6])
    ax.legend(frameon=False, loc="center left", bbox_to_anchor=(.02, .39))
    for ax in axes:
        ax.grid(axis="y", alpha=.3)
    fig.savefig(FIGURES / "frontiers.pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)
    return ["Figure 1 written (figures/frontiers.pdf)"]


if __name__ == "__main__":
    RESULTS.mkdir(exist_ok=True)
    FIGURES.mkdir(exist_ok=True)
    log = []
    for step in (run_lp_checks, run_constructions, run_repeated_chains, run_table, run_figure):
        lines = step()
        print("\n".join(lines))
        log += lines
    log.append("All checks passed.")
    print(log[-1])
    with open(RESULTS / "run_log.txt", "w", newline="\n") as f:
        f.write("\n".join(log) + "\n")

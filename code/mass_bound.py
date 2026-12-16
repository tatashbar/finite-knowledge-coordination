#!/usr/bin/env python3
"""Mass bound of Theorem 1 and its linear relaxation (Section 11 of the paper).

`mass_bound(k, t, p)` is the closed form M(k, t, p) of Theorem 1, `worst_loss(k, t, p, alpha)` is the
conditional loss L of equation (3), and `lp_mass_bound(k, t, p)` solves the aggregated linear relaxation
described in Section 11. Run as a program, it compares the closed form with the linear relaxation on a
grid of 150 parameter points and writes results/lp_checks.csv. At 10 of the 150 points p is at least
p* = (1+t)/2; there M = 0 by the first case of Theorem 1 and no linear program is solved. The program
reports how many linear programs were solved.
"""
import csv
import pathlib
import numpy as np
from scipy.optimize import linprog

ROOT = pathlib.Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
TOLERANCE = 1e-8


def mass_bound(k, t, p):
    """Closed form M(k, t, p) of Theorem 1 (exact for Fractions, floating point for floats)."""
    if 2 * p >= 1 + t:
        return 0 * t
    if 2 * t >= 1:
        return 0 * t + 1
    a = (1 - t) / t
    h = max(0 * t + 1, (p - t) / t)
    return 2 * t / (a ** k + (h - 1) * h ** k)


def worst_loss(k, t, p, alpha):
    """Supremum L(k, t, p, alpha) of the conditional welfare loss, equation (3)."""
    if alpha == 1:
        return 0 * t
    m = mass_bound(k, t, p)
    if m == 1:
        return 1 - t
    return (1 - t) * min(1, (1 - alpha) * m / (alpha * (1 - m)))


def lp_mass_bound(k, t, p, verbose=False):
    """Optimum of the linear relaxation of Section 11 for t < 1/2 and p < (1+t)/2.

    Groups are pairs (j, c): level j in 0..k and mark c (1 = incident to the common-belief event).
    A variable is the unit-normalized weight of edges from group u to group v, good (g = 1) or bad
    (g = 0). Good edges join levels that differ by at most one and are directed by deletion order;
    bad edges join two groups of level zero. Constraints: outgoing good weight at most t times the
    mass of the group; at marked groups, good weight and weight to marked groups at least p times
    the mass. Objective: good weight from (k, 1) to (k, 1).
    """
    if not (2 * t < 1 and 2 * p < 1 + t):
        raise ValueError("the linear relaxation is used only for t < 1/2 and p < (1+t)/2")
    groups = [(j, c) for j in range(k + 1) for c in (0, 1)]
    links = [(u, v, g) for u in groups for v in groups for g in (0, 1)
             if (abs(u[0] - v[0]) <= 1 if g else u[0] == v[0] == 0)]
    rows = []
    for u in groups:
        incident = np.array([int(a == u) + int(b == u) for a, b, g in links])
        outgoing = np.array([int(g and a == u) for a, b, g in links])
        rows.append(outgoing - t * incident)
        if u[1]:
            good = np.array([g for a, b, g in links])
            both_marked = np.array([a[1] * b[1] for a, b, g in links])
            rows.append(p * incident - incident * good)
            rows.append(p * incident - incident * both_marked)
    target = np.array([int(g and a == b == (k, 1)) for a, b, g in links])
    res = linprog(-target, A_ub=rows, b_ub=np.zeros(len(rows)),
                  A_eq=[np.ones(len(links))], b_eq=[1], method="highs")
    if not res.success:
        raise RuntimeError(res.message)
    if verbose:
        for link, x in zip(links, res.x):
            if x > 1e-10:
                print(link, round(x, 7))
    return -res.fun


def grid():
    """The 150 grid points of Section 11: k = 1..5, six values of t, five values of p."""
    for k in range(1, 6):
        for t in [.12, .20, .29, .33, .40, .49]:
            for p in [0, t, .5, (1 + t) / 2 - .001, .999 * 2 * t]:
                yield k, t, p


def run_lp_checks():
    """Compare the closed form with the linear relaxation on the grid; write results/lp_checks.csv."""
    RESULTS.mkdir(exist_ok=True)
    solved = zero_by_theorem = 0
    largest = 0.0
    with open(RESULTS / "lp_checks.csv", "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["k", "t", "p", "closed_form_M", "lp_optimum", "method"])
        for k, t, p in grid():
            closed = mass_bound(k, t, p)
            if 2 * p >= 1 + t:
                zero_by_theorem += 1
                out.writerow([k, t, p, closed, "", "p >= p*: M = 0 by Theorem 1, no linear program"])
                continue
            value = lp_mass_bound(k, t, p)
            solved += 1
            largest = max(largest, abs(closed - value))
            assert abs(closed - value) < TOLERANCE, (k, t, p, closed, value)
            out.writerow([k, t, p, closed, value, "linear program"])
    lines = [
        f"grid points: {solved + zero_by_theorem}",
        f"linear programs solved: {solved}",
        f"points with p >= p* (M = 0 by Theorem 1, no linear program): {zero_by_theorem}",
        f"largest difference between linear program and closed form: {largest:.3g} (tolerance {TOLERANCE:g})",
    ]
    return lines


if __name__ == "__main__":
    print("\n".join(run_lp_checks()))

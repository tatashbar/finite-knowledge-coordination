#!/usr/bin/env python3
"""Finite information structures of Section 7 of the paper (Lemmas 13 and 14), built and checked in exact rational arithmetic.

`build(k, t, p, s, n)` assembles the construction of Lemma 13 (supply trees feeding a target path, for
s <= 1/2) or of Lemma 14 (the growing chain, for s > 1/2), in two mirrored copies. It checks that all
weights are positive, that the graph is bipartite (so that it is an information structure of two
players), that every marked type gives probability at least p to E and to the marked types, that the
designated target states lie in K^k E (computed by iterating the knowledge operator) and join two
marked types, and that iterated deletion removes every type. It returns the number of states and the
prior mass of the designated targets. Run as a program, it builds 14 graphs, compares their target mass
with the closed form M(k, t, p) and writes results/constructions.csv.
"""
import csv
import pathlib
import sys
from fractions import Fraction as F

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from mass_bound import mass_bound, worst_loss  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"


def build(k, t, p, s, n):
    """Build and check one construction; return (number of states, target mass as a Fraction)."""
    assert 0 < s < t and 2 * p <= 1 + s
    edges, marks, stubs, targets = [], [], [], []   # edge = (type, type, weight, good)

    def new_type(marked):
        marks.append(marked)
        return len(marks) - 1

    def link(i, j, w, good=True):
        if w:
            edges.append((i, j, F(w), good))

    a = (1 - s) / s
    b = max(0, (p - s) / s)      # marked supply share (equal to h when p > 2s)
    h = max(1, b)

    def supply(receiver, level, marked, w):
        """Attach a sender of weight w at level `level - 1` with its own supply tree."""
        if not w:
            return
        u = new_type(marked)
        link(u, receiver, w)
        if level == 1:                                   # sender at level zero
            if marked:
                supply(u, 1, False, b * w)               # b*w good units from unmarked level-zero senders
            stubs.append((u, (a - b * marked) * w))      # bad weight, shared with the mirror copy
        else:
            if marked:
                supply(u, level - 1, True, b * w)
            supply(u, level - 1, False, (a - b * marked) * w)

    v = new_type(True)
    if s <= F(1, 2):                                     # Lemma 13: target path at level k
        supply(v, k, True, F(1))
        for _ in range(n):
            supply(v, k, True, h - 1)
            supply(v, k, False, a - h)
            u = new_type(True)
            targets.append(len(edges))
            link(v, u, 1)
            v = u
    else:                                                # Lemma 14: growing chain
        w = (1 - s) / 2
        stubs.append((v, w))                             # root: bad edge to its mirror
        aux = new_type(False)
        link(aux, v, w)
        link(aux, new_type(False), w, False)             # auxiliary type: bad edge to a leaf
        for i in range(k + n):
            u = new_type(True)
            if i >= k:
                targets.append(len(edges))
            link(v, u, s / a ** i)
            v = u
    # Mirror copy with exchanged players; pair the bad stubs across copies.
    n_types, n_edges = len(marks), len(edges)
    marks *= 2
    targets += [i + n_edges for i in targets]
    edges += [(u + n_types, v + n_types, w, g) for u, v, w, g in edges]
    for u, w in stubs:
        link(u, u + n_types, w, False)
    cells = [[] for _ in marks]
    for i, (u, v, w, g) in enumerate(edges):
        assert w > 0
        cells[u].append((v, i, w, g))
        cells[v].append((u, i, w, g))
    # Bipartite: the types split into cells of player 1 and player 2.
    colour = {0: 0}
    todo = [0]
    while todo:
        u = todo.pop()
        for v, *_ in cells[u]:
            if v not in colour:
                colour[v] = 1 - colour[u]
                todo.append(v)
            assert colour[v] != colour[u]
    assert len(colour) == len(cells)
    # K^k E by iterating the knowledge operator.
    known = {i for i, e in enumerate(edges) if e[3]}
    for _ in range(k):
        sure = {u for u, c in enumerate(cells) if all(i in known for v, i, w, g in c)}
        known = {i for i, (u, v, w, g) in enumerate(edges) if u in sure and v in sure}
    assert set(targets) <= known
    # Witness shares at marked types.
    for u, c in enumerate(cells):
        mass = sum(w for v, i, w, g in c)
        if marks[u]:
            assert sum(w for v, i, w, g in c if g) >= p * mass
            assert sum(w for v, i, w, g in c if marks[v]) >= p * mass
    assert all(marks[edges[i][0]] and marks[edges[i][1]] for i in targets)
    # Iterated deletion removes every type.
    active = set(range(len(cells)))
    while active:
        gone = {u for u in active
                if sum(w for v, i, w, g in cells[u] if g and v in active) < t * sum(w for v, i, w, g in cells[u])}
        assert gone, "deletion stops before every type is removed"
        active -= gone
    total = sum(w for u, v, w, g in edges)
    return len(edges), sum(edges[i][2] for i in targets) / total


CASES = [  # (t, p, s, list of (k, n))
    (F(1, 5), F(1, 2), F(1999, 10000), [(2, 10), (2, 100), (3, 50)]),
    (F(2, 5), F(3, 5), F(3999, 10000), [(2, 10), (2, 100), (3, 50)]),
    (F(1, 2), F(7, 10), F(4999, 10000), [(2, 10), (2, 100), (3, 50)]),
    (F(2, 3), F(33, 40), F(13, 20), [(i, i) for i in (1, 5, 10, 20, 50)]),
]


def run_constructions():
    """Build the 14 graphs; write results/constructions.csv; return printable lines."""
    RESULTS.mkdir(exist_ok=True)
    lines = []
    with open(RESULTS / "constructions.csv", "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["t", "p", "s", "k", "n", "states", "target_mass", "closed_form_M"])
        for t, p, s, sizes in CASES:
            assert worst_loss(2, t, (1 + t) / 2, F(1, 2)) == worst_loss(2, t, p, 1) == 0
            for k, n in sizes:
                states, mass = build(k, t, p, s, n)
                bound = mass_bound(k, t, p)
                assert mass <= bound
                out.writerow([t, p, s, k, n, states, f"{float(mass):.15g}", f"{float(bound):.15g}"])
                lines.append(f"t={t} p={p} s={s} k={k} n={n} states={states} "
                             f"target mass={float(mass):.15g} M={float(bound):.15g}")
    lines.append(f"{len(lines)} graphs built and checked")
    return lines


if __name__ == "__main__":
    print("\n".join(run_constructions()))

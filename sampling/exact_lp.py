# Copyright 2026 Ran Baixin
# SPDX-License-Identifier: Apache-2.0
# Developed with OpenAI Codex (GPT-6).
"""Independent exact finite LP for small geographical groups.
This verifier uses neither the event-mass cuts nor the matching reduction.
"""

from fractions import Fraction as F
from itertools import accumulate, product
from math import lcm


def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def state_space(fields):
    groups = []
    means = [F(1)]
    base = 0
    coefs = [0]
    for g in fields:
        cells = [(value, n) for value, n in ((1, g.plus), (0, g.zero), (-1, g.minus)) if n]
        if g.q in (0, g.n) or len(cells) == 1:
            if g.q:
                base += g.plus - g.minus if g.q == g.n else g.q * cells[0][0]
            continue
        labels = [v for v, n in cells]
        caps = [n for v, n in cells]
        means.extend(F(g.q * k, g.n) for k in list(accumulate(caps))[:-1])
        coefs.extend(a - b for a, b in zip(labels[:-1], labels[1:], strict=True))
        base += g.q * labels[-1]
        states = []
        for pref in product(*(range(min(g.q, r) + 1) for r in caps[:-1])):
            last = g.q - sum(pref)
            if 0 <= last <= caps[-1]:
                coords = tuple(accumulate(pref))
                y = dot(labels, (*pref, last)) - g.q * labels[-1]
                states.append((y, coords))
        groups.append(states)
    coefs[0] = base
    return groups, means, coefs


def initial(groups, means):
    # A systematic cumulative-count rounding law, including zero
    # probabilities where simultaneous jumps occur. Its triangular
    # structure gives the exact inverse without a numerical factorization.
    n = len(means)
    unit = [1] + [0] * (n - 1)
    column = [v.numerator // v.denominator for v in means]
    start = tuple(column)
    jumps = sorted((column[j] + 1 - means[j], j) for j in range(1, n))
    cuts = [[0] * n]
    basis = [start]
    for _, j in jumps:
        row = [0] * n
        row[0] = column[j] + 1
        row[j] = -1
        cuts.append(row)
        column[j] += 1
        basis.append(tuple(column))
    cuts.append(unit)
    inv = [
        [x - y for x, y in zip(a, b, strict=True)] for a, b in zip(cuts[1:], cuts[:-1], strict=True)
    ]
    for j, vec in enumerate(basis):
        assert all(dot(row, vec) == (i == j) for i, row in enumerate(inv))
        validate(groups, vec)
    return basis, inv


def validate(groups, vec):
    assert vec[0] == 1
    off = 1
    for states in groups:
        d = len(states[0][1])
        assert any(coords == vec[off : off + d] for _, coords in states)
        off += d
    assert off == len(vec)


def price(groups, dual, base, D, pay):
    # Choose the least-price count vector for each attainable total.
    costs = {base: (dual[0], (1,))}
    k = 1
    for states in groups:
        d = len(states[0][1])
        w = dual[k : k + d]
        k += d
        own = {}
        for s, z in states:
            v = dot(w, z)
            if s not in own or v < own[s][0]:
                own[s] = (v, z)
        new = {}
        for s, (u, z) in own.items():
            for t, (v, col) in costs.items():
                if s + t not in new or u + v < new[s + t][0]:
                    new[s + t] = (u + v, col + z)
        costs = new
    return max((D * pay(s) - v, col) for s, (v, col) in costs.items())


def exact_maximum(fields, threshold=1, *, variance=False):
    def pay(s):
        return -s * s if variance else int(s >= threshold)

    groups, means, coefs = state_space(fields)
    columns, inv = initial(groups, means)
    start = tuple(columns)
    n = len(means)
    L = lcm(*(x.denominator for x in means))
    rhs = [int(x * L) for x in means]
    D = 1
    counter = 0
    while True:
        counter += 1
        obj = [pay(dot(coefs, b)) for b in columns]
        weights = [dot(r, rhs) for r in inv]
        assert min(weights) >= 0 and sum(weights) == L * D
        dual = [dot(row, obj) for row in zip(*inv, strict=True)]
        delta, col = price(groups, dual, coefs[0], D, pay)
        assert delta == D * pay(dot(coefs, col)) - dot(dual, col)
        if delta <= 0:
            # Direct verification of the sparse law and all marginal
            # equalities, plus exact agreement with the dual support.
            for v in columns:
                validate(groups, v)
            assert all(
                dot(r, weights) == D * x for r, x in zip(zip(*columns, strict=True), rhs, strict=True)
            )
            assert dot(weights, obj) == dot(dual, rhs)
            return F(dot(weights, obj), L * D), counter
        direction = [dot(r, col) for r in inv]
        candidates = [j for j, z in enumerate(direction) if z > 0]
        assert candidates
        j = min(candidates, key=lambda i: F(weights[i], direction[i]))
        tied = [i for i in candidates if weights[i] * direction[j] == weights[j] * direction[i]]
        if len(tied) > 1:

            def rule(i, inv=inv, direction=direction):
                return tuple(F(dot(inv[i], b), direction[i]) for b in start)

            j = min(tied, key=rule)
        newD = direction[j]
        assert newD > 0
        pivot = inv[j]
        for i in range(n):
            if i == j:
                continue
            z = [newD * x - direction[i] * y for x, y in zip(inv[i], pivot, strict=True)]
            assert all(a % D == 0 for a in z)
            inv[i] = [a // D for a in z]
        columns[j] = col
        D = newD

# Copyright 2026 Ran Baixin
# SPDX-License-Identifier: Apache-2.0
# Developed with OpenAI Codex (GPT-6).
"""Independent finite-vertex check of exact tail and stop-loss bounds."""

import sys
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from balancing import balanced, unequal
from risk import Envelope, Field
from sweep import Sweep


def solve(rows):
    M = [list(map(F, r)) for r in rows]
    N = len(M)
    for j in range(N):
        pick = next((i for i in range(j, N) if M[i][j]), None)
        if pick is None:
            return None
        M[j], M[pick] = M[pick], M[j]
        pivot = M[j][j]
        M[j] = [x / pivot for x in M[j]]
        for i in range(N):
            if i == j or not M[i][j]:
                continue
            f = M[i][j]
            M[i] = [x - y * f for x, y in zip(M[i], M[j], strict=True)]
    return tuple(row[-1] for row in M)


def vertices(spec, probs=None):
    if probs is None:
        probs = [[F(q, n)] * n for n, q in spec]
    tests = list(product(*(list(combinations(range(n), q)) for n, q in spec)))
    constraints = [([1] * len(tests), F(1))]
    for i, (n, q) in enumerate(spec):
        for j in range(n - 1):
            constraints.append(([int(j in s[i]) for s in tests], probs[i][j]))
    all_laws = set()
    for subset in combinations(range(len(tests)), len(constraints)):
        w = solve([[row[j] for j in subset] + [rhs] for row, rhs in constraints])
        if not w or min(w) < 0:
            continue
        vec = [F(0)] * len(tests)
        for j, z in zip(subset, w, strict=True):
            vec[j] = z
        all_laws.add(tuple(vec))
    assert all_laws
    for w in all_laws:
        assert sum(w) == 1
        for i, (n, q) in enumerate(spec):
            for j in range(n):
                assert sum(x for x, s in zip(w, tests, strict=True) if j in s[i]) == probs[i][j]
    return tests, all_laws


def options(n, q):
    return [Field(a, b, n - a - b, q) for a in range(n + 1) for b in range(n - a + 1)]


def check(spec):
    tests, laws = vertices(spec)
    cases = corrections = 0
    for fields in product(*(options(*s) for s in spec)):
        values = [[1] * f.plus + [-1] * f.minus + [0] * f.zero for f in fields]
        scores = [
            sum(sum(v[j] for j in row) for v, row in zip(values, choice, strict=True))
            for choice in tests
        ]
        env = Envelope(fields)
        sweep = Sweep(fields)
        central = balanced(fields)
        for t in range(min(scores) - 1, max(scores) + 2):
            expected = max(sum(w for w, v in zip(law, scores, strict=True) if v >= t) for law in laws)
            risk = max(
                sum(w * (v - t) for w, v in zip(law, scores, strict=True) if v > t) for law in laws
            )
            best = min(
                sum(w * (v - t) for w, v in zip(law, scores, strict=True) if v > t) for law in laws
            )
            assert sum(w * max(v - t, 0) for v, w in central.items()) == best
            bound = env.tail(t)
            assert sweep.tail(t)[0] == expected
            assert bound.exact == expected, (fields, t, bound, expected)
            assert env.stop_loss(t)[0] == risk, (fields, t)
            corrections += int(expected < bound.relaxed)
            cases += 1
    print(
        "sizes and quotas",
        spec,
        "feasible vertices",
        len(laws),
        "tested",
        cases,
        "strict parity corrections",
        corrections,
        flush=True,
    )
    return cases, corrections


def uneven():
    tested = 0
    examples = [
        [[F(1, 8), F(3, 8), F(5, 8), F(7, 8)], [F(1, 6), F(5, 6)]],
        [[F(1, 6), F(1, 3), F(1, 2)], [F(1), F(1, 4), F(3, 4)]],
    ]
    for probs in examples:
        tests, laws = vertices([(len(row), int(sum(row))) for row in probs], probs)
        for values in product(*(product((-1, 0, 1), repeat=len(row)) for row in probs)):
            sets = [
                [[p for p, s in zip(pi, x, strict=True) if s == t] for t in (1, -1, 0)]
                for pi, x in zip(probs, values, strict=True)
            ]
            central = unequal(sets)
            scores = [
                sum(sum(v[j] for j in row) for v, row in zip(values, test, strict=True))
                for test in tests
            ]
            for t in range(min(scores) - 1, max(scores) + 2):
                least = min(
                    sum(w * (v - t) for w, v in zip(law, scores, strict=True) if v > t) for law in laws
                )
                assert sum(w * max(0, v - t) for v, w in central.items()) == least
                tested += 1
    print("Additional convex minima with unequal inclusion probabilities", tested, flush=True)


def main():
    specs = [
        [(2, 1)],
        [(3, 1)],
        [(4, 2)],
        [(5, 2)],
        [(3, 1), (3, 2)],
        [(2, 1), (4, 2)],
        [(2, 1), (2, 1), (3, 2)],
    ]
    results = [check(s) for s in specs]
    uneven()
    print(
        "Tail and stop-loss checks passed",
        sum(x for x, _ in results),
        "parity essential",
        sum(y for _, y in results),
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    main()

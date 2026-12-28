# Copyright 2026 Ran Baixin
# SPDX-License-Identifier: Apache-2.0
# Developed with OpenAI Codex (GPT-6).
"""Exhaustive deterministic replication of the unequal-inclusion extension."""

import sys
from fractions import Fraction as F
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from balancing import unequal
from tiny import vertices
from unequal import Unequal


def verify(probs):
    spec = [(len(row), int(sum(row))) for row in probs]
    tests, laws = vertices(spec, probs)
    checked = inner = 0
    for values in product(*(product((-1, 0, 1), repeat=len(row)) for row in probs)):
        types = [
            [[p for p, s in zip(pi, x, strict=True) if s == t] for t in (1, -1, 0)]
            for pi, x in zip(probs, values, strict=True)
        ]
        env = Unequal(types)
        central = unequal(types)
        scores = [
            sum(sum(v[j] for j in sel) for v, sel in zip(values, test, strict=True)) for test in tests
        ]
        for t in range(min(scores) - 1, max(scores) + 2):
            largest = max(sum(w for w, v in zip(law, scores, strict=True) if v >= t) for law in laws)
            result = env.tail(t)
            assert result == largest, (types, t, largest, result)
            best = min(
                sum(w * (v - t) for w, v in zip(law, scores, strict=True) if v > t) for law in laws
            )
            assert sum(w * max(0, v - t) for v, w in central.items()) == best
            checked += 1
            inner += int(0 < result < 1)
    print(
        "Sizes and quotas",
        spec,
        "vertices",
        len(laws),
        "thresholds",
        checked,
        "interior tails",
        inner,
        flush=True,
    )
    return checked


if __name__ == "__main__":
    runs = [
        [[F(1, 8), F(3, 8), F(5, 8), F(7, 8)], [F(1, 6), F(5, 6)]],
        [[F(1, 6), F(1, 3), F(1, 2)], [F(1), F(1, 4), F(3, 4)]],
        [[F(0), F(1, 3), F(2, 3), F(1)], [F(2, 5), F(3, 5)]],
        [[F(1, 9), F(1, 3), F(5, 9), F(1, 3), F(2, 3)]],
    ]
    results = [verify(probs) for probs in runs]
    assert sum(results[:2]) == 8550
    print("All unequal-inclusion tails and least hinge expectations passed", sum(results))

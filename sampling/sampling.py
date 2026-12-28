# Copyright 2026 Ran Baixin
# SPDX-License-Identifier: Apache-2.0
# Developed with OpenAI Codex (GPT-6).
"""Simple random sampling within each parcel, independent across parcels."""

from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache
from math import comb


@dataclass(frozen=True)
class Sample:
    mean: F
    variance: F
    win: F
    tie: F
    loss: F
    upward: F
    downward: F


@lru_cache(maxsize=1024)
def support(field):
    q, n = field.q, field.n
    draws = []
    for cap in (field.plus, field.minus, field.zero):
        draws.append([comb(cap, j) for j in range(min(q, cap) + 1)])
    a, b, z = draws
    ways = [0] * (2 * q + 1)
    for u in range(len(a)):
        for v in range(max(0, q - u - field.zero), min(len(b), q - u + 1)):
            ways[q + u - v] += a[u] * b[v] * z[q - u - v]
    assert sum(ways) == comb(n, q)
    return tuple((j - q, w) for j, w in enumerate(ways) if w)


def panel(fields):
    mean = variance = F(0)
    product = {0: 1}
    denominator = 1
    for f in sorted(fields, key=lambda f: len(support(f))):
        n, q = f.n, f.q
        mu = F(f.plus - f.minus, n)
        mean += q * mu
        if n > 1:
            variance += F(q * (n - q), n - 1) * (F(f.plus + f.minus, n) - mu * mu)
        denominator *= comb(n, q)
        old = product
        product = {}
        for s, x in support(f):
            for t, y in old.items():
                product[s + t] = product.get(s + t, 0) + x * y
    assert sum(product.values()) == denominator
    assert F(sum(s * w for s, w in product.items()), denominator) == mean
    assert F(sum(s * s * w for s, w in product.items()), denominator) - mean * mean == variance
    win = F(sum(w for s, w in product.items() if s > 0), denominator)
    tie = F(product.get(0, 0), denominator)
    loss = 1 - win - tie
    upward = F(sum(s * w for s, w in product.items() if s > 0), denominator)
    downward = -F(sum(s * w for s, w in product.items() if s < 0), denominator)
    assert upward - downward == mean
    return Sample(mean, variance, win, tie, loss, upward, downward)


def examples():
    from risk import Envelope, Field

    rows = []
    for n in range(3, 15):
        for q in range(1, n):
            for d in range(1, n):
                values = []
                for b in range((n - d) // 2 + 1):
                    f = Field(b + d, b, n - 2 * b - d, q)
                    law = panel([f])
                    tail = Envelope([f.reversed()])
                    bound = tail.tail(1)
                    values.append((law.loss, law.downward, bound.exact, tail.stop_loss()[0]))
                if len(values) < 3:
                    continue
                assert all(
                    a[1] <= b[1] and a[3] <= b[3] for a, b in zip(values[:-1], values[1:], strict=True)
                )
                if max(x[0] for x in values) > max(values[0][0], values[-1][0]):
                    for b, (loss, risk, high, stop) in enumerate(values):
                        rows.append(
                            dict(
                                n=n,
                                q=q,
                                margin=d,
                                plus=b + d,
                                minus=b,
                                zero=n - 2 * b - d,
                                independent_loss=str(loss),
                                independent_size=str(risk),
                                maximal_loss=str(high),
                                maximal_size=str(stop),
                            )
                        )
                    return rows
    raise AssertionError("No small counterexample found")

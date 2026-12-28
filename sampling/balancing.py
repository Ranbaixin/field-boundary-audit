# Copyright 2026 Ran Baixin
# SPDX-License-Identifier: Apache-2.0
# Developed with OpenAI Codex (GPT-6).
"""Least convex-order law of an integer signed total under exact field quotas."""

from fractions import Fraction as F
from math import floor


def both(s, t):
    return t if s is None else s if t is None else min(s, t)


def penalty(options):
    result = [F(0), None]
    for group in options:
        updated = [None, None]
        for a, old in enumerate(result):
            if old is None:
                continue
            for b, cost in group:
                updated[a ^ b] = both(updated[a ^ b], old + cost)
        result = updated
    assert None not in result and sum(result) >= 1
    return result


def complete(mean, fees):
    j = floor(mean)
    eta = mean - j
    left = fees[1 ^ (j % 2)]
    right = fees[j % 2]
    assert left + right >= 1 and min(left, right) >= 0
    if left < 1 - eta:
        t = j
    elif right < eta:
        t = j + 1
    else:
        out = {j: 1 - eta, j + 1: eta}
        return {s: m for s, m in out.items() if m}
    r = 1 - fees[1 ^ (t % 2)]
    delta = mean - t
    assert 1 >= r > abs(delta)
    out = {t - 1: (r - delta) / 2, t: 1 - r, t + 1: (r + delta) / 2}
    assert (
        min(out.values()) >= 0
        and sum(out.values()) == 1
        and sum(s * m for s, m in out.items()) == mean
    )
    return {s: m for s, m in out.items() if m}


def balanced(fields):
    alternatives = []
    mu = F(0)
    for f in fields:
        mu += F(f.q * (f.plus - f.minus), f.n)
        choices = []
        for count, offset in [(f.zero, f.q), (f.plus + f.minus, 0)]:
            for m in {0, 1, count - 1, count}:
                if 0 <= m <= count:
                    d = F((count - m) * f.q + m * (f.n - f.q), f.n)
                    choices.append(((offset + m) % 2, d))
        alternatives.append(choices)
    return complete(mu, penalty(alternatives))


def unequal(groups):
    """For each field supply (positive probabilities, negative probabilities, neutral probabilities)."""
    alternatives = []
    mu = F(0)
    for p, n, z in groups:
        p, n, z = [list(map(F, c)) for c in (p, n, z)]
        probs = p + n + z
        assert probs and min(probs) >= 0 and max(probs) <= 1
        q = sum(probs)
        assert q.denominator == 1
        mu += sum(p) - sum(n)
        choices = []
        for subset, offset in [(z, int(q)), (p + n, 0)]:
            nearest = sum(v > F(1, 2) for v in subset)
            d = sum(min(v, 1 - v) for v in subset)
            bit = (offset + nearest) % 2
            choices.append((bit, d))
            if subset:
                choices.append((1 - bit, d + min(abs(1 - 2 * v) for v in subset)))
        alternatives.append(choices)
    return complete(mu, penalty(alternatives))


def statistics(law):
    mu = sum(s * p for s, p in law.items())
    var = sum(s * s * p for s, p in law.items()) - mu * mu
    return (
        mu,
        var,
        sum(max(0, s) * p for s, p in law.items()),
        sum(max(0, -s) * p for s, p in law.items()),
    )


def excess(law):
    return max(law) - min(law) > 1

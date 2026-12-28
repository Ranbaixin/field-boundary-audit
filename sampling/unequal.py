# Copyright 2026 Ran Baixin
# SPDX-License-Identifier: Apache-2.0
# Developed with OpenAI Codex (GPT-6).
"""Exact upper tails with arbitrary rational first-order inclusion and field quotas."""

from fractions import Fraction as F
from math import factorial, lcm


def clipped(lo, hi, total, c):
    """Return c times a vector with entries clipped from a common level."""
    mass = sum(lo)
    assert mass <= total <= sum(hi)
    if mass == total:
        return [c * x for x in lo]
    if total == sum(hi):
        return [c * x for x in hi]
    events = sorted([(x, 1) for x in lo] + [(x, -1) for x in hi])
    active = last = 0
    for z, change in events:
        if active and total <= mass + active * (z - last):
            level = c * last + (total - mass) * (c // active)
            out = [min(c * u, max(c * b, level)) for b, u in zip(lo, hi, strict=True)]
            assert sum(out) == total * c
            return out
        mass += active * (z - last)
        last = z
        active += change
    raise AssertionError("Water level not bracketed")


def side(values, scale, bit):
    fee = 0
    extra = 2 * scale
    for x in values:
        y = scale - x
        fee += min(x, y)
        extra = min(extra, abs(x - y))
        bit ^= x > y
    # Empty boundary permits only the unflipped bit. A cost of two
    # scaled units exceeds the test requirement and can stand in for infinity.
    return (fee + extra, fee) if bit else (fee, fee + extra)


class Unequal:
    """Each field contains three lists, in positive, negative, neutral order."""

    def __init__(self, groups):
        assert groups and all(len(g) == 3 for g in groups)
        widths = [sum(map(len, g)) for g in groups]
        assert min(widths) > 0
        values = [F(x) for g in groups for a in g for x in a]
        assert min(values) >= 0 and max(values) <= 1
        self.den = lcm(*(v.denominator for v in values))
        self.c = lcm(*range(1, max(widths) + 1))
        self.bound = self.den * factorial(1 + sum(widths))
        self.groups = []
        for g in groups:
            a = [[int(self.den * F(x)) for x in cat] for cat in g]
            k, r = divmod(sum(map(sum, a)), self.den)
            assert r == 0
            self.groups.append((k, (a[0], a[2], a[1])))

    def feasible(self, t, num, den):
        if num == 0:
            return True
        assert 0 < num <= den
        p = num * self.den
        scale = p * self.c
        full = den * self.den
        even = 0
        odd = 2 * scale
        score = 0
        for q, g in self.groups:
            lows = [[max(0, den * v + p - full) for v in cat] for cat in g]
            highs = [[min(p, den * v) for v in cat] for cat in g]
            free = q * p - sum(map(sum, lows))
            mass = []
            for a, b in zip(lows, highs, strict=True):
                total = min(sum(b), sum(a) + free)
                mass.append(clipped(a, b, total, self.c))
                free -= total - sum(a)
            assert free == 0
            pos, zero, neg = mass
            score += sum(pos) - sum(neg)
            a, b = side(pos + neg, scale, 0)
            x, y = side(zero, scale, q % 2)
            a, b = min(a, x), min(b, y)
            even, odd = min(even + a, odd + b), min(even + b, odd + a)
        fee = even if t % 2 else odd
        return score >= t * scale and score + fee >= (t + 1) * scale

    def tail(self, t):
        if self.feasible(t, 1, 1):
            return F(1)
        # Maximal event mass is a rational with bounded denominator
        # by Cramer's rule on a vertex of the full sampling-law LP.
        a, b = 0, 1
        for _ in range(2 * self.bound.bit_length() + 1):
            a, b = 2 * a, 2 * b
            a += int(self.feasible(t, a + 1, b))
        p = F(2 * a + 1, 2 * b).limit_denominator(self.bound)
        assert a <= p * b < a + 1 and self.feasible(t, p.numerator, p.denominator)
        return p

# Copyright 2026 Ran Baixin
# SPDX-License-Identifier: Apache-2.0
# Developed with OpenAI Codex (GPT-6).
"""Exact extremal tail and stop-loss bounds with one inclusion probability per field."""

from dataclasses import dataclass
from fractions import Fraction as F
from math import lcm


@dataclass(frozen=True)
class Field:
    plus: int
    minus: int
    zero: int
    q: int

    def __post_init__(self):
        if min(self.plus, self.minus, self.zero, self.q) < 0 or self.q > self.n or self.n == 0:
            raise ValueError("Invalid finite audit")

    @property
    def n(self):
        return self.plus + self.minus + self.zero

    def reversed(self):
        return Field(self.minus, self.plus, self.zero, self.q)


def add(x, y):
    return x[0] + y[0], x[1] + y[1]


def sub(x, y):
    return x[0] - y[0], x[1] - y[1]


def times(s, x):
    return s * x[0], s * x[1]


def evaluate(line, p):
    # Affine lines use a shared scale. Return a signed integer.
    return line[0] * p.numerator + line[1] * p.denominator


def categories(arm):
    g, b, n, q = arm.plus, arm.minus, arm.n, arm.q
    # These slopes and intercepts represent mass multiplied by n.
    high = [(n * g, 0), (0, q * g), (q * n, 0), ((q - n + g) * n, (n - g) * (n - q))]
    low = [(0, 0), (b * n, -b * (n - q)), ((q - n + b) * n, 0), (q * n, -(n - b) * q)]
    return high, low


def combine(a, b, choose):
    """Min-plus multiplication keeping parity of the boundary subset."""
    pair = [None, None]
    for i, x in enumerate(a):
        if x is None:
            continue
        for j, y in enumerate(b):
            if y is None:
                continue
            z = add(x, y)
            t = i ^ j
            if pair[t] is None or choose(z) < choose(pair[t]):
                pair[t] = z
    return pair


def penalties(count, weight, total, choose):
    # A category of 'count' exchangeable boundary edges has common
    # event mass (weight/total)/count per edge. For a fixed parity,
    # affine distance to a binary vector is minimized at an endpoint.
    if count == 0:
        assert weight == (0, 0) or choose(weight)[0] == 0
        return [(0, 0), None]
    step = total - 2 * weight[0] // count, -2 * weight[1] // count
    assert weight[0] % count == weight[1] % count == 0
    out = []
    for parity in [0, 1]:
        j = count - ((count - parity) % 2)
        out.append(min(add(weight, times(parity, step)), add(weight, times(j, step)), key=choose))
    return out


@dataclass(frozen=True)
class Bound:
    relaxed: F
    exact: F
    line: tuple[int, int]
    parity_cuts: int
    iterations: int


class Envelope:
    def __init__(self, fields):
        assert fields
        self.fields = tuple(fields)
        self.scale = lcm(*(u.n * max(1, c) for u in fields for c in (u.plus, u.minus, u.zero)))
        self.records = [(u, *categories(u), self.scale // u.n) for u in fields]

    def support(self, p, threshold=0, parity=False):
        # For each category choose a supporting line of its greedy mass.
        # The tie break picks the right derivative of the score.
        def choose(z):
            return evaluate(z, p), z[0]

        score = (-threshold * self.scale, 0)
        dp = [(0, 0), None]
        for arm, high, low, factor in self.records:
            good = times(factor, min(high, key=choose))
            bad = times(factor, max(low, key=choose))
            score = add(score, sub(good, bad))
            if parity:
                neutral = sub((arm.q * self.scale, 0), add(good, bad))

                def costs(n, mass):
                    return penalties(n, mass, self.scale, choose)

                inside = costs(arm.zero, neutral)
                if arm.q % 2:
                    inside.reverse()
                outside = combine(costs(arm.plus, good), costs(arm.minus, bad), choose)
                fav = []
                for a, b in zip(inside, outside, strict=True):
                    c = [x for x in (a, b) if x is not None]
                    fav.append(min(c, key=choose) if c else None)
                dp = combine(dp, fav, choose)
        if not parity:
            return score, None
        odd = dp[1 ^ (threshold % 2)]
        if odd is None:
            return score, None
        assert evaluate(odd, p) >= 0
        return score, add(score, sub(odd, (self.scale, 0)))

    def tail(self, threshold):
        """Sharp upper probability of score >= threshold. Use reflected scores for lower bounds."""
        p = F(1)
        relaxed = None
        passes = 0
        last = (0, 0)
        n = 0
        while p > 0:
            n += 1
            raw, cut = self.support(p, threshold, False)
            if evaluate(raw, p) < 0:
                line = raw
            else:
                if relaxed is None:
                    relaxed = p
                if evaluate(raw, p) >= self.scale * p.numerator:
                    break
                base, cut = self.support(p, threshold, True)
                assert base == raw
                if cut is None or evaluate(cut, p) >= 0:
                    break
                line = cut
                passes += 1
            slope, intercept = line
            assert slope < 0 and intercept >= 0
            next_p = F(intercept, -slope)
            assert 0 <= next_p < p
            last = line
            p = next_p
        if relaxed is None:
            relaxed = F(0)
        assert p <= relaxed <= 1
        assert p == 1 or evaluate(last, p) == 0
        return Bound(relaxed, p, last, passes, n)

    def stop_loss(self, threshold=0):
        """Max E[(S-threshold)_+] over the same conditional sampling class."""

        def line(p):
            return self.support(p, threshold, False)[0]

        left, right = line(F(0)), line(F(1))
        if left[0] <= 0:
            return F(0), F(0)
        if right[0] >= 0:
            return F(sum(right), self.scale), F(1)
        while True:
            a, b = sub(left, right)
            p = F(-b, a)
            assert 0 <= p <= 1
            tangent = line(p)
            if evaluate(tangent, p) == evaluate(left, p) or tangent[0] == 0:
                return F(evaluate(tangent, p), self.scale * p.denominator), p
            assert evaluate(tangent, p) < evaluate(left, p)
            if tangent[0] > 0:
                left = tangent
            else:
                right = tangent

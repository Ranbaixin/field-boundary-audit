# Copyright 2026 Ran Baixin
# SPDX-License-Identifier: Apache-2.0
# Developed with OpenAI Codex (GPT-6).
"""A second exact threshold algorithm using a sorted knot search."""

from fractions import Fraction as F
from functools import lru_cache
from math import lcm


def hull(lines):
    """Lower envelope, slopes decreasing from left to right."""
    best = {}
    for a, b in lines:
        if a not in best or b < best[a]:
            best[a] = b
    stack = []
    starts = []
    for a, b in sorted(best.items(), reverse=True):
        while stack:
            u, v = stack[-1]
            cut = F(b - v, u - a)
            if len(stack) == 1 or cut > starts[-1]:
                break
            stack.pop()
            starts.pop()
        if stack:
            starts.append(cut)
        stack.append((a, b))
    assert len(stack) == len(starts) + 1
    return tuple(stack), tuple(k for k in starts if 0 < k < 1)


def choices(n):
    return {x for x in (0, 1, n - 1, n) if 0 <= x <= n}


@lru_cache(maxsize=4096)
def field_lines(n, g, b, z, q):
    # Upper mass of successes and negated lower mass of failures each
    # contribute a minimum of four affine functions, here scaled by n.
    P = [(n * g, 0), (0, g * q), (n * q, 0), (n * (q - n + g), (n - g) * (n - q))]
    N = [(0, 0), (-n * b, b * (n - q)), (n * (n - q - b), 0), (-n * q, (n - b) * q)]
    d = lcm(max(1, g), max(1, b), max(1, z))

    def put(acc, cp, cn, c):
        assert cp >= 0 and cn >= 0
        for a1, b1 in P:
            for a2, b2 in N:
                acc.add((cp * a1 + cn * a2 + c * n, cp * b1 + cn * b2))

    def mult(count, chosen):
        return 0 if not count else (count - 2 * chosen) * (d // count)

    odds = [set(), set()]
    raw = set()
    put(raw, d, d, 0)
    for f in choices(z):
        u = mult(z, f)
        put(odds[(f + q) % 2], d - u, d + u, u * q + d * f)
    for a in choices(g):
        for c in choices(b):
            u, v = mult(g, a), mult(b, c)
            put(odds[(a + c) % 2], d + u, d - v, d * (a + c))
    assert odds[0] and odds[1]
    boxes = [hull(s) for s in (raw, *odds)]
    join = hull(odds[0] | odds[1])[1]
    knots = set(join)
    for _, t in boxes:
        knots.update(t)
    return n * d, tuple(x for x, _ in boxes), tuple(knots)


class Sweep:
    def __init__(self, fields):
        groups = [field_lines(t.n, t.plus, t.minus, t.zero, t.q) for t in fields]
        self.scale = lcm(*(s for s, _, _ in groups))
        self.pieces = []
        knots = {F(0), F(1)}
        for s, lines, cuts in groups:
            r = self.scale // s
            self.pieces.append(tuple(tuple((a * r, b * r) for a, b in region) for region in lines))
            knots.update(cuts)
        self.breakpoints = tuple(sorted(knots))

    def constraints(self, p, t):
        def price(pair):
            return pair[0] * p.numerator + pair[1] * p.denominator

        raw_a, raw_b = -t * self.scale, 0
        base_a, base_b = -(t + 1) * self.scale, 0
        parity = t % 2
        extra = []
        for first, left, right in self.pieces:
            a, b = min(first, key=price)
            raw_a += a
            raw_b += b
            u = min(left, key=price)
            v = min(right, key=price)
            if price(u) > price(v):
                u, v = v, u
                parity = 1 - parity
            base_a += u[0]
            base_b += u[1]
            extra.append((v[0] - u[0], v[1] - u[1]))
        results = [(raw_a, raw_b)]
        if parity == 1:
            results.append((base_a, base_b))
        else:
            results.extend((base_a + a, base_b + b) for a, b in extra)
        return results

    def tail(self, t):
        checks = 0

        def valid(p):
            nonlocal checks
            checks += 1
            return all(a * p.numerator + b * p.denominator >= 0 for a, b in self.constraints(p, t))

        if valid(F(1)):
            return F(1), checks
        L, R = 0, len(self.breakpoints) - 1
        while R > L + 1:
            j = (L + R) // 2
            if valid(self.breakpoints[j]):
                L = j
            else:
                R = j
        left, right = self.breakpoints[L], self.breakpoints[R]
        assert valid(left) and not valid(right)
        lines = self.constraints((left + right) / 2, t)
        result = min(F(b, -a) for a, b in lines if a * right.numerator + b * right.denominator < 0)
        assert left <= result < right and valid(result)
        return result, checks

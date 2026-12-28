# Copyright 2026 Ran Baixin
# SPDX-License-Identifier: Apache-2.0
# Developed with OpenAI Codex (GPT-6).
"""Read grouped paired counts and construct exact finite-population scoring weights."""

import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal, localcontext
from fractions import Fraction as F
from itertools import permutations

from risk import Field

NAMES = ("tile", "patch", "class", "field")
SENSORS = ("optical", "radar")
SCOPES = ("narrow", "broad")
STRATA = ("fixed", "patch_class", "class", "pooled")


def show(x):
    z = F(x)
    if z == 0:
        return "0"
    with localcontext() as ctx:
        ctx.prec = 11
        return str(Decimal(z.numerator) / Decimal(z.denominator))


def sign(x):
    return int(x > 0) - int(x < 0)


@dataclass(frozen=True)
class Parcel:
    path: tuple
    n: int
    ww: int
    wc: int
    cw: int
    cc: int

    @property
    def rate(self):
        return F(self.cw - self.wc, self.n)

    def field(self, q, overlap="actual"):
        a = self.ww + self.wc
        b = self.ww + self.cw
        both = {"actual": self.ww, "least": max(0, a + b - self.n), "most": min(a, b)}[overlap]
        plus, minus = b - both, a - both
        assert F(plus - minus, self.n) == self.rate
        return Field(plus, minus, self.n - plus - minus, q)


def source(path, split, sensors=SENSORS):
    values = defaultdict(list)
    with path.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            assert row["split"] == split
            if row["sensor"] not in sensors:
                continue
            idx = tuple(int(row[x]) for x in ("tile", "patch", "label", "parcel"))
            n = int(row["n"])
            counts = [int(row[x]) for x in ("ww", "wc", "cw", "cc")]
            assert n >= 8 and min(counts) >= 0 and sum(counts) == n
            values[row["sensor"], row["scope"]].append(Parcel(idx, n, *counts))
    assert set(values) == {(s, w) for s in sensors for w in SCOPES}
    first = None
    for rows in values.values():
        rows.sort(key=lambda x: x.path[-1])
        assert len(rows) == len({r.path[-1] for r in rows}) == 80
        for j, t in enumerate((40, 8, 4, 1), 1):
            assert set(Counter(r.path[:j] for r in rows).values()) == {t}
        assert {r.path[2] for r in rows} == {1, 2}
        panel = [(r.path, r.n) for r in rows]
        if first is None:
            first = panel
        assert first == panel
    return values


def hierarchy(rows):
    sizes = Counter()
    for row in rows:
        for j in range(5):
            sizes[row.path[:j]] += row.n
    costs = {}
    for bits in range(16):
        weights = []
        for r in rows:
            w = F(1)
            for j, branches in enumerate((2, 5, 2, 4)):
                w *= (
                    F(sizes[r.path[: j + 1]], sizes[r.path[:j]]) if bits & (1 << j) else F(1, branches)
                )
            weights.append(w)
        assert sum(weights) == 1
        costs[bits] = sum(w * r.rate for w, r in zip(weights, rows, strict=True))
    assert costs[0] == sum(r.rate for r in rows) / len(rows)
    assert costs[15] == F(sum(r.cw - r.wc for r in rows), sum(r.n for r in rows))
    out = {j: [] for j in range(4)}
    for order in permutations(range(4)):
        bits = 0
        for j in order:
            next_mask = bits | (1 << j)
            out[j].append(costs[next_mask] - costs[bits])
            bits = next_mask
    components = [
        dict(
            level=NAMES[j],
            average_pp=show(100 * sum(out[j]) / 24),
            min_pp=show(100 * min(out[j])),
            max_pp=show(100 * max(out[j])),
        )
        for j in range(4)
    ]
    assert sum(sum(v) for v in out.values()) == 24 * (costs[15] - costs[0])
    return costs, components


def strata(rows, scheme):
    groups = defaultdict(list)
    for i, r in enumerate(rows):
        key = {"patch_class": r.path[:3], "class": r.path[2], "pooled": 0}[scheme]
        groups[key].append(i)
    return list(groups.values())


def allocate(rows, budget, scheme):
    assert min(r.n for r in rows) >= budget >= 1
    if scheme == "fixed":
        return [budget] * len(rows)
    q = [1] * len(rows)
    for group in strata(rows, scheme):
        extra = (budget - 1) * len(group)
        cap = sum(rows[i].n - 1 for i in group)
        if not cap:
            assert extra == 0
            continue
        remainders = []
        for i in group:
            slots, rem = divmod((rows[i].n - 1) * extra, cap)
            q[i] += slots
            remainders.append((-rem, i))
        left = budget * len(group) - sum(q[i] for i in group)
        assert 0 <= left < len(group)
        for _, i in sorted(remainders)[:left]:
            q[i] += 1
        assert sum(q[i] for i in group) == budget * len(group)
    assert sum(q) == budget * len(rows) and all(1 <= x <= r.n for x, r in zip(q, rows, strict=True))
    return q


def moves(rows, budget, scheme):
    """Extremal change in a linear mean at each integer transfer budget."""
    score = budget * sum(r.rate for r in rows)
    s = sign(score)
    if not s:
        return dict(moves="tie", best_opposite_pp="", prior_pp="", cross_pp="")
    changes = []
    for group in strata(rows, scheme):
        low = sorted((s * rows[i].rate, i) for i in group)
        high = list(reversed(low))
        src = dst = 0
        spare = [budget - 1] * len(rows)
        free = [r.n - budget for r in rows]
        while src < len(group) and dst < len(group):
            a, i = high[src]
            b, j = low[dst]
            if a <= b:
                break
            w = min(spare[i], free[j])
            if w:
                changes.append((a - b, w, i, j))
            spare[i] -= w
            free[j] -= w
            if not spare[i]:
                src += 1
            if not free[j]:
                dst += 1
    changes.sort(reverse=True)
    assert {x[2] for x in changes}.isdisjoint({x[3] for x in changes})
    remaining = s * score
    total = budget * len(rows)
    used = 0
    cut = "none"
    before = after = ""
    for gain, n, i, j in changes:
        if cut == "none" and remaining < n * gain:
            k = remaining // gain + 1
            cut = used + k
            before = show(s * 100 * (remaining - (k - 1) * gain) / total)
            after = show(s * 100 * (remaining - k * gain) / total)
        remaining -= n * gain
        used += n
    direct = F(0)
    for group in strata(rows, scheme):
        rest = (budget - 1) * len(group)
        for i in sorted(group, key=lambda i: s * rows[i].rate):
            take = min(rest, rows[i].n - 1)
            direct += (1 + take) * s * rows[i].rate
            rest -= take
        assert rest == 0
    assert direct == remaining
    return dict(
        moves=cut, best_opposite_pp=show(-100 * remaining / total), prior_pp=before, cross_pp=after
    )

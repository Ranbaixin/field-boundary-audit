# Copyright 2026 Ran Baixin. SPDX-License-Identifier: Apache-2.0
# Developed with OpenAI Codex (GPT-6).
"""Offline report audit. Inputs are field and sampling aggregate tables only.

The calculations start with anonymous counts, without using any source program.
They check the consequences of the released aggregates. They cannot confirm
imagery, field identity, pixel distances or the matching theorem from scratch.
"""

import csv
from collections import Counter, defaultdict
from datetime import datetime
from hashlib import sha256
from fractions import Fraction as F
from functools import cache
from itertools import permutations, product
from math import ceil, comb, floor, fsum, gcd, isclose, lcm
from pathlib import Path
from statistics import fmean, median

if not __debug__:
    raise RuntimeError("Run without -O so assertions remain active")
ROOT = Path(__file__).resolve().parents[1]
PANELS = {"main": ("t31tfj", "t32ulu"), "hold": ("t30uxv", "t31tfm")}
SENSORS = ("optical", "radar")
BANKS = ("A", "B", "C", "AB", "BC")
LEVELS = ("tile", "patch", "class", "field")
MASS = 1 << 23


def close(actual, expected):
    assert isclose(float(actual), float(expected), rel_tol=1e-10, abs_tol=2e-9), (actual, expected)


def table(rel, length):
    with (ROOT / (rel + ".csv")).open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == length and all(None not in r and None not in r.values() for r in rows), rel
    return rows


def fields(panel, name, length):
    return table("fields/results/" + panel + "/" + name, length)


def sampling(panel, name, length):
    rows = table("sampling/results/" + panel + "-" + name, length)
    assert all(r["split"] == panel for r in rows)
    return rows


def key(rows, *cols):
    indexed = {tuple(r[k] for k in cols): r for r in rows}
    assert len(indexed) == len(rows)
    return indexed


def blocks(label):
    # Anonymous row order within each panel is tile / patch / class / field.
    out = defaultdict(list)
    for i in range(80):
        group = {"field": i, "patch_class": i // 4, "class": i // 4 % 2,
                 "patch": i // 8, "tile": i // 40, "pooled": 0, "all": 0}
        out[group[label]].append(i)
    return list(out.values())


def geography():
    counts = key(table("fields/results/identity", 5), "tile")
    total = counts["all",]
    for col in set(total) - {"tile"}:
        assert int(total[col]) == sum(int(counts[t,][col]) for pair in PANELS.values() for t in pair)
    check = [int(total[k]) for k in ("metadata", "instance", "ids", "crop_ids",
                                      "crop_pixels", "repeated_with_0_crop", "repeated_with_1_crop")]
    assert check == [152397, 149534, 148510, 85951, 20114998, 328, 696]
    support = fields("main", "support", 4)
    assert support == fields("hold", "support", 4)
    assert sum(int(r["patches"]) for r in support) == 2433
    for r in support:
        record = counts[r["tile"],]
        assert r["fragments"] == record["instance"] and r["unique_ids"] == record["ids"]
        assert int(r["fragments"]) == int(r["unique_ids"]) + int(r["repeated_ids"])
        assert int(r["fragments"]) == sum(int(record[k + "_fragments"])
                                          for k in ("crop", "background", "void"))
        assert r["cross_tile_ids"] == r["mixed"] == record["repeated_with_2_crop"] == "0"
        sizes = list(map(int, r["per_fold"].split()))
        assert len(sizes) == 5 and min(sizes) >= 1 and sum(sizes) == int(r["eligible"])
    geo = fields("main", "geometry", 10)
    assert geo == fields("hold", "geometry", 10)
    assert sum(int(r["pairs"]) for r in geo) == comb(20, 2)
    assert min(float(r["gap_lower_bound_m"]) for r in geo) > 41500
    gaps = key(geo, "tile1", "tile2")
    for side, pair in PANELS.items():
        assert float(gaps[pair]["gap_lower_bound_m"]) > (429700 if side == "main" else 414800)
        dates = key(fields(side, "calendar", 4), "tile", "sensor")
        for sensor, n in zip(SENSORS, (3, 4)):
            a, b = [[datetime.strptime(k, "%Y%m%d").date() for k in dates[t, sensor]["dates"].split()]
                    for t in pair]
            assert len(a) == len(b) == n and sorted(a) == a and sorted(b) == b
            assert max(a[0], b[0]) < min(a[-1], b[-1])
            offset = max(abs((u - v).days) for u, v in zip(a, b))
            assert offset == (0 if side == "main" else (4 if n == 3 else 3))


def populations(side):
    rows = fields(side, "joint", 960)
    meta = [0] * 80
    paired = {}
    for r in rows:
        i = int(r["parcel"])
        n = int(r["n"])
        assert r["split"] == side and 0 <= i < 80 and n >= 8 and meta[i] in (0, n)
        meta[i] = n
        assert int(r["patch"]) == i // 8 and int(r["tile"]) == i // 40
        assert int(r["label"]) == 1 + i // 4 % 2
        w, b, g, c = [int(r[k]) for k in ("ww", "wc", "cw", "cc")]
        assert min(w, b, g, c) >= 0 and w + b + g + c == n
        paired[r["sensor"], r["scope"], i] = (n, g, b, w)
    assert len(paired) == 960 and all(n >= 8 for n in meta)
    assert (sum(meta), min(meta), max(meta)) == ((12594, 24, 819) if side == "main" else (18447, 29, 1125))
    sizes = tuple(meta)
    for r in fields(side, "sizes", 13):
        vals = sorted(sizes[i] for i in targets(r["targets"]))
        assert [int(r[k]) for k in ("fields", "pixels", "min_field", "max_field")] == [
            len(vals), sum(vals), min(vals), max(vals)]
        close(r["largest_share"], 100 * max(vals) / sum(vals))
        close(r["top_five_share"], 100 * sum(vals[-5:]) / sum(vals))
        close(r["inverse_concentration"], round(sum(vals)**2 / sum(v*v for v in vals), 8))
    return sizes, paired


def targets(label):
    if label == "all":
        return range(80)
    if label in ("meadow", "wheat"):
        return blocks("class")[int(label == "wheat")]
    if label.startswith("tile"):
        return blocks("tile")[int(label[-1])]
    if label.startswith("field"):
        return [i for i in range(80) if i != int(label[5:])]
    assert label.startswith(("patch", "drop"))
    return [i for i in range(80) if (i // 8 == int(label[-1])) == label.startswith("patch")]


@cache
def weights(sizes, label, unit):
    active = targets(label)
    if unit == "parcel":
        return tuple((i, 1 / len(active)) for i in active)
    buckets = {"pixel": 0, "class_pixel": 1, "patch_pixel": 2, "cell_pixel": 3}
    groups = {i: [0, i // 4 % 2, i // 8, i // 4][buckets[unit]] for i in active}
    totals = Counter()
    for i in active:
        totals[groups[i]] += sizes[i]
    return tuple((i, sizes[i] / (len(totals) * totals[groups[i]])) for i in active)


@cache
def patches(home, bank):
    if bank.startswith("P"):
        return [int(bank[1:])]
    return [p for p in range(10) if ("A" if p == home else
                                    "B" if p // 5 == home // 5 else "C") in bank]


@cache
def combinations_in_bank(home, bank, k):
    places = patches(home, bank)
    count = len(places) * 4
    return comb(count, k) * comb(count - int(home in places), k)


def library_totals(side, sizes):
    for r in fields(side, "coverage", 10):
        bank, k = r["bank"], int(r["k"])
        whole = combinations_in_bank(0, bank, k)
        same = sum(combinations_in_bank(0, "P" + str(p), k) for p in patches(0, bank))
        assert whole == int(r["field_sets"]) and same == int(r["one_patch_sets"])
        close(r["same_patch_pct"], 100 * same / whole)
    # Treat the integer-valued all-pixel counts separately so their outward
    # enclosures can also be checked with exact fractions.
    records = {}
    for name, n in (("counts", 28800), ("uniform_counts", 1600)):
        for r in fields(side, name, n):
            policy = r.get("policy", "uniform")
            mass = {"uniform": MASS, "center": 1, "eight": 8}[policy]
            i, k, bank = int(r["parcel"]), int(r["k"]), r["bank"]
            libs = combinations_in_bank(i // 8, bank, k) * mass**(2 * k)
            assert libs == int(r["libraries"])
            scale = 2 * sizes[i] * libs
            losses, ties = int(r["twice_loss"]), int(r["tied"])
            assert ties >= 0 and ties <= losses <= scale - ties and (losses - ties) % 2 == 0
            records[r["mode"], policy, k, i, bank] = (losses, ties, scale)
    assert len(records) == 30400
    return records


def summaries(side, sizes, total):
    tv = [F((MASS % n) * (n - MASS % n), n * MASS) for n in sizes]

    @cache
    def radius(i, bank, k):
        ids = [j for p in patches(i // 8, bank) for j in range(8*p, 8*p+8) if j != i]
        freq = Counter(j // 4 % 2 for j in ids)
        return 100 * k * sum(tv[j] / freq[j // 4 % 2] for j in ids)

    @cache
    def stats(mode, policy, k, design, i):
        risk, tied, rad = {}, 0, {}
        for bank in BANKS:
            available = [bank] if design == "pool" else ["P" + str(p) for p in patches(i // 8, bank)]
            row = [total[mode, policy, k, i, b] for b in available]
            if policy == "uniform":
                err, _, scale = row[0]
                risk[bank] = F(100 * err, scale)
                rad[bank] = radius(i, bank, k)
            else:
                risk[bank] = 100 * fmean(err / den for err, _, den in row)
                rad[bank] = 0
            if bank != "B":
                tied += 100 * fmean(tie / den for _, tie, den in row)
        for d, op in ((risk, -1), (rad, 1)):
            d["broad"] = d["C"] + op * d["AB"]
            d["narrow"] = d["BC"] + op * d["A"]
            d["change"] = d["narrow"] + op * d["broad"]
        risk["local_part"] = risk["AB"] - risk["A"]
        risk["outside_part"] = risk["BC"] - risk["C"]
        risk["across_tiles"] = risk["C"] - risk["B"]
        risk["tie_bound_change"] = tied
        return risk, rad

    for name, length in (("summary", 432), ("targets", 240), ("uniform_summary", 276)):
        for r in fields(side, name, length):
            mode, policy, k = r["mode"], r.get("policy", "uniform"), int(r["k"])
            active = weights(sizes, r["targets"], r["weight"])
            items = [(w, *stats(mode, policy, k, r.get("design", "pool"), i)) for i, w in active]
            for metric in items[0][1]:
                if metric in r:
                    close(r[metric], fsum(w * u[metric] for w, u, _ in items))
                if metric + "_lo" in r:
                    err = fsum(w * v[metric] for w, _, v in items)
                    close(r[metric + "_lo"], float(r[metric]) - err)
                    close(r[metric + "_hi"], float(r[metric]) + err)
            if name == "uniform_summary" and r["targets"] == "all":
                # Rebuild exact target weights. Validate the published last digit
                # before any further rounding to the three places in the report.
                group = [i // 4 % 2 if r["weight"] == "class_pixel" else 0 for i in range(80)]
                denom = [n if r["weight"] != "parcel" else 1 for n in sizes]
                mass = Counter()
                for i, count in enumerate(denom):
                    mass[group[i]] += count
                for signed, end, rounding in ((-1, "_lo", floor), (1, "_hi", ceil)):
                    x = sum((u["change"] + signed * v["change"]) * denom[i] /
                            (mass[group[i]] * len(mass)) for i, (_, u, v) in enumerate(items))
                    assert F(r["change"+end]) == F(rounding(x * 10**10), 10**10)


    @cache
    def vector(mode, policy, k):
        return [(float(a["change"]), float(b["change"]))
                for i in range(80) for a, b in [stats(mode, policy, k, "pool", i)]]

    for r in fields(side, "weights", 12):
        v = vector(r["mode"], r["policy"], int(r["k"]))
        for unit in ("parcel", "pixel", "patch_pixel", "class_pixel", "cell_pixel"):
            w = weights(sizes, "all", unit)
            x, b = [fsum(a * v[i][j] for i, a in w) for j in (0, 1)]
            close(r[unit], x)
            close(r[unit + "_lo"], x - b)
            close(r[unit + "_hi"], x + b)
        for key1, src, dest in (("within_cell", "parcel", "cell_pixel"),
                                ("patch_in_class", "cell_pixel", "class_pixel"),
                                ("class_mass", "class_pixel", "pixel"),
                                ("class_in_patch", "cell_pixel", "patch_pixel"),
                                ("patch_mass", "patch_pixel", "pixel")):
            close(r[key1], float(r[dest]) - float(r[src]))
        a, b = float(r["parcel"]), float(r["pixel"])
        if r["mix_pct"]:
            assert a * b < 0
            close(r["mix_pct"], 100 * a / (a - b))

    for r in fields(side, "omit", 36):
        v = vector(r["mode"], r["policy"], int(r["k"]))
        kept = []
        kind, n = ("field", 80) if r["omit"] == "field" else ("drop", 10)
        assert int(r["scored_variants"]) == n
        for h in range(n):
            w = weights(sizes, kind + str(h), r["weight"])
            x, b = [fsum(a * v[i][j] for i, a in w) for j in (0, 1)]
            kept.append((x - b, x + b))
        close(r["change_lower"], min(a for a, _ in kept))
        close(r["change_upper"], max(b for _, b in kept))
        assert [int(r[k]) for k in ("positive", "negative", "unresolved")] == [
            sum(a > 0 for a, b in kept), sum(b < 0 for a, b in kept), sum(a <= 0 <= b for a, b in kept)]

    # All 65 sets of candidate pixels, including the initial choice.
    grid = {}
    for r in fields(side, "panel_counts", 10400):
        p, i, k = [int(r[j]) for j in ("panel", "parcel", "k")]
        risk = []
        for bank in BANKS:
            a, _, den = total["radar", "eight", k, i, bank]
            count = int(r[bank])
            assert 0 <= count <= den and (p != 0 or count == a)
            risk.append(100 * count / den)
        A, _, C, AB, BC = risk
        grid[p, k, i] = (C - AB, BC - A)
    assert len(grid) == 10400
    extra = defaultdict(list)
    for r in fields(side, "panel_values", 390):
        p, k, unit = int(r["panel"]), int(r["k"]), r["weight"]
        broad, narrow = [fsum(w * grid[p, k, i][j] for i, w in weights(sizes, "all", unit))
                         for j in (0, 1)]
        close(r["broad"], broad)
        close(r["narrow"], narrow)
        close(r["change"], narrow - broad)
        if p:
            extra[k, unit].append(narrow - broad)
    for r in fields(side, "panel_summary", 6):
        k, unit = int(r["k"]), r["weight"]
        vals = extra[k, unit]
        assert len(vals) == 64 and sum(x < 0 for x in vals) == int(r["negative"])
        assert sum(x > 0 for x in vals) == int(r["positive"])
        for name, fn in (("mean", fmean), ("minimum", min), ("maximum", max), ("median", median)):
            close(r[name], fn(vals))
        w = weights(sizes, "all", unit)
        v = vector("radar", "uniform", k)
        for link, sign in (("uniform_lo", -1), ("uniform_hi", 1)):
            close(r[link], fsum(a * (v[i][0] + sign * v[i][1]) for i, a in w))
    stats.cache_clear()
    radius.cache_clear()
    vector.cache_clear()


def apportion(sizes, r, scheme):
    if scheme == "fixed":
        return (r,) * len(sizes)
    q = [1] * len(sizes)
    for group in blocks(scheme):
        free = (r - 1) * len(group)
        total = sum(sizes[i]-1 for i in group)
        remainder = []
        for i in group:
            a, b = divmod(free * (sizes[i] - 1), total)
            q[i] += a
            remainder.append((-b, i))
        left = r * len(group) - sum(q[i] for i in group)
        for _, i in sorted(remainder)[:left]:
            q[i] += 1
        assert sum(q[i] for i in group) == r * len(group)
    assert all(1 <= q[i] <= n for i, n in enumerate(sizes))
    return tuple(q)


def attr(side, sizes, populations):
    # Compute the 16 target mixtures from the leaf rates and nested masses.
    mix = {}
    weights_ = sampling(side, "weights", 64)
    for r in weights_:
        m = (r["sensor"], r["scope"])
        y = populations[m]
        mask = tuple(int(r[name]) for name in LEVELS)
        result = 0
        for i, (n, g, b, _) in enumerate(y):
            a = (g-b) / n
            for on, width, parent in zip(mask, (40, 8, 4, 1), (80, 40, 8, 4)):
                j, h = i // width * width, i // parent * parent
                a *= sum(sizes[j:j+width]) / sum(sizes[h:h+parent]) if on else width / parent
            result += 100*a
        mix[m, mask] = result
        close(result, r["difference_pp"])
    for r in sampling(side, "attribution", 16):
        m, vals = (r["sensor"], r["scope"]), []
        for path in permutations(LEVELS):
            index = path.index(r["level"])
            a, b = (mix[m, tuple(int(k in path[:j]) for k in LEVELS)] for j in (index, index+1))
            vals.append(b-a)
        close(fmean(vals), r["average_pp"])
        close(min(vals), r["min_pp"])
        close(max(vals), r["max_pp"])


def move_costs(side, populations):
    # Minimize the signed sum by matching a ranked list of unit reductions
    # to independently ranked increases, truncating each stratum at its quota.
    for r in sampling(side, "moves", 24):
        budget, total = int(r["budget"]), int(r["total"])
        y = populations[r["sensor"], r["scope"]]
        rate = [F(g - b, n) for n, g, b, _ in y]
        start = budget * sum(rate)
        orientation = 1 if start > 0 else -1
        gains = []
        for ids in blocks(r["restriction"]):
            high = sorted([orientation * rate[i] for i in ids for _ in range(budget-1)], reverse=True)
            low = []
            for i in sorted(ids, key=lambda j: orientation * rate[j]):
                low.extend([orientation * rate[i]] * min(y[i][0] - budget, len(high) - len(low)))
            gains.extend(x - z for x, z in zip(high, low) if x > z)
        best = abs(start)
        found = None
        for j, delta in enumerate(sorted(gains, reverse=True), 1):
            before, best = best, best - delta
            if best < 0 <= before:
                found = j
                close(r["prior_pp"], 100 * orientation * before / total)
                close(r["cross_pp"], 100 * orientation * best / total)
        assert r["moves"] == ("none" if found is None else str(found))
        close(r["best_opposite_pp"], -100 * best / total)


def paired_data(side, sizes, joint):
    populations = {}
    for r in sampling(side, "panels", 4):
        sensor = r["sensor"], r["scope"]
        y = [joint[*sensor, i] for i in range(80)]
        populations[sensor] = y
        sums = [sum(z) for z in zip(*y)]
        n, g, b, w = sums
        low = sum(max(0, 2*v+x+z-m) for m, x, z, v in y)
        high = sum(v + min(x, z) for m, x, z, v in y)
        assert (n, g, b, w, low, high, w+b, w+g) == tuple(int(r[k]) for k in
                ("pixels", "only_local_correct", "only_outside_correct", "common_error_observed",
                 "common_error_min", "common_error_max", "local_errors", "outside_errors"))
        close(r["field_pp"], 100 * fmean((x-z)/m for m, x, z, _ in y))
        close(r["area_pp"], 100 * (g-b) / n)
        assert (float(r["area_pp"]) * float(r["field_pp"]) < 0) == bool(int(r["opposite"])) == (side == "main")
    attr(side, sizes, populations)
    move_costs(side, populations)
    quota = {}
    for r in sampling(side, "quotas", 36):
        budget = int(r["budget"])
        model = r["sensor"], r["scope"]
        q = apportion(sizes, budget, r["scheme"])
        quota[budget, r["scheme"]] = q
        expected = fsum(a * (g-b)/n for a, (n, g, b, _) in zip(q, populations[model])) * 100/sum(q)
        close(r["expected_pp"], expected)
        assert sum(abs(budget-j) for j in q) == 2 * int(r["slots_moved"])
        assert sum(q) == int(r["total"]) and min(q) == int(r["min_quota"]) and max(q) == int(r["max_quota"])
        assert sum(q[i] for i in blocks("class")[0]) == int(r["class_one"])
    return populations, quota


def scenario(y, q, overlap):
    out, shared = [], 0
    for (n, g, b, w), k in zip(y, q):
        t = {"actual": w, "most": w + min(g, b), "least": max(0, 2*w + g + b - n)}[overlap]
        shared += t
        out.append((n, k, g+w-t, b+w-t))
    return out, shared


def histogram(row):
    n, q, g, b = row
    c = n-g-b
    h = Counter()
    for j in range(max(0, q-c), min(g+b, q)+1):
        neutral = comb(c, q-j)
        for a in range(max(0, j-b), min(j, g)+1):
            h[2*a-j] += neutral*comb(g, a)*comb(b, j-a)
    assert sum(h.values()) == comb(n, q)
    return h


def aligned(histograms):
    # Generate each quantile change point on an integer grid shared by the
    # fields in this block. Merge simultaneous changes before updating a total.
    if len(histograms) == 1:
        return histograms[0]
    M = lcm(*(sum(h.values()) for h in histograms))
    total = sum(min(h) for h in histograms)
    changes = Counter()
    for h in histograms:
        scale, pos, prev = M // sum(h.values()), 0, None
        for score in sorted(h):
            if prev is not None:
                changes[pos] += score-prev
            prev = score
            pos += scale*h[score]
        assert pos == M
    data = {}
    pos = 0
    for k in sorted(changes):
        data[total] = k-pos
        total += changes[k]
        pos = k
    data[total] = M-pos
    return data


def convolution(histograms):
    law = {0: 1}
    for h in sorted(histograms, key=len):
        g = gcd(*h.values())
        if g > 1:
            h = {x: a // g for x, a in h.items()}
        nxt = defaultdict(int)
        for x, a in h.items():
            for y, b in law.items():
                nxt[x+y] += a*b
        law = nxt
    return law


def moments(hist, size):
    denom = sum(hist.values())
    rate = F(100, size)
    mu = rate * F(sum(x*v for x, v in hist.items()), denom)
    var = rate**2 * F(sum(x*x*v for x, v in hist.items()), denom) - mu**2
    signed = []
    for sign in (1, -1):
        prob = F(sum(v for x, v in hist.items() if sign*x > 0), denom)
        excess = rate * F(sum(max(0, sign*x)*v for x, v in hist.items()), denom)
        signed.append([prob, excess])
    return mu, var, *signed


def combined_moments(histograms):
    # Split the histograms and form two half-sums. Evaluate sign probabilities
    # and truncated moments by one ordered scan of the two resulting supports.
    # This avoids multiplying every pair of large integer counts at the end.
    ordered = sorted(histograms, key=len, reverse=True)
    left = convolution(ordered[::2])
    right = convolution(ordered[1::2])
    denominator = sum(left.values()) * sum(right.values())
    ml, vl = moments(left, 100)[:2]
    mr, vr = moments(right, 100)[:2]
    mu, var = ml+mr, vl+vr
    keys = sorted(right, reverse=True)
    losses = ties = deficit = count = value = 0
    for x in sorted(left, reverse=True):
        freq = left[x]
        while keys and keys[-1] < -x:
            j = keys.pop()
            count += right[j]
            value += right[j]*j
        losses += freq*count
        ties += freq*right.get(-x, 0)
        deficit -= freq*(x*count + value)
    negative = F(deficit, denominator)
    return mu, var, (1-F(losses+ties, denominator), mu+negative), (F(losses, denominator), negative)


def raw_envelope(rows, threshold):
    # For the count K of selected rows of a given type, h <= K <= r.
    # Its maximal contribution on an event of mass p is min(r*p, E K-h*(1-p)).
    # Applying this to the positive and the nonnegative types simultaneously
    # turns the raw event score into a sorted sequence of slope reductions.
    slope = -threshold
    knots = Counter()
    for n, q, g, b in rows:
        slope -= q
        for m in (g, n-b):
            h, r = max(0, q+m-n), min(q, m)
            slope += r
            if h < r:
                knots[F(q*m-h*n, (r-h)*n)] += r-h
    knots[F(1)] += 0
    before = excess = peak = F(0)
    for point in sorted(knots):
        current = excess + slope*(point-before)
        if current < 0:
            return before - excess / slope, peak
        peak = max(peak, current)
        before, excess, slope = point, current, slope-knots[point]
    return F(1), peak


def margins(rows, p):
    # Integer-scaled dynamic program over the two possible parities. The
    # returned costs are event mass times the conditional mismatch costs.
    a, d = p.numerator, p.denominator
    denom = lcm(*(n*lcm(g or 1, b or 1, n-g-b or 1) for n, q, g, b in rows))
    full = d*denom
    u = a*denom
    inf = (sum(n for n, *_ in rows)+1) * full
    even, odd, score = 0, inf, 0
    for n, q, g, b in rows:
        c = n-g-b
        lower = max(0, full//n*q + u - full)
        upper = min(full//n*q, u)
        pos = min(g*upper, q*u - (n-g)*lower)
        neg = max(b*lower, q*u - (n-b)*upper)
        score += pos-neg
        local = [inf, inf]
        for bit, counts in ((0, ((g, pos), (b, neg))), (q % 2, ((c, q*u-pos-neg),))):
            cost, change = 0, inf
            for m, amount in counts:
                if m:
                    assert amount % m == 0
                    per = amount // m
                    assert lower <= per <= upper
                    cost += m * min(per, u-per)
                    bit ^= (m % 2) * (2*per > u)
                    change = min(change, abs(u - 2*per))
                else:
                    assert amount == 0
            local[bit] = min(local[bit], cost)
            local[1-bit] = min(local[1-bit], cost + change)
        even, odd = min(even+local[0], odd+local[1]), min(even+local[1], odd+local[0])
    return F(score, full), (F(odd, full), F(even, full))


def tail(rows, t):
    raw, peak = raw_envelope(rows, t)

    def valid(p):
        score, costs = margins(rows, p)
        return score >= t*p and score+costs[t % 2] >= (t+1)*p

    if valid(raw):
        return raw, raw, peak
    # Only needed for the small subgroups. Enclose each corrected value to
    # tighter than 2^-50 without relying on the archived optimization method.
    lo, hi = F(0), raw
    for _ in range(50):
        m = (lo+hi) / 2
        if valid(m):
            lo = m
        else:
            hi = m
    assert valid(lo) and not valid(hi) and hi-lo <= F(1, 1 << 50)
    return raw, lo, peak


def least(rows):
    d, cost = margins(rows, F(1))
    k = floor(d)
    assert sum(cost) >= 1
    for t in (k, k+1):
        z, r = d-t, 1-cost[t % 2]
        if abs(z) < r:
            return {t-1: (r-z)/2, t: 1-r, t+1: (r+z)/2}
    return {k: k+1-d, k+1: d-k}


def exact(*values):
    return sha256(" ".join(str(F(t)) for t in values).encode("ascii")).hexdigest()


def validate_policies(side, populations, quotas):
    tags = ("sensor", "scope", "budget", "scheme", "overlap")
    cert = key(sampling(side, "certificates", 432), *tags, "orientation", "threshold")
    sweep = key(sampling(side, "sweep", 432), *tags, "orientation", "threshold")
    support = key(sampling(side, "balancing", 108), *tags)
    corr = key(sampling(side, "blocks", 180), *tags[:-1], "block")
    for r in sampling(side, "sampling", 108):
        tag = tuple(r[k] for k in tags)
        model, budget, scheme, overlap = tag[:2], int(tag[2]), tag[3], tag[4]
        q = quotas[budget, scheme]
        total = sum(q)
        y, common = scenario(populations[model], q, overlap)
        assert int(r["both_wrong"]) == common and int(r["disagree"]) == sum(g+b for n, a, g, b in y)
        rate = F(100, total)
        hs = [histogram(t) for t in y]
        result = combined_moments(hs)
        mu, var, (win, up), (loss, down) = result
        assert var == sum(F(a*(n-a), n-1) * (F(g+b, n)-F(g-b, n)**2) for n, a, g, b in y)
        mx, upper = {}, {}
        for orient, rows in (("win", y), ("loss", [(n, a, b, g) for n, a, g, b in y])):
            for t in (0, 1):
                limit, bound, peak = tail(rows, t)
                c = cert[*tag, orient, str(t)]
                assert limit == bound and c["parity_essential"] == "0"
                close(c["mean_only_limit"], limit)
                close(c["exact_limit"], bound)
                assert exact(bound) == sweep[*tag, orient, str(t)]["limit_hash"]
                mx[orient, t] = bound
                if t == 0:
                    upper[orient] = peak
        lo1, hi1 = 1-mx["loss", 0], mx["win", 1]
        lo2, hi2 = 1-mx["win", 0], mx["loss", 1]
        peak1, peak2 = upper["win"], upper["loss"]
        assert lo1 <= win <= hi1 and lo2 <= loss <= hi2
        assert peak1 - peak2 == mu == up - down and up <= peak1
        tie = 1-win-loss
        assert r["exact_sha256"] == exact(mu, var, win, loss, tie, lo1, hi1,
                                           lo2, hi2, up, down, peak1, peak2)
        display = (mu*rate, var*rate**2, win, loss, tie, lo1, hi1, lo2, hi2,
                   up*rate, down*rate, peak1*rate, peak2*rate)
        for field, x in zip(("expected_pp", "variance_pp2", "independent_win", "independent_loss",
                             "independent_tie", "min_win", "max_win", "min_loss", "max_loss",
                             "mean_positive_pp", "mean_negative_pp", "max_mean_positive_pp",
                             "max_mean_negative_pp"), display):
            close(r[field], x)

        base = support[tag]
        balanced = least(y)
        assert sum(balanced.values()) == 1 and min(balanced.values()) >= 0
        m, v, (_, a), (_, b) = moments(balanced, 100)
        assert m == mu and base["exact_sha256"] == exact(m, v, a, b)
        assert int(base["min_score"]) == min(balanced) and int(base["max_score"]) == max(balanced)
        assert int(base["wider"]) == int(len(balanced) > 2)
        close(base["min_variance_pp2"], v * rate**2)
        close(base["min_positive_pp"], a * rate)
        close(base["min_negative_pp"], b * rate)
        if overlap != "actual":
            continue

        # Rebuild every complete-law block coupling, not just marginal checks.
        v, low = var, down
        for level in ("field", "patch_class", "patch", "tile", "all"):
            z = corr[*tag[:4], level]
            gs = blocks(level)
            assert int(z["blocks"]) == len(gs)
            if level == "field":
                paired = result
            else:
                paired = combined_moments([aligned([hs[i] for i in ids]) for ids in gs])
            m, w, (p1, pos), (p2, neg) = paired
            assert m == mu and v <= w and low <= neg <= peak2
            assert z["exact_sha256"] == exact(m, w, p1, p2, pos, neg)
            close(z["difference_pp"], rate*m)
            close(z["max_variance_pp2"], rate**2*w)
            close(z["max_positive_pp"], rate*pos)
            close(z["max_negative_pp"], rate*neg)
            close(z["aligned_win"], p1)
            close(z["aligned_loss"], p2)
            close(z["aligned_tie"], 1-p1-p2)
            v, low = w, neg
        if budget == 1:
            assert low == peak2


def verify_groups(side, populations):
    tags = ("sensor", "scope", "budget", "level")
    cuts = key(sampling(side, "parity", 96), *tags, "orientation", "threshold")
    refs = key(sampling(side, "validation", 12), *tags[:-1])
    changes = Counter()
    widened = forced = 0
    for r in sampling(side, "variance-checks", 24):
        tag = tuple(r[k] for k in tags)
        groups = blocks(tag[3])
        rows, _ = scenario(populations[tag[:2]], [int(tag[2])]*80, "actual")
        assert int(r["programs"]) == len(groups)
        extra, two, reduced = [], 0, defaultdict(list)
        for group in groups:
            part = [rows[i] for i in group]
            law = least(part)
            m, v, (_, a), (_, b) = moments(law, 100)
            frac = m-floor(m)
            two += min(a, b) > 0
            extra.append(v-frac*(1-frac))
            for label, tests in (("win", part), ("loss", [(n, q, b, g) for n, q, g, b in part])):
                for t in (0, 1):
                    raw, corr, _ = tail(tests, t)
                    reduced[label, str(t)].append(raw-corr)
        close(r["max_additional_variance"], max(extra))
        assert int(r["wider"]) == sum(x > 0 for x in extra)
        assert int(r["both_signs"]) == two
        widened += int(r["wider"])
        forced += two
        for orient, diffs in reduced.items():
            cert = cuts[*tag, *orient]
            assert len(diffs) == int(cert["groups"])
            stricter = sum(x > 0 for x in diffs)
            assert (not stricter or tag[2] == "1") and int(cert["tighter"]) == stricter
            close(cert["sum_reduction"], sum(diffs))
            close(cert["mean_reduction"], fmean(diffs))
            close(cert["max_reduction"], max(diffs))
            changes[tag[:3]] += stricter
    for tag, ref in refs.items():
        assert int(ref["strict_corrections"]) == changes[tag] and int(ref["exact_programs"]) == 120
    assert sum(changes.values()) == (11 if side == "main" else 14)
    return widened, forced


def examples():
    for r in table("sampling/results/overlap-example", 3):
        row = tuple(int(r[k]) for k in ("n", "q", "plus", "minus"))
        _, _, _, (prob, severity) = moments(histogram(row), 100)
        n, k, g, b = row
        _, mx, _ = tail([(n, k, b, g)], 1)
        worst = raw_envelope([(n, k, b, g)], 0)[1]
        assert (prob, severity, mx, worst) == tuple(F(r[k]) for k in (
            "independent_loss", "independent_size", "maximal_loss", "maximal_size"))
    assert tail([(2, 1, 1, 1)], 0)[:2] == (1, F(1, 2))
    assert least([(5, 2, 2, 2)]) == {-1: F(1, 5), 0: F(3, 5), 1: F(1, 5)}


def main():
    geography()
    examples()
    reports = []
    for side in PANELS:
        sizes, pairs = populations(side)
        summaries(side, sizes, library_totals(side, sizes))
        data, quotas = paired_data(side, sizes, pairs)
        validate_policies(side, data, quotas)
        reports.append(verify_groups(side, data))
    assert tuple(sum(v) for v in zip(*reports)) == (5, 2)
    print("All aggregate checks passed.")


if __name__ == "__main__":
    main()


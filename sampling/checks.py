# Copyright 2026 Ran Baixin
# SPDX-License-Identifier: Apache-2.0
# Developed with OpenAI Codex (GPT-6).
"""Offline checks on the supplied anonymous tables and numerical routines."""

import csv
import sys
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from design import Parcel, moves, show
from unequal import Unequal


def manifest():
    seen = set()
    for line in (ROOT / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split("  ", 1)
        f = (ROOT / name).resolve()
        assert ROOT in f.parents and f not in seen
        assert sha256(f.read_bytes()).hexdigest() == digest, name
        seen.add(f)
    assert all(f.resolve() in seen for f in (ROOT / "results").glob("*.csv"))
    print("Package hashes checked", len(seen))


def receipts():
    n = 0
    historical = []
    for f in sorted((ROOT / "checks").glob("stage-*.log")):
        for line in f.read_text().splitlines():
            digest, _, name = line.partition(" ")
            if len(digest) != 64:
                continue
            name = name.strip()
            if name == "evidence/main-locked.log":
                path = ROOT / "checks" / "stage-main-locked.log"
            elif name.startswith("portable/"):
                path = ROOT / name.removeprefix("portable/")
            else:
                assert name in ("sibling main", "sibling hold", "sibling plan")
                assert digest in (ROOT / "SOURCES.md").read_text()
                continue
            assert ROOT in path.resolve().parents
            if path.suffix == ".py":
                if sha256(path.read_bytes()).hexdigest() != digest:
                    historical.append((f.stem, path.name))
                continue
            assert sha256(path.read_bytes()).hexdigest() == digest, path.name
            n += 1
    print("Local design and output receipt checks", n, "historical source versions", historical)


def close(x, y):
    assert abs(F(x) - F(y)) < F(1, 10**7), (x, y)


def table(split, name, key, size):
    output = {}
    with (ROOT / "results" / f"{split}-{name}.csv").open(newline="") as f:
        for row in csv.DictReader(f):
            k = tuple(row[x] for x in ("sensor", "scope", *key))
            assert row["split"] == split and k not in output
            output[k] = row
    assert len(output) == size
    return output


def cross_tables(split):
    spec = ("budget", "scheme")
    full = (*spec, "overlap")
    panels = table(split, "panels", (), 4)
    weights = table(split, "weights", ("tile", "patch", "class", "field"), 64)
    levels = table(split, "attribution", ("level",), 16)
    quotas = table(split, "quotas", spec, 36)
    cert = table(split, "certificates", (*full, "orientation", "threshold"), 432)
    sampling = table(split, "sampling", full, 108)
    central = table(split, "balancing", full, 108)
    blocks = table(split, "blocks", (*spec, "block"), 180)
    parity = table(split, "parity", ("budget", "level", "orientation", "threshold"), 96)
    validation = table(split, "validation", ("budget",), 12)
    check = table(split, "variance-checks", ("budget", "level"), 24)
    sweep = table(split, "sweep", (*full, "orientation", "threshold"), 432)
    move = table(split, "moves", ("budget", "restriction"), 24)
    for k, row in panels.items():
        a, b, j = (int(row[f]) for f in ("local_errors", "outside_errors", "common_error_observed"))
        assert a - j == int(row["only_outside_correct"]) and b - j == int(row["only_local_correct"])
        close(row["area_pp"], F(100 * (b - a), int(row["pixels"])))
        assert int(row["opposite"]) == int(F(row["area_pp"]) * F(row["field_pp"]) < 0)
        for flag, entry in (("0", "field_pp"), ("1", "area_pp")):
            close(row[entry], weights[k + (flag,) * 4]["difference_pp"])
        effects = []
        for i, level in enumerate(("tile", "patch", "class", "field")):
            z = levels[k + (level,)]
            values = []
            for mask in product(("0", "1"), repeat=4):
                if mask[i] == "1":
                    continue
                other = mask[:i] + ("1",) + mask[i + 1 :]
                diff = F(weights[k + other]["difference_pp"]) - F(weights[k + mask]["difference_pp"])
                values.extend([diff] * (6 if sum(map(int, mask)) in (0, 3) else 2))
            close(z["min_pp"], min(values))
            close(z["max_pp"], max(values))
            close(z["average_pp"], sum(values) / 24)
            effects.append(F(z["average_pp"]))
        close(F(row["area_pp"]) - F(row["field_pp"]), sum(effects))
    for k, q in quotas.items():
        assert int(q["covered"]) == 80 and int(q["total"]) == 80 * int(k[2])
        if k[-1] == "fixed":
            close(q["expected_pp"], panels[k[:2]]["field_pp"])
        if k[-1] in ("patch_class", "pooled"):
            m = move[k]
            if int(q["sign"]) * F(panels[k[:2]]["field_pp"]) < 0:
                assert int(q["slots_moved"]) >= int(m["moves"])
        last = F(-1)
        data = sampling[k + ("actual",)]
        for mode in ("field", "patch_class", "patch", "tile", "all"):
            row = blocks[k + (mode,)]
            close(row["difference_pp"], q["expected_pp"])
            close(F(row["max_positive_pp"]) - F(row["max_negative_pp"]), q["expected_pp"])
            close(sum(F(row["aligned_" + n]) for n in ("win", "loss", "tie")), 1)
            downside = F(row["max_negative_pp"])
            assert last <= downside <= F(data["max_mean_negative_pp"])
            if mode == "field":
                close(downside, data["mean_negative_pp"])
                close(row["max_variance_pp2"], data["variance_pp2"])
                close(row["aligned_loss"], data["independent_loss"])
            last = downside
        if k[2] == "1":
            close(last, data["max_mean_negative_pp"])
    for k, data in sampling.items():
        mean = F(quotas[k[:-1]]["expected_pp"])
        close(data["expected_pp"], mean)
        low = central[k]
        close(low["mean_pp"], mean)
        assert F(low["min_variance_pp2"]) <= F(data["variance_pp2"])
        for p in ("min_", "mean_", "max_mean_"):
            z = low if p == "min_" else data
            close(F(z[p + "positive_pp"]) - F(z[p + "negative_pp"]), mean)
        assert (
            F(low["min_negative_pp"]) <= F(data["mean_negative_pp"]) <= F(data["max_mean_negative_pp"])
        )
        close(sum(F(data["independent_" + j]) for j in ("win", "loss", "tie")), 1)
        for side, rev in (("win", "loss"), ("loss", "win")):
            value = F(data["independent_" + side])
            assert F(data["min_" + side]) <= value <= F(data["max_" + side])
            close(cert[k + (side, "1")]["exact_limit"], data["max_" + side])
            close(1 - F(cert[k + (rev, "0")]["exact_limit"]), data["min_" + side])
    assert set(sweep) == set(cert) and sum(int(z["parity_essential"]) for z in cert.values()) == 0
    assert sum(int(z["wider"]) for z in central.values()) == 0
    for k, row in validation.items():
        matching = [x for key, x in parity.items() if key[:3] == k]
        assert sum(int(x["groups"]) for x in matching) == int(row["exact_programs"])
        assert sum(int(x["tighter"]) for x in matching) == int(row["strict_corrections"])

    def total(t, f):
        return sum(int(z[f]) for z in t.values())

    assert all(z["budget"] == "1" for z in parity.values() if int(z["tighter"]))
    print(
        split,
        "reversals",
        total(panels, "opposite"),
        "of",
        len(panels),
        "local parity corrections",
        total(parity, "tighter"),
        "of",
        total(parity, "groups"),
        "three-point laws",
        total(check, "wider"),
        "of",
        total(check, "programs"),
        "two signs forced",
        total(check, "both_signs"),
    )


def transfer_checks():
    # Compare the sorted-list construction with every quota vector on
    # four small fields. These tests include unavailable destinations and ties.
    sizes = (3, 4, 5, 4)
    total = 0
    for r in (1, 2, 3):
        vectors = [q for q in product(*(range(1, n + 1) for n in sizes)) if sum(q) == 4 * r]
        for pattern in product((-1, 0, 2), repeat=4):
            rows = [
                Parcel((0, j // 2, 1, j), n, 0, max(-v, 0), max(v, 0), n - abs(v))
                for j, (v, n) in enumerate(zip(pattern, sizes, strict=True))
            ]
            rates = [x.rate for x in rows]
            start = sum(rates)
            for mode in ("pooled", "patch_class"):
                result = moves(rows, r, mode)
                total += 1
                if not start:
                    assert result["moves"] == "tie"
                    continue
                sign = 1 if start > 0 else -1
                options = [
                    (
                        sum(max(0, x - r) for x in q),
                        sign * sum(x * d for x, d in zip(q, rates, strict=True)),
                    )
                    for q in vectors
                    if mode == "pooled" or q[0] + q[1] == 2 * r
                ]
                least = min((j for j, z in options if z < 0), default="none")
                assert least == result["moves"]
                assert show(-25 * min(z for j, z in options) / r) == result["best_opposite_pp"]
                if least != "none":
                    for steps, name in ((least, "cross_pp"), (least - 1, "prior_pp")):
                        assert (
                            show(sign * 25 * min(z for j, z in options if j <= steps) / r)
                            == result[name]
                        )
    print("Quota movement checks against full enumeration", total)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    manifest()
    receipts()
    for split in ("main", "hold"):
        cross_tables(split)
    transfer_checks()
    assert Unequal([([F(1, 4)], [F(3, 4)], [F(1, 2)] * 2)]).tail(0) == F(1, 2)
    print("All internal checks passed.")

# Copyright 2026 Ran Baixin
# SPDX-License-Identifier: Apache-2.0
# Developed with OpenAI Codex (GPT-6).
"""Cross-check the least-dispersed law against exact finite programs on each small block."""

import sys
import time
from argparse import ArgumentParser
from fractions import Fraction as F
from hashlib import sha256
from math import floor
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from balancing import balanced, excess, statistics, unequal
from blocks import clusters
from design import SCOPES, SENSORS, STRATA, allocate, show, source
from exact_lp import exact_maximum
from run import DIGEST, exact, save


def local(items, budget, depth):
    groups = clusters(items, depth)
    wider = force = passes = 0
    extra = []
    for group in groups:
        fields = [items[i].field(budget) for i in group]
        law = balanced(fields)
        check = unequal(
            [
                ([F(budget, f.n)] * f.plus, [F(budget, f.n)] * f.minus, [F(budget, f.n)] * f.zero)
                for f in fields
            ]
        )
        assert check == law
        mu, var, pos, neg = statistics(law)
        v, n = exact_maximum(fields, variance=True)
        assert -v == var + mu * mu
        eta = mu - floor(mu)
        extra.append(var - eta * (1 - eta))
        assert (extra[-1] > 0) == excess(law)
        wider += int(excess(law))
        force += int(min(pos, neg) > 0)
        passes += n
    return dict(
        level="patch" if depth == 2 else "patch_class",
        programs=len(groups),
        wider=wider,
        both_signs=force,
        max_additional_variance=show(max(extra)),
        sum_basis_checks=passes,
    )


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("split", choices=("main", "hold"))
    p.add_argument("file", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    panel = args.split
    assert sha256(args.file.read_bytes()).hexdigest() == DIGEST[panel]
    rows = source(args.file, panel)
    records = []
    checks = []
    t = time.monotonic()
    for sensor in SENSORS:
        for scope in SCOPES:
            items = rows[sensor, scope]
            for budget in (1, 4, 8):
                tag = dict(split=panel, sensor=sensor, scope=scope, budget=budget)
                for depth in [2, 3]:
                    checks.append(dict(**tag, **local(items, budget, depth)))
                for scheme in ["fixed"] if budget == 1 else STRATA:
                    q = allocate(items, budget, scheme)
                    N = sum(q)
                    for pairing in ("most", "actual", "least"):
                        fields = [i.field(h, pairing) for i, h in zip(items, q, strict=True)]
                        law = balanced(fields)
                        mu, var, pos, neg = statistics(law)
                        assert sum(law.values()) == 1 and mu == sum(
                            i.rate * h for i, h in zip(items, q, strict=True)
                        )
                        records.append(
                            dict(
                                **tag,
                                scheme=scheme,
                                overlap=pairing,
                                total=N,
                                min_score=min(law),
                                max_score=max(law),
                                wider=int(excess(law)),
                                mean_pp=show(100 * mu / N),
                                min_variance_pp2=show(10000 * var / N**2),
                                min_positive_pp=show(100 * pos / N),
                                min_negative_pp=show(100 * neg / N),
                                exact_sha256=exact((mu, var, pos, neg)),
                            )
                        )
            print(
                panel,
                sensor,
                scope,
                "variance checks elapsed",
                round(time.monotonic() - t, 2),
                flush=True,
            )
    save(panel + "-balancing", records, args.write)
    save(panel + "-variance-checks", checks, args.write)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    main()

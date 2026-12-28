# Copyright 2026 Ran Baixin
# SPDX-License-Identifier: Apache-2.0
# Developed with OpenAI Codex (GPT-6).
"""A second design preserving the complete simple-random-sample law in each field."""

import sys
import time
from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from math import comb, lcm
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from design import SCOPES, SENSORS, STRATA, allocate, show, source
from risk import Envelope
from run import DIGEST, exact, save
from sampling import support


def simultaneous(block):
    laws = [support(f) for f in block]
    sizes = [comb(f.n, f.q) for f in block]
    denom = lcm(*sizes)
    steps = Counter()
    base = 0
    for arcs, n in zip(laws, sizes, strict=True):
        base += arcs[0][0]
        level = 0
        for (v, a), (w, _) in zip(arcs[:-1], arcs[1:], strict=True):
            level += a
            steps[level * (denom // n)] += w - v
    last = 0
    output = []
    for t, move in sorted(steps.items()):
        assert last < t < denom and move > 0
        output.append((base, t - last))
        base += move
        last = t
    output.append((base, denom - last))
    assert sum(z for _, z in output) == denom
    assert F(sum(x * y for x, y in output), denom) == sum(
        F(f.q * (f.plus - f.minus), f.n) for f in block
    )
    return output, denom


def combine(parts):
    # Convolve blocks independently after coupling within each block.
    law = {0: 1}
    denom = 1
    for data, n in sorted(parts, key=lambda t: len(t[0])):
        old = law
        law = {}
        for x, a in data:
            for y, b in old.items():
                law[x + y] = law.get(x + y, 0) + a * b
        denom *= n
    assert sum(law.values()) == denom

    def avg(f):
        return F(sum(f(x) * z for x, z in law.items()), denom)

    mean = avg(int)
    pos = avg(lambda x: max(x, 0))
    neg = avg(lambda x: max(-x, 0))
    assert pos - neg == mean
    return mean, avg(lambda x: x * x) - mean**2, avg(lambda x: x > 0), avg(lambda x: x < 0), pos, neg


def clusters(rows, depth):
    result = defaultdict(list)
    for j, r in enumerate(rows):
        result[r.path[:depth]].append(j)
    return list(result.values())


def evaluate(spec, rows, output, correction):
    for budget in (1, 4, 8):
        for d, name in ((2, "patch"), (3, "patch_class")):
            groups = clusters(rows, d)
            for orientation in ["win", "loss"]:
                results = []
                for ids in groups:
                    group = [rows[i].field(budget) for i in ids]
                    if orientation == "loss":
                        group = [f.reversed() for f in group]
                    env = Envelope(group)
                    results.append([env.tail(t) for t in (0, 1)])
                for t in (0, 1):
                    diff = [x[t].relaxed - x[t].exact for x in results]
                    assert min(diff) >= 0
                    correction.append(
                        dict(
                            **spec,
                            budget=budget,
                            level=name,
                            orientation=orientation,
                            threshold=t,
                            groups=len(groups),
                            tighter=sum(v > 0 for v in diff),
                            max_reduction=show(max(diff)),
                            mean_reduction=show(sum(diff) / len(groups)),
                            sum_reduction=show(sum(diff)),
                        )
                    )
        for scheme in ["fixed"] if budget == 1 else STRATA:
            q = allocate(rows, budget, scheme)
            n = sum(q)
            arms = [r.field(x) for r, x in zip(rows, q, strict=True)]
            expected = sum(x * r.rate for r, x in zip(rows, q, strict=True))
            unrestricted = Envelope(arms).stop_loss()[0]
            previous = None
            for depth, name in enumerate(["all", "tile", "patch", "patch_class", "field"]):
                indices = clusters(rows, depth)
                parts = [simultaneous([arms[i] for i in group]) for group in indices]
                mean, var, win, loss, positive, negative = combine(parts)
                assert mean == expected and positive <= unrestricted
                if depth == 0 and budget == 1:
                    assert positive == unrestricted
                if previous is not None:
                    assert var <= previous[0] and positive <= previous[1] and negative <= previous[2]
                previous = (var, positive, negative)
                if depth == 4:
                    assert var == sum(
                        F(f.q * (f.n - f.q), f.n - 1)
                        * (F(f.plus + f.minus, f.n) - F(f.plus - f.minus, f.n) ** 2)
                        for f in arms
                    )
                output.append(
                    dict(
                        **spec,
                        budget=budget,
                        scheme=scheme,
                        block=name,
                        blocks=len(indices),
                        total=n,
                        difference_pp=show(100 * mean / n),
                        max_variance_pp2=show(10000 * var / n**2),
                        max_positive_pp=show(100 * positive / n),
                        max_negative_pp=show(100 * negative / n),
                        aligned_win=show(win),
                        aligned_loss=show(loss),
                        aligned_tie=show(1 - win - loss),
                        exact_sha256=exact((mean, var, win, loss, positive, negative)),
                    )
                )


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("main", "hold"))
    parser.add_argument("file", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    assert sha256(args.file.read_bytes()).hexdigest() == DIGEST[args.split]
    values = source(args.file, args.split)
    output = []
    correction = []
    start = time.monotonic()
    for sensor in SENSORS:
        for scope in SCOPES:
            evaluate(
                dict(split=args.split, sensor=sensor, scope=scope),
                values[sensor, scope],
                output,
                correction,
            )
            print(args.split, sensor, scope, "elapsed", round(time.monotonic() - start, 2), flush=True)
    save(args.split + "-blocks", output, args.write)
    save(args.split + "-parity", correction, args.write)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    main()

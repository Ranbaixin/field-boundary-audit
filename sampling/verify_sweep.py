# Copyright 2026 Ran Baixin
# SPDX-License-Identifier: Apache-2.0
# Developed with OpenAI Codex (GPT-6).
"""Check the knot algorithm against every full-panel probability certificate."""

import csv
import sys
from argparse import ArgumentParser
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from design import allocate, source
from risk import Envelope
from run import DIGEST, exact, save
from sweep import Sweep


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("split", choices=("main", "hold"))
    p.add_argument("file", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    panel = args.split
    assert sha256(args.file.read_bytes()).hexdigest() == DIGEST[panel]
    groups = source(args.file, panel)
    output = []
    prior = None
    with (ROOT / "results" / (panel + "-certificates.csv")).open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            tag = {
                k: r[k]
                for k in ("split", "sensor", "scope", "budget", "scheme", "overlap", "orientation")
            }
            if tag != prior:
                rows = groups[r["sensor"], r["scope"]]
                limits = allocate(rows, int(r["budget"]), r["scheme"])
                fields = [row.field(q, r["overlap"]) for row, q in zip(rows, limits, strict=True)]
                if r["orientation"] == "loss":
                    fields = [f.reversed() for f in fields]
                prior = tag
                sweep = Sweep(fields)
                env = Envelope(fields)
            t = int(r["threshold"])
            first = env.tail(t)
            assert (
                exact(
                    (
                        first.relaxed,
                        first.exact,
                        F(first.line[0], env.scale),
                        F(first.line[1], env.scale),
                    )
                )
                == r["exact_sha256"]
            )
            answer, visits = sweep.tail(t)
            assert answer == first.exact
            output.append(
                dict(
                    **tag,
                    threshold=t,
                    knots=len(sweep.breakpoints),
                    feasibility_checks=visits,
                    limit_hash=exact((answer,)),
                )
            )
    print(panel, "checked", len(output), "exact knot and cutting-plane limits", flush=True)
    save(panel + "-sweep", output, args.write)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use assertions.")
    main()

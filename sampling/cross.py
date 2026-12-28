# Copyright 2026 Ran Baixin
# SPDX-License-Identifier: Apache-2.0
# Developed with OpenAI Codex (GPT-6).
"""Regenerate all small-region tail limits independently from finite marginal constraints."""

import csv
import sys
import time
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from design import SCOPES, SENSORS, show, source
from exact_lp import exact_maximum
from risk import Envelope
from run import DIGEST, save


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
    with (ROOT / "results" / (panel + "-parity.csv")).open(encoding="utf-8") as f:
        refs = {
            (
                a["sensor"],
                a["scope"],
                int(a["budget"]),
                a["level"],
                a["orientation"],
                int(a["threshold"]),
            ): a
            for a in csv.DictReader(f)
        }
    t0 = time.monotonic()
    for sensor in SENSORS:
        for scope in SCOPES:
            items = rows[sensor, scope]
            for budget in (1, 4, 8):
                total = tighter = complete = cap = 0
                for name, dim in (("patch", 2), ("patch_class", 3)):
                    keys = sorted({v.path[:dim] for v in items})
                    for orientation in ("win", "loss"):
                        for threshold in (0, 1):
                            gap = []
                            for key in keys:
                                fields = [v.field(budget) for v in items if v.path[:dim] == key]
                                if orientation == "loss":
                                    fields = [f.reversed() for f in fields]
                                result, steps = exact_maximum(fields, threshold)
                                ref = Envelope(fields).tail(threshold)
                                assert result == ref.exact, "Finite LP and cut bound differ"
                                gap.append(ref.relaxed - result)
                                total += 1
                                tighter += result < ref.relaxed
                                complete += steps
                                cap = max(cap, steps)
                            r = refs[sensor, scope, budget, name, orientation, threshold]
                            assert (
                                show(max(gap)) == r["max_reduction"]
                                and show(sum(gap)) == r["sum_reduction"]
                            )
                print(
                    panel,
                    sensor,
                    scope,
                    budget,
                    total,
                    "cases",
                    tighter,
                    "strict cuts",
                    round(time.monotonic() - t0, 2),
                    flush=True,
                )
                records.append(
                    dict(
                        split=panel,
                        sensor=sensor,
                        scope=scope,
                        budget=budget,
                        exact_programs=total,
                        strict_corrections=tighter,
                        sum_basis_checks=complete,
                        max_basis_checks=cap,
                    )
                )
    save(panel + "-validation", records, args.write)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use assertions.")
    main()

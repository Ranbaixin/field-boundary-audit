# Copyright 2026 Ran Baixin
# SPDX-License-Identifier: Apache-2.0
# Developed with OpenAI Codex (GPT-6).
"""Offline replay of finite parcel audit tables from B19 anonymous joint counts."""

import csv
import sys
import time
from argparse import ArgumentParser
from fractions import Fraction as F
from hashlib import sha256
from io import StringIO
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from design import (
    NAMES,
    SCOPES,
    SENSORS,
    STRATA,
    allocate,
    hierarchy,
    moves,
    show,
    sign,
    source,
)
from risk import Envelope
from sampling import examples, panel

DIGEST = {
    "hold": "3c036b22ea88d455f5c238c8c1264ac3b750c36e0726b6c9d43c150d38f2b504",
    "main": "0288ee762134d0701d176b56f72c45e46b6200d6693f90f4c9f9ebf4028e32f9",
}
FILES = ("panels", "weights", "attribution", "moves", "quotas", "sampling", "certificates")


def save(name, rows, write):
    output = StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=rows[0].keys(), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    dest = ROOT / "results" / (name + ".csv")
    data = output.getvalue().encode("utf-8")
    if write:
        dest.parent.mkdir(exist_ok=True, parents=True)
        dest.write_bytes(data)
    assert dest.read_bytes() == data, name
    print("Verified", name, len(rows), sha256(data).hexdigest()[:12], flush=True)


def exact(values):
    body = " ".join(str(F(v)) for v in values)
    return sha256(body.encode("ascii")).hexdigest()


def analyze(fields, tag, out):
    obs = panel(fields)
    total = sum(f.q for f in fields)
    mu = obs.mean
    dates = {}
    endpoints = {}
    for orient, arms in (("win", fields), ("loss", [f.reversed() for f in fields])):
        env = Envelope(arms)
        stop, p = env.stop_loss()
        dates[orient] = stop
        for cutoff in (0, 1):
            bound = env.tail(cutoff)
            endpoints[orient, cutoff] = bound.exact
            out["certificates"].append(
                dict(
                    **tag,
                    orientation=orient,
                    threshold=cutoff,
                    mean_only_limit=show(bound.relaxed),
                    exact_limit=show(bound.exact),
                    parity_essential=int(bound.exact < bound.relaxed),
                    parity_passes=bound.parity_cuts,
                    passes=bound.iterations,
                    score_slope=show(F(bound.line[0], env.scale)),
                    intercept=show(F(bound.line[1], env.scale)),
                    exact_sha256=exact(
                        (
                            bound.relaxed,
                            bound.exact,
                            F(bound.line[0], env.scale),
                            F(bound.line[1], env.scale),
                        )
                    ),
                )
            )
    low_win = 1 - endpoints["loss", 0]
    low_loss = 1 - endpoints["win", 0]
    max_win = endpoints["win", 1]
    max_loss = endpoints["loss", 1]
    assert low_win <= obs.win <= max_win
    assert low_loss <= obs.loss <= max_loss
    assert dates["win"] - dates["loss"] == mu
    assert obs.upward <= dates["win"] and obs.downward <= dates["loss"]
    out["sampling"].append(
        dict(
            **tag,
            expected_pp=show(100 * mu / total),
            variance_pp2=show(obs.variance * 10000 / total**2),
            independent_win=show(obs.win),
            independent_loss=show(obs.loss),
            independent_tie=show(obs.tie),
            min_win=show(low_win),
            max_win=show(max_win),
            min_loss=show(low_loss),
            max_loss=show(max_loss),
            mean_positive_pp=show(100 * obs.upward / total),
            mean_negative_pp=show(100 * obs.downward / total),
            max_mean_positive_pp=show(100 * dates["win"] / total),
            max_mean_negative_pp=show(100 * dates["loss"] / total),
            disagree=sum(r.plus + r.minus for r in fields),
            exact_sha256=exact(
                (
                    mu,
                    obs.variance,
                    obs.win,
                    obs.loss,
                    obs.tie,
                    low_win,
                    max_win,
                    low_loss,
                    max_loss,
                    obs.upward,
                    obs.downward,
                    dates["win"],
                    dates["loss"],
                )
            ),
        )
    )
    return mu, (obs.variance, obs.upward, obs.downward, dates["win"], dates["loss"])


def summarize(spec, rows, out):
    levels, components = hierarchy(rows)
    for bits, value in levels.items():
        out["weights"].append(
            dict(
                **spec,
                **{nm: int(bool(bits & (1 << j))) for j, nm in enumerate(NAMES)},
                difference_pp=show(value * 100),
                sign=sign(value),
            )
        )
    for line in components:
        out["attribution"].append(dict(**spec, **line))
    fields = len(rows)
    total = sum(r.n for r in rows)
    both = {
        "least": sum(max(0, r.ww - r.cc) for r in rows),
        "actual": sum(r.ww for r in rows),
        "most": sum(r.ww + min(r.cw, r.wc) for r in rows),
    }
    out["panels"].append(
        dict(
            **spec,
            fields=fields,
            pixels=total,
            min_size=min(r.n for r in rows),
            max_size=max(r.n for r in rows),
            local_errors=sum(r.ww + r.wc for r in rows),
            outside_errors=sum(r.ww + r.cw for r in rows),
            only_local_correct=sum(r.cw for r in rows),
            only_outside_correct=sum(r.wc for r in rows),
            common_error_min=both["least"],
            common_error_observed=both["actual"],
            common_error_max=both["most"],
            field_pp=show(100 * levels[0]),
            area_pp=show(100 * levels[15]),
            opposite=int(levels[0] * levels[15] < 0),
        )
    )
    for budget in (1, 4, 8):
        for scheme in ("patch_class", "pooled"):
            out["moves"].append(
                dict(
                    **spec,
                    budget=budget,
                    restriction=scheme,
                    total=budget * fields,
                    **moves(rows, budget, scheme),
                )
            )
        for scheme in ["fixed"] if budget == 1 else STRATA:
            q = allocate(rows, budget, scheme)
            mu = sum(t * r.rate for t, r in zip(q, rows, strict=True))
            if scheme == "fixed":
                assert mu == levels[0] * sum(q)
            tag = dict(**spec, budget=budget, scheme=scheme)
            out["quotas"].append(
                dict(
                    **tag,
                    total=sum(q),
                    covered=sum(x > 0 for x in q),
                    min_quota=min(q),
                    max_quota=max(q),
                    slots_moved=sum(max(0, x - budget) for x in q),
                    class_one=sum(x for x, r in zip(q, rows, strict=True) if r.path[2] == 1),
                    expected_pp=show(mu * 100 / sum(q)),
                    sign=sign(mu),
                )
            )
            prev = None
            for pairing in ("most", "actual", "least"):
                arms = [r.field(x, pairing) for r, x in zip(rows, q, strict=True)]
                result, key = analyze(
                    arms, dict(**tag, overlap=pairing, both_wrong=both[pairing]), out
                )
                assert mu == result
                if prev is not None:
                    assert all(u <= v for u, v in zip(prev, key, strict=True))
                prev = key


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("main", "hold"))
    parser.add_argument("file", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    split = args.split
    digest = sha256(args.file.read_bytes()).hexdigest()
    assert DIGEST[split] == digest
    print(split, "input", digest, flush=True)
    seconds = time.monotonic()
    values = source(args.file, split)
    out = {name: [] for name in FILES}
    for sensor in SENSORS:
        for scope in SCOPES:
            summarize(dict(split=split, sensor=sensor, scope=scope), values[sensor, scope], out)
            print(
                sensor, scope, "verified", "elapsed", round(time.monotonic() - seconds, 2), flush=True
            )
    for name, records in out.items():
        save(split + "-" + name, records, args.write)
    if split == "main":
        save("overlap-example", examples(), args.write)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use assertions.")
    main()

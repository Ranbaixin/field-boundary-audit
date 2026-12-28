# Copyright 2026 Ran Baixin
# SPDX-License-Identifier: Apache-2.0
# Developed with OpenAI Codex (GPT-6).
"""Build or check the offline comparison using anonymous aggregate tables."""

import csv
from argparse import ArgumentParser
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PANELS = ("main", "hold")
LABELS = ("First panel", "Geographic check")
BLOCKS = (
    ("field", "80 fields"),
    ("patch_class", "20 patch classes"),
    ("patch", "10 patches"),
    ("tile", "2 tiles"),
    ("all", "1 panel"),
)

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>What determines the winner of a field audit?</title>
<style>
*{box-sizing:border-box}body{font:16px/1.5 system-ui,sans-serif;color:#182e39;background:#f6f6f0;margin:0}
main{max-width:1060px;margin:auto;padding:2.5em 4%}
h1{font:700 clamp(2rem,5vw,3.8rem)/1.06 Georgia,serif;letter-spacing:-.035em;max-width:16em;margin:.45em 0}
h2{font-size:1.35rem;margin:1.6em 0 .35em}
p{max-width:53em;margin:.45em 0 1.1em}
small,.small{color:#435961;font-size:.92rem}
header{font-size:.78rem;letter-spacing:.16em;text-transform:uppercase;font-weight:bold;color:#11685a}
label{display:inline-block;padding:.4em .7em;border-radius:.45em;margin:.15em .25em .15em 0;border:1px solid #8f9f9c;cursor:pointer}
input{position:absolute;opacity:0}
input:checked+label{background:#14363e;color:white}
input:focus-visible+label{outline:3px solid #e29049;outline-offset:3px}
section{display:none}
table{font-variant-numeric:tabular-nums;border-collapse:collapse;width:100%;background:#fff}
th,td{border-bottom:1px solid #dce2e2;text-align:right;padding:.45rem .8rem}
th{font-size:.88em;font-weight:600;background:#e1eae8}
td:first-child,th:first-child{text-align:left}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(21em,100%),1fr));gap:12px}
.card{background:white;padding:1rem;border-radius:.45em;border:1px solid #dce2e2}
.pos{color:#066352}.neg{color:#a13d12}.track,.signed{position:relative;background:#edf1ef;height:.52rem;border-radius:.2rem}
.signed:after{content:"";position:absolute;width:1px;background:#354953;left:50%;top:-2px;bottom:-2px}
.signed span,.track span{height:100%;display:block;border-radius:.2rem;position:absolute}
.val{display:flex;justify-content:space-between;margin:.6rem 0 .16rem;font-variant-numeric:tabular-nums}
.signed span.pos{background:#007d6a}.signed span.neg{background:#c45d27}.track span{background:#395f92}
figure{margin:.3em 0 .8em}b{font-weight:650}
a{color:#065964}footer{margin-top:2em;padding-top:1em;border-top:1px solid #abc}
@media(max-width:580px){th,td{padding:.36em;font-size:.87rem} main{padding-top:1.5rem}}
</style>
</head><body><main>
<header>Paired field audits &nbsp; / &nbsp; France</header>
<h1>What determines the winner of a field audit?</h1>
<p>Each panel has 80 fields. Use the controls to compare the same test pixels under two weighting rules, then follow a 320-pixel audit. Positive values favor local training. Negative values favor outside training.</p>
<p class="small">Narrow compares donors in the same patch with all other patches. Broad compares the same tile against the other tile. The entire target field is excluded in both cases.</p>
"""
END = """<footer class="small">Ran Baixin with OpenAI Codex (GPT-6) · PASTIS-R, V. Sainte Fare Garnot and L. Landrieu · 28 December 2026<br>
<a href="REPORT.md">Report</a> &nbsp; <a href="METHODS.md">Design</a> &nbsp; <a href="THEOREM.md">Sharp limits</a> &nbsp; <a href="SOURCES.md">Sources</a></footer>
</main></body></html>
"""


def load(panel, name, sensor, scope):
    with (ROOT / "results" / (panel + "-" + name + ".csv")).open(newline="") as f:
        return [
            r
            for r in csv.DictReader(f)
            if r["sensor"] == sensor
            and r["scope"] == scope
            and r.get("budget", "4") == "4"
            and r.get("overlap", "actual") == "actual"
        ]


def bar(label, value, maxsize, signed=False):
    assert abs(value) <= maxsize
    kind = ("pos" if value >= 0 else "neg") if signed else ""
    out = f"{value:+.3f}" if signed else f"{value:.3f}"
    width = (50 if signed else 100) * abs(value) / maxsize
    start = (50 if value >= 0 else 50 - width) if signed else 0
    track = "signed" if signed else "track"
    return (
        f'<div class="val"><span>{label}</span><b class="{kind}">{out}</b></div>'
        f'<div class="{track}" aria-hidden="true"><span class="{kind}" style="left:{start:.4f}%;width:{width:.4f}%"></span></div>'
    )


def section(sensor, scope):
    panels = [load(k, "panels", sensor, scope)[0] for k in PANELS]
    quotas = [load(k, "quotas", sensor, scope) for k in PANELS]
    blocks = [
        {x["block"]: x for x in load(k, "blocks", sensor, scope) if x["scheme"] == "fixed"}
        for k in PANELS
    ]
    sample = [
        next(x for x in load(k, "sampling", sensor, scope) if x["scheme"] == "fixed") for k in PANELS
    ]
    out = '<h2>1 · Change the scoring weights</h2><p class="small">Local minus outside accuracy, percentage points. The center line is zero. Both scales run from −15 to +15.</p><div class="tiles">'
    for label, z in zip(LABELS, panels, strict=True):
        out += f'<div class="card"><b>{label}</b> · {int(z["pixels"]):,} pixels'
        out += bar("Equal fields", float(z["field_pp"]), 15, True) + bar(
            "Equal pixels", float(z["area_pp"]), 15, True
        )
        out += "</div>"
    out += '</div><h2>2 · Keep 320 slots and cover every field</h2><p class="small">Expected difference in points. Each unequal plan reserves one slot per field and allocates the rest proportionally to remaining capacities in its stratum.</p>'
    out += "<table><tr><th>Allocation</th><th>First</th><th>Check</th></tr>"
    for scheme, title in (
        ("fixed", "Four per field"),
        ("patch_class", "Within patch and class"),
        ("class", "Within class"),
        ("pooled", "Across all fields"),
    ):
        out += f"<tr><td>{title}</td>"
        for quota in quotas:
            val = float(next(v["expected_pp"] for v in quota if v["scheme"] == scheme))
            kind = "pos" if val >= 0 else "neg"
            out += f'<td class="{kind}">{val:+.3f}</td>'
        out += "</tr>"
    out += "</table><h2>3 · Fix four per field and change dependence</h2>"
    out += "<p>Expected downside is the local shortfall in points, counted as zero for wins and ties. The first five bars are sharp maxima when each field has simple random sampling and blocks are independent. The final bar allows any dependence with equal pixel inclusion inside each field.</p>"
    maximum = max(float(z["max_mean_negative_pp"]) for z in sample)
    out += f'<p class="small">Both panels use the same scale from 0 to {maximum:.3f} points.</p><div class="tiles">'
    for label, values, z in zip(LABELS, blocks, sample, strict=True):
        out += f'<div class="card"><b>{label}</b>'
        for key, title in BLOCKS:
            out += bar(title, float(values[key]["max_negative_pp"]), maximum)
        out += bar("Only inclusion fixed", float(z["max_mean_negative_pp"]), maximum)
        out += "</div>"
    out += '</div><h2>4 · Separate event chance from severity</h2><p class="small">Probability of a strict local loss. Ties are excluded from losses. All columns use the observed error intersections.</p>'
    out += "<table><tr><th>Panel</th><th>Independent fields</th><th>Sharp range with only quotas and inclusion fixed</th></tr>"
    for label, z in zip(("First", "Check"), sample, strict=True):
        out += f"<tr><td>{label}</td><td>{100 * float(z['independent_loss']):.2f}%</td><td>{100 * float(z['min_loss']):.2f}% – {100 * float(z['max_loss']):.2f}%</td></tr>"
    out += '</table><p class="small">The sharp limits allow coordination using the known paired scores. They describe compatible designs on these selected fields. No geographic population probability or confidence interval is implied.</p>'
    return out


def build():
    states = [(x, y) for x in ("optical", "radar") for y in ("narrow", "broad")]
    styles = buttons = body = ""
    for i, (sensor, scope) in enumerate(states):
        label = f"{sensor.title()} · {scope}"
        styles += f"#s{i}:checked~#view{i}{{display:block}}\n"
        checked = " checked" if i == 0 else ""
        buttons += f'<input type="radio" name="mode" id="s{i}" aria-controls="view{i}"{checked}><label for="s{i}">{label}</label>\n'
        body += (
            f'<section id="view{i}" aria-label="{label}">' + section(sensor, scope) + "</section>\n"
        )
    page = PAGE.replace("</style>", styles + "</style>") + buttons + body + END
    HTMLParser().feed(page)
    assert page.count("<section ") == 4 and page.count("<table>") == page.count("</table>") == 8
    assert page.count('class="track"') == 48 and page.count('class="signed"') == 16
    assert "<script" not in page and "https://" not in page
    return page.encode("utf-8")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    flags = parser.parse_args()
    body = build()
    target = ROOT / "comparison.html"
    if flags.write:
        target.write_bytes(body)
    assert target.read_bytes() == body
    print("Four offline panels and comparison HTML checked", len(body), "bytes")

# Reproducing the field comparisons

Run `sh reproduce.sh` from the checkout with Python 3.12 or 3.14 and GNU coreutils. Leave Python assertions enabled. The top-level verifier checks reported quantities directly from the anonymous tables. Each component then checks its own inputs, tables or embedded figures. The default path needs no network, optimizer or third-party Python library. It takes the field-level counts as given. It cannot independently authenticate the original imagery.

## Recompute from satellite data

Use CPython 3.12, a temporary directory with room for the selected ranges and intermediate files, and a GNU-compatible C++17 compiler with 128-bit integer support. An isolated environment can be created outside the checkout.

    set -eu
    root=$PWD
    work=$(mktemp -d)
    python3.12 -m venv "$work/env"
    py="$work/env/bin/python"
    "$py" -m pip install -r fields/requirements.txt
    cd "$root/fields"
    "$py" -IB run.py --fetch "$work/inputs" --all-pixels --panels
    "$py" -IB audit.py "$work/inputs" "$work/tables/main" main
    "$py" -IB audit.py "$work/inputs" "$work/tables/hold" hold
    cd "$root/sampling"
    for split in main hold
    do
        for program in run blocks cross verify_sweep verify_balancing
        do
            "$py" -IB "$program.py" "$split" "$work/tables/$split/joint.csv"
        done
    done
    cd "$root"

The [input manifest](fields/ranges.csv) fixes 46 byte ranges totaling 49,934,569 bytes of [PASTIS-R v1](https://doi.org/10.5281/zenodo.5735646). The provider must support HTTP partial content. The analysis checks each range before use. No whole-archive checksum was recomputed. See the [field instructions](fields/README.md) for a fully offline replay with cached ranges and [sampling instructions](sampling/README.md) for the fixed-prediction sweep. To repeat only the sweep, use `$root/fields/results` in place of `$work/tables`. The two directories retain their original verification notes and stage records.

## Formal coverage

Follow the [Lean 4.33.1 instructions](sampling/README.md#auxiliary-lean-proofs) from the sampling directory. Both files use the Lean standard library. The [checked statements](sampling/CHECKS.md) cover arithmetic consequences. The matching and sampling arguments also require the [written proof](sampling/THEOREM.md).

## Rebuild the report

The text, graphics and tables are typeset locally with Typst's bundled fonts. In a fresh checkout at the cited release revision, the following commands build the PDF in a private working directory. The first two commands install the pinned Python binding. They are unnecessary for numerical verification.

    python3 -m venv .venv
    .venv/bin/python -m pip install -r requirements-report.txt
    .venv/bin/python -IB report/render.py --date 2026-12-28 \
      --doi 10.5281/zenodo.25712057 --repository https://github.com/Ranbaixin/field-boundary-audit \
      --revision "$(git rev-parse HEAD)" --out .local/report.pdf

Use `--draft` in place of the DOI, repository and revision arguments if the checkout has been modified. The script refuses to replace an existing PDF with different bytes. Use a fresh output path when experimenting. There is no CI upload or background process.

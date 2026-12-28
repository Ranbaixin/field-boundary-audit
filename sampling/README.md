# Paired map audits under fixed field quotas

**Ran Baixin with OpenAI Codex (GPT-6)** · 28 December 2026

Changing one vote per field to one vote per pixel reversed four of four model comparisons on the first pair of French tiles and **none** on the second. With four audited pixels per field, the narrow optical comparison could also have very different chances of local loss at the **same** expected score. We separate scoring weights, integer quotas, overlap of classification errors and the joint sampling law.

- [Read the quantitative report](REPORT.md) or open [the interactive comparison](comparison.html) offline.
- [See the empirical design](METHODS.md), [sources and closest comparisons](SOURCES.md) and [verification history](CHECKS.md).
- [Read the mathematical note](THEOREM.md) for sharp tail bounds, a least-dispersed law supported on at most three consecutive integers, and an unequal-inclusion extension.

This is a local research package. Its mathematical results can be tested directly on synthetic populations. The geographic analysis reuses a deterministic diagnostic from the companion study *Geographic boundaries and the choice of fields and pixels*. It contains no new fitting or independent external registration.

## Offline checks

All code in this directory uses Python's standard library or Lean's standard library. Run the following from the package root, with Python assertions enabled. CPython 3.12.16 and 3.14.10 were used for development and numerical checks.

    python3 -IB checks.py
    python3 -IB figure.py
    python3 -IB tiny.py
    python3 -IB verify_unequal.py

The first command checks the package hashes, design receipts, cross-table identities and small quota problems. The second rebuilds the interactive page in memory and compares the bytes. The others compare mathematical predictions with exhaustive probability-law vertices. No external optimizer is needed.

## Rebuild the empirical tables

The package contains anonymous aggregate outcomes. To reconstruct all tables, obtain the companion's two `joint.csv` diagnostic files as described in [SOURCES.md](SOURCES.md). No raw images or per-field records are included here. Point `tables` at the directory immediately above `main` and `hold`. For example, when following the companion reconstruction commands next to this directory, run

    set -e
    tables=../reconstructed
    for split in main hold
    do
        for program in run blocks cross verify_sweep verify_balancing
        do
            python3 -IB "$program.py" "$split" "$tables/$split/joint.csv"
        done
    done

Each command checks the paired input SHA-256 and the exact regenerated CSV bytes. The order matters because the verification programs also compare to earlier stages. The read-only replay took several minutes on one core. It needs only the two authenticated source tables once available. Do not add `--write` during verification. That option regenerates output files and is intended for development in a separate copy.

## Auxiliary Lean proofs

With Lean 4.33.1, use an empty temporary build directory and put it first on the Lean module search path.

    set -e
    build=$(mktemp -d)
    export LEAN_PATH="$build"
    for file in Sampling Balance
    do
        lean -j1 -o "$build/$file.olean" "$file.lean"
        leanchecker "$file"
    done

The modules import `Std` and print their axiom dependencies. [Verification scope](CHECKS.md) explains which arithmetic steps are formalized. The full mathematical note relies on the capacitated matching theorem and arguments outside these Lean files.

## Reading the results

Every panel table name starts with `main-` or `hold-`. The first panel has 12,594 test pixels, the geographic check 18,447. Positive scores favor the local pool. A column ending in `pp` is in percentage points and `pp2` in squared percentage points. Probabilities use the interval from zero to one. Budget is the average number of audited pixels per field, and a plan always covers all 80 fields.

| Table after prefix | Interpretation |
|---|---|
| `panels.csv` | Fixed counts and the equal-field and equal-pixel differences |
| `weights.csv`, `attribution.csv` | All 16 hybrid weighting rules and mean and range over change orders. One denotes a proportional branch. |
| `quotas.csv`, `moves.csv` | Nine designs and least transfers from equal quotas for a strict expected reversal. In the moves table `prior_pp` and `cross_pp` retain the original score direction. `best_opposite_pp` faces opposite the initial sign. `none` means no strict crossing. |
| `sampling.csv` | Independent field sampling, sharp minimum and maximum strict sign probabilities, expected magnitudes and upper bounds. `most` and `least` refer to maximal and minimal common errors given separate field error counts. |
| `blocks.csv` | Observed overlap only. Sharp convex maxima preserving each field's sample law, and attained sign probabilities under alignment |
| `certificates.csv`, `sweep.csv` | Separate supporting-line and sorted-breakpoint tail results. Win uses $S$ and loss $-S$. Threshold one is strict and zero weak. A mean-only limit omits the parity condition. |
| `balancing.csv` | Minimum convex penalties and the support range of a least-dispersed total. `wider` marks failure of the usual adjacent-integer support. |
| `parity.csv`, `validation.csv`, `variance-checks.csv` | Small geographical units, aggregate effects of parity and independent finite-program comparisons. Additional variance in the small-unit table is measured in raw signed-total units squared. |
| [overlap-example.csv](results/overlap-example.csv) | Unprefixed synthetic counterexample. Magnitudes use raw total units. |

All 27 aggregate tables and proof sources are covered by [SHA256SUMS](SHA256SUMS). Individual sampling assignments, source field identities and raw imagery are excluded.

## Credit

OpenAI Codex (GPT-6) assisted with design, literature review, proof development, programming, validation, analysis, visualization and writing. Ran Baixin is the named researcher. [Apache 2.0](Apache-2.0.txt) covers the original software and Lean sources. [CC BY 4.0](CC-BY-4.0.txt) covers the original writing, figure and aggregate analysis. The [source credits](SOURCES.md) identify PASTIS-R by Vivien Sainte Fare Garnot and Loic Landrieu, the companion study and the unchanged upstream rights.

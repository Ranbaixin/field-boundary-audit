# Geographic boundaries and the choice of fields and pixels

Ran Baixin with OpenAI Codex (GPT-6)

On 160 French fields, our test of a regional split gave larger local advantages when scoring fields equally in each of two disjoint geographic pairs. With radar and pixel scoring on the second pair, the direction depended on which pixels were eligible to enter the same four-reference library. [Read the results](FINDINGS.md), open the [interactive comparison](comparison.html) locally or review the [derivation](METHODS.md).

This is a local analysis of a public archive. A reference to the [source dataset](https://doi.org/10.5281/zenodo.5735646) does not register this study. [SOURCES.md](SOURCES.md) identifies data credits, related comparisons and an unresolved count convention. The package includes selected-field aggregates, without the original image arrays or source parcel IDs.

## Reproduction

Run commands inside the extracted directory. A Unix-like system with CPython 3.12 is recommended. The offline check needs the Python standard library alone. It rehashes the manifest and stage records, reconstructs the main and sensitivity tables from aggregate counts in a temporary directory, and compares the generated CSV files byte for byte with both sets of reference results. It takes the released counts, calendars, geometry, field support and joint counts as inputs.

    python3 -IB run.py
    python3 -IB dashboard.py

The second command checks the embedded data and rendering source of the self-contained HTML view. No browser library or network connection is needed for either command. Assertions are part of verification. Leave Python optimization off.

To reconstruct from the original data, use a Python environment with NumPy as pinned in [requirements.txt](requirements.txt). Source reconstruction was tested locally with 64-bit Linux, CPython 3.12.16, NumPy 2.5.5 and a GNU-compatible C++17 compiler called c++ that supports unsigned 128-bit integers and shared objects. The runner constrains common numeric thread pools to one and compiles in a temporary directory. Choose a temporary directory that allows loading shared libraries.

    python3 -IB run.py --fetch ../inputs
    python3 -IB run.py --inputs ../inputs --all-pixels --panels

The first command requests missing ranges from Zenodo and checks all 46 SHA-256 hashes. Approximately 47.62 MiB of compressed ranges are needed. The provider must support HTTP 206 with the specified range. The script refuses a full-file response and refuses changes to cached bytes. It then rebuilds the archive label inventory, spatial selection, date and field checks, deterministic joint counts, two-candidate-policy fits and the independent count verification. The second command uses the same files offline and also recomputes the two expensive exploratory sensitivities. Use the two optional flags with the first command to do the entire reconstruction once. Omitting a flag uses the supplied aggregate count file for that sensitivity. Either way all summaries are recomputed. The expensive paths may take several minutes on a single core.

To generate only the deterministic diagnostics after obtaining the input ranges, run the following. The output directories should be empty or contain matching copies of the corresponding tables.

    python3 -IB audit.py ../inputs ../reconstructed/main main
    python3 -IB audit.py ../inputs ../reconstructed/hold hold

## Reading the files

[Main](results/main) and [geographic check](results/hold) use the same file names. Percentages denote errors, ties or weights. Differences are in percentage points. Bank names are defined in [METHODS.md](METHODS.md). Pair-specific target indices start at zero. Each pair has 80 fields nested in ten patches and two tiles, with the tiles ordered as shown in each calendar. Within a tile, patches follow the supplied fold numbers. The raw field IDs are omitted.

| File in each pair | Interpretation |
|---|---|
| support.csv, geometry.csv | Annotation eligibility and separation for all four tiles, identical in both subdirectories |
| calendar.csv | Selected early acquisition dates as YYYYMMDD in release order |
| joint.csv | Separate fixed four-reference diagnostic for each field, sensor mode and boundary. A w is wrong and c is correct. The first letter refers to local, the second to outside. The four counts sum to n, the scored pixels in that field. This version takes the first two eligible fields of each class by hash order, a spatial-center donor and ties in favor of class 1. |
| counts.csv | Primary and planned controls. The denominator for twice_loss is 2 × libraries × n. The denominator for tied is libraries × n. P0 through P9 are single-patch sources. |
| summary.csv | A, B, C, AB and BC errors, both outside-minus-local gaps, change, decomposition, C minus B and a worst-case bound on changing tie decisions |
| coverage.csv | Number of feasible field selections, those within one patch and their ratio. One-patch sampling uses uniform patches. |
| targets.csv | Primary-policy contributions per patch and results after omitting one patch from scoring |
| uniform_counts.csv, uniform_summary.csv | Exploratory all-pixel donor calculation. The denominator uses integer mass units. Bound columns enclose exact uniform-draw results. |
| weights.csv, sizes.csv, omit.csv | Target-mix accounting, pixel concentration and scoring deletions. Blank crossing cells indicate no certified interior crossing. |
| panel_counts.csv, panel_values.csv, panel_summary.csv | Pooled radar sweeps. Counts by bank are twice loss with the eight-candidate denominator from counts.csv. List 0 is the original. Only 1–64 enter the sensitivity summary. |

In summary.csv, optical and radar mean short time stacks. The suffix same uses the last included position on both sides and lag uses the first donor with the last test position. Design pool draws across the eligible fields and one_patch samples a contributing patch first. The three standard weights are parcel (equal fields), pixel and class_pixel (equal classes with equal pixels within each). All primary tests keep the complete target field out of training.

## Audit history

[PLAN.md](PLAN.md) precedes the first study image requests. [FORMAT.md](FORMAT.md) follows format inspection and precedes scoring. The spatial support and calendars of all four tiles were available during selection. The first result receipt was checked before the first image range of the reserved pair was requested. They share a UTC second. Both main and check results precede [ALL_PIXELS.md](ALL_PIXELS.md), [WEIGHTS.md](WEIGHTS.md) and [PANELS.md](PANELS.md). Those three later checks are exploratory. [stages.csv](stages.csv) and [addendum.csv](addendum.csv) list local times and digests, with the original result receipts under [receipts](receipts). These records have no external timestamp. A stored path starting with portable/ in a receipt refers to this package root.

[NOTICE](NOTICE) records authorship, AI assistance and attribution. The original software uses [Apache-2.0](LICENSE). Original documentation, the figure and aggregate analysis use [CC BY 4.0](LICENSE-DOCUMENTATION). Upstream data retain their own license.

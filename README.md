# Field boundaries and reference sampling in cross-region crop classification

**Ran Baixin** · Technical report · Version 1.0.0 · OpenAI Codex (GPT-6) assisted

[Report and supporting tables](https://doi.org/10.5281/zenodo.25712057) · [Reproduce](REPRODUCE.md) · [Sources and terms](NOTICE.md)

Would a narrower definition of “local” make local crop labels more useful? On **160 French fields** we compare optical and radar classification of meadows and soft winter wheat. We withhold each test field in full. The four-reference classifier is deliberately small so that the averages over its training libraries can be computed exactly.

## Two questions on the same fields

1. **Where do the reference pixels come from?** When a patch replaced a whole tile as the local area, the mean accuracy advantage of a local optical library increased by **7.18** percentage points on the first pair of tiles and **12.11** on a separate pair. Radar gains were smaller. Giving each field equal weight mattered. On one radar comparison with equal pixel weights, the sign changed with the reference candidate list. [Results](fields/FINDINGS.md) · [Reference design](fields/METHODS.md)
2. **Which test pixels count?** For a separate set of fixed predictions, moving from equal field weights to equal pixel weights reversed all four rankings on the first pair and **none** on the second. With four audited pixels per field, the first narrow optical comparison has a 7.84% chance of local loss under independent simple random sampling. Keeping the same individual inclusion chances but allowing arbitrary dependence gives a sharp range from zero to 92.87%. [Results](sampling/REPORT.md) · [Proofs and assumptions](sampling/THEOREM.md)

The extreme audit designs can use the outcomes. The bounds describe what the sampling constraints alone identify. They do not estimate field performance across France. Sensor calendars differ between pairs. The samples were deliberately chosen from eligible fields in one archive.

## Check the evidence

Run `sh reproduce.sh` offline for both sets of aggregate checks. The [reproduction guide](REPRODUCE.md) also covers reconstruction from 46 public byte ranges and two auxiliary Lean modules. Each section provides a local interactive figure, one on [reference choice](fields/comparison.html) and one on [test sampling](sampling/comparison.html).

## Citation and terms

The report DOI is reserved for this version. If the deposit is still being processed, use the source revision and [CITATION.cff](CITATION.cff). Code is Apache-2.0. Original text and summary material are CC BY 4.0. See [scope and attribution](NOTICE.md). This report has not undergone peer review.

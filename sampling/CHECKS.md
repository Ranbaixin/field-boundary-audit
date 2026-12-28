# Verification and chronology

## Local design history

Dates in this section are 28 December 2026 UTC. The records are local files. They provide a reproducible account of the order of work and carry no independent time stamp or external registration.

| Time | Scope recorded | Receipt |
|---|---|---|
| 06:04:20 | [Original design](PLAN.md) before seeing either joint table. The companion study's protocol was known. | [plan](checks/stage-plan.log) |
| 06:09:16 | First-panel results fixed before opening the check outcomes | [first results](checks/stage-main-locked.log) |
| 06:10:00 | [Small-group and block extensions](DEPENDENCE.md) following first-panel results. The check panel size was known. | [extension](checks/stage-ext.log) |
| 06:11:06 | Geographic check results fixed | [check results](checks/stage-hold-locked.log) |
| 06:17:00 | [Grouped fast algorithm](ALGORITHM.md) after the local tail program checks | [algorithm](checks/stage-algorithm.log) |
| 06:19:14 | [Simultaneous convex minima](BALANCING.md) after the two tail routines agreed | [balancing](checks/stage-balancing.log) |
| 06:29:36 | [Unequal-inclusion extension](UNEQUAL.md), synthetic only | [unequal](checks/stage-unequal.log) |

The receipts retain their original path labels. Here `portable/` denotes the package root, `evidence/main-locked.log` is [the first-panel receipt](checks/stage-main-locked.log), and sibling references identify the [companion hashes](SOURCES.md). Both historical result sets and all the design files still match. The first receipt predates the final versions of `risk.py` and `run.py`. Both result receipts predate the final synthetic checking code `tiny.py`. We supply the final code and preserve the earlier source digests as historical metadata. The same final code reproduced both panels byte for byte.

## Independent routes to the numbers

All main calculations use integers or exact rational arithmetic. CSV decimals are rounded to 11 significant digits. Several tables retain a SHA-256 digest of the unrounded rational values in program order. For these fields [run.py](run.py) joins the standard reduced fraction strings with a single space before hashing. The numerical digests permit equality checks when decimal displays coincide. They do not prove correctness by themselves.

| Question | Primary calculation | Check |
|---|---|---|
| Quota moves | Paired descending gains in [design.py](design.py) | A direct optimum from filling available destinations, plus exhaustive search over all quota vectors for 486 small settings in [checks.py](checks.py) |
| Weight attribution | 24 orders of level changes | Independent subset coefficients on the sixteen-mask tables in [checks.py](checks.py) |
| Independent samples | Exact hypergeometric convolutions | Total mass, field means, finite population variance, sign probabilities and the independent-block reduction |
| Upper tails | Supporting-line algorithm in [risk.py](risk.py) | [sweep.py](sweep.py) and [verify_sweep.py](verify_sweep.py) solve the same problem using the union of affine breakpoints, with exact agreement on 864 panel limits |
| Local tails | Two-state parity recurrence on four-field and eight-field groups | [cross.py](cross.py) compares against 2,880 independent rational programs |
| Least-law variances | [balancing.py](balancing.py) | [verify_balancing.py](verify_balancing.py) compares against 720 additional exact programs. It also checks the individual-probability formula on those groups. |
| Small synthetic populations | General formulas for tails and expected magnitudes | [tiny.py](tiny.py) enumerates all vertices for seven equal-inclusion designs and checks 3,130 thresholds, including 363 requiring parity corrections. It also checks the least convex law at 8,550 thresholds for unequal probabilities. |
| Unequal-inclusion tails | [unequal.py](unequal.py) uses clipping, parity and rational reconstruction | [verify_unequal.py](verify_unequal.py) compares upper tails and least hinge expectations to vertex optima for 14,358 thresholds, including the previous 8,550. These two counts must not be added. |

Checks described as independent here use different mathematical formulations or implementations. They share inputs and authorship, without independent external replication or review.

### The local finite program

[exact_lp.py](exact_lp.py) avoids both the event-mass construction and the matching theorem. It enumerates feasible triples of positive, neutral and negative sample counts for each field separately. For nonempty types it records cumulative counts, dropping the final fixed quota. One column of the linear program specifies one such state per field. The column weight is its probability. The constraints fix total mass to one and expected cumulative counts to the corresponding population fractions times each quota.

These constraints are exact. Every permitted audit induces such counts. Conversely, after choosing the counts, uniformly sampling that many rows in each type gives every row its prescribed inclusion. The objective is the expected threshold indicator or the negative second moment. Minimizing the second moment is equivalent to minimizing variance because the first moment is fixed.

An initial basis rounds all cumulative means using the same uniform shift before flooring. Each successive breakpoint increases one coordinate. Simultaneous changes introduce intermediate basis columns of zero probability. For adjacent coordinates tied at a breakpoint, the intervening expected count is an integer strictly between zero and the type capacity after excluding deterministic fields. It therefore has slack in both directions. The same holds at a fixed endpoint if the adjacent expectation is integral. These intermediate columns are feasible and their consecutive differences give coordinate unit vectors. The code verifies each column and the initial inverse directly.

Subsequent pivots use integer numerators with a shared positive denominator, exact ratio comparisons and lexicographic tie breaking in the original basis. To price all columns, a dynamic program retains the least dual cost per attainable total while appending fields. Both objectives depend only on the total score. On termination it rechecks the returned sparse weights against every marginal, confirms no positive reduced cost over any possible column, and verifies exact agreement of the primal and dual objective values. Sparse designs are reconstructed internally and omitted from the release to avoid giving field-level assignments.

## Replays and scope of formal checking

[The numerical replay log](checks/replay.log) records an offline run on CPython 3.14.10. The package and both paired input files were mounted read-only in a separate network namespace. The primary development run used CPython 3.12.16. The audit calculations enumerate probabilities exactly, use deterministic sorting and require no simulation or random seed. The companion uses a fixed SHA-256 order for the deterministic diagnostic. A [separate offline replay](checks/unequal.log) covers the unequal-inclusion extension. No raw imagery is required for either once the two count files are available.

[Sampling.lean](Sampling.lean) proves seven auxiliary integer statements for greedy category masses, distance changes, an odd cut, complementary subdivision edges, dummy edges, a neutral spread and a two-pair hinge inequality. [Balance.lean](Balance.lean) adds six statements for parity deficits, probability masses, terminal leaf costs, centered distance and hinge comparisons. In particular `leastHinge` compares the three-point expectation with any competing expectation satisfying the stated moment and parity lower bounds. We used Lean 4.33.1 with `Std` only. [The formal log](checks/formal.log) records successful compilation, axiom reports and separate `leanchecker` exits. The reported dependencies are among `propext`, `Classical.choice` and `Quot.sound`.

The full matching reduction, existence of probability laws, complexity arguments, unequal-inclusion proof and data analysis remain mathematical and computational arguments in this package. The 13 auxiliary statements are not a full formalization of the four theorems. The offline HTML check reconstructs its numerical content and validates the generated source. No browser rendering test is claimed.

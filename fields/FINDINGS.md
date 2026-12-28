# When a smaller local region changes the apparent value of local labels

Ran Baixin with OpenAI Codex (GPT-6)

**The error gap widened for a typical field in both pairs of French regions.** It widened by 7.18 and 12.11 percentage points for optical imagery, and by 1.18 and 1.52 points for radar. These are changes in the penalty for using a remote library after subdividing the local area. They come from an intentionally small experiment with two crop classes, a nearest-neighbor classifier and four stored reference pixels.

The radar result for a typical **pixel** on the second pair is more fragile. With the original fixed list of candidate pixels, the gap narrowed by 0.67 points. With every pixel eligible as a donor it widened by about 0.60 points. Among 64 additional fixed candidate lists, 11 gave a narrower gap when scoring pixels and none did when scoring fields. The fixed choice of donor candidates can matter even when the number of stored references and the full set of test pixels never change.

[Explore the radar comparisons](comparison.html) · [Methods and checks](METHODS.md) · [Data credit and related work](SOURCES.md)

## A direct geographic check

We carried a question from Arizona land-cover polygons to [PASTIS-R](https://doi.org/10.5281/zenodo.5735646) fields in France. The Arizona comparison found a 20.54-point increase on southern targets when its local region was split in two. Here each tile is split into five sampled patches. The first pair has exactly matched acquisition dates. We froze its results before obtaining the study imagery for the second pair. We had already seen all four tiles' annotation support and calendars. Neither training nor test images cross from one pair to the other.

| Pair | Sentinel tiles | Fields | Pixels scored | Pixels per field |
|---|---|---:|---:|---:|
| Date-matched | T31TFJ and T32ULU | 80 | 12,594 | 24–819 |
| Geographic check | T30UXV and T31TFM | 80 | 18,447 | 29–1,125 |

Each patch contains four selected meadows and four soft winter wheat fields. Hold one whole field out and score all of its pixels. The broad boundary treats all sampled patches on the target's tile as local. Only the other tile supplies the outside bank. The narrow boundary makes the target's own patch local. The four remaining patches in its tile join the outside bank. For either bank, draw two distinct fields per class and one donor pixel from the eight fixed candidates in each chosen field. The primary error is the exact mean over these library draws, giving every target field equal weight. Equal field weights also give the two classes equal mass.

The gap is outside error minus local error. A positive gap favors local. The change subtracts the broad gap from the narrow gap. All gaps, changes and decompositions below are in percentage points (pp). A change can be negative even if both gaps are positive.

| Pair and sensor | Broad gap | Narrow gap | Change | Gain from restricting local | Change from expanding outside |
|---|---:|---:|---:|---:|---:|
| Date-matched optical | +2.00 | +9.18 | **+7.18** | +7.49 | −0.32 |
| Date-matched radar | +1.42 | +2.60 | **+1.18** | +1.64 | −0.46 |
| Check optical | +1.94 | +14.05 | **+12.11** | +12.42 | −0.31 |
| Check radar | +1.73 | +3.25 | **+1.52** | +2.16 | −0.63 |

Rounding may affect displayed sums. All four increases are driven by reduced error in the narrower local bank. The enlarged outside bank also improves, offsetting part of the local gain. In the check radar comparison local error falls from 42.52% to 40.36% while outside error falls from 44.25% to 43.61%. These numbers do not support a story that a more remote bank became harder to use. Here the outside bank gains access to additional fields from the target tile.

The four positive results survive each single-patch scoring deletion. The ranges of the ten changes are +5.70 to +8.69 and +9.38 to +13.69 for optical, and +0.50 to +1.71 and +0.76 to +2.52 for radar, in date-matched and check pairs respectively. These are target-composition checks. Donor libraries remain unchanged.

The combined pairs conceal directional differences. For equal fields, the optical broad gap in T31TFJ is −5.56 pp, versus +9.56 in T32ULU. In the check pair the radar change in T30UXV is −0.26 pp, versus +3.30 in T31TFM. In T31TFM the radar gap itself changes sign, from −1.14 to +2.16. An average over two directions cannot certify either one.

[Date-matched summary](results/main/summary.csv) · [Check summary](results/hold/summary.csv) · [Patch deletions](results/hold/targets.csv)

## What happens when a pixel receives the vote?

The table holds donors and predictions fixed. Only target weighting changes.

| Pair and sensor | Equal fields | Equal pixels within each of two equal classes | Equal pixels |
|---|---:|---:|---:|
| Date-matched optical | +7.18 | +7.47 | +7.97 |
| Date-matched radar | +1.18 | +2.57 | +2.53 |
| Check optical | +12.11 | +11.80 | +12.68 |
| Check radar | **+1.52** | **−0.37** | **−0.67** |

In the last row the pixel-weighted radar gaps stay positive, moving from +3.27 to +2.60. Local performance still improves by 0.90 pp. Outside performance improves by 1.57 pp. Their ordering accounts for the negative change. The largest possible movement from any reallocation of exact class ties is under 0.00011 pp here.

An [exploratory decomposition](WEIGHTS.md) separates mechanisms. The largest five fields hold 24.86% of the check pixels, against 6.25% of field mass. Starting from +1.524 pp, weighting pixels inside each of the 20 equally weighted patch-by-class cells yields +1.255. Allowing patches to take their actual pixel shares within each class moves the result to −0.369. Restoring the overall class proportions gives −0.667. If we instead first restore class proportions within each equally weighted patch, the intermediate change is +0.365. Both routes illustrate why simply balancing classes can leave the reversal in place.

The straight mixture from equal fields to equal pixels reaches zero at **69.57% pixel weight**. This is the mixing coefficient between two complete scores. It is unrelated to a fraction of pixels sampled. Removing any one field from scoring leaves the pixel-weighted change negative, between −1.007 and −0.029. Omitting all eight fields in patch 2 or patch 3 gives +0.063 or +1.089. Omitting any of the other eight patches leaves it negative.

[Weights](results/hold/weights.csv) · [Deletion ranges](results/hold/omit.csv) · [Concentration](results/hold/sizes.csv)

## How much does the donor convention matter?

The planned spatial-center control gave +3.063 pp in the check radar pixel score. That disagreement motivated the [all-eligible follow-up](ALL_PIXELS.md). We keep the same field draws, choosing one uniformly random pixel from the entire chosen field, as in the Arizona calculation. The quantities below are rigorous numerical enclosures rounded outward. They bound the small difference between an integer proxy distribution and perfect uniformity. They provide no geographic confidence level.

| Pair and sensor | Equal-field change with all donors eligible | Equal-pixel change with all donors eligible |
|---|---:|---:|
| Date-matched optical | +8.028 to +8.040 | +7.502 to +7.514 |
| Date-matched radar | +1.496 to +1.508 | +3.249 to +3.260 |
| Check optical | +12.661 to +12.676 | +12.401 to +12.416 |
| Check radar | +1.566 to +1.581 | **+0.596 to +0.612** |

All eight signs are positive on these complete target panels. The check radar pixel result stays positive after dropping any single field, yet omitting patch 6 gives a small strictly negative interval, −0.018 to −0.002 pp. The eight-candidate and all-eligible rules share a four-pixel library size, but their choice distributions differ.

We then fixed [64 more donor candidate sets](PANELS.md) without using spectral values to pick among them. Each set contains eight eligible pixels per field. The exact expectation over references was recomputed separately for each list. The original list is excluded from the counts below.

| Radar with two fields per class | Negative changes out of 64 | Minimum | Median | Maximum | Mean |
|---|---:|---:|---:|---:|---:|
| Date-matched, fields | 0 | +0.792 | +1.566 | +2.555 | +1.546 |
| Date-matched, pixels | 0 | +1.220 | +3.242 | +4.840 | +3.206 |
| Check, fields | 0 | +0.714 | +1.520 | +2.212 | +1.524 |
| Check, pixels | 11 | −0.822 | +0.556 | +1.701 | +0.515 |

Equal classes with pixel weights within class give 10 negative changes on the check pair. Independent uniform resampling of eight candidates per field would recover the all-eligible expectation when averaged over candidate sets. Our finite deterministic list need not give exactly that mean. A single fixed set can yield a different sign.

[Date-matched all-eligible bounds](results/main/uniform_summary.csv) · [Check bounds](results/hold/uniform_summary.csv) · [Date-matched panels](results/main/panel_summary.csv) · [Check panels](results/hold/panel_summary.csv)

## Budget, coverage and date controls

| Equal-field change | Main optical | Check optical | Main radar | Check radar |
|---|---:|---:|---:|---:|
| Two fields per class, eight candidates | +7.18 | +12.11 | +1.18 | +1.52 |
| One field per class | +6.48 | +12.65 | +1.44 | +1.35 |
| All four donors from a single patch | +4.94 | +9.69 | +0.74 | +1.35 |
| Last included date on each side | +10.29 | +2.30 | +0.15 | +0.52 |
| First donor date, last test date | +2.83 | +2.76 | **−0.83** | +0.46 |

Under pooled draws, just 0.499% of broad local or broad outside libraries have all four donors from one patch, versus 100% of narrow local and 0.082% of narrow outside. The [coverage control](results/main/coverage.csv) draws a single patch first. This reduces the gap changes while retaining their positive signs. The negative pixel-weighted change for the check radar data also occurs with one field per class (−0.182) and with the four donors restricted to one patch (−0.677).

The optical stacks begin in September 2018 and the radar stacks in October 2018. The first and last acquisition dates are strictly separated across each pair for each sensor. [Main dates](results/main/calendar.csv) match between tiles and [check dates](results/hold/calendar.csv) differ by up to four days at matched positions. In the main radar lag control, the broad gap is +0.308 and the narrow gap is −0.523. That opposite sign does not replicate on the other pair. The intervention changes the dates of the reference imagery. It does not establish that an operational model had access to the seasonal crop labels then.

## Scope of the evidence

The directional Arizona comparison carries over to both French pairs when equal fields are the target and a short stack is used. The magnitude varies considerably. A narrower boundary does not invariably widen a gap for a given direction, date control or weighting rule. Four tiles, two selected classes, early images and one low-budget classification rule leave substantial uncertainty about other regions, seasons, crops and models. The tiles are spatially disjoint but belong to one data collection. The many shared pixels and overlapping reference banks give no basis for treating tests as independent replications. We report no population significance test.

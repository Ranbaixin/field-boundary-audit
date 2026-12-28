# When a paired field audit changes the winner

**Ran Baixin with OpenAI Codex (GPT-6)**

## The result that did and did not transfer

With one vote per field, a local optical classifier beat its outside competitor by **2.684 percentage points** on the first pair of French tiles. Scoring all retained pixels equally gave the outside classifier a **3.192 point** lead. Neither predictions nor labels changed. On the second, geographically separate pair, the local optical classifier led under **both** weightings.

For a different question the two panels behaved similarly. Suppose a scorekeeper samples four distinct pixels per field with the same chance of review for every pixel within that field. What is the chance that local loses the narrow optical comparison? Independent simple random samples give 7.84% and 8.48% on the two panels. The stated sample counts and chances alone permit loss probabilities from zero to **92.87%** and **93.48%** respectively. The extremes allow designs with knowledge of the paired results. They measure how little the stated constraints determine about the randomization.

These statements concern fixed paired predictions in a small field study using [PASTIS-R](https://doi.org/10.5281/zenodo.5735646). They are conditional calculations. The tables contain no modeled geographic population probabilities.

## What was held fixed

We used 160 eligible fields split equally between two disjoint panels of two tiles. All four sensor and boundary comparisons within each panel reuse the same test fields. Each classifier stores one central pixel from each of four deterministically chosen donor fields, two per class. It compares meadow with soft winter wheat by nearest neighbor. The entire test field is excluded from training. A narrow boundary compares other fields in the same patch against fields in all other patches of the panel. A broad boundary compares other fields in the same tile against fields of the other tile. Calendar alignment differs between the panels. The [sampling protocol](METHODS.md) and [source notes](SOURCES.md) distinguish this fixed diagnostic from the companion study's average over many possible training libraries.

Each pixel contributes +1 if only local is right, −1 if only outside is right and 0 otherwise. We report **local minus outside accuracy**, in percentage points. Equal-field accuracy averages the within-field pixel rates. Area weighting gives every retained grid pixel the same mass.

| Comparison | First, fields | First, area | Check, fields | Check, area |
|---|---:|---:|---:|---:|
| Optical, narrow | +2.684 | −3.192 | +2.910 | +8.077 |
| Optical, broad | +0.973 | −0.516 | +2.826 | +12.858 |
| Radar, narrow | −1.085 | +0.619 | +3.308 | +7.503 |
| Radar, broad | +6.457 | −0.040 | −3.580 | −5.551 |

Signs reversed in all four first-panel comparisons and none in the check panel. The first broad radar pixel difference is only five net pixels among 12,594. The second panel contains 18,447 pixels. These are deliberately selected cases, with only four tiles in all. A local advantage, a geographic reversal and the prevalence of reversals cannot be generalized from them.

## Why the first sign changed

The first narrow optical pixel result has 1,987 wins and 2,389 losses, a net −402. The equal-field result gives each field the same total influence despite sizes from 24 to 819 pixels. Separating the four levels at which weighting can change reveals an important cancellation. In the table each entry is the change toward pixel weighting averaged over all orders of changing the four levels. Parentheses give the minimum and maximum across the orders.

| Level of weighting | First panel | Geographic check |
|---|---:|---:|
| Between tiles | +0.87 (+0.28, +1.23) | −1.26 (−1.51, −0.90) |
| Between patches of a tile | −5.69 (−6.91, −4.03) | +1.53 (−0.03, +3.14) |
| Between classes of a patch | −5.22 (−7.33, −3.56) | +3.46 (+2.30, +4.68) |
| Between fields within a patch and class | +4.16 (+3.65, +5.12) | +1.44 (+0.53, +2.63) |
| Combined | **−5.88** | **+5.17** |

In the first panel, increasing the weight of larger fields **within** each patch and class favored local in every order. The direction changed because patch and class composition outweighed this effect. The check panel gave a different sign for the class contribution in every order. These are decompositions for a specified hierarchy. The ranges capture order sensitivity, with no causal or confidence interpretation.

## Changing quotas at the same cost

Score 320 pixels while covering every one of the 80 fields. In the three unequal designs, reserve one slot per field, then allocate the remainder in proportion to unused capacities within the listed strata by largest remainders. A slot moved away from the four-per-field starting point is counted once.

| Narrow optical plan | First, moved | First, expected points | Check, moved | Check, expected points |
|---|---:|---:|---:|---:|
| Four per field | 0 | +2.684 | 0 | +2.910 |
| Allocate within each patch and class | 49 | +5.935 | 63 | +3.294 |
| Allocate within each class | 71 | +0.075 | 88 | +6.599 |
| Allocate across all fields | 76 | −1.534 | 88 | +6.745 |

The all-field scheme altered the first sign. The class-preserving scheme left a very small positive mean. Moving the same number of slots in the check panel's last two schemes gave different means. The total number moved cannot tell us the direction.

A second analysis allows the reallocation to use the known scores. The least number of moves to reverse the mean while preserving every patch-by-class total is **six** on the first panel. After five optimal moves local still leads by 0.148 points. Six turn that into a 0.345-point loss. The corresponding minimum in the check panel is **nine**. With only total size and full coverage fixed, five suffice in each panel. These are achievable worst cases, separate from the count-based rules above. At one slot per field full coverage alone fixes every quota.

## Keeping quotas and changing the draws

Return to four slots per field and the observed narrow optical pairings. With independent simple random samples, the first panel has strict win, tie and loss probabilities of 89.62%, 2.54% and 7.84%. The check probabilities are 89.13%, 2.39% and 8.48%. These values follow from exact counting of subsets.

Now preserve the full simple-random-sample distribution inside every field. Draws in separate blocks stay independent. Within each block allow any association of the draws across fields. The table reports the **largest expected downside**, the average positive shortfall in local accuracy in points, counting zero when local wins or ties. Its optimizer aligns the within-field score quantiles. We show the optimizer's loss probabilities as attainable illustrations. They need not maximize the loss probability.

| Blocks drawn independently | First, downside | First, loss at alignment | Check, downside | Check, loss at alignment |
|---|---:|---:|---:|---:|
| 80 individual fields | 0.084 | 7.84% | 0.101 | 8.48% |
| 20 patch and class combinations | 0.418 | 20.24% | 0.496 | 21.11% |
| 10 patches | 0.800 | 26.90% | 0.945 | 27.75% |
| 2 tiles | 2.788 | 38.83% | 3.069 | 39.06% |
| 1 panel | 4.473 | 44.97% | 4.868 | 41.26% |

Relaxing the within-field law further, retain just four distinct pixels and the fixed inclusion chance $4/n_i$ for each pixel. Expected downside can now reach **8.316** and **9.051** points. The sharp strict-loss intervals in this larger class are **[0%, 92.87%]** and **[0%, 93.48%]**. The law achieving a tail endpoint can differ from the one maximizing expected shortfall. At the other extreme a single law minimizes every convex penalty on the total signed score. It uses only 8 and 9 net wins in the first panel, or 9 and 10 in the second. Those outcomes have zero downside.

Every law in these comparisons retains the same mean within a panel. The high maxima require strong coordination. An observed spatial pattern of errors does not establish such coordination in an audit. The score-aware extremizers quantify uncertainty about the sampling rule and provide no justification for choosing test pixels after seeing who wins.

## The cost of losing paired information

In the first narrow optical comparison local makes 4,421 errors and outside 4,019. Their intersection is 2,032. Holding the separate field error counts fixed allows intersections from 1,911 to 2,087 in aggregate. The corresponding values in the second panel are 2,210 to 3,461, with 2,882 observed. Moving between these endpoints leaves every fixed-quota mean unchanged.

| Intersection | First, independent loss | First, independent downside | Check, independent loss | Check, independent downside |
|---|---:|---:|---:|---:|
| Smallest | 9.97% | 0.121 | 12.78% | 0.193 |
| Observed | 7.84% | 0.084 | 8.48% | 0.101 |
| Largest | 7.14% | 0.074 | 4.92% | 0.046 |

A smaller intersection increases or preserves expected convex loss by a mean-preserving spread. Strict loss happens to follow the same order here. A [five-pixel example](results/overlap-example.csv) disproves that ordering in general. The comparison concerns overlap **between the two predictors' mistakes on the very same test pixels**. We varied neither the training footprint nor spatial spacing.

## Where integer feasibility mattered

A check using just the expected score within a proposed success event can be too optimistic. A replacement from −1 to +1 skips an integer. The [mathematical note](THEOREM.md) derives a parity correction and exact algorithms, including a common least-dispersed law for all convex penalties. It also gives a four-row example where unequal inclusion probabilities require care even in the treatment of the two score-zero rows.

- Across 864 upper tail calculations on whole panels, including weak thresholds and alternative error intersections, the correction never tightened the bound.
- Across 2,880 smaller calculations at patch and patch-by-class scales the correction tightened 11 bounds in the first panel and 14 in the check panel. All used one sampled pixel per field. The largest decreases were 7.63 and 21.39 **probability percentage points**. These are counts of calculations, with repeated groups and related thresholds.
- Of 720 smaller minimum-variance calculations, five could not attain a total confined to the nearest two integers. In two first-panel cases both signs were unavoidable for any law. The [independent exact program](CHECKS.md) checked all 3,600 local optima.

These local checks and the block scenarios were added after seeing the first panel. The fast algorithm and least-law extensions followed the two-panel calculations. [Design history](CHECKS.md) records this sequence.

## Implications for reporting

Specify who receives weight, the number of pixels per field, how draws in different fields are linked and which pixels both predictors got wrong. A reader can reconstruct the mean from the first two items and the separate field error rates. For the distribution of the paired score, the same information can permit widely divergent conclusions. A field study with independent randomization can report its own design distribution. A study with unknown dependence can state the sensitivity interval and the assumptions needed to make it narrower.

The strongest empirical negative result is the lack of transfer of all four field-versus-area sign reversals. These two deliberately selected panels, with small fixed training libraries and only two crop classes, offer no estimate of the frequency of such reversals elsewhere. The four comparisons reuse each panel and should not be counted as independent replications. The calculations support a finite design audit and a mathematical statement about achievable score laws. They do not assess a production crop map.

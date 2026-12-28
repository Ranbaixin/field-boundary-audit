# A finite audit of competing map predictions

Ran Baixin with OpenAI Codex (GPT-6) · 28 December 2026

This local protocol precedes access to either panel of B19 joint predictions. The sibling study's design and preliminary counts of eligible fields are known. So are the Arizona findings and the earlier studies on group reweighting, boundary effects and spatial clustering. This protocol has no public registration or external time stamp. It changes no modeling decision in the sibling study.

## Scope and question

Take the separate deterministic two-reference-parcels-per-class diagnostic in the sibling PASTIS-R study. The original source is [Sainte Fare Garnot and Landrieu, PASTIS-R](https://doi.org/10.5281/zenodo.5735646). The sibling plan digest is `806cf2e1c39d51c8c591ac99af86349de98b8d714914df1e1103b5c77f197b30`. It specifies four tiles, five patches per tile, two classes and four whole fields per patch and class, each with at least eight pixels. Each test field is omitted from training. Only anonymous aggregates are used here.

Does the same paired map comparison have a stable sign when an audit scores a fixed number of distinct pixels in every field? Is sign uncertainty caused by field weights, by sampling dependence, or by how often the two predictions fail on the same pixels? The uncertainty concerns a hypothetical audit of these fixed predictions. The supplied labels are treated as fixed throughout.

Analyze the main pair before the held geographic pair. Inspect the paired table for the second set only after saving hashes of the primary outputs. Use `optical` and `radar` under both the narrow and broad neighborhood definitions. The first description concerns narrow optical at four audited pixels per field. Report all signs and unresolved cases. The two other timing conditions per sensor, if available, are reserved for possible extensions. The two sensors, two neighborhood definitions and many budgets reuse the same labels.

Score each pixel +1 if only local is correct, −1 if only outside is correct, and zero otherwise. The same sampled pixels score both predictors. A win is a strictly positive sum, a loss strictly negative. A tie stays a tie. Compute the two marginal error counts, common errors, equal-field and pooled-area contrasts. Report the amount of genuine paired information in the disagreement counts. A field's size is the number of retained equal-grid cells, not an external cadastral area.

## Which weighting change moves the mean?

Construct the balanced sampling tree from tile to patch to class to field. Compare equal probabilities among children and probabilities proportional to counts of descendant pixels. Equal choices at all four levels produce equal field weights. Area choices at all levels produce equal pixel weights. Compute all 16 mixed contrasts to attribute the difference to the four levels, averaging the 24 orders of changing them. Report the range of a level's change over these orders. This is descriptive accounting. There is no privileged order or causal interpretation.

Audit every field without replacement. Budgets are one, four and eight pixels per field on average. At one per field there is a single design. At four and eight use each of these allocations, keeping exactly the same total number of rows and covering every field.

- Equal quotas.
- Reserve one row per field. Within each patch and class independently, allocate remaining slots proportionally to remaining capacities.
- Do this within each class across all patches.
- Do this across the whole panel.

For these three allocations use largest remainders, breaking ties by the fixed anonymous field order common to the sensors and neighborhood comparisons. A capacity is the number of remaining distinct rows. These are scoring weights, with no inverse-probability correction. State each estimand. For equal quotas also compute the least number of slots that must move to permit a strict expected reversal with every field still covered, both globally and preserving each patch-by-class total. Keep the fitted predictors and the entire potential test frame fixed.

## Sharp probability and loss limits

For given quotas $q_i$ and field sizes $n_i$, retain only the assumptions that a realized audit takes exactly $q_i$ distinct pixels of each field and every pixel has marginal inclusion $q_i/n_i$. Arbitrary dependence within and between fields is allowed. Compare this with an explicit design that takes independent simple random samples without replacement in every field. Calculate the latter's strict win, strict loss and tie probabilities and its expected positive and negative score parts by exact convolution. For the larger class of audit laws seek sharp lower and upper probabilities of strict wins and strict losses, and the largest expected positive or negative part of the signed score.

For each proposed event mass, the marginal requirements impose lower and upper bounds on the amount of each outcome type in the event. Test a greedy filling in decreasing score order within each field. An integer score cut can fail even with sufficient expected score because a replacement from −1 to +1 changes the score by two. Use a parity-sensitive integer-hull argument via capacitated b-matching or an equivalent proof, and a two-state dynamic program to handle the parity restriction. Seek exact rational answers, with no numerical LP in the primary computation. Cross-check sharp bounds against independently enumerated small designs, including nongeneric cases where the continuous answer fails. Document any unresolved bound.

## Dependence of the two model errors

Keep both per-field error counts fixed. Compare the observed joint table with maximal and minimal possible overlap of the errors inside each field. Changing these overlaps leaves every fixed-quota expected score unchanged. Determine its effects on the paired sample variance and the expected wrong-sign score under independent stratified sampling, and on the sharp worst-case expected loss. Treat changes in pairing as hypothetical rearrangements. They do not describe new predictions. Check whether strict reversal probabilities can behave differently from the expected magnitude. Report a synthetic example or a negative result. Do not interpret error overlap as a shared training footprint.

## Evidence and scope

Compare the approach to object versus area weighting, SOAK, balanced sampling, extremal dependence bounds, and capacitated matching. The projection onto fixed label budgets in the earlier acquisition study and the fixed-score geographic partitions in the cluster study address different questions. No new fitting or publication is intended. Preserve complete code, hashes, tests, numerical checks, anonymous summaries and mathematical arguments. No source imagery, parcel-level results, raw labels, model predictions, coordinates, original IDs or fitted sampling laws will be in the release candidate. Do not infer spatial independence, field prevalence outside these panels, model generalization or individual causes from this experiment.

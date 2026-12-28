# How the finite comparison works

## Which patches can participate?

The [plan](PLAN.md) defines two pairs of French Sentinel tiles. Here a patch is a 128 by 128 subimage. A tile contains hundreds of patches. Our two comparisons use 10 patches apiece, one per published fold in each tile. Every selected patch has four meadow and four soft winter wheat parcels. We fix the same fields for every model variant within its pair. The five fold labels help spread the selection. We do not reproduce the official five-fold task.

First remove raw nonzero parcel IDs that occur in any other patch, touch the outer pixel frame, have multiple labels in the same patch, or have fewer than eight pixels. Restrict the remaining parcels to labels 1 and 2. A patch must have at least four of each. [Support](results/main/support.csv) shows the number eligible per fold. All four tiles have support, but one fold in T31TFJ allows only a single patch. The [selection code](sample.py) starts in the least supported fold. For the next fold, in order of increasing support, choose the candidate with greatest minimum squared center distance to earlier choices within this tile. Resolve initial and exact ties by the hash order in the plan. Select four fields per class by a separate fixed hash.

The metadata coordinates are in EPSG 2154. The distance from a patch center to its farthest corner gives a disk enclosing its entire quadrilateral. Subtract both radii from the projected center distance to lower-bound the footprint gap. All 190 selected pairs have positive bounds. The [geometry table](results/main/geometry.csv) groups these by tile and displays minima to 0.01 m. The minimum across patches exceeds 41.5 km. The paired tiles have gaps above 429.7 km in the first pair and 414.8 km in the check pair. These are conservative bounds for the selected footprints in projected coordinates. The procedure gives neither random spatial sampling nor independence.

## What information can the model use?

Class labels enter the quota design and scoring. The classifier sees the squared Euclidean distances from one target pixel to the stored donors on each indicated channel stack, with no region, fold, ID, coordinate or time feature. The feature values are the released values. The [format record](FORMAT.md) describes exact integer scaling and array checks. The target field is never in its reference library. A parcel in the same patch can be spatially close. This is a conditional comparison of a local labeled library with a remote one.

For each patch the first three optical frames supply 30 coordinates. The first four descending radar frames supply eight coordinates from VV and VH. We use no fusion, selection by cloud appearance or normalization. In single-date modes, the same test observations always come from the final included date for that sensor. Donors come either from that date within their patch or from the first included date. Each pair passes the strict cross-patch check that the latest first date precedes the earliest last date. The check pair has offsets even in the matched-position control. Both modes assume a pre-labeled library, with no claim that a seasonal label was available at its acquisition. The dates belong to a single early season. They cannot establish year-to-year performance.

## A fixed test, two boundaries

For each target field let A denote its own patch except that field, B the other four sampled patches of its own tile and C all five sampled patches of the other tile in the pair. Let R(S) denote expected classification error in a bank S for the same test distribution. A positive gap means the local bank fares better. In the broad comparison both A and B are local. In the narrow comparison only A is local.

    broad  = R(C)  − R(AB)
    narrow = R(BC) − R(A)
    change = narrow − broad = [R(AB) − R(A)] + [R(BC) − R(C)]

Here AB and BC are unions of disjoint banks. Both sides change when the boundary moves. Reporting the two terms avoids attributing everything to a longer distance. This is a simultaneous subdivision of each tile into its five sampled patches. It is not a comparison of two government boundary releases.

The pooled design independently samples k distinct fields per class, uniformly without replacement, with k = 2 for the primary analysis. One pixel per chosen field enters the library. Draw it uniformly from a fixed set of eight within that field. The spatial-center control uses one nearest-to-centroid pixel, with the smallest row-major index breaking ties. Each comparison retains the same number of stored references, class quota and scored pixels. Field selection, labeling effort, feature extraction and geographic coverage need not cost the same. The additional one-patch design first selects a patch uniformly from the bank, then both classes from that patch. This is different from conditioning a pooled draw on co-location, because the home patch has one field excluded.

## Integer computation

For a given target pixel, bank and class, give a candidate pixel positive integer mass. Independent draws from each chosen field use its masses divided by their common sum M. In the primary design M is 8, with unit mass per candidate. With the center control M is 1. For threshold t let s_i be the total mass in eligible field i with squared distance strictly greater than t. The mass of draws with every candidate beyond t equals

    E₁ = Σᵢ sᵢ
    E₂ = Σᵢ<ⱼ sᵢ sⱼ.

The second expression enforces distinct fields. Before seeing any distance, the class has total mass choose(number of fields, k) × Mᵏ. A deletion of mass h in field i reduces E₁ by h and E₂ by h(E₁ − sᵢ), using the pre-deletion values. Remove all equal-distance events before evaluating losses. For each class, the reduction L in Eₖ over the whole tied block is the mass with minimum exactly at that distance. Denote the remaining mass of the correct class by T. Then

    twice error mass added = L_wrong × (2 T + L_right)
    tie mass added         = L_wrong × L_right.

Draws for the two classes are independent. This counts a cross-class tie at half loss. Sum across distinct distances and across all target pixels in one field. Divide twice error mass by twice the product of class masses times the field's pixel count. [count.cpp](count.cpp) shares one increasing-distance sweep across 15 banks. Distances and primary counts fit signed 64-bit integers. [tables.py](tables.py) computes target weights and all risk summaries with rational arithmetic before display. Half the sum of the four class-tie probabilities bounds the effect on change of altering the rule for those ties.

### Checks with a different counting order

[crosscheck.py](crosscheck.py) recomputes distances by norm and inner product. It orders candidates from farthest to nearest. For k = 2 a candidate completes as many class pairs as there are earlier same-class candidates on **different** fields. The cumulative count of completed correct-class pairs supplies its opponents when a wrong-class pair completes. For k = 1 each candidate is a completed draw. Sweep with the wrong class first within equal distance to count strict losses and last to include tied losses. Their sum gives twice loss and their difference gives ties. This independently recomputes all 115,200 integers across the two pairs, including both quotas, six date or sensor modes, two candidate rules and the 15 banks. Input parsing, field selection and matrix construction are shared. Twenty synthetic examples and local-bank data for the first target of each pair and mode also undergo explicit enumeration. A failing synthetic case in development exposed a reversal error in within-field ranks for this verifier. After correction, both sweeps and enumerations agree. No primary count or comparison changed.

## Allowing every donor pixel

[ALL_PIXELS.md](ALL_PIXELS.md) was added after the primary results. For a field of n pixels let M = 2²³ and r = M mod n. The first r pixels receive one extra mass unit above floor(M/n). Each field still has total mass M. The [weighted sweep](weighted.cpp) uses unsigned 64-bit state and unsigned 128-bit loss totals. With at most 36 fields per class, the largest two-field class mass is 630 M², below 2⁵⁶. Even an entire 16,384-pixel patch yields twice loss below 2¹²⁸. The [driver](wide.py) also checks the actual maximum, includes a direct unequal-field enumeration, and recomputes the original capped results at the larger scale.

The true uniform distribution differs from that proxy by total variation r(n−r)/(nM) in this field. This follows by summing the positive mass differences among the first r pixels. For fixed selected fields, couple each pixel choice with a uniform one. A union bound on any mismatch also bounds the change in expected loss, since losses lie in [0,1]. The class selection includes each eligible field with probability k divided by its class pool size. Summing the individual bounds with those inclusion probabilities gives a bank bound for the entire field. Average with the target weights. Add the four bank bounds for a bound on change. [full_tables.py](full_tables.py) displays lower and upper endpoints rounded outward using integer arithmetic. These intervals concern discretization alone.

If each fixed eight-pixel set were independently and uniformly resampled without replacement on each training field, averaging that procedure would equal the true uniform donor calculation. Every one of n pixels has inclusion probability 8/n and conditional selection probability 1/8. Independence across selected fields gives the required product distribution. This expectation identity does not force any one fixed candidate list to have the average sign. [PANELS.md](PANELS.md) describes 64 further deterministic rank lists for each radar pair. Only index 0 reproduces the predeclared rule. We do not treat different hash lists as independent regional experiments.

## Which targets receive more mass?

Uniform field weights give equal class and patch masses here. Uniform pixel weights give a field mass proportional to its count n. Class-balanced pixel scoring gives each class half of the mass and uses counts within class. [WEIGHTS.md](WEIGHTS.md) defines an exploratory accounting through equal patch-by-class cells, followed by changing class or patch totals in either order. Each step is a difference of linear weighted means. The contributions depend on the route. For a difference between weights w and v, the proxy radius is Σᵢ |wᵢ−vᵢ| bᵢ with field radius bᵢ. For a straight mixture of equal fields and pixels, let F and P be the endpoint changes. The zero, when they have opposite signs, lies at pixel weight F/(F−P). In the bounded case all four corners of the two endpoint intervals give conservative extrema because the ratio varies monotonically with each endpoint while their signs stay fixed.

A deletion removes one patch, or in the later check one field, from **scoring only**. The remaining weights are normalized under their original scheme. All training comparisons for the retained fields are unchanged. The reciprocal of the sum of squared field masses describes the concentration of pixels. It is not a count of independent observations.

# Evidence, related results and scope

## Data and companion analysis

The public source is [PASTIS-R, Zenodo record 5735646](https://zenodo.org/records/5735646) by Vivien Sainte Fare Garnot and Loic Landrieu, [DOI 10.5281/zenodo.5735646](https://doi.org/10.5281/zenodo.5735646). Its record identifies the dataset as [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). A [local metadata check](checks/upstream.log) records the public DOI, license identifier and provider checksum from the companion's cached Zenodo metadata. We credit the data creators for the images and annotations. Our contribution uses derived counts. No endorsement is implied.

The fixed predictions come from Ran Baixin with OpenAI Codex (GPT-6), *Geographic boundaries and the choice of fields and pixels*, local study B19. We use only the two deterministic prediction tables out of this companion study. There is no separate acquisition of images here. B19 retrieved 46 byte ranges from the 53,695,489,854-byte ZIP and retained their checksums. We rely on those range checks. We make no whole-archive verification claim. B19 describes an unresolved difference between the dataset description and several archive-wide definitions of the object count. Every denominator here uses the 160 selected fields, never a nominal total over France.

The following SHA-256 values identify the exact inputs and companion source version.

| Item in companion package | SHA-256 |
|---|---|
| `SHA256SUMS` | `47323939241cc04e4f2310923f9ccf81f0ba96237431a3a551d5b22a1ef87fa6` |
| `PLAN.md` | `806cf2e1c39d51c8c591ac99af86349de98b8d714914df1e1103b5c77f197b30` |
| `archive.py` | `1237565a87aaadc4e39d45161700886be05093d9386c3aa6d73ba8b92e550245` |
| `sample.py` | `ecdf29a78864a6d808db8c7f3b339dac9c63b86ff2c244cd03f7bf7a52e72b3c` |
| `audit.py` | `01b273243e984742cf65fe95fba554b696b3527f89e7a7a7bfa3e76ab673f728` |
| `results/main/joint.csv` | `0288ee762134d0701d176b56f72c45e46b6200d6693f90f4c9f9ebf4028e32f9` |
| `results/hold/joint.csv` | `3c036b22ea88d455f5c238c8c1264ac3b750c36e0726b6c9d43c150d38f2b504` |

The companion archive and an environment with its numerical dependencies are needed to rebuild the two inputs from public imagery. In the companion directory, with fresh output locations, the commands are

    python3 -IB run.py --fetch ../inputs
    python3 -IB audit.py ../inputs ../reconstructed/main main
    python3 -IB audit.py ../inputs ../reconstructed/hold hold

The first command also verifies the companion's basic analyses. The last two regenerate the deterministic paired counts using the cached ranges. Run the [verification commands](README.md) here on the two reconstructed files. [run.py](run.py) requires exact input hashes. The companion package is a dependency, and no separate public availability of that package is asserted in these local notes.

## Closest comparisons

**Estimands and geographic transfer.** [Good Practices for Object-Based Accuracy Assessment](https://www.mdpi.com/2072-4292/9/7/646) explicitly distinguishes count and area weighting of objects. The [UN crop-map validation handbook](https://fao-eostat.github.io/UN-Handbook/th_validation.html) gives broader context on design and reference sampling. [Hocking et al., SOAK](https://doi.org/10.1002/sam.70055) compare predictors trained within and outside specified subsets and on their union. These ideas motivate the empirical contrasts. Equal-field accuracy here is a mean of within-field pixel accuracies. We never convert an entire parcel to a single predicted label. The weighting decomposition applies [Shapley's average marginal contribution](https://www.rand.org/pubs/papers/P295.html) to four specific levels of a fixed tree.

**Balanced designs.** [Chauvet](https://www150.statcan.gc.ca/n1/pub/12-001-x/2009001/article/10888-eng.pdf) discusses stratified balanced sampling. [Tillé's account of the cube method](https://www150.statcan.gc.ca/n1/pub/12-001-x/2011002/article/11609-eng.pdf) discusses balancing constraints, inclusion probabilities and rounding. [Tillé and Rivest](https://doi.org/10.1093/biomet/asaf058) study exact balance through integer sampling polytopes, including conditions involving total unimodularity. Here fixed-size strata are compulsory and one extra signed score can induce a determinant of two, already for columns $(1,1)$ and $(1,-1)$. A parity fee quantifies the obstruction even when exact balance is impossible. The least-law theorem also handles noninteger expected totals.

**Matching and integer feasibility.** The proof uses the capacitated matching hull due to Edmonds and Pulleyblank, as stated by [Letchford and Theis, equation (4)](https://www.lancaster.ac.uk/staff/letchfoa/articles/2008-bmatching.pdf#page=1). The matching hull and general blossom separation are established results. Our reduction specializes them to disjoint fixed quotas and a single ternary score. The resulting cut check has two parity states. This structure supports a grouped tail algorithm, a least-dispersed law and a clipping rule for unequal inclusion rates.

**Dependence and convex order.** [Padmanabhan et al.](https://arxiv.org/abs/2109.01591) study extremal probability bounds under marginal information in combinatorial optimization. [Wang and Wang](https://sas.uwaterloo.ca/~wang/papers/2015Wang-Wang-MOR.pdf) study when prescribed marginal laws allow a constant sum. [Jakobsons, Han and Wang](https://www.math.uwaterloo.ca/~wang/papers/2016Jakobsons-Han-Wang-SAJ.pdf) give lower bounds for aggregates under uncertain dependence. With fixed complete within-field distributions the maximum for convex loss uses classical [comonotonicity](https://doi.org/10.2143/AST.32.1.1015). When only the quotas and individual inclusion rates are fixed, the field totals' marginal laws can themselves vary. The [three-point minimum and five-row counterexample](THEOREM.md) refer to this larger, constrained set of joint laws. A single design attaining all convex maxima need not exist in that set.

## Distinguishing the studies

The companion work averages over training reference choices and examines sensitivity to changing the donor library, field versus pixel scoring and other training rules. This follow-up takes its separate deterministic diagnostic and studies which **test rows enter the score**. The two panels use exactly the same field populations as the companion. They must not be counted as new independent datasets.

Earlier work in this series assigned training opportunities across acquisition groups, compared near and distant predictions at cloud boundaries, or changed geographic clusters in summaries and resampling. Here each realized audit must select a fixed number of distinct test rows in **every** group. The sharp event and convex-order calculations retain every row's inclusion probability. They describe finite-population sampling with compulsory quotas. A bootstrap or reassignment of training locations imposes different restrictions.

The reviewed work establishes the underlying evaluation concepts, balancing ideas, matching theorem and convex-order tools. We propose the explicit reductions and their numerical audit as results to examine. This comparison is selective. It establishes neither priority nor external validation.

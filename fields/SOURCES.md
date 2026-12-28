# Data credit and related comparisons

## Data and terms

We used the single [PASTIS-R v1 archive](https://doi.org/10.5281/zenodo.5735646) by Vivien Sainte Fare Garnot and Loic Landrieu. The [Zenodo record](https://zenodo.org/records/5735646) identifies the data as [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We inspected the public metadata and downloaded byte ranges on 28 December 2026 UTC. The provider reports a 53,695,489,854-byte ZIP file with MD5 4887513d6c2d2b07fa935d325bd53e09. We have no independent checksum of the complete ZIP. [ranges.csv](ranges.csv) lists our SHA-256 digests over 46 specific ranges totaling 49,934,569 bytes. The source DOI identifies the underlying dataset only. Our analysis has no external evaluation or registration.

The [source project](https://github.com/VSainteuf/pastis-benchmark) credits CNES processing for THEIA with Copernicus data and algorithms from THEIA's Scientific Expertise Centres. The [French land parcel register](https://www.data.gouv.fr/fr/datasets/registre-parcellaire-graphique-rpg-contours-des-parcelles-et-ilots-culturaux-et-leur-groupe-de-cultures-majoritaire/) is credited to IGN. This study contains modified Copernicus Sentinel data (2018) in the form of derived statistics. We selected masks for two cover classes, sampled fields and pixels, compared models and aggregated their errors. The package contains original analytical code and derived counts. It omits imagery, masks, original parcel identifiers, coordinates and fitted prediction arrays. Public archive member identifiers in the input manifest are necessary for reproducibility. Field numbers in the results are deterministic within-pair indices. A person rerunning the selection on public data can reconstruct their meaning.

- Sainte Fare Garnot and Landrieu, [Panoptic segmentation of satellite image time series with convolutional temporal attention networks](https://arxiv.org/abs/2107.07933), ICCV 2021, describe the original agricultural benchmark. Its [project page](https://github.com/VSainteuf/pastis-benchmark) specifies 2,433 patches of 128 by 128 pixels at 10 m, with five supplied folds, 18 crop categories, background and void.
- Sainte Fare Garnot, Landrieu and Nesrine Chehata, [Multi-modal temporal attention models for crop mapping from satellite time series](https://doi.org/10.1016/j.isprsjprs.2022.03.012), ISPRS Journal of Photogrammetry and Remote Sensing, 2022. This [study](https://arxiv.org/abs/2112.07558) extends the original data with aligned radar. [IGN's description of this extension](https://huggingface.co/datasets/IGNF/PASTIS-HD/blob/main/README.md) documents VV, VH and their ratio. We used the first two radar channels in descending passes only. [TorchGeo's label order](https://github.com/torchgeo/torchgeo/blob/main/torchgeo/datasets/pastis.py) supports class 1 for meadow and class 2 for soft winter wheat. The pixel class comes from the first TARGET layer. Neither the HD imagery nor TorchGeo software enters the calculations.

### Counting fields

The project description reports 124,422 parcels. Our [archive count](results/identity.csv) and [code](identity.py) separate several concepts across the 2,433 metadata patches. Per-patch counts count one fragment when a given nonzero parcel ID occurs in one patch. The raw data contain more than just labeled crops.

| Quantity in these arrays | Count |
|---|---:|
| Sum of the metadata field N_Parcel | 152,397 |
| Nonzero instance indices counted within each patch and summed | 149,534 |
| Nonzero parcel IDs counted within each patch and summed | 149,534 |
| Distinct nonzero parcel IDs across all patches | 148,510 |
| Fragments with code 0 (background) | 27,666 |
| Fragments with code 19 (void) | 35,917 |
| Fragments with codes 1 through 18 | 85,951 |
| Distinct nonzero parcel IDs with at least one crop-class pixel | 85,951 |

All 20,114,998 pixels with codes 1 through 18 have a nonzero parcel and instance index. No raw nonzero parcel ID has multiple classes within one patch. Each repeated ID occurs in two patches within the same tile. Of 1,024 repeated IDs, 328 have no crop-class fragment and 696 have one. Zero have two such fragments. We discard all 1,024 before selection. The reported 124,422 cannot be recovered from the displayed count definitions alone. We leave that convention unresolved. The denominator of every risk here follows recorded pixel masks and their verified identities.

## Closest comparisons

| Evidence | Existing comparison | What this analysis asks |
|---|---|---|
| [Hocking and colleagues, SOAK](https://doi.org/10.1002/sam.70055) and [Arizona Trees 3](https://www.openml.org/d/47151) and [4](https://www.openml.org/d/47152) | Within-subset and outside-subset evaluation, including multiple regional partitions of the same Arizona data | Does an analogous change of regional boundary matter for fixed French farm fields when exactly two fields per class supply one reference pixel each? |
| [Cui and colleagues, STAR](https://www.sciencedirect.com/science/article/pii/S0924271626004508) | Four-region PASTIS generalization with a region left out and the other three used for training | For each held-out field, what happens if the four other sampled patches in its own tile move between two otherwise specified donor pools? |
| [Sainte Fare Garnot and colleagues](https://doi.org/10.1016/j.isprsjprs.2022.03.012) | Optical and radar fusion for classification and segmentation | How does the same geographic rule behave separately under two short acquisition sequences? |
| [UN handbook on crop-map validation](https://fao-eostat.github.io/UN-Handbook/th_validation.html) | Validation design, reference sampling and target accuracy | How does an explicitly selected finite comparison change when fields, pixels or classes receive equal mass? |

The preceding local Arizona experiment gave a change of about +20.54 percentage points on southern targets in a four-reference design. That result motivated our directional check. It was known when the design was chosen and is not a score of the SOAK authors. We used no Arizona data here. A field in one of four French tiles differs from an Arizona land-cover polygon. We also used two disjoint pairs of tiles and different features. Similarity of direction does not transfer an effect size.

Prior work establishes regional validation and crop transfer. Our contribution is a controlled case where training candidates and test weighting can interact, with explicit integer counts, a separated check pair and bounded error for an all-pixel comparison. We make no priority claim. We intentionally used these two well-supported classes and small libraries. We cannot compare our descriptive error rates directly with leaderboard segmentation scores.

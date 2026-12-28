# Follow-up on the weighting contrast

Both pairs of primary estimates are known. The all-donor sensitivity has been started and its summary has yet to be read. The original primary and hold analyses are unchanged.

For each of the three pooled donor rules (eight candidates, spatial center, all pixels) and both quotas, interpolate between equal fields and equal pixels. Describe a sign change by its zero crossing if one exists. Distinguish three weighting steps. Start with uniform fields. Give pixels equal weight within each of the 20 patch-by-class cells and preserve equal total cell mass. Next, give pixels equal weight within class while preserving equal class mass. Finally, give all pixels equal weight. Report the contribution at each step and repeat the last two steps in the opposite nesting order. This is descriptive accounting, with no causal or sampling claim. Report concentration of scored pixels. Include deterministic rounding bounds for the all-pixel donor sensitivity.

The original deletion plan covers dropping one patch from scoring. For the four-pixel pooled library, also report the range from dropping one field from scoring at a time. Keep training unchanged. A single changed weight or target set can expose a fragile direction even when a two-tile aggregate looks clear.

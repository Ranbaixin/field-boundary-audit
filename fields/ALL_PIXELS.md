# Follow-up after both geographic pairs

The predeclared eight-candidate design and the fixed center control do not agree on the direction of the radar gap change under pixel scoring on the geographic check pair. The mask and test populations are fixed throughout. We now test the within-parcel sampling convention directly. This is an exploratory sensitivity analysis designed with knowledge of both main and check-pair results.

Keep the same 160 field masks, banks, quotas k=1 and k=2, optical and radar time stacks, and pooled sampling. Extend the set of eligible donor pixels in each available field to every observed pixel. This is the within-field draw convention of the Arizona analysis. It does not alter which fields were selected. Test each pair, tile and scoring weight as in the original work. Also record changes when one patch is removed from scoring only.

For n pixels put M=2²³ equal mass units on each field. Give every pixel the integer quotient of M by n. Give one further unit to each of the first r pixels in row-major order where r is the remainder. Use exact integer counts and half credit for class ties. For the unrounded uniform within-field law, bound each field's total variation distance from the integer proxy by r(n−r)/(nM). Add the bounds of the selected fields and average over the uniform field subsets. Add the four resulting error bounds for a difference of two gaps. Preserve the interval even if a result is close to zero.

Validate the counting implementation against the earlier eight-candidate calculation and a small direct enumeration with unequal field sizes. Keep the same acquisition dates. No new data, candidate tuning or commercial services are needed.

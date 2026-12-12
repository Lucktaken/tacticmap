# Offline software schema 1.0.0

Software version 0.2.0 packages accepted research version `2.0.0-research-review`, research commit `5e7ab76` and accepted report commit `3830bfc`. Runtime compatibility is explicit: a missing/unsupported schema or wrong bundle SHA-256 fails before a query.

## Profiles

The logical identity is `(provider, competition_season, cohort_id, population_kind, coach_filter, period_selection, context, aggregation, representation, model_version)`. Club IDs begin `club:`; other cohort IDs identify verified coach spells. A profile also includes match count, first/last dates and D01/D02 source reference. Unknown coach appearances remain in club samples but are excluded from verified-spell samples.

`values[feature]` contains `value`, `numerator`, `denominator`, `valid_matches`, `low`, `high`, `missing_reason` and `uncertainty_scope`. JSON null means unavailable or not estimated, never zero. The feature dictionary supplies units, operational definition, denominator population, source IDs and construct limits. Rate numerators are counts; per-100 rates multiply count/denominator by 100. Defensive-action medians, widths and progression medians retain population counts without exposing locations. No per-feature pooled intervals were fitted; their null intervals are labeled accordingly.

The default representation is `raw_pooled`, aggregation `pooled_sufficient_statistics`. Its pooled ratios and locations reproduce the accepted research. Training club profiles also contain `club_mean_representations` for `raw_16`, `possession_adjusted_15` and `context_adjusted_15`, aggregation `mean_match_features`. These are taken directly from the accepted club-unit CSVs. Adjusted values are unstandardized residuals in original feature units. They are not portable to coach subsets, single matches or later/full periods by changing a selector. The saved model scales standardize them only for prototype diagnostics.

## Other objects

- `axes`: complete-season pooled recovery/action summaries under fixed saved training references, with separate marginal intervals, matched sample kind, modal-quadrant frequency and explicit boundary mass. Four quadrant frequencies plus boundary equal one. Confidence intervals are conditional fixture resamples; frequencies are not posterior probabilities.
- `cluster_models`: saved feature order, OLS target/context imputation, coefficients, scaler means/scales, medoid clubs/prototypes, original groups, prototype groups and model unit. Keys are local to provider/representation/algorithm. Training assignment fidelity differs from unseen-period validity. No new-period assignment or v1 support threshold is supplied.
- `historical_guardiola`: the only permitted cross-provider profile pairs, on the five screened fields, full verified-spell samples and marginal saved difference intervals. `historical_core`: the two same-provider original later-period pairs. Reversing a comparison reverses delta and interval endpoints. Other supported same-provider comparisons have null difference intervals.
- `classification`, `paired_classification`, `reliability` and `permutation_importance`: saved performance/uncertainty diagnostics, not runnable identity models. The product offers no live prediction, so metadata-only forests are not represented as executable models and no pickle is required.
- `policy_interface`: version 1.0.0 describes future state/action/player/opponent/profile inputs and action-score/movement-target outputs. `estimated_coach_controls` is empty and status is `unestimated`. It creates no implied mapping from event rates to intent or an executable named-coach controller.

## Distribution integrity

`demo/manifest.json` pins bundle SHA-256, producer hashes and every source input hash. `software/release_manifest.json` pins the portable ZIP and embedded HTML plus each distribution file. The HTML is generated from the same verified JSON in the Python runtime; it never fetches data or code. Its security policy disables connections and external assets. JSON embedding escapes less-than signs to prevent a source string from terminating the script element. Research provenance URLs are user-initiated links.

# Stage two: inspectable tactical research software

Status: handoff specification, not an implemented interface. This stage follows acceptance of the revised research content in PR18. Stage-two changes need separate author approval before merge. The proposal and archived v1 report/video remain unchanged.

## Product objective

Let a user inspect what the event data support about a team, season and verified coaching spell without downloading every raw match or retraining a model. The software should make measurements, learned patterns, uncertainty and extrapolation visible. The longer-term football-game objective requires a further policy/behavior layer; descriptive profiles and club recognition do not supply a validated game controller.

The first software version is a research explorer with a small local data bundle and an optional full reproduction path. A static HTML view and lightweight profile command are possible implementation choices from the author review. Their exact layout and framework are intentionally left for stage-two implementation.

## Research objects the software must preserve

| Object | Meaning | Required context |
|---|---|---|
| Observable profile | Counts/locations summarized into interpretable rates | Provider, competition-season, team, recorded coach filter, dates, opportunity counts, aggregation and missingness |
| Conditional profile | Observable variation remaining after a saved training nuisance regression | Adjustment covariates, coefficients, training reference and limits; possession itself can be tactical |
| Learned group | Training club-profile grouping and medoid assignment | Representation, scaling, training population, K selection, stability and null diagnostics |
| Descriptive axis | All-season recovery/action summary under fixed training cutoffs | Raw/adjusted definition, counts, bootstrap scope and separate intervals; no predictive-validation label |
| Predictive diagnostic | Club-identification scores from chronological held-out matches | Training-only inner selection, identical cases, baseline, paired intervals and exploratory status |
| Behavioral control | A separately identified mechanism used by a simulator | Units, estimator, data/coach linkage, support and trajectory validation; unsupported values remain null |

Continuous profiles are the primary software representation because the unit-aligned adjusted groups have weak resampling stability. Group IDs are local to a provider, representation and fitted model. Neither group IDs nor predicted club identities may be displayed as verified tactical-school labels. A selected K=2 is a candidate description rather than proof that two discrete tactical styles exist.

## Small-bundle boundary

The research pass exports small summary CSVs and JSON under `reports/revision_v2/`, with fitted research objects in `artifacts/revision_v2/`. Stage two must curate a distributable bundle from those outputs after checking provider terms. A bundle manifest must pin schema version, research protocol and output hashes. Raw event records, player traces and temporary pickle files are outside the minimal demo bundle.

Suggested logical keys:

```text
provider / competition_season / team / coach_filter / population_kind
context / period_selection / representation / aggregation / model_version
```

`population_kind` distinguishes a complete club season from a verified-coach subset. `period_selection` distinguishes training, holdout and full-season descriptive samples. `aggregation` distinguishes pooled counts/locations from an arithmetic mean of match features. These are different research objects and must not be silently mixed.

Minimum profile fields: feature ID, value, unit, numerator/denominator where meaningful, sample count, date range, missing/unsupported reason, source reference, and uncertainty scope. A model reference must include feature order, nuisance adjustment, scaling, prototype IDs, assignment rule and support diagnostics. V2 club-profile medoids cannot be applied directly to single-match rows, and v1 support thresholds do not transfer to v2. Until calibrated, new-period v2 group assignments are unvalidated. The final lightweight schema will be implemented and tested during stage two rather than fabricated as an already functioning API.

## Planned user paths and acceptance criteria

1. **Quick inspection.** A fresh installation opens the bundled summaries and explains the research in a few commands, with no network access or raw download. The README receives a three-line quick start only after that path works.
2. **Compare profiles.** Select team-season/coaching subsets, raw versus adjusted representation and period. Show differences with counts and uncertainty; block unsupported cross-provider composite scores. Guardiola Barcelona-City is available only on the five screened indicators, with the World Cup-to-league transportability caveat.
3. **Inspect the map.** Show all twenty reference club seasons, named-coach overlays and fixed cutoffs. Distinguish full-season descriptions from train/holdout checks. Do not label bootstrap frequencies as posterior probabilities.
4. **Inspect learned structure.** Show representative training club profiles, group summaries, stability, dominance associations and null results. Unsupported or weak structure remains a visible result.
5. **Optional full reproduction.** Use the pinned raw-data pipeline to regenerate the bundle, respecting provider terms and preserving persistent storage. The small-bundle workflow remains usable without it.

Acceptance requires numerical agreement with approved research tables; correct filtering and units; explicit errors for incompatible providers/models; meaningful empty/missing states; reproducible bundle hashes; and an offline demo exercised in a clean environment. Software tests should focus on those behaviors, not simply mirror rendering code.

## Space reserved for executable football behavior

Keep the observable/profile model separate from a policy adapter. A future adapter would take a state, candidate actions, player constraints and opponent context and produce decisions or movement parameters. The interface may consume supported profile descriptors, but it must not assume a coefficient mapping from match frequencies to coach intent.

The existing anonymous five-second prototype can later serve as a mechanism demo. Before presenting calibrated controller values, revisit the urgency grid boundary using training data and evaluate any revised controller on genuinely new trajectories. Do not overwrite the old simulation lock or treat repeated game-two evaluation as fresh evidence. Named-coach presets require coach-linked tracking and repeated matches; a full match engine requires separate possession/rule/player/interaction validation.

## Implementation sequence after content approval

- S2.1: curate and version the approved small table/model bundle; settle the concrete schema and provider-term checks.
- S2.2: implement lightweight profile inspection and an offline explorer, using the same approved transformations and definitions.
- S2.3: test profile comparison, missing/support states and clean-environment quick start; write concise run/inspection instructions.
- S2.4: consider a separately labeled movement demonstration only after the research explorer works and its validation boundary is clear.

None of these software acceptance criteria are marked complete by this content-only revision. No interface, new public CLI command or game-engine capability is claimed yet.

# Stage two: inspectable tactical research software

Status: implemented for separate author review under #20 after the author merged report PR22 (`3830bfc`). The research definitions below remain the contract; the v0.2.0 runtime implements them. The proposal, accepted scientific outputs and archived v1 report/video remain unchanged. No automatic merge or video production is part of this change.

## Product objective

Let a user inspect what the event data support about a team, season and verified coaching spell without downloading every raw match or retraining a model. The software should make measurements, learned patterns, uncertainty and extrapolation visible. The longer-term football-game objective requires a further policy/behavior layer; descriptive profiles and club recognition do not supply a validated game controller.

The release provides a self-contained HTML application, standard-library Python commands and a deterministic portable source/demo ZIP. No server, account, package installation or network is needed for inspection. [Run instructions](../software/README.md), [implemented schema](software_schema.md), [release hashes](../software/release_manifest.json) and [source attribution](../software/THIRD_PARTY.md) document the artifact.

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

The bundle combines accepted CSV/JSON outputs with pooled sufficient statistics from the preserved feature table. It contains 156 profiles: forty complete club seasons and twelve verified coaching spells over three periods. The producer verifies all 1,920 accepted profile-summary rows. Its manifest pins schema 1.0.0, provider references, research version and input/output hashes. Raw event records, player traces, pickle/joblib objects and research dependencies are excluded. Provider terms/attribution accompany the artifact, and the StatsBomb logo is embedded.

Suggested logical keys:

```text
provider / competition_season / team / coach_filter / population_kind
context / period_selection / representation / aggregation / model_version
```

`population_kind` distinguishes a complete club season from a verified-coach subset. `period_selection` distinguishes training, holdout and full-season descriptive samples. `aggregation` distinguishes pooled counts/locations from an arithmetic mean of match features. These are different research objects and must not be silently mixed.

Implemented profile fields include feature ID, value, unit, numerator/denominator where meaningful, sample count, date range, missing/unsupported reason, source reference and uncertainty scope. Saved models retain feature order, nuisance adjustment, scaling, prototype IDs, assignment rule and diagnostics. Conditional representations are restricted to reference training club means. V2 medoids cannot be applied to single-match rows, and v1 thresholds do not transfer; new-period assignments are unvalidated. Classifiers are displayed as saved diagnostics, without live prediction or execution of metadata-only forest JSON.

## Implemented user paths and acceptance criteria

1. **Quick inspection.** Open the bundled HTML or use the verified three-command quick start. A fresh no-pip venv running Python `-I -S` exercises the extracted release alone; no raw inputs or network are needed.
2. **Compare profiles.** Select team-season/coaching subsets, raw versus adjusted representation and period. Show differences with counts and uncertainty; block unsupported cross-provider composite scores. Guardiola Barcelona-City is available only on the five screened indicators, with the World Cup-to-league transportability caveat.
3. **Inspect the map.** Show all twenty reference club seasons, named-coach overlays and fixed cutoffs. Distinguish full-season descriptions from train/holdout checks. Do not label bootstrap frequencies as posterior probabilities.
4. **Inspect learned structure.** Show representative training club profiles, group summaries, stability, dominance associations and null results. Unsupported or weak structure remains a visible result.
5. **Optional full reproduction.** Use the pinned raw-data pipeline to regenerate the bundle, respecting provider terms and preserving persistent storage. The small-bundle workflow remains usable without it.

Acceptance requires numerical agreement with approved research tables; correct filtering and units; explicit errors for incompatible providers/models; meaningful empty/missing states; reproducible bundle hashes; and an offline demo exercised in a clean environment. Software tests should focus on those behaviors, not simply mirror rendering code.

## Space reserved for executable football behavior

Keep the observable/profile model separate from a policy adapter. A future adapter would take a state, candidate actions, player constraints and opponent context and produce decisions or movement parameters. The interface may consume supported profile descriptors, but it must not assume a coefficient mapping from match frequencies to coach intent.

The existing anonymous five-second prototype can later serve as a mechanism demo. Before presenting calibrated controller values, revisit the urgency grid boundary using training data and evaluate any revised controller on genuinely new trajectories. Do not overwrite the old simulation lock or treat repeated game-two evaluation as fresh evidence. Named-coach presets require coach-linked tracking and repeated matches; a full match engine requires separate possession/rule/player/interaction validation.

## Completed implementation and evidence

- S2.1: schema 1.0.0, approved summaries/model parameters, opportunity counts, source attribution and deterministic version/hash manifests.
- S2.2: profile/compare/structure/explore/verify commands; browser profiles/comparison, tactical map, learned structure, mining evidence and source scope.
- S2.3: behavior tests, eight isolated-release commands and ten real offline browser paths. CSV/JSON downloads agree with Python values; filters, reversed historical intervals, missing/unsupported states, all-twenty-club maps and mobile layout are exercised. No JavaScript errors or external requests were observed. See [receipts and screenshots](../reports/software_v1/).
- S2.4: actual commands/screenshot synchronized into Section 10.3/Appendix D of a regenerated 15-page report, with accepted research findings and 21 active references retained. A separate checksum-verified software snapshot preserves source, bundle, release, tests, evidence and report.

The software is implemented for author review; acceptance and merge remain separate. The future policy interface is versioned with unestimated controls. The anonymous movement experiment remains archived appendix evidence: no new movement calibration or game-engine capability is claimed by this release.

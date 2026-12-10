# Tactical research model and software boundary

Status: revised research content for PR18 after author review, 2026-12-09. The original proposal is unchanged. V1 is archived fitted work; v2 is a retrospective exploratory revision with separate outputs and protocols. No merge or auto-merge is authorized before explicit author approval.

## Objective and units

The research object is a contextual profile of a team, season and verified coaching spell, with a longer-term route toward executable football tactics. Current estimates describe observed behavior. They do not identify a coach's utility, a complete tactical policy, or a mapping from event rates to simulator controls.

Three units must remain distinct:

- **Team-match:** the input measurement and supervised-prediction unit. Both opponents share their fixture split and resampling draw.
- **Training club profile:** the unsupervised unit, defined by mean match features over that club's training period. Club-level nuisance adjustment is fitted on these twenty training profiles.
- **Descriptive season or coaching spell:** a pooled count/location summary using all eligible appearances, separate from predictive testing. Named spells require recorded coach identity; full club-season backgrounds do not impute a coach.

## Inputs and learned objects

1. Start from the source-versioned, audited v1 events/sufficient statistics and original chronological fixture split. Do not overwrite the v1 feature table, models, locks or archived report/video.
2. Audit every original indicator's temporal stability, opportunity counts and dominance associations. Temporal correlation combines noise and actual change; it is not pure reliability or construct validity.
3. Build raw sixteen-feature and conditional fifteen-feature representations. Exclude possession from conditional targets; regress the remaining features on possession, with opponent pre-match points per game and venue as a sensitivity. Imputation and regression use training data only. Possession may itself express tactics, so retain both raw and conditional outputs.
4. For discovery, fit nuisance effects at the same club-profile unit that is clustered. The first-pass match-adjusted results are preserved to show why orthogonality at one unit does not guarantee orthogonality after aggregation. Standardize twenty club profiles and compare Ward/Euclidean with seeded k-means for K=2-6. Keep expected school labels out of every fit and selection rule.
5. Save fitted hierarchies, scaling, medoid club profiles, candidate K diagnostics, assignment fidelity and full-pipeline fixture-bootstrap stability. A Gaussian geometry diagnostic is conditional on its unimodal covariance assumptions, not proof of discrete schools. V2 conditional groups are unstable; continuous profiles are the primary interpretation.
6. For predictive diagnostics, fit twenty-class logistic and random-forest models on team-match rows. Nuisance effects are fitted at match level within every forward inner fold. Compare full/adjusted representations with the possession/forward-pass baseline on identical held-out fixtures. Prediction is club recognition, not coach recognition or tactical-school ground truth.
7. Keep original-definition held-out axes, all-season original-definition axes, pooled-club-cutoff variants and recovery-only conditional axes separate. The revised recovery axis removes the sparse shot-share component. All-season maps are descriptive; they do not validate prediction. Boundary probability is explicitly retained alongside the four quadrant frequencies.
8. For the proposal's Guardiola Barcelona-City comparison, use only the five original parity-screened observables with raw units and uncertainty. Do not infer a common cross-provider cluster, sixteen-feature distance or tactical-school score. World Cup parity is not historical transportability proof.

## New data and inference boundary

Saved transformations have a provider, reference season, feature order and unit. A V2 club-profile medoid cannot classify a single match by treating it as a club mean. Any later period/profile assignment must use the same aggregation and adjustment unit and disclose its support status. The existing v1 99th-percentile support rule belongs to v1; it is not automatically validated for the new profile model. Until a v2 support rule is calibrated, new-season or new-provider group assignments must be labeled unvalidated rather than silently accepted.

The classifier accepts measured provider-specific team-match features and does not take coach or club labels as predictors. Portable logistic exports contain nuisance coefficients, scaling, class order and fitted coefficients. Forest metadata identify a separate local fitted object; a metadata JSON alone is not an executable forest. Stage two will decide the validated lightweight model bundle.

## Required evidence and outputs

All v2 research tables and content are under `reports/revision_v2/`; fitted working objects are under `artifacts/revision_v2/`. Small fitted JSON copies are available in the research `fitted/` folder for inspection.

| Question | Evidence | Important limitation |
|---|---|---|
| RQ1 measurement | All-feature temporal correlations, opportunity counts, dominance audit | Temporal stability is not observed intent or expert validity |
| RQ2 structure | Unit-aligned raw/conditional clustering, algorithms, candidate K, medoids, refitted bootstrap and null diagnostics | Linear adjustment removes an algebraic association, not a causal coach effect; weak groups remain weak |
| RQ3 continuity | Same-provider core pairs plus five-field Guardiola Barcelona-City comparison | Coach, roster, era, competition and source remain confounded |
| RQ4 discrimination | Twenty-class match predictions, baseline, paired fixture intervals, inner selection and permutation diagnostics | V1 holdout informed review; v2 is retrospective exploratory evidence |
| RQ5 appendix | Existing anonymous five-second movement experiment | No named-coach linkage, unique policy identification or complete game engine |

Exact settings are in `configs/research_revision_v2.json` and `configs/research_unit_sensitivity.json`. The second records the targeted unit-alignment correction after the first-pass diagnostic. Supplementary Holm reporting covers the twelve declared learner/representation/provider contrasts; it does not make them confirmatory. A new season or reserved dataset is needed before a stronger generalization claim.

## Stage-two software contract

The next stage packages approved tables and models for lightweight inspection. It must support continuous profiles, raw/adjusted comparisons, uncertainty, reference/aggregation keys and visible missing/support states without requiring full raw downloads for the basic demo. See [software_stage2.md](software_stage2.md) for acceptance criteria. No new explorer or profile interface is claimed by this research-content pass.

Future behavioral adapters must model observed states, available actions, constraints and responses and be separately validated. The 56-entry candidate specification is a requirements interface; unsupported policy coefficients remain null. The anonymous urgency-grid boundary must be revisited with training-only calibration and new trajectory evidence before upgraded controller claims. Workload is not used to remove the core questions; evidence limits are stated explicitly.

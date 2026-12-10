# Research content revision: from dominance to conditional tactical description

Status: research content accepted by the author for merge through [PR18](https://github.com/Lucktaken/tacticmap/pull/18). The original proposal and archived v1 report/video remain unchanged. This manuscript supersedes their interpretation; it is not a regenerated final report.

## Main conclusion

Tactical style can be quantified as continuous profiles, but these data do not support describing it as a small set of discrete schools. Passing-structure observables (long-pass share, passes per possession, pass completion, wide-pass share) are temporally stable and carry repeatable club-level signal beyond a possession/forward-pass baseline. The most visible raw structure, however, is match dominance: stronger teams have more of the ball, defend higher and recover faster. Tendencies must therefore be separated from team strength before they are read as tactical preferences.

The two concepts behind the attributed four-quadrant framework, transition attack and forward ball recovery, are weakly measured by event data. The focal coaches' quadrant placements change with reasonable choices of sample and axis definition, so the framework is neither confirmed nor refuted; the finding is about measurement validity. The one placement that holds in every version and remains clear after possession adjustment is Klopp's higher defensive activity. After dominance adjustment, stable groups are not detectable among twenty clubs per league. That is a limit of sample size as well as of structure, not proof that tactical schools cannot exist.

For game-style tactical parameters, this supports continuous settings on the stable dimensions, such as passing directness, build-up length and width, expressed relative to a league and adjusted for strength. Defensive-line height and compactness are not observed in event data. Estimating parameters that reproduce behavior inside a simulator would require coach-linked tracking data and a separate inverse-estimation study.

## Problem, objective and research questions

The objective remains an interpretable model of football tactical behavior that can eventually inform executable football-game mechanisms. This stage asks which event-derived tendencies are repeatable and distinguishable after accounting for observed match dominance. The research object is a contextual team/coaching-spell profile; a coach name, club prediction or cluster label is not a policy coefficient.

| RQ | Revised empirical question | Analysis |
|---|---|---|
| RQ1 | Which observables are stable enough to interpret, and how strongly do they track dominance? | All-feature temporal stability, opportunity counts and possession associations |
| RQ2 | Does coherent style structure remain after dominance adjustment at the correct unit? | Raw and conditional club-profile Ward/k-means, resampling, medoids and a unimodal-null diagnostic |
| RQ3 | What persists or changes across spells under available mapping parity? | Existing same-provider cases plus Guardiola Barcelona-City on five screened observables |
| RQ4 | Do richer observables add match-level club-identification signal beyond the two-feature baseline? | Twenty-class logistic/random-forest models, forward inner selection, paired fixture uncertainty and permutation checks |
| RQ5, conditional appendix | Can a supported mechanism execute a short defensive transition? | Retain the anonymous v1 prototype as bounded appendix evidence; reserve further controller calibration for stage two |

The data-mining contribution is the evaluated connection between measurement, nuisance adjustment, unsupervised structure and supervised repeatability. It is an empirical modeling study, not a new Ward, logistic or forest algorithm. Continuous profiles remain usable even if discrete clusters are weak.

## Evidence status and evaluation boundary

The author reviewed v1 holdout results before this revision. All revised performance estimates are therefore retrospective exploratory evidence. Each new transformation and classifier is fitted using training rows only, and hyperparameters use forward inner folds, but this does not erase the fact that the representation was reconsidered after review. A new season or separately reserved dataset is needed for confirmatory validation. The v1 locks, feature table, fitted model, PDF and MP4 were checksum-checked and preserved.

Two complete reference leagues contain 380 fixtures and twenty clubs each: Wyscout England 2017/18 and StatsBomb Premier League 2015/16. The unchanged 70/30 split gives 266 training and 114 test fixtures, or 532 and 228 team-match rows, per provider. Both sides of a fixture share every split and resampling draw. Historical selected-team seasons remain separate. Fourteen unknown-coach appearances stay outside named-spell estimates, while club-season background summaries include all club appearances.

## RQ1: measurement opportunity, stability and dominance

Temporal correlations compare twenty pooled club profiles across the original training/later period and across chronological season halves. They combine measurement variation with genuine tactical or contextual change; they are not pure test-retest reliability coefficients. Every original indicator is shown, including less stable ones. Intervals resample club profiles as a descriptive sensitivity and do not constitute a sample of independent coaches.

| Indicator | Wy train/later | Wy halves | SB train/later | SB halves |
|---|---|---|---|---|
| quick progression rate | 0.561 | 0.857 | 0.647 | 0.595 |
| transition shot share | 0.481 | 0.481 | 0.178 | 0.438 |
| defensive activity height | 0.785 | 0.730 | 0.547 | 0.440 |
| possession share | 0.888 | 0.914 | 0.813 | 0.828 |
| forward pass share | 0.739 | 0.739 | 0.714 | 0.736 |
| long pass share | 0.902 | 0.936 | 0.889 | 0.899 |
| pass completion rate | 0.920 | 0.944 | 0.865 | 0.872 |
| passes per possession | 0.943 | 0.964 | 0.912 | 0.861 |
| progression speed | 0.665 | 0.657 | 0.657 | 0.692 |
| ball use width | 0.555 | 0.600 | 0.640 | 0.723 |
| wide pass share | 0.852 | 0.854 | 0.761 | 0.745 |
| attacking third entry rate | 0.904 | 0.908 | 0.667 | 0.676 |
| shots per 100 possessions | 0.879 | 0.905 | 0.627 | 0.724 |
| high defensive action share | 0.789 | 0.841 | 0.460 | 0.565 |
| quick recovery rate | 0.728 | 0.635 | 0.374 | 0.526 |
| recovery to shot rate | 0.483 | 0.649 | 0.571 | 0.605 |
| original attack index | 0.452 | 0.531 | 0.617 | 0.522 |

![Temporal stability](figures/feature_reliability.png)

The review's Wyscout associations are reproduced: pooled training-club defensive height correlates r=0.900 with possession, and the original attack index correlates r=0.594. The median training team-match has 7 shots but 75 eligible recoveries. The sparse transition-shot component has lower temporal stability than passing measures. This limits interpretation of the original combined attack axis.

The revised attack sensitivity uses quick progression among eligible recoveries alone. It removes the sparse shot-share component rather than replacing it with a renamed copy of the same rate. Recovery windows of ten and fifteen seconds remain visible; the denser measure still does not directly observe a preference for transition attacks.

## RQ2: conditional discovery at the profile unit

For each training league, aggregate match observables into twenty club mean-feature vectors. Retain the sixteen-feature raw representation; adjusted representations exclude possession itself and regress the remaining fifteen features on possession, with a further context sensitivity adding pre-match opponent points per game and venue. Fit the nuisance regression on the same twenty training club means that are clustered. Standardize those profiles, then compare Ward/Euclidean and seeded k-means for K=2 through 6 with minimum group size two. Select by training silhouette, preferring fewer groups within 0.01. No expected coach quadrant or outer-test accuracy selects K.

The first-pass match-level adjustment is also preserved. It removes a linear match-level association by construction, but aggregation can retain a between-club association; its PC1-possession correlations demonstrate that unit mismatch. The subsequent unit-aligned analysis is explicitly recorded as a targeted retrospective sensitivity, not hidden replacement of an inconvenient result. Classifier adjustment remains at match level because that predictive task uses match rows.

One hundred joint-fixture bootstraps refit aggregation, nuisance effects, scaling, K selection and medoids. An additional selected-K comparison against a Ledoit-Wolf Gaussian club-profile null diagnoses whether the observed geometry is unusual under a regularized unimodal elliptical reference. These approximate null values depend on the Gaussian/covariance assumptions and are not proof of the existence or absence of tactical schools.

| Provider | Representation | Algorithm | K | Silhouette | Median ARI | Possession eta2 | Gaussian diagnostic |
|---|---|---|---|---|---|---|---|
| wyscout | raw_16 | ward_euclidean | 2 | 0.448 | 1.000 | 0.775 | 0.020 |
| wyscout | raw_16 | kmeans | 2 | 0.484 | 1.000 | 0.727 | unavailable |
| wyscout | possession_adjusted_15 | ward_euclidean | 2 | 0.155 | 0.197 | 0.005 | 0.483 |
| wyscout | possession_adjusted_15 | kmeans | 2 | 0.146 | 0.211 | 0.002 | unavailable |
| wyscout | context_adjusted_15 | ward_euclidean | 3 | 0.163 | 0.155 | 0.015 | 0.462 |
| wyscout | context_adjusted_15 | kmeans | 2 | 0.160 | 0.117 | 0.008 | unavailable |
| statsbomb | raw_16 | ward_euclidean | 2 | 0.282 | 0.800 | 0.610 | 0.076 |
| statsbomb | raw_16 | kmeans | 2 | 0.270 | 0.800 | 0.623 | unavailable |
| statsbomb | possession_adjusted_15 | ward_euclidean | 2 | 0.234 | 0.216 | 0.017 | 0.114 |
| statsbomb | possession_adjusted_15 | kmeans | 2 | 0.188 | 0.210 | 0.022 | unavailable |
| statsbomb | context_adjusted_15 | ward_euclidean | 2 | 0.202 | 0.055 | 0.013 | 0.226 |
| statsbomb | context_adjusted_15 | kmeans | 2 | 0.231 | 0.217 | 0.004 | unavailable |

![Conditional structure](figures/conditional_structure.png)

The raw Wyscout profile geometry is dominated by possession (absolute PC1 correlation about 0.97). After unit-aligned possession adjustment, both providers have much lower bootstrap stability; the adjusted Ward median ARIs are about 0.20 and 0.22. Their Gaussian-reference diagnostics do not show clear exceptional separation. K=2 can still be selected without representing a robust pair of tactical schools. With only twenty clubs per league, these diagnostics have limited power: they show that stable conditional groups are not detectable here, not that tactical schools cannot exist. We therefore treat groups as exploratory summaries and prioritize the continuous conditional profiles. Removing possession may also remove a genuine part of tactical identity; residuals are not a uniquely correct or causal coach style.

## RQ4: a larger, paired match-level diagnostic

The target is club identity among twenty classes within a provider-season. This tests whether the measured behavior repeats across matches; roster, strength and venue can also distinguish clubs. No coach-identification or tactical-school accuracy is claimed. A two-feature possession/forward-pass baseline is compared with raw sixteen-feature, possession-adjusted fifteen-feature and context-adjusted fifteen-feature inputs for both multinomial logistic regression and random forests.

Three expanding training-only folds use the first 40/60/80 percent of training fixtures to predict the next 20 percent. Logistic C is chosen from {0.1,1,10}; random forests use 300 trees with declared depth/leaf choices. Nuisance regression, imputation and scaling are refitted inside each fold. Final evaluation uses the same 228 later team-match rows for every learner and representation. Two thousand paired fixture bootstraps and 10,000 fixture-level sign flips preserve opposing-team dependence. Accuracy is primary; balanced accuracy, macro-F1 and log-loss are also exported.

| Provider | Learner | Representation | Accuracy [95%] | Balanced | Macro-F1 |
|---|---|---|---|---|---|
| wyscout | multinomial_logistic | two_feature_baseline | 0.145 [0.101, 0.189] | 0.148 | 0.110 |
| wyscout | multinomial_logistic | raw_16 | 0.180 [0.132, 0.237] | 0.180 | 0.164 |
| wyscout | multinomial_logistic | possession_adjusted_15 | 0.118 [0.075, 0.167] | 0.118 | 0.106 |
| wyscout | multinomial_logistic | context_adjusted_15 | 0.145 [0.101, 0.193] | 0.144 | 0.133 |
| wyscout | random_forest | two_feature_baseline | 0.123 [0.083, 0.162] | 0.123 | 0.112 |
| wyscout | random_forest | raw_16 | 0.202 [0.149, 0.259] | 0.204 | 0.178 |
| wyscout | random_forest | possession_adjusted_15 | 0.189 [0.136, 0.241] | 0.188 | 0.166 |
| wyscout | random_forest | context_adjusted_15 | 0.162 [0.114, 0.219] | 0.161 | 0.147 |
| statsbomb | multinomial_logistic | two_feature_baseline | 0.105 [0.070, 0.145] | 0.105 | 0.073 |
| statsbomb | multinomial_logistic | raw_16 | 0.211 [0.158, 0.268] | 0.210 | 0.195 |
| statsbomb | multinomial_logistic | possession_adjusted_15 | 0.219 [0.167, 0.276] | 0.220 | 0.213 |
| statsbomb | multinomial_logistic | context_adjusted_15 | 0.197 [0.145, 0.250] | 0.199 | 0.186 |
| statsbomb | random_forest | two_feature_baseline | 0.110 [0.070, 0.154] | 0.108 | 0.091 |
| statsbomb | random_forest | raw_16 | 0.224 [0.171, 0.281] | 0.222 | 0.206 |
| statsbomb | random_forest | possession_adjusted_15 | 0.162 [0.114, 0.215] | 0.163 | 0.147 |
| statsbomb | random_forest | context_adjusted_15 | 0.140 [0.092, 0.193] | 0.139 | 0.122 |

![Match identification](figures/match_identification.png)

| Provider | Learner | Contrast vs 2 features | Accuracy delta [95%] | Sign-flip p | Holm p, 12 contrasts |
|---|---|---|---|---|---|
| wyscout | multinomial_logistic | raw_16 | 0.035 [-0.026, 0.096] | 0.3367 | 1.0000 |
| wyscout | multinomial_logistic | possession_adjusted_15 | -0.026 [-0.088, 0.035] | 0.4732 | 1.0000 |
| wyscout | multinomial_logistic | context_adjusted_15 | 0.000 [-0.057, 0.061] | 1.0000 | 1.0000 |
| wyscout | random_forest | raw_16 | 0.079 [0.018, 0.140] | 0.0234 | 0.1872 |
| wyscout | random_forest | possession_adjusted_15 | 0.066 [0.004, 0.127] | 0.0640 | 0.4480 |
| wyscout | random_forest | context_adjusted_15 | 0.039 [-0.022, 0.101] | 0.2626 | 1.0000 |
| statsbomb | multinomial_logistic | raw_16 | 0.105 [0.039, 0.171] | 0.0028 | 0.0280 |
| statsbomb | multinomial_logistic | possession_adjusted_15 | 0.114 [0.053, 0.184] | 0.0017 | 0.0187 |
| statsbomb | multinomial_logistic | context_adjusted_15 | 0.092 [0.026, 0.162] | 0.0140 | 0.1260 |
| statsbomb | random_forest | raw_16 | 0.114 [0.057, 0.175] | 0.0008 | 0.0096 |
| statsbomb | random_forest | possession_adjusted_15 | 0.053 [-0.009, 0.114] | 0.1561 | 0.9365 |
| statsbomb | random_forest | context_adjusted_15 | 0.031 [-0.026, 0.088] | 0.3787 | 1.0000 |

The larger diagnostic finds incremental signal in several StatsBomb comparisons, while Wyscout gains are weaker and learner-dependent. In Wyscout, raw random-forest accuracy increases from 0.123 to 0.202, but that contrast does not survive the supplementary twelve-contrast Holm correction. In StatsBomb, raw random-forest accuracy increases from 0.110 to 0.224; the paired interval and Holm-adjusted diagnostic remain favorable. Possession adjustment does not uniformly improve identification. This is evidence of repeated observable differences, not proof that the extra signal is tactical intent. The old four/eight-profile top-1 results remain archived as low-resolution diagnostics rather than the main generalization argument.

Permutation importance is calculated by moving individual features or complete concept families in paired fixture blocks. It is descriptive fixed-model performance loss, not causal importance. Correlated variables can share or conceal individual importance; family permutations provide a complementary view. Complete values, including negative drops, are retained in the permutation tables. The following ranks the three largest individual drops and largest family drop in each raw-feature learner; it does not select a new model or redefine features.

| Provider | Learner | Largest individual accuracy drops | Largest joint-family drop |
|---|---|---|---|
| wyscout | multinomial_logistic | wide_pass_share: 0.026, long_pass_share: 0.013, possession_share: 0.013 | family:passing: 0.089 |
| wyscout | random_forest | long_pass_share: 0.059, wide_pass_share: 0.057, quick_recovery_rate: 0.034 | family:passing: 0.123 |
| statsbomb | multinomial_logistic | long_pass_share: 0.054, pass_completion_rate: 0.041, passes_per_possession: 0.031 | family:passing: 0.147 |
| statsbomb | random_forest | long_pass_share: 0.088, wide_pass_share: 0.048, pass_completion_rate: 0.039 | family:passing: 0.155 |

## Descriptive quadrants and sample size

First separate point patterns from interval support in the original held-out four cases:

| Coach | n | Attack point | Defense point | Modal bootstrap quadrant | Modal frequency | Interval result |
|---|---|---|---|---|---|---|
| Pep Guardiola | 11 | agreement | agreement | organized_high | 0.623 | uncertain |
| Jurgen Klopp | 11 | agreement | agreement | transition_high | 0.612 | uncertain |
| Jose Mourinho | 12 | opposed | boundary | organized_deep | 0.385 | uncertain |
| Arsene Wenger | 10 | agreement | opposed | organized_high | 0.722 | uncertain |

Thus the v1 point pattern contains two full sign agreements and one attack-only agreement; Mourinho has an opposed attack sign and a defensive point exactly on the boundary. Calling the last point simply deep or treating all four interval-uncertain cases as equally informative would lose detail. Frequencies describe bootstrap draws, not posterior probabilities of a framework.

Then estimate complete-season descriptions using all available verified-coach matches and show all twenty club seasons. An original-definition map keeps the same two-component attack formula and v1 cutoffs, so sample-size changes can be inspected without changing the measure. A separate map centers that same formula at medians of pooled training club profiles. A third comparison changes to recovery-only raw and possession-conditioned axes; it must not be conflated with a pure power improvement.

![Same-definition holdout and full season](figures/legacy_holdout_full_season.png)

| Coach | All verified matches | Original attack [95%] | Original defense [95%] | Modal quadrant | Frequency |
|---|---|---|---|---|---|
| Pep Guardiola | 38 | 0.175 [-0.080, 0.428] | 7.5 [3.5, 10.5] | transition_high | 0.911 |
| Jurgen Klopp | 35 | 0.095 [-0.139, 0.293] | 4.5 [2.5, 5.5] | transition_high | 0.795 |
| Jose Mourinho | 36 | 0.027 [-0.209, 0.255] | 0.5 [-0.5, 2.5] | transition_high | 0.462 |
| Arsene Wenger | 35 | -0.073 [-0.233, 0.063] | 0.5 [-1.5, 2.5] | organized_high | 0.626 |

The full-season original-axis attack intervals still cross zero for all four cases. City moves from a negative held-out attack point to a positive full-season point, illustrating temporal/sample sensitivity rather than establishing an organized/transition label. Interval narrowing is measured rather than assumed to equal a fixed 1.8 factor. Exact-axis draws form an explicit fifth boundary state in axis_boundary_audit.csv; quadrant frequencies need not sum to one unless that state is included. Full-season estimates are descriptive and cannot be reused as predictive holdout evidence.

![Recovery-only and conditional axes](figures/revised_axes.png)

The recovery-only raw map places the high-possession focal teams mostly on the quick-progression side. Possession conditioning changes several positions and leaves substantial uncertainty. This is a construct sensitivity that exposes how operational choices affect the map. Neither a changed location nor a significant raw interval alone validates or falsifies the attributed commentary framework.

The point patterns side by side, each cell giving the attack/defense sign relative to the coach's expected quadrant:

| Coach | Expected | v1 holdout | v1 axes, full season | Recovery-only, full season | Possession-adjusted, full season |
|---|---|---|---|---|---|
| Pep Guardiola | organized / high | agree / agree | opposed / agree | opposed / agree | opposed / agree |
| Jurgen Klopp | transition / high | agree / agree | agree / agree | agree / agree | opposed / agree |
| Jose Mourinho | transition / deep | opposed / boundary | agree / opposed | agree / opposed | agree / opposed |
| Arsene Wenger | organized / deep | agree / opposed | agree / opposed | opposed / opposed | agree / agree |

Expected signs that hold in all four versions: Pep Guardiola (defense), Jurgen Klopp (defense). No coach matches both expected signs in every version. Placements on the remaining axes change with the sample or the axis definition. Defensive height is the dimension most associated with possession, so the possession-adjusted column is the relevant check: Pep Guardiola 1.14 [-1.01, 3.72], which crosses zero; Jurgen Klopp 1.28 [0.09, 2.34], which stays above zero (standardized units, full-season fixture bootstrap). Only an interval that stays above zero after adjustment indicates higher defensive activity beyond what possession alone predicts.

## RQ3: restore Guardiola Barcelona versus Manchester City

The primary contrast is Barcelona 2010/11 versus City 2017/18; all other covered Barcelona seasons are displayed as prespecified sensitivities. Use all available appearances with recorded Guardiola identity. Only the five indicators that passed the original paired World Cup screen are compared in their own units. Passing that screen is not a guarantee of transportability to older leagues. No cross-provider sixteen-feature distance, cluster ID or common quadrant score is computed.

| 2010/11 indicator | Barcelona | City | City - Barcelona [95%] |
|---|---|---|---|
| possession_share | 0.665 | 0.686 | 0.022 [-0.009, 0.050] |
| forward_pass_share | 0.561 | 0.565 | 0.004 [-0.009, 0.017] |
| passes_per_possession | 5.687 | 6.353 | 0.667 [-0.092, 1.392] |
| wide_pass_share | 0.337 | 0.386 | 0.049 [0.025, 0.072] |
| shots_per_100_possessions | 9.942 | 11.883 | 1.941 [0.226, 3.554] |

![Screened Guardiola comparison](figures/guardiola_screened_comparison.png)

In the declared 2010/11 comparison, the marginal intervals stay positive for wide_pass_share, shots_per_100_possessions. They cross zero for possession_share, forward_pass_share, passes_per_possession. This describes higher observed wide-pass usage and shot density in City under these definitions, while the other measurements remain inconclusive; an interval crossing zero is not evidence of equality. No multiplicity-adjusted historical claim or causal coach effect is inferred.

The observable differences honor the proposal's headline cross-club comparison while preserving provider, era, squad and competition confounding. They cannot isolate what Guardiola personally carried over. Earlier Wenger cross-spell and Guardiola-Alonso professional-tie tables remain available as qualified same-provider descriptions.

## Interpretation, follow-up and software handoff

Possession-related dominance explains much of the raw structure, while several event observables, mainly passing structure, contain temporally repeatable and match-discriminative information. Style is therefore best represented as continuous, strength-adjusted profiles. The available data do not establish four universal schools, stable discrete conditional clusters, causal coach inheritance, or an event-rate-to-game-policy mapping. Reliability, statistical discrimination and tactical construct validity are separate questions.

The 56-control dictionary is an evidence/requirements interface rather than the main data-mining contribution. The anonymous movement experiment belongs in an appendix: only two controls execute, the urgency optimum lies on the original grid boundary, and the paired ADE advantage over constant velocity is uncertain. Any expanded calibration grid needs training-only selection and new trajectory validation; it is not silently rerun under the old lock.

Stage two will package approved continuous profiles, raw/adjusted comparisons, uncertainty and model diagnostics into inspectable software with a small offline data bundle. The current pass supplies software_profile_summaries.csv and fitted research exports as handoff objects, but does not claim that a new explorer/profile CLI already exists. The [software-stage contract](../../docs/software_stage2.md) reserves interfaces, filtering, missing/support states, provider checks and future behavioral adapters without committing to an unvalidated game engine.

A new season, coach-linked tracking and independent expert coding are the next scientific validation needs. Sequence-based descriptions are a possible future extension where they answer a specific unresolved question; adding an algorithm merely to increase the count is not a contribution.

## Source and method attribution

The attributed Angry Paul framework remains provisional indexed text with unauthenticated original speech; the source catalog and material codes preserve those limits. The feature and source audit remains grounded in the existing reviewed literature, including SoccerMix, the same-Wyscout chain/LDA study, and [Davis et al. on sports-analytics methodology and evaluation](https://link.springer.com/article/10.1007/s10994-024-06585-0). Context adjustment here is our engineering operationalization, not their prescribed regression.

Technical guidance consulted: [scikit-learn cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html) and [permutation importance with correlated features](https://scikit-learn.org/stable/auto_examples/inspection/plot_permutation_importance_multicollinear.html). The installed versions are preserved in the original tested-environment file; the linked conceptual guidance does not change the pinned software version. OpenAI Codex assisted with this research revision, code, diagnostics and writing; no human expert review is invented.

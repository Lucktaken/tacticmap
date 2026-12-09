# Tactical model: implementation and evaluation contract

Status: agreed implementation plan, 2026-12-09. No model has been fitted. This contract clarifies the frozen proposal through TODO; it does not edit the proposal. Material definitions remain subject to source review.

## Research object and model boundary

The research object is a contextual tactical profile for a coach, team, and coaching spell. The course model learns an interpretable descriptive representation of match behavior. Its behavioral parameter specification provides a path toward executable tactics. An executable scenario must be separately implemented and evaluated before making behavioral simulation claims.

## Inputs

- Provider-versioned match events, match IDs, periods, ordered times, action types and outcomes, normalized locations, and reconstructed possessions.
- Coaching-spell IDs for aggregation and comparison. Coach identities, expected schools, and names must not enter clustering features or select a solution.
- Score before each action, player-count state, venue, and independently sourced pre-match opponent strength for contextual analysis. Document unavailable fields instead of manufacturing them.
- A reviewed concept-to-feature map, inclusion rules, and source-specific coverage/definition checks.

## Learned objects and inference

1. Build one supported feature vector per team-match from the proposed 12 to 16 features. Retain counts and missingness. State the actual eligible dimensions rather than guaranteeing all candidates will be observable.
2. Fit missing-value rules, scaling, feature eligibility, and any data-derived settings on training matches only. Save the fitted transformation and feature order.
3. Fit hierarchical clustering on transformed training team-match vectors. Select the feasible grouping using a training-only selection protocol that is written before model comparison. Expected coach quadrants never influence selection.
4. Save the hierarchy, selected grouping, cluster feature summaries, and a representative training medoid per cluster under the declared distance. A medoid must correspond to an actual training observation.
5. For an unseen match, compute the same features, apply the saved transformation, and assign to the nearest saved medoid under the declared metric. Specify missing-feature and out-of-support rejection rules before holdout use. This is a prototype assignment extension; agglomerative clustering is not refitted on the query.
6. Aggregate eligible match assignments into each spell's style distribution, retaining context breakdowns and uncertainty. Export pooled observable features and quadrant indices separately. A mixture across match styles allows adaptation within a spell.

No observed feature is automatically a decision-policy coefficient. Keep measured frequencies, inferred preferences, and unestimated behavioral controls distinct. Multiple tactical mechanisms can produce similar event summaries.

## Required outputs

| Output | Required content |
|---|---|
| `reports/model_spec.json` | Inputs, schema/version, feature eligibility, training IDs, transform, distance/linkage, group-selection rule, prototype assignment and rejection rules, seed, source/configuration hashes |
| `artifacts/model/` (ignored cache) | Serialized fitted transformation, hierarchy, grouping and training prototypes; regeneration command required |
| `reports/cluster_summary.csv` | Group sizes, feature summaries, representative matches, stability and interpretation limits |
| `reports/profile_summary.csv` | Coach/team/spell, sample counts, pooled features, style distribution, axes, context and uncertainty |
| `reports/parameter_spec.json` | Concept, source locator, unit/range, intended behavioral effect, data requirement, estimator if supported, estimate status and limitations for each parameter |
| `reports/rq_evidence.csv` | RQ, methods, source/data versions, outputs, results, uncertainty, unanswered parts |

Final small tables/specifications may be committed. Large cached models and raw events remain reproducible from versioned inputs.

## Distinct evaluation questions

| Layer | Required evidence | Insufficient by itself |
|---|---|---|
| Construct correspondence, RQ1 | Contextual material coding and a training-only sequence pilot, including counterexamples and failed attempts | Recognizable coach names or attractive quadrant placement |
| Discovered structure, RQ2 | Cluster summaries, representative sequences, training resampling stability, and algorithm/feature comparisons | One silhouette score |
| Continuity/adaptation, RQ3 | At least one eligible same-coach cross-spell pair and one eligible documented professional-tie pair, with contextual and provider checks | An assumed coaching relationship or a single historical final |
| Generalization, RQ4 | Whole-match chronological holdout, same-case baseline comparisons, uncertainty and sensitivity with frozen settings | Reusing holdout data to tune definitions or groups |
| Behavioral fidelity, RQ5 | Implemented mechanisms plus held-out trajectories and a retreat-to-shape baseline in a scoped scenario | Plausible animation or anonymous tracking assigned to a famous coach |

## Required comparisons and ablations

- Keep the proposal's possession-share/forward-pass-share representation baseline on identical eligible cases. Do not compare raw distance magnitudes between differently dimensioned representations; compare common identification or stability outcomes.
- Compare hierarchical clustering with a seeded k-means comparator using the same transformed training data, admissible group counts, selection budget, and evaluation population. Record restarts and other settings. This is a methodological comparator added after the proposal, not a claim of a new algorithm.
- Remove attack/progression, passing, and defensive feature families in turn using families fixed from the concept map. Refit each variant on training data, then freeze it before holdout evaluation. Report redundancy and coverage changes.
- Check sensitivity to the proposal's timing windows, component weights, defensive-event definitions, context restrictions, and provider mappings. Do not select a preferred variant by desired coach positions or holdout performance.
- Separate resampling used to assess a fitted model with frozen transforms from full training-pipeline resampling used to assess discovery stability. Preserve whole-match dependencies in both.
- Do not require the proposed method to outperform every baseline to complete the research. Null, unstable, or contrary findings are valid if the comparison and limitations are reported faithfully.

## RQ3 core and extension

The core requires an actual covered comparison for each of the two relation types above. Select eligible cases through the documented coverage audit and source evidence. If the required evidence cannot be acquired, report that part as unanswered and record the proposal deviation; closing a data-search task does not mean answering RQ3. Expanding toward the proposal's 8 to 12 profiles is a separate P1 work package. Workload alone is not a reason to remove a core RQ or bypass an acceptance criterion.

## Behavioral specification and conditional execution

The parameter specification must connect each retained tactical concept to an explicit intended decision or movement effect and its evidence status. Calibrate only quantities identifiable from the available data. RQ5 remains conditional on suitable spatial evidence, as in the frozen proposal. If pursued, define the observed transition, initial conditions, player capabilities, opponent policy, action/movement rules, and training/holdout trajectories. Compare observed behavior and parameter responses separately. Full-match game-engine development is a later scope.

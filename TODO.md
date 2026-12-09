# tacticmap implementation TODO

Owner is Yifei Xu. This plan starts on December 9, 2026 in America/New_York and works toward the December 11 final deliverable date in the syllabus. The exact Canvas submission time must be checked. The November schedule in the proposal is the original plan. All unchecked items below remain pending.

## Execution and issue tracking

Use the [GitHub issue map](docs/github_issues.md) for the 14 work packages, six milestones, priorities, RQs and prerequisites. All GitHub-facing text is English. Implementation proceeds through a feature branch and pull request; attach actual checks and evidence before marking tasks complete. Preserve important raw data and results in persistent local storage with versioned manifests and SHA-256 verification; any Colab session is a compute environment rather than the sole data store.

## Modeling objective and intended outputs

The ultimate objective is an evidence-grounded, parameterized model of football tactics that can support executable behavior in a football game. Material review, style measurement, and coach comparisons supply definitions and constraints for that model. The four-quadrant view is an interpretable summary of the richer representation.

Connect the work in five steps: identify tactical concepts in the materials; define observable states, available actions, and context; specify interpretable parameters and their effects on action selection or movement; estimate the supported parts for team/coaching spells with uncertainty; evaluate observed behavior and, where spatial evidence permits, a short executable scenario.

The course core must produce the fitted descriptive style model and a machine-readable tactical parameter specification that connects each supported concept to observable evidence and its intended behavioral effect. Distinguish an observed feature, an inferred decision preference, and an unestimated simulator control. Event frequencies alone do not identify a policy. The frozen proposal's short simulation remains conditional on suitable spatial evidence; a full match engine is a later development goal. State exactly which modeling layers have been implemented and validated.

The [model contract](docs/model_contract.md) specifies the inputs, learned objects, unseen-match assignment, outputs and separate validation layers. The [decision log](docs/method_decisions.md) records the tightened implementation design and differences from the proposal. No model has been fitted yet.

## Research questions and data-mining contribution

The organizing question is: **How can match data and documented tactical concepts support an interpretable, parameterized model of football tactics across coaches and seasons?** Material-led interpretation is the research method; mining match data is a required computational part of the model. These questions unpack the frozen proposal rather than revise it. RQ1 to RQ4 are the core questions; RQ5 retains the proposal's conditional simulation scope.

| RQ | Research question | Computational approach | Evidence and evaluation | Proposal connection |
|---|---|---|---|---|
| RQ1 Representation | Which documented attacking and defensive tendencies can be represented by interpretable, measurable parameters? | Reconstruct possessions; build the supported 12 to 16 candidate features; fit training-only transformations and spell profiles | Concept-to-indicator correspondence, contextual sequence coding, field coverage, counts and uncertainty; this is representation construction, not by itself a mining algorithm | Representation and mining approach; parameter dictionary deliverable |
| RQ2 Structure discovery | What tactical style structure does the data reveal, and how does it relate to the attributed four-quadrant framework? | Hierarchical clustering on the supported multi-feature representation, preferably training team-match records; summarize cluster characteristics and spell mixtures; compare with the proposed axes | Feasible cluster counts, silhouette, resampling stability, representative sequences, and qualified quadrant agreement; never force four clusters or use expected coach labels for selection | Hierarchical clustering and four-quadrant comparison |
| RQ3 Continuity and adaptation | Which tendencies persist or change across a coach's spells and among coaches with documented professional ties? | Compare standardized profile distances and discovered style mixtures across eligible spells and matched contexts | Actual match counts, bootstrap differences, score/venue/opponent/player-count checks and provider parity; interpret associations without inferring causal inheritance | Cross-club, cross-season and coaching-relationship comparisons |
| RQ4 Generalization | How stable and discriminative is the fitted representation on unseen matches, relative to a simple baseline? | Frozen whole-match chronological holdout; profile-distance identification and train/holdout comparisons; frozen cluster prototypes if assigning held-out records | Compare with possession-share/forward-pass-share on the same cases; bootstrap uncertainty, threshold/weight sensitivity, context checks; distinguish statistical stability from tactical construct validity | Holdout evaluation, baseline, uncertainty and sensitivity |
| RQ5 Behavioral use, conditional | Can supported tactical parameters drive a short defensive-transition model that resembles observed behavior? | Implement a small parameter-controlled scenario and calibrate only identifiable controls using suitable training trajectories | Held-out movement direction and spatial occupancy against retreat-to-shape, plus parameter-response checks; with insufficient evidence, deliver the behavioral specification and explicit validation requirements | Optional five-to-ten-second simulation and parameter dictionary |

The principal data-mining algorithm is hierarchical clustering, already specified in the proposal. It is a core model component, with fitted structure, interpretation, and quantitative evaluation. Coordinate cleaning, summary plots, manual quadrants, or a literature review alone do not complete the computational objective. Additional sequence mining or mixture models may be justified by a specific unresolved RQ and available time; they are not required merely to increase the algorithm count.

Course basis: `SI_671_Syllabus_F26.pdf`, section 5.1.5, page 5, describes developing and implementing data-mining algorithms for a relevant problem and delivering software, a detailed write-up, and a presentation. The local proposal rubric labels itself a draft; it must not be represented as an additional official final-project specification.

- [ ] Create `reports/rq_evidence.csv` with each RQ's data/version, implemented method, baseline where applicable, output paths, result, uncertainty, and unresolved limitations. An unanswered or infeasible RQ must be reported as such.
- [ ] Confirm that the final software fits and exports an actual mining model and its evaluation, alongside interpretable parameter/profile outputs. Map each main report finding to an RQ and supporting materials.

## Evidence-led scope and frozen proposal

The proposal is frozen. Leave its DOCX, PDF, and `docs/proposal.md` unchanged. Record implementation corrections here first and explain material deviations in the final report. The [evidence review](docs/evidence_review.md) records the December 9 audit; the [reference catalog](data/reference_catalog.csv) distinguishes actual reading from metadata-only leads.

Angry Paul's articles and videos are the principal materials for interpreting his framework. Research papers supply prior findings and methods, and actual match records supply empirical evidence. Build claims from those materials and preserve disagreements. A proposed index or simulation control is our operational choice until its source, observable meaning, and limitations are documented.

The frozen proposal's ten-second window, equal transition weights, league-median cutoffs, split ratio, and resampling counts are proposed settings, not established tactical laws or definitions verified from Angry Paul. Existing configuration and parameter files remain planning artifacts pending M0A review. Review the meaning of an indicator before implementing or interpreting it.

## Priority and completion rules

- P0 covers RQ1 to RQ4: the reproducible descriptive tactical model, implemented and evaluated hierarchical clustering, the evidence-linked parameter specification, uncertainty, report, and five-minute video. RQ3 requires at least one eligible same-coach cross-spell pair and one eligible documented professional-tie pair. Missing evidence leaves that part unanswered; do not mark it complete.
- P1 expands beyond the RQ3 core toward the proposal's target of 8 to 12 eligible profiles. Workload alone does not justify removing core requirements.
- P2 covers a local simulation after the core results and written report are complete.
- Mark an item complete only when its output exists and its acceptance criteria pass. Put the relevant commit, output path, or limitation in the progress log.
- A coaching-spell profile requires at least 15 usable matches, with at least 10 training and 5 held-out appearances under the global split. Sparse cases can be described separately with their actual counts.
- If time or coverage limits the final sample, record the difference from the proposal and the reason in the report.

## Milestones and available time

| Milestone | Target in Eastern Time | Effort estimate | Completion evidence |
|---|---|---|---|
| M0 Repository and plan | December 9 | 1 hour | Initial commit, proposal, TODO, configuration, inventories |
| M0A Materials and prior-work gate | December 9, before M2 | 2 to 3 hours initially | Source provenance, coded principal claims, concept-to-indicator map, recorded unresolved issues |
| M1 Verified data and event adapter | December 9 evening | 4 to 6 hours | Download records, normalized sample, coverage and quality tables |
| M2 Core features and fixed analysis settings | December 10 morning | 4 to 5 hours | Match feature table, saved split, core edge-case checks |
| M3 Profiles, uncertainty, clustering, historical cases | December 10 afternoon and evening | 5 to 7 hours | Figures, metric tables, sensitivity results, coverage decisions |
| M4 Report and video | December 11, before the Canvas cutoff | 4 to 6 hours | Report, runnable code, video, final submission checklist |
| M5 Conditional simulation | After model definitions and spatial-data verification | Feasibility review, then evidence-based estimate | A scoped validated result or explicit unanswered research requirements |

These are coordination estimates, not quality thresholds or completed work. M0A may overlap independent M1 downloads. Keep core acceptance criteria intact regardless of workload. Track the actual submission cutoff separately; if evidence remains missing, report the affected RQ as unanswered and explain the deviation. Check the submission time during M1.

## M0 Repository preparation

- [x] Read the latest proposal and retain its author information.
- [x] Create the private GitHub repository `Lucktaken/tacticmap`.
- [x] Add this plan, a repository guide, source inventory, feature definitions, and proposed settings.
- [x] Complete the initial commit and verify that local `main` matches `origin/main`.
- [ ] Record the exact submission time and submission fields from Canvas.

## M0A Principal materials and prior research P0

Depends on M0. Required before interpreting M2 axes or locking coach expectations. M1 acquisition can proceed independently. Outputs are `data/reference_catalog.csv`, `docs/references.bib`, `docs/evidence_review.md`, `data/claim_evidence.csv`, and, after actual review, `data/material_codes.csv` and `docs/method_decisions.md`.

- [x] Complete a first-pass search and register 22 sources with reading status, relevant findings, limitations, and follow-up needs: three principal-material leads, thirteen research works, four data sources, and two FIFA materials. This does not mark full papers or video contents as reviewed.
- [x] Audit the four existing proposal references and identify unsupported equivalences and unverified method choices in the evidence review and initial claim ledger.
- [ ] Locate Angry Paul's own publication/account where possible. Trace the attributed article and third-party recordings to their origins; distinguish original, repost, recording, and interpretation. If the original cannot be recovered, document the search and the exact secondary version used.
- [ ] Read/watch the relevant principal materials in context. Record source ID, publication version, paragraph or start/end timestamp, brief quote or paraphrase, intended meaning, coach/team/period, exceptions, and unresolved ambiguity in `data/material_codes.csv`. Do not invent timestamps or infer content from a title.
- [ ] Verify whether the named coaches are examples of ideal types or claims about specific seasons. Check the material's own account of the framework's origin rather than treating repost attributions as established authorship.
- [ ] Extract the actual samples, variables, methods, findings, and section/page locators from the studies used to justify an implemented method. Prioritize R02, R06, R08, R09, and R10. Keep unread or abstract-only sources labeled accordingly.
- [ ] Compare with the closest existing representations, especially same-data topic modeling (R09) and SoccerMix (R06). Describe this project's contribution as material-led interpretation and empirical comparison; do not claim the first event-based model of style.
- [ ] Extend `data/claim_evidence.csv` into a concept-to-indicator map: material claim, locator, interpretation, observable behavior, candidate numerator/denominator, data fields, possible alternative explanations, evidence status, and validation plan. Include counterexamples and conflicting sources.
- [ ] Review all 16 candidate event features and the full simulation dictionary against that map. Mark each as source-defined, source-adapted, our proposed operationalization, or currently unobservable. Add units, source ID, estimation status, and limitations before using a parameter as a coach trait.
- [ ] Specify the smallest supported tactical model: phases and context inputs, observable states, candidate actions or movement targets, parameter meanings, behavioral mappings, and measurable outputs. Select the formalism after reviewing materials and data. Record which parts are descriptive, executable, or still unidentifiable; do not fill missing mechanisms with unsupported rules.
- [ ] Pilot the observable definitions on a small training-only sample of contextual sequences, including failed pressure attempts, slower progressions, different score states, and ambiguous cases. Select across contexts before inspecting desired coach positions. Record sample selection and coding rules.
- [ ] For this individual project, recode a subset after a delay and report disagreements and rule changes. Do not label this as inter-rater reliability or expert agreement.
- [ ] Review the ten-second windows, component weights, median cutoffs, and defensive-event proxy. Distinguish published definitions from our choices, show component measures separately, and record retained or revised settings before holdout inspection. Explain any deviation from the frozen proposal in `docs/method_decisions.md`.
- [ ] Check both construct correspondence and data feasibility. If a concept cannot be supported, narrow the claim to the observable statistic or retain it as a documented research question. Do not silently equate intent with outcomes or adjust definitions to force four expected quadrants.

Acceptance requires traceable material claims for the framework used, a source-and-limitation record for every main axis, a training-only pilot, and a dated decision record. Missing original materials must remain explicit. If provenance or construct support remains unresolved, exploratory event plots may proceed with that limitation; claims that the framework itself has been validated must wait.

## M1 Data acquisition and coverage audit P0

Depends on M0. Planned outputs are `data/source_manifest.csv`, `data/download_manifest.json`, `data/coach_spells.csv`, `data/interim/events.parquet`, and `reports/data_quality.csv`.

- [x] Create a Python environment and a small dependency file for pandas, NumPy, SciPy, scikit-learn, matplotlib, PyArrow, and the chosen downloader. Record the tested versions after the first successful run.
- [x] Download Wyscout's 2017/18 England events, matches, teams, players, coaches, and event tag definitions. Locate the official dataset through the paper and record the final download URLs.
- [x] Cache each download and record source URL, retrieval time, file size, SHA-256, license or terms, and dataset version. Implement retries and skip files whose checksum already matches.
- [ ] Build a list of all available league matches and identify Manchester City, Liverpool, Manchester United, and Arsenal using stable IDs.
- [ ] Verify the coach for each match and coaching dates. Split a season at any change of coach.
- [ ] Count usable matches by team and coaching spell, periods covered, missing coordinates, missing tags, duplicates, and excluded records.
- [ ] Read the data's citation and redistribution terms. Commit the retrieval recipe and small audit outputs.
- [ ] Produce a provider field map for passes, shots, accurate outcomes, tackles or defensive duels, interceptions, restarts, and live-ball recoveries. Decide from the tag definitions which events support each feature.
- [ ] Normalize coordinates to 0 to 100 on both axes with the team in possession attacking toward positive x. Verify whether the provider already supplies team-relative coordinates before applying any reflection.
- [ ] Preserve both raw coordinates and normalized coordinates with a recorded direction source.
- [ ] Normalize period time into a monotonically increasing match clock. Preserve period, source event ID, event order, team, player, score before the action, and player-count state.
- [ ] Reconstruct possessions from controlled actions and explicit restarts. Resolve contested duels without manufacturing a succession of possession changes.
- [ ] Classify live-ball changes separately from corners, free kicks, throw-ins, kickoffs, and other restarts. A recovery requires a controlled change of team possession.
- [ ] Inspect at least ten possession sequences, including a goal, a foul, a half-time boundary, an unsuccessful pass, and a contested duel.

Acceptance requires every normalized event to map to a source event, valid coordinate bounds, reproducible event order, no possessions crossing periods, and an exclusion log. Confirm 380 scheduled England league fixtures against the downloaded match inventory and explain any discrepancy. The four focal spells must meet the profile threshold before M2 proceeds.

## M2 Match features and quadrants P0

Depends on M1 and M0A's concept-to-indicator review. The formulas below retain the frozen proposal's planned baseline; any evidence-based change must first be recorded in M0A and the decision log. Planned outputs are `data/processed/team_match_features.parquet`, `data/processed/splits.csv`, `reports/feature_quality.csv`, and `reports/analysis_settings.json`.

- [ ] Implement the supported candidates among the 16 proposed features in `data/feature_dictionary.csv`, recording exclusions and changes. Store source IDs, numerators, denominators, and applicability flags alongside each rate.
- [ ] Use open-play events for the two main axes. Exclude restarts and possession changes caused by the period ending.
- [ ] An eligible quick progression begins with a live-ball recovery at x below 66.667. Count a success when controlled possession reaches x at or beyond 66.667 within 10 seconds and before possession ends.
- [ ] Tag a transition shot only when it occurs within 10 seconds of the same possession's live-ball recovery. Preserve recoveries that begin inside the attacking third for the shot statistic.
- [ ] Estimate defensive activity height from open-play tackle and interception locations. Resolve overlapping tags and duplicate records once per event. Keep tackle and interception distributions available separately.
- [ ] Mark zero-denominator rates as missing with an explanatory flag. Define the minimum event count before inspecting results.
- [ ] Split whole league matches chronologically into 70 percent training and 30 percent holdout. Both teams and all events from a match share the same assignment.
- [ ] Check the 10 training and 5 holdout appearance rule. If it fails for a historical spell, document a time-blocked alternative before fitting and freeze that alternative.
- [ ] Fit means, standard deviations, missing-value handling, and quadrant cutoffs on training records only. Exclude axes with unsupported denominators from scoring and list exclusions.
- [ ] Compute `transition_index = 0.5 * z(quick_progression_rate) + 0.5 * z(transition_shot_share)` using the saved training scaling parameters.
- [ ] Export the two transition components separately and inspect their agreement and opportunity counts. A composite must not conceal opposing component behavior; use only the interpretation supported by the material review.
- [ ] Save the fitted descriptive representation and spell-specific estimates separately from the parameter specification. Link every estimated quantity to source features and uncertainty, and every proposed control to its intended decision or movement effect. Leave unsupported estimates empty.
- [ ] Set the defensive index to the median normalized x of the defined defensive actions. Save its raw scale and the training reference median.
- [ ] Center both indices on the medians across eligible training team-match records for the whole England league. Save sample counts and weighting rules. Do not refit either cutoff on held-out or historical data.
- [ ] Build coaching-spell rates from pooled counts and defensive locations, then apply the saved transformations. Report each spell's match and event counts.
- [ ] Add focused checks for direction changes, exact 10-second boundaries, half-time, restarts, a recovery already in the attacking third, duplicate defensive tags, a zero denominator, and shared-match split assignment.

Acceptance requires traceable formulas, fixed training transformations, interpretable missing values, and the same input/configuration producing the same feature table and split.

### Expected quadrants to record before evaluation

Positive x on the proposed figure means a higher measured quick-transition index. Positive y means recorded defensive actions occur higher up the pitch. The following are provisional hypotheses from the attributed commentary framework; the source's applicability to each 2017/18 spell remains to be verified in M0A. They are not externally labeled ground truth.

| Coach and 2017/18 team | Expected attack index | Expected defensive activity height |
|---|---|---|
| Guardiola, Manchester City | Below league cutoff | Above league cutoff |
| Klopp, Liverpool | Above league cutoff | Above league cutoff |
| Mourinho, Manchester United | Above league cutoff | Below league cutoff |
| Wenger, Arsenal | Below league cutoff | Below league cutoff |

Each axis is a proposed proxy for a tactical tendency. Preserve an uncertain or contrary result in the results table. Do not infer whole-team defensive-line height from event locations, equate successful recoveries with all pressing attempts, or treat a season's profile as the coach's timeless style.

## M3 Evaluation and clustering P0

Depends on M2. Planned outputs are `reports/profile_summary.csv`, `reports/holdout_metrics.csv`, `reports/sensitivity.csv`, and the figures listed below.

- [ ] Draw `reports/figures/quadrants.png` and a vector PDF with the full league context, four named cases, fixed axes and cutoffs, sample counts, and the figure's sign convention.
- [ ] Bootstrap whole held-out matches 2,000 times with the configured seed. Recompute each profile from its resampled events or sufficient statistics, keeping the fitted training transformation and cutoffs fixed.
- [ ] Resample league fixtures jointly when estimating comparisons involving opposing teams. This preserves the dependency between their observations.
- [ ] Export marginal 95 percent percentile intervals for both indices and the fraction of bootstrap samples in each quadrant. State that the marginal intervals are separate intervals.
- [ ] Label a case as clear support under the proposal rule only when both marginal intervals stay on their expected sides. Label boundary-crossing intervals as uncertain and opposite-side results as contrary evidence.
- [ ] Count supported, uncertain, and contrary cases out of four. Avoid describing the four cases as independent classifier accuracy.
- [ ] Qualify those labels as agreement with provisional expectations under the chosen measurement and cutoff rules. A mismatch alone does not falsify the source framework, and stable agreement alone does not establish construct validity. Report material-coding evidence separately.
- [ ] Compare distances between training and held-out spell profiles on the full feature set. Use training scaling and identical eligible spells for the possession-share/forward-pass-share baseline. Rank whether each held-out profile is nearest its own training counterpart and report uncertainty.
- [ ] Check quick progression and recovery windows of 5, 10, and 15 seconds. Check transition component weights of 0.25/0.75, 0.5/0.5, and 0.75/0.25. Refit variant training transformations using training data only, then evaluate each frozen variant.
- [ ] Compare tackle-only, interception-only, and combined defensive activity height where counts permit.
- [ ] Compare drawing/eleven-versus-eleven records with the main sample, then home/away and opponent-strength groups where support is sufficient. Use opponent-strength information available before the match and document its source.
- [ ] Fit hierarchical clustering on scaled training match features or training spell profiles, with the chosen unit stated. Compare 2 to 6 groups, with eligible sample counts determining the feasible range.
- [ ] Prefer training team-match records to discover league-wide structure, then summarize each spell's distribution across styles. Finalize the unit, distance, linkage, and eligible features after M0A and before holdout inspection. Save transformations, the fitted hierarchy, selected grouping, and cluster feature summaries.
- [ ] If assigning held-out records to discovered styles, predefine a training-prototype distance rule and save its prototypes. Do not rerun clustering on combined train/holdout data or imply that the assignment rule is a new fit of the hierarchy.
- [ ] Use silhouette scores, resampling stability, and cluster feature summaries to select and interpret a solution. Keep quadrant labels out of fitting and cluster selection.
- [ ] Compare hierarchical clustering with seeded k-means on identical transformed training data, feasible group counts and a predeclared selection budget. Save both configurations; assess group structure and stability without choosing by desired coach positions.
- [ ] Run feature-family ablations for attack/progression, passing and defense using a grouping declared from the concept map. Refit each variant on training only, freeze it, and compare common outcomes on the same eligible holdout cases. Do not compare raw distance magnitudes across different feature dimensions.
- [ ] Distinguish frozen-model uncertainty from full training-pipeline discovery stability. Record whether each resampling run refits transforms, grouping and prototypes, and preserve whole-match dependencies.
- [ ] Export `reports/figures/cluster_heatmap.png`, `reports/figures/profile_comparison.png`, and `reports/figures/holdout_stability.png` with units and legends.
- [ ] Inspect representative sequences from one supported, one uncertain, and one contrary case if those outcomes occur. Write down whether tactical interpretation or event coverage explains the pattern.

Acceptance requires fixed held-out comparisons, visible uncertainty, a baseline using the same sample, and traceable results for every hypothesis. All reported numbers and figures must be generated by saved scripts.

## Historical and coaching succession comparisons: core P0, expansion P1

Can begin during M1. Final analysis depends on M2 and on provider comparability.

- [ ] P0: complete at least one same-coach cross-spell comparison and one documented professional-tie comparison, each with eligible profiles and provider/context checks. Record selection before looking at desired results. If no defensible pair is available, leave the corresponding RQ3 result unanswered and record the evidence gap.

- [ ] Audit StatsBomb competition and match lists for Barcelona 2010/11, Arsenal 2003/04, and Leverkusen 2023/24. Record actual available matches, coach names, event fields, and 360 availability.
- [ ] P1: expand beyond the core pairs toward 8 to 12 eligible profiles. A second covered Arsenal or Barcelona season is a candidate. Ancelotti and Arteta require a verified source and sufficient usable matches before inclusion.
- [ ] Pin the StatsBomb source revision and record event schema versions. Keep its adapter separate from Wyscout's adapter while exporting a shared event schema.
- [ ] Compare event definitions, clock handling, recovery reconstruction, and defensive tags. Use jointly covered matches for a direct provider check if available. Otherwise report the remaining source confounding.
- [ ] Apply the England reference only to fields with demonstrated mapping parity. Use source-specific descriptive plots when a common reference is unsupported, with the chosen reference clearly labeled.
- [ ] Verify coaching relationships using primary club or interview sources. Save relation type, dates, and a source URL in `data/coach_relations.csv`.
- [ ] Compare matched contexts for the same coach across clubs and different coaches with documented ties. Record changes in squad, competition, era, and provider alongside interpretation.
- [ ] Export `reports/historical_coverage.csv`, `reports/figures/style_evolution.png`, and a short case-comparison section for the report.

Core acceptance requires both relation types, transparent inclusion/exclusion reasons, match counts for each displayed profile, uncertainty and a clear comparison population. Expansion has its own coverage target. A coverage audit alone does not answer RQ3; missing historical evidence remains an explicit unanswered result.

## M4 Reproduction, report, and video P0

Depends on the core M3 results. Planned final outputs are the runnable repository, `reports/final_report.pdf`, final figures/tables, and a five-minute presentation video or submission link.

- [ ] Organize implementation into `src/tacticmap/` with provider adapters, possessions, features, indices, evaluation, clustering, and plotting modules as needed. Add CLI entry points after their implementations work.
- [ ] Provide one documented sequence that downloads or locates cached inputs, builds features, fits profiles, evaluates, and renders figures. Fail with actionable messages when data are missing.
- [ ] Save dependency versions, source checksums, seed, split file, configuration, and run timestamp with every final result set.
- [ ] Run the documented workflow from a fresh environment or a clean clone and compare summary results. Verify there are no absolute user-specific paths in the workflow.
- [ ] Update README with working commands, actual data coverage, and a compact result overview.
- [ ] Write the report around the research questions, data and exclusions, feature definitions, methods, results, interpretation, limitations, and follow-up work.
- [ ] Add related work that compares definitions, evidence, and methods rather than listing citations. Address the closest same-data study and separate commentary claims, institutional definitions, published findings, and our design choices.
- [ ] Organize the findings around RQ1 to RQ4 and, if attempted, RQ5. Explain how the implemented mining algorithm contributes to the tactical model; include algorithm settings, learned outputs, baseline comparisons, and limitations in the software/report.
- [ ] Explain reconstruction uncertainty, weak evidence about off-ball defense, cross-provider effects, small samples, and the role of commentary hypotheses where they affect conclusions.
- [ ] Document the parameter dictionary's units, intended behavior, evidence level, and estimated status. Keep unestimated simulation controls distinct from calculated match features in file names and tables.
- [ ] Describe how the delivered model connects material concepts, observed features, estimated profiles, and intended executable behavior. State which layers are implemented and validated and what evidence is still needed to run or calibrate the remaining layers.
- [ ] Cite data versions, methods, the tactical framework, and AI assistance. Cite the exact repost/recording when that is what was reviewed; include paragraph or verified timestamp locators for principal claims. Audit every substantive claim against the cited passage, including disconfirming evidence. Do not cite unread originals as if reviewed.
- [ ] Include a compact provenance appendix linking main concepts to materials, indicators, field availability, and decision-log entries. Report unresolved source and measurement gaps and deviations from the frozen proposal.
- [ ] Outline and record the five-minute video. Allocate about 40 seconds to motivation, 50 to data, 70 to methods, 100 to findings, and 40 to limitations and follow-up.
- [ ] Check the rendered report, audio, duration, figure labels, links, and required submission fields.
- [ ] Commit final source and small outputs, tag the submitted version, and verify the remote commit. Confirm the report and video refer to that version.
- [ ] Submit the required artifacts before the verified Canvas cutoff and retain the receipt locally.

Acceptance requires a reproducible run, consistent figures and report values, complete attribution, a playable video, and a recorded submitted version.

## M5 Local simulation P2

Start after the core model definitions and parameter evidence are established and suitable tracking has been verified. The frozen proposal makes this extension conditional; workload alone is not an evidence-based reason to reject it. Keep course submission status distinct from the longer-term research backlog.

- [ ] Check whether accessible tracking trajectories support 5 to 10 second defensive-transition segments. Record the source, permitted use, and sample count.
- [ ] Review R08/R13 and the actual tracking cohort before selecting validation targets. Anonymous or unrelated-team samples can support method development but cannot validate a named coach's tactical parameters. Call an uncalibrated prototype a mechanism demonstration.
- [ ] Choose two controls such as counterpress duration and recovery urgency and explicitly define how each changes player movement or task assignment.
- [ ] Build a small seeded two-dimensional scenario with fixed players, initial state, and opponent policy. Add a retreat-to-shape baseline.
- [ ] Compare held-out movement direction and spatial occupancy if real trajectories are available. Report parameter-response checks separately from comparisons with real data.
- [ ] Save a small animation and metric table if the prototype reaches its acceptance criteria.
- [ ] If the extension lacks adequate evidence, write its missing data and implementation requirements in future work. If unfinished at submission, state its actual status rather than claiming validation.

## Suggested commit sequence

1. `Initial commit with proposal and implementation plan`
2. `Add evidence review and material-led research requirements`
3. `Add data inventory and reproducible downloads`
4. `Normalize events and reconstruct possession sequences`
5. `Add match features and frozen training splits`
6. `Fit tactical indices and produce quadrant profiles`
7. `Evaluate holdouts uncertainty and sensitivity`
8. `Add core historical comparisons and behavioral parameter specification`
9. `Complete report video materials and reproduction guide`

Each later commit should record the evidence for any newly completed checklist items.

## Progress log

| Date in Eastern Time | Work completed | Evidence |
|---|---|---|
| 2026-12-09 | Repository preparation and planning | Proposal files, README, TODO, configuration, and inventories in the initial revision |
| 2026-12-09 | First-pass evidence and literature audit; implementation plan now requires principal-material provenance and construct checks | `docs/evidence_review.md`, 22-source catalog, bibliography, initial claim ledger, and M0A. Video contents, full-paper method extraction, and data downloads remain pending. Proposal remains frozen. |
| 2026-12-09 | Clarified the ultimate football-tactics modeling objective and its connection to course deliverables | Modeling objective above and M0A/M2/M4 tasks connect concepts, states/actions, parameter effects, fitted profiles, and validation. Full-match execution remains a later goal; proposal unchanged. |
| 2026-12-09 | Decomposed the frozen proposal into four core RQs and a conditional behavioral RQ; made the implemented mining model an explicit core deliverable | RQ/method/evaluation table, M3 fitted-clustering outputs, and M4 RQ reporting; checked syllabus section 5.1.5 and distinguished the local draft rubric. Proposal unchanged. |
| 2026-12-09 | Tightened the model contract, algorithm comparisons and validation layers; promoted minimum RQ3 cases to P0 | `docs/model_contract.md`, `docs/method_decisions.md`, M3 comparison/ablation tasks and RQ3 core acceptance. No experiments completed; proposal unchanged. |
| 2026-12-09 | Started implementation in PR #15; retrieved and checksum-backed up official event/tracking inputs; inspected training sequences and refined control semantics | 652 StatsBomb event files, seven Wyscout source files, six Metrica event/tracking files; download manifests, source/method records, `reports/pilot_coding.csv`, regression tests. Main model fitting still pending final normalization. |

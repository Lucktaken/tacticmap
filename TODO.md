# tacticmap implementation TODO

Owner: Yifei Xu. Research release: December 9, 2026 (America/New_York). The supplied submission guide gives December 11, 2026, 11:59 p.m. Eastern; the author's latest instructions require 10-15 report pages. Actual Canvas submission/access and receipt remain unverified. The proposal DOCX, PDF and extracted text remain frozen. This file records implementation corrections and actual evidence, including uncertain results.

## Current delivery stages

Merged PR18 at `5e7ab76` is the accepted research baseline; the author merged report PR22 at `3830bfc`. The report, software and video are separate stages; old M4 checks below describe archived v1 production, not current deliverable acceptance.

- [x] Stage 1 / #19: author reviewed and merged the 14-page report through PR22. It covers RQ1-4, methods/results, principal-material provenance, 21 active references including AI attribution, qualified quadrant/history analysis and the conditional simulation appendix. The access audit retires unavailable AP01, repairs paper entry points and distinguishes abstract/record/full-text access.
- [x] Supply editable manuscript, expanded Markdown, reproducible report builder, numerical/source audit and layout review evidence under `reports/stage1_report/`.
- [x] Replace the plain report template with the editorial edition; regenerate `tacticmap_report_editorial.pdf` and the canonical PDF, retain 14 pages and byte-identical manuscript content, and inspect the new layout page by page.
- [x] Record the author's December 11 confirmation of report review and subsequent merge of PR22; retain the requested author-contribution/AI disclosure and formal report prose.
- [x] Stage 2 / #20: author accepted and merged PR23 at `1a470ab`; portable explorer, verified CLI/browser paths and synchronized 15-page report are complete.
- [x] Stage 3 / #21 preparation: eight editable slides, 500-word English script, cumulative 300-second plan, seven slide advances, software interaction cues and source/AI attribution. Native PowerPoint/Word renders inspected; the accepted report remains frozen.
- [ ] Stage 3 / #21 recording: the author records their own narration/software segment, verifies actual duration, audio/captions and readability, then submits the video. The preparation PR remains separately reviewable and unmerged.
- [ ] Parent #14: verify instructor access, submit both Canvas assignments and retain actual receipts.

Stage 1 preserves the frozen proposal and archived v1 PDF/video. The latest author-supplied requirements override the earlier incomplete one-page guide on report length. Production and artifact checks do not imply author acceptance or course submission.

## Active content revision after PR18 review

The completed v1 milestone checklists below are historical, not accepted final conclusions. Current research content and evidence are in reports/revision_v2/research_findings.md. The author reviewed and accepted this research content for merge through PR18. The author review identifies dominance confounding, weak attack-axis temporal stability, small profile-identification samples and a missing Guardiola Barcelona-City comparison. This revision strengthens the research content before a separate software stage. The original proposal, report/video, protocols and evaluation artifacts remain unchanged.

- [x] Recompute all-feature temporal stability and opportunity counts for all twenty clubs in each complete reference league.
- [x] Audit dominance correlations, then compare raw, possession-adjusted and context-adjusted club-profile clustering with algorithm, resampling and unimodal-null controls.
- [x] Add twenty-class match-level logistic/random-forest comparisons with a paired two-feature baseline, training-only tuning, fixture-level uncertainty and permutation diagnostics.
- [x] Separate all-season descriptive quadrants from predictive holdout evaluation; use a denser recovery-based attack axis, pooled-club reference cutoffs, all twenty league clubs and verified-coach overlays.
- [x] Restore the proposal's Guardiola Barcelona-City comparison on the five parity-screened observables, retaining provider/era/competition caveats.
- [x] Revise the RQs and claims from actual evidence and prepare a small-table/model interface contract for the next software stage; no UI or controller expansion in this pass.

Settings are recorded in configs/research_revision_v2.json before fitting this revision. Because the v1 holdout and its weaknesses have already been reviewed, revised tests are retrospective exploratory evidence, not fresh confirmatory validation. Possession adjustment can remove a real part of tactics; raw/adjusted differences are a sensitivity analysis. Club classification measures repeatability, not coach identity or tactical-school truth. The anonymous movement prototype moves to an appendix; its boundary optimum must be revisited with new validation evidence before software calibration claims.

## Modeling objective and intended outputs

The ultimate objective is an evidence-grounded, parameterized model of football tactics that can support executable football-game behavior. Implemented chain: attributed concepts -> observable events -> 16-dimensional match representation -> learned hierarchical styles and coaching-spell summaries -> behavioral interface -> two-control local movement experiment. Event rates do not identify utilities or a coach's policy. No learned named-coach-to-controller transfer is established.

## Research questions and data-mining contribution

| RQ | Revised research question | Current evidence | Scientific boundary |
|---|---|---|---|
| 1 | Which observables are stable and how strongly do they track dominance? | All sixteen indicators, two temporal splits, counts and possession associations | Temporal drift/noise are not separated; not expert construct validity |
| 2 | Does structure persist after adjustment at the correct unit? | Twenty training club profiles, Ward/k-means, raw/conditional representations, 100 refitted bootstraps and Gaussian diagnostic | Weak adjusted stability; no verified tactical schools |
| 3 | What persists across spells under available parity? | Existing core pairs plus five-field Guardiola Barcelona-City comparison over four Barcelona seasons | Provider/era/league/squad confounding remains |
| 4 | Do richer observables add repeatable match-level signal? | Twenty-class logistic/forest diagnostics, 228 held-out rows per provider, inner selection and paired inference | Retrospective exploratory club recognition, not coach or policy identification |
| 5, appendix | Can a supported control execute a short transition? | Archived anonymous v1 mechanism, with uncertainty and grid-boundary caveat | Revised controller and named-coach validation reserved for later evidence |

The current RQ evidence map is reports/revision_v2/rq_evidence.csv; the earlier reports/rq_evidence.csv remains a v1 snapshot. The main data-mining contribution combines conditional structure discovery and supervised repeatability with measurement audits. The software exposes this evidence without refitting research results.

## Stage two software: implemented for author review (#20)

- [x] Curate schema 1.0.0 with 156 profiles, saved model/diagnostic exports, provider terms and SHA-256 manifests; match all 1,920 accepted summary rows.
- [x] Implement standard-library profile/compare/structure/explore/verify commands, a self-contained offline HTML interface and deterministic v0.2.0 source/demo ZIP.
- [x] Preserve provider, reference, population, aggregation and model-unit keys; distinguish pooled summaries from training club means and expose missing/unvalidated states. Restrict cross-provider comparisons to approved Guardiola cases and five screened observables.
- [x] Preserve a versioned future state/action/policy boundary with unestimated controls. Learned groups and classifiers remain diagnostics; no new policy calibration or movement claim is introduced.
- [x] Validate numerical agreement and errors, the clean-environment three-line quick start, real offline browser filtering/downloads/map/diagnostics, and mobile layout. See reports/software_v1/.
- [x] Synchronize Section 10.3 and add Appendix D with actual software commands/screenshot; regenerate a 15-page PDF with unchanged research results and 21 references.
- [x] Preserve the release, bundle, sources, screenshots, tests and synchronized report in checksum-verified persistent storage.
- [x] Obtain author acceptance of the software: the author approved merging PR23; merged at `1a470ab`. Stage three now prepares materials for the author's recording, with the report frozen.
- [x] Obtain author content approval before merge: research content accepted for merge through PR18 (2026-12-09); the author performs the merge.

Implementation and acceptance evidence are in docs/software_stage2.md; runtime/schema details are in software/README.md and docs/software_schema.md. Optional future controller work requires new trajectory evidence and remains outside this release.

## Execution and issue tracking

Accepted research is in [merged PR #18](https://github.com/Lucktaken/tacticmap/pull/18); current delivery is tracked by #19-#21 and parent #14 in the [issue map](docs/github_issues.md). GitHub text is English. Important data have checksum-verified persistent storage; Colab was not needed. Completion means the analysis was performed, not that a hypothesis was supported. Repository release and course submission are separate.

## M0A Principal materials and prior research P0

- [x] Audit AP01-AP04 and record reviewed text, metadata-only leads and unsuccessful original-source searches.
- [x] Code seven attributed-text claims with passage descriptors; maintain the 24-source catalog, bibliography and method/claim ledgers.
- [x] Review applicable methods including SoccerMix, counterpress detection, the closest same-Wyscout sequence/LDA study and validity guidance; distinguish abstracts from read sections.
- [x] Inspect 16 structural boundary sequences from eight early training fixtures, revise reconstruction and reinspect; disclose AI assistance and no expert/video/inter-rater validation.

Original authorship and full speech remain unverified. Public audio returned HTTP 403 and was not bypassed. Indexed passage descriptors are not authenticated original paragraph numbers or invented video timestamps. This is an explicit research limitation.

## M1 Data acquisition and coverage audit P0

- [x] Pin/download/verify Wyscout, 652 StatsBomb event files and two Metrica games, with receipts and backups.
- [x] Normalize 1,096 provider-match records / 1,032 distinct fixtures / 3,065,879 provider events.
- [x] Resolve extra-time scores and one keeper-only score without inventing a shot; zero final score mismatches, duplicate IDs or nonmonotonic clocks.
- [x] Reconstruct control, contested actions, recovery and restart exclusions; add focused tests.
- [x] Exclude 14 unknown-coach target appearances from named profiles; document ineligible Ancelotti/Arteta/Bayern/Chelsea candidates.
- [x] Audit 64 shared World Cup fixtures: only five of 16 indicators pass; retain provider-specific references.

Evidence: source manifests, `reports/data_quality.csv`, `historical_coverage.csv`, `provider_parity.csv`, `coach_identity_exclusions.csv`.

## M2 Features and parameter definitions P0

- [x] Implement 16 traceable observables, pooled sufficient statistics and missing-denominator handling.
- [x] Freeze whole-fixture splits, training transforms/references and support rules before holdout.
- [x] Separate observed profiles from 56 policy/control candidates; unsupported coach coefficients stay null.
- [x] Identify two controls actually consumed by the executable prototype and disclose anonymous calibration.
- [x] Check period/restart/control/score boundaries, shared splits, serialization and support flags.

Evidence: feature dictionary, model/cohort protocols, `reports/parameter_spec.json`, `observed_parameter_proxies.csv`, `model_spec.json`.

## M3 Evaluation and clustering P0

- [x] Fit Ward/Euclidean and seeded k-means; evaluate K=2-6 with predeclared selection and minimum size five.
- [x] Refit transforms/clusters/medoids in 30 discovery bootstraps; save candidate scores and medoids.
- [x] Freeze nearest-medoid extension and 99th-percentile distance threshold; retain an unknown bin.
- [x] Run 2,000 joint fixture resamples, same-case baseline, paired differences, three ablations and accepted-only diagnostics.
- [x] Preserve four uncertain quadrant outcomes and separate marginal intervals; report bootstrap frequencies without treating them as theory probabilities.
- [x] Run 324 sensitivity combinations and drawing-11v11, venue and prior-opponent contexts where available.
- [x] Generate scientific figures with units, counts, cutoffs, attribution and limits.

No supported or contrary case occurred; none was fabricated. The training pilot checks reconstruction, while independent expert construct validation remains future evidence. Paired baseline intervals cross zero. Coarse mixtures lose fine profile identity.

## Historical and coaching succession comparisons: core P0, expansion P1

- [x] Complete both declared core pairs with all 16 deltas, marginal intervals and source-specific reference scales.
- [x] Verify the Guardiola-Alonso Bayern professional tie using UEFA; distinguish it from the elsewhere/later coaching samples.
- [x] Expand to 12 eligible spells with actual split counts.
- [x] Report partial schedules, unavailable opponent contexts and unsupported observations; avoid causal claims.

Evidence: coach relations, `reports/core_case_comparison.csv`, `context_checks.csv`, `figures/style_evolution.png`.

## M4 Reproduction, report, and video P0

- [x] Package all acquisition/build/audit/train/evaluate/analyze/simulate/plot/report/predict/backup/restore stages.
- [x] Save dependencies, source hashes, seed, splits, protocols, fitted artifacts and locks.
- [x] Write README and reproduction guide with actual scope, commands and restoration.
- [x] Write the English report with related work, results, complete core-pair differences, provenance and AI disclosure.
- [x] Produce the five-minute narrated English walkthrough, captions, script and timing receipt.
- [x] Complete independent clean-clone numerical reproduction: 4384 feature rows, 12 core tables and byte-identical fitted JSON; see reproduction receipt.
- [x] Complete 13-page visual review, full 300.02-second video decode/audio checks and verified restore of 1438 files; see delivery and backup/restore receipts.
- [x] Preserve the historical v1 publication evidence. Its merge was reset; the author subsequently merged the accepted research revision through PR18. New delivery PRs require separate review and must not merge automatically.
- [x] Tag and verify tacticmap-research-v1 at research-artifact commit 5209caa; remote annotated tag and target checked.
- [ ] Verify Canvas cutoff/fields, submit author-reviewed artifacts and retain actual receipt.

The last item is course administration. No Canvas submission or human authorship review is claimed without observed evidence.

## M5 Local simulation P2

- [x] Pin synchronized anonymous Metrica data and predeclare game-1 training/game-2 testing.
- [x] Execute pursuit duration and recovery urgency with bounded movement and fixed opponent extrapolation.
- [x] Calibrate on 82 segments and test 71 against retreat and constant velocity.
- [x] Export displacement/direction/occupancy, paired conditional intervals and parameter-response tests.
- [x] Save the first eligible held-out animation by declared order, not favorable error.

ADE is 5.084 m versus 6.368 m retreat and 5.585 m constant velocity. The paired ADE advantage over constant velocity is uncertain; occupancy is not better. Only two anonymous controls are calibrated. Most controls and named-coach transfer remain unsupported.

## Progress log

| Date (Eastern) | Completed work | Evidence |
|---|---|---|
| 2026-12-09 | Planning, English issues, model contract and proposal preservation | Git history, 14 issues, PR #15 |
| 2026-12-09 | Sources, acquisition, reconstruction and pilot corrections | Catalog, manifests, tests and audit tables |
| 2026-12-09 | Frozen experiments, uncertainty, 12 profiles and simulation | CSV/JSON results and scientific figures |
| 2026-12-09 | Report, five-minute walkthrough and reproduction guide | PDF, MP4, SRT and documented CLI |

| 2026-12-09 | Author-review content revision: conditional discovery, reliability, match-level prediction, all-season maps, Guardiola comparison and software handoff | reports/revision_v2/, docs/review_response.md; report/video unchanged; no merge |
| 2026-12-09 | Main-conclusion framing, n=20 wording and quadrant robustness table; research content accepted for merge | reports/revision_v2/research_findings.md, docs/method_decisions.md D017 |

# tacticmap implementation TODO

**Review status:** Main was restored to its pre-merge contents through [rollback #16](https://github.com/Lucktaken/tacticmap/pull/16). The implementation is now in [draft PR #17](https://github.com/Lucktaken/tacticmap/pull/17), awaiting explicit author approval. Do not merge or enable auto-merge before that approval. Research artifacts and data remain preserved.

Owner: Yifei Xu. Research release: December 9, 2026 (America/New_York). The syllabus gives December 11 as the hard deadline; exact Canvas cutoff and submission receipt remain unverified. The proposal DOCX, PDF and extracted text remain frozen. This file records implementation corrections and actual evidence, including uncertain results.

## Modeling objective and intended outputs

The ultimate objective is an evidence-grounded, parameterized model of football tactics that can support executable football-game behavior. Implemented chain: attributed concepts -> observable events -> 16-dimensional match representation -> learned hierarchical styles and coaching-spell summaries -> behavioral interface -> two-control local movement experiment. Event rates do not identify utilities or a coach's policy. No learned named-coach-to-controller transfer is established.

## Research questions and data-mining contribution

| RQ | Core question | Implemented evidence | Scientific boundary |
|---|---|---|---|
| 1 | Which documented tendencies are measurable? | 16 observables, pooled estimates/intervals, 56-entry control specification | Most policy controls remain unestimated; intent is not observed |
| 2 | What structure is discovered, and how does it relate to four quadrants? | Ward K=2-6 selection, k-means, 30 refitted fixture bootstraps; both full models select K=2 | Four focal cases uncertain; source/construct validity provisional |
| 3 | What persists or changes across spells and professional ties? | 12 profiles; Wenger 2003/2015 and Guardiola 2010/Alonso 2023; all 16 deltas/intervals | Era, squad and competition confounded; no causal inheritance |
| 4 | Does the frozen model generalize beyond a simple baseline? | Chronological 70/30 fixture split; 2,000 joint resamples; paired baseline, three ablations, 324 sensitivity rows | Top-1 0.75 in each provider; improvement not established |
| 5 | Can controls execute a short movement model? | 82 train/71 held-out segments; two controls; retreat/constant-velocity baselines | Five-second anonymous open-loop evidence; no full-match validity |

The actual map is `reports/rq_evidence.csv`. Hierarchical clustering is the principal implemented mining algorithm. Materials and measurement support it rather than substitute for it. Syllabus section 5.1.5 requires software, a detailed report and a five-minute video. The local draft proposal rubric is not an official final-project specification.

## Execution and issue tracking

Delivery uses [PR #15](https://github.com/Lucktaken/tacticmap/pull/15) and the [14-issue dependency map](docs/github_issues.md). GitHub text is English. Important data have checksum-verified persistent storage; Colab was not needed. Completion means the analysis was performed, not that a hypothesis was supported. Repository release and course submission are separate.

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
- [x] Push final branch, verify both CI workflows, update 14 issue evidence records and mark PR ready; final merge is recorded by PR #15.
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

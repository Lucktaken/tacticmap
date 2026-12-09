"""Refresh release documentation and RQ evidence from completed experiments."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

README = """# tacticmap

**Review status:** Main was restored to its pre-merge contents through [rollback #16](https://github.com/Lucktaken/tacticmap/pull/16). The implementation is now in [draft PR #17](https://github.com/Lucktaken/tacticmap/pull/17), awaiting explicit author approval. Do not merge or enable auto-merge before that approval. Research artifacts and data remain preserved.

An evidence-grounded model of football tactical styles across coaches and seasons. SI 671 individual project by Yifei Xu.

The project connects attributed tactical concepts to 16 observable match indicators, fits hierarchical style models, compares 12 coaching spells, and implements a two-control defensive-transition movement model. The ultimate objective is executable football tactics. The delivered learned model is descriptive; no learned coach-to-controller transfer is established.

## Research release

Implementation and review: [PR #15](https://github.com/Lucktaken/tacticmap/pull/15). The proposal DOCX/PDF/text remain frozen. [TODO](TODO.md) records completed work, evidence boundaries and remaining course administration.

- [Final report](reports/final_report.pdf): questions, related work, data, methods, results and limitations.
- [Five-minute video](reports/project_presentation.mp4), [captions](reports/presentation_captions.srt), [narration script](reports/presentation_script.md).
- [RQ evidence map](reports/rq_evidence.csv), [24-source catalog](data/reference_catalog.csv), [decision log](docs/method_decisions.md).
- [Reproduction guide](docs/reproduction.md), [issue map](docs/github_issues.md), [model contract](docs/model_contract.md).

## Findings

The event analysis covers 1,096 provider-match records, 1,032 distinct fixtures and 3,065,879 provider events. Sixty-four World Cup fixtures are shared between Wyscout and StatsBomb. Only five of 16 indicators pass the declared parity screen, so each provider retains a separate reference league. Fourteen unknown-coach target appearances are excluded from named profiles.

Both full Ward hierarchical models select two groups. All four focal quadrant cases are uncertain under the declared interval rule. Full-feature held-out profile identification is 0.75 for each provider, compared with baseline 0.75 (Wyscout) and 0.625 (StatsBomb). Paired intervals cross zero; superiority is not established. Group mixtures summarize styles but lose fine profile identity. Same-coach and documented professional-tie comparisons are descriptive and confounded by squad, competition and era.

The anonymous tracking extension uses 82 training and 71 held-out continuous five-second segments. Calibrated movement ADE is 5.084 m, versus 6.368 m for fixed retreat and 5.585 m for constant velocity. Its paired ADE advantage over constant velocity is uncertain; occupancy does not improve over that baseline. The 56-entry specification contains proposed controls, not 56 estimated coach parameters; only two run in this calibrated prototype.

## Run

From the repository root with Python 3.12, create and activate a virtual environment. For the tested versions:

```text
python -m pip install -r requirements-tested.txt
python -m pip install -e ".[dev]"
tacticmap acquire --backup-root ../research_backups/tacticmap-data
tacticmap acquire-tracking --backup-root ../research_backups/tacticmap-data
tacticmap build
tacticmap audit
tacticmap train
tacticmap evaluate
tacticmap analyze
tacticmap simulate
tacticmap plot
tacticmap report
python -m pytest -q
python scripts/check_repo.py
tacticmap backup --backup-root ../research_backups/tacticmap-data
```

Source acquisition is resumable and checksum-verified. A fresh reproduction root should have no old evaluation lock; existing locks intentionally reject changed models/inputs. Do not tune the frozen protocol using held-out outcomes. Full instructions, inference and restoration are in [docs/reproduction.md](docs/reproduction.md).

Raw data, intermediate events and environments are ignored by Git. Small result tables, figures, report and video are versioned. Important data have a SHA-256-verified backup in a separate persistent local tree; this same-drive copy is not offsite protection. Colab was not required.

## Attribution and interpretation

The principal conceptual source is the indexed repost of the framework attributed to Angry Paul. Recording metadata were verified, but original authorship, speech content and timestamps remain unverified; inaccessible audio was not bypassed. The framework supplies provisional hypotheses. The source catalog records actual reading scope, including reviewed methods and metadata-only leads.

Wyscout/Figshare, Hudl StatsBomb Open Data and Metrica Sports sample data are acknowledged in the report and manifests. Raw files are not redistributed. StatsBomb research/noncommercial and brand terms apply; relevant figures include its logo. See [assets/README.md](assets/README.md).

OpenAI ChatGPT/Codex assisted with planning, sources, code, analysis and writing. The sequence pilot was AI-assisted event-log inspection, not expert video coding. The video uses standard synthetic English narration. Yifei Xu is the author responsible for reviewing the submission.
"""

REPRO = """# Reproduction and preservation

The scientific release is `tacticmap-research-v1` (December 9, 2026). Report and video use that research release date. A delivery receipt records source revision, artifact hashes and checks. Course submission is separate from repository release.

## Full workflow

Use Python 3.12. Create a new virtual environment without system site packages, activate it, install `requirements-tested.txt`, then `python -m pip install -e ".[dev]"`. Follow the commands in README in order from the repository root. Broad package minimum versions support development; the pinned versions define the tested numerical environment.

`acquire` retrieves pinned Wyscout article versions and StatsBomb revision; `acquire-tracking` retrieves pinned Metrica games. Downloads have receipts and hashes, and existing cache contents are checked. `build` reconstructs source-traceable events and sufficient statistics; `audit` checks scores, clocks, coverage and provider parity. `train` fits full/comparator/ablation models using training only. `evaluate` freezes input/model/configuration hashes before accessing held-out summaries. `analyze` adds context, sensitivity and pairwise results. `simulate` separately freezes calibration and tests game 2. `plot` and `report` render artifacts from saved tables. Existing evaluation locks intentionally reject changed inputs/models.

| Layer | Main outputs |
|---|---|
| Source versions | `data/*download_manifest.json` |
| Normalized events | `data/interim/{provider}/*.parquet`, ignored |
| Features and splits | `data/processed/team_match_features.parquet`, `splits.csv`, ignored |
| Fitted transforms, hierarchy, medoids and support | `artifacts/model/*.json`, ignored and backed up |
| Model and holdout results | `reports/model_spec.json`, `training_selection.csv`, `holdout_metrics.csv` |
| Coaching comparisons | `reports/profile_summary.csv`, `axis_intervals.csv`, `core_case_comparison.csv` |
| Behavioral interface | `reports/parameter_spec.json`, `observed_parameter_proxies.csv` |
| Movement experiment | `reports/simulation_*.csv`, `simulation_lock.json` |
| Final artifacts | `reports/figures/`, `final_report.pdf`, `project_presentation.mp4` |

The clean-clone experiment in `scripts/verify_reproduction.py` rebuilds from raw inputs in a separate clone and independent environment. A verified Windows directory junction shares the pinned raw files; no intermediate caches or fitted objects are copied. It tests computation from the same evidence, not a second independent data collection. The actual receipt is `reports/reproduction_check.json`. Numerical tables use relative tolerance 1e-9 and absolute tolerance 1e-10; fitted JSON is compared byte-for-byte. Run time depends on CPU/storage and the full evaluation bootstrap budget.

## New-match inference

Compute all required provider-specific whole-match features before prediction:

```text
tacticmap predict --provider wyscout --input my_wyscout_features.csv --output predictions.csv
```

Inputs require all 16 model feature columns. Do not mix providers or contexts. Outputs include candidate group, distance, support flag and final `style_group`. Unsupported matches are `unassigned`; the nearest candidate is retained for diagnostics. A group index has meaning only inside its own provider/model.

## Persistent backup and restoration

```text
tacticmap backup --backup-root ../research_backups/tacticmap-data
tacticmap restore --root ../restored_tacticmap --backup-root ../research_backups/tacticmap-data
```

Backups include raw archives/events/tracking, processed features, fitted models, evaluation artifacts and research outputs. Extracted Wyscout duplicates are regenerable from preserved archives. Each file is hashed after copying; the manifest records size and SHA-256. Restore rejects traversal, corruption and overwriting different existing files. Code/configuration come from Git: restore copies research data rather than creating a checkout. The manifest excludes itself to avoid self-reference.

The release uses a separate persistent local tree on the same drive. This protects against temporary-session loss and accidental working-tree changes, but not drive failure. No Colab runtime owns the only copy of important evidence. A future Colab run must copy and verify results back to persistent storage before disconnecting.

## Report and walkthrough

`tacticmap report` uses ReportLab. Render with Poppler and visually inspect every page. The MP4 is a narrated scientific-figure walkthrough, not a live Zoom recording. If Canvas requires a particular recording format, follow the actual instructions.

On Windows, install `.[presentation]` and run `python scripts/make_walkthrough.py` to regenerate the five-minute MP4, SRT and script. The optional helper uses the installed Microsoft Zira standard voice and FFmpeg; no voice cloning is used. WAV files stay ignored. Regenerated figures require regenerating the walkthrough. Timing and decoder checks record actual duration and audio presence.

## Terms and evidence limits

Raw provider files are not committed. Respect StatsBomb research/noncommercial and branding terms. Figshare API license fields were null at retrieval; do not infer a redistribution license from a secondary source. Metrica anonymous sample data are acknowledged. Source receipts preserve versions and hashes. Report endpoint access restrictions without bypassing them. Computational reproduction does not authenticate commentary sources or establish expert tactical validity.
"""

TODO = """# tacticmap implementation TODO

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
"""


def main():
    (ROOT/"README.md").write_text(README,encoding="utf-8")
    (ROOT/"docs/reproduction.md").write_text(REPRO,encoding="utf-8")
    (ROOT/"TODO.md").write_text(TODO,encoding="utf-8")
    rows = [
        ["RQ1","Wyscout/StatsBomb pinned manifests","16 observable features and pooled spell profiles; control specification","not applicable","reports/observed_parameter_proxies.csv;reports/parameter_spec.json","16 measured indicators; 56 proposed controls; unsupported policy estimates null","2000 fixture bootstrap intervals","Intent and most behavioral controls unidentified; AI event-log pilot not expert validation"],
        ["RQ2","Separate provider reference leagues, 532 training rows each","Ward Euclidean K2-6; training silhouette and 30 refitted fixture bootstraps","seeded k-means, n_init20","reports/training_selection.csv;reports/axis_intervals.csv","Both full Ward models select K2; four focal quadrant cases uncertain","Full-pipeline discovery ARI; fixed-model holdout intervals","Provisional commentary provenance; event proxies do not identify schools"],
        ["RQ3","12 eligible coaching spells from pinned sources","Two declared pairs; pooled differences and source-specific scaling","same-provider reference; context strata","reports/core_case_comparison.csv;reports/context_checks.csv","Same-coach and documented professional-tie comparisons completed","Marginal feature intervals, not multiplicity corrected","Era/squad/competition and historical support remain confounded"],
        ["RQ4","Whole-fixture chronological 70/30 split","Frozen profile ranking, mixtures, three family ablations, 324 sensitivity rows","possession-share/forward-pass-share","reports/holdout_metrics.csv;reports/paired_model_comparisons.csv;reports/sensitivity.csv","Full-feature top1 .75 per provider; no established improvement; coarse groups lose identity","2000 joint fixture bootstrap resamples; paired differences cross zero","Small candidate profile sets; diagnostic not independent coach classifier"],
        ["RQ5","Pinned Metrica games1/2; 82train/71heldout segments","Two-control five-second open-loop movement, train-grid calibration","fixed retreat and constant initial velocity","reports/simulation_metrics.csv;reports/simulation_comparison.csv","ADE5.084m vs retreat6.368m and constant5.585m","Paired segment intervals conditional on one heldout match; ADE vs constant interval crosses zero","Anonymous continuous-play subset; no full-match or coach-to-policy validation"],
    ]
    with (ROOT/"reports/rq_evidence.csv").open("w",newline="",encoding="utf-8") as out:
        writer=csv.writer(out)
        writer.writerow(["rq","data_version","implemented_method","baseline","outputs","result","uncertainty","unresolved_limitations"])
        writer.writerows(rows)
    plan=json.loads((ROOT/"docs/issue_plan.json").read_text())
    plan["status"]="research_implemented_course_submission_unverified"
    (ROOT/"docs/issue_plan.json").write_text(json.dumps(plan,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()

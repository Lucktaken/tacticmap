# tacticmap

Evidence-grounded football tactical modeling across coaches and seasons. SI 671 individual project by Yifei Xu.

The accepted research is in merged [PR18](https://github.com/Lucktaken/tacticmap/pull/18); the author reviewed and merged the report through [PR22](https://github.com/Lucktaken/tacticmap/pull/22). This software release makes those profiles and diagnostics inspectable offline. The proposal and archived v1 report/video remain unchanged.

## Open the software

Download and extract [the portable source/demo ZIP](software/tacticmap-0.2.0.zip), then double-click `software/tacticmap-explorer.html`. There is no server, account, installation or network requirement for the interface. Downloading the HTML alone also works; GitHub's HTML source preview does not run the application.

With Python 3.11 or later, these three commands work from the extracted archive or repository root without installing dependencies:

```text
python tacticmap.py verify
python tacticmap.py profile --provider wyscout --team "Manchester City" --season 2017/2018 --population club_season
python tacticmap.py explore
```

The explorer contains 156 period-specific profiles: forty complete club seasons and twelve verified coaching spells across three period selections. Compare raw observations, inspect reference training club means and conditional representations, explore the tactical map, or review clustering/classification/stability evidence. [Run instructions and examples](software/README.md), [schema and scientific scope](docs/software_schema.md), [acceptance evidence](reports/software_v1/browser_verification.json) and [release hashes](software/release_manifest.json) describe the exact supported behavior. Continuous profiles remain primary; no executable named-coach policy is inferred.

## Current review documents

- [Report PDF - editorial edition](reports/stage1_report/tacticmap_report_editorial.pdf), [readable report](reports/stage1_report/report.md), and [editable manuscript](reports/stage1_report/manuscript.md): 15 pages, including references and appendices. The accepted research prose and results are retained; Section 10.3 and the new Appendix D document the actual software, commands and screenshot. The named editorial PDF and canonical PDF have identical bytes.
- [Report compliance and review checklist](reports/stage1_report/review_checklist.md), [numerical audit](reports/stage1_report/numeric_audit.csv), and [validation receipt](reports/stage1_report/validation_receipt.json).
- [Citation access audit](reports/stage1_report/reference_access.csv): 21 active references checked by content retrieval or Chrome, with access scope recorded. Unavailable AP01 is retired; the current quadrant account uses explicitly secondary AP04, and the broken R07 PDF is replaced by a public record plus author code.
- [Revised research content and results](reports/revision_v2/research_findings.md)
- [Response to each author comment](docs/review_response.md)
- [Revised model contract](docs/model_contract.md)
- [Software implementation and acceptance evidence](docs/software_stage2.md)
- [RQ evidence](reports/revision_v2/rq_evidence.csv), [research model card](reports/revision_v2/research_model_card.json), [validation receipt](reports/revision_v2/validation_receipt.json)

## Research core

The ultimate goal is interpretable, parameterized football tactics with a path toward executable behavior. The current learned objects are descriptive profiles and diagnostics; observed event rates do not identify a named coach's decision policy.

The revised study connects all-feature temporal stability and dominance audits to raw/conditional club-profile discovery and match-level supervised diagnostics. Twenty training club profiles per complete reference league are compared using Ward and k-means, with unit-aligned nuisance adjustment, refitted fixture bootstraps and a unimodal geometry diagnostic. Twenty-class logistic and random-forest models use training-only forward selection and the same 228 held-out team-match rows per provider. The proposal's Guardiola Barcelona-City comparison is restored on five provider-screened observables.

**Main conclusion.** Tactical style can be quantified as continuous, strength-adjusted profiles, but these data do not support a small set of discrete schools. Passing structure is the most stable and discriminative signal; raw structure is dominated by match dominance; transition and forward-recovery concepts are weakly measured by events, so the attributed four-quadrant framework is neither confirmed nor refuted. See the [main conclusion](reports/revision_v2/research_findings.md#main-conclusion).

Key findings are qualified rather than forced into named schools. Wyscout pooled defensive height correlates r=0.900 with possession. After possession adjustment at the club-profile unit, Ward bootstrap median ARI falls to about 0.20/0.22 across providers, leaving weak discrete structure. In StatsBomb, raw-forest club-identification accuracy is 0.224 versus 0.110 for the two-feature baseline; the paired difference is 0.114 [0.057, 0.175], with a supplementary Holm diagnostic p=0.0096. Wyscout evidence is weaker and learner-dependent. Club recognition is not tactical-school validity. Original-definition full-season attack intervals still cross zero for all four focal cases, and City's point changes sign relative to the held-out subset.

These are retrospective exploratory revisions: the original holdout already informed the author's critique. Training-only fitting prevents direct fitting leakage but does not create a fresh confirmatory test. New-season and expert validation remain necessary.

## Reproduce this research revision

Use Python 3.12 and the pinned environment in `requirements-tested.txt`. The original verified raw/features/models are prerequisites; [docs/reproduction.md](docs/reproduction.md) describes the v1 acquisition/build workflow. Once those inputs are available:

```text
python scripts/run_research_revision.py
python scripts/run_unit_sensitivity.py
python scripts/build_revision_content.py
python scripts/validate_research_revision.py
python -m pytest -q
python scripts/check_repo.py
```

`configs/research_revision_v2.json` records the post-review protocol. `configs/research_unit_sensitivity.json` separately records the adjustment-unit correction. Small CSVs, fitted JSON and research figures are versioned under `reports/revision_v2/`; fitted forests and working artifacts remain local and persistently backed up. The portable JSON contains executable logistic coefficients but only metadata for forests, as labeled.

## Delivery stages

1. [Report #19](https://github.com/Lucktaken/tacticmap/issues/19): author reviewed and merged PR22. The synchronized report remains within the 10-15 page requirement, including references and appendices.
2. [Software #20](https://github.com/Lucktaken/tacticmap/issues/20): the author accepted and merged [PR23](https://github.com/Lucktaken/tacticmap/pull/23); the portable software is complete.
3. [Presentation/video #21](https://github.com/Lucktaken/tacticmap/issues/21): [eight-slide PPTX](presentation/tacticmap_five_minute.pptx), [500-word speaking pack](presentation/tacticmap_speaking_script.docx), [text script](presentation/speaking_script.md) and [recording guide](presentation/recording_guide.md) are prepared in a separate review PR. The 300-second plan includes all seven slide advances and an actual software segment. The author records the final video; recording, audio/captions and submission remain open. The accepted report is frozen.

Build the report from the accepted derived inputs with `python scripts/build_stage1_report.py`, then run `python scripts/validate_stage1_report.py` using `requirements-tested.txt` (includes pypdf). The builder performs no model fitting, verifies the frozen v1 artifacts, and produces a deterministic PDF, expanded Markdown, figures and evidence hashes. Page-by-page visual review remains necessary after edits. These are research/report commands; the portable software quick start above needs no research environment.

## Software validation and reproduction

The distributable bundle is generated by `python scripts/build_software_bundle.py` from accepted summaries/models and the preserved processed features, with agreement checks against all 1,920 approved profile-summary rows. `python scripts/package_software.py` creates the embedded HTML, deterministic ZIP and release hashes. Regeneration needs the research environment and local inputs; inspection uses the included bundle alone.

`python scripts/verify_software.py` verifies hashes and exercises the ZIP in a fresh venv with no pip/site packages or raw data. `python -m pytest -q` covers research semantics and software behavior. For real browser checks, install `requirements-browser.txt`, run `python -m playwright install chromium`, then `python scripts/test_explorer_browser.py`. The Windows run used an existing isolated headless Chrome via `--browser`; CI uses Playwright Chromium. Browser tooling is a development dependency only. [Validation receipts and screenshots](reports/software_v1/) record the inspected paths.

Weak clusters are optional and visibly qualified. A V2 club-profile model cannot be applied to a single match as if it were a club mean; its support rule needs separate validation. Classifier results are saved diagnostics; no metadata-only forest export is presented as executable prediction. Named-coach game controls require evidence beyond club classification and anonymous tracking. See [the implementation contract](docs/software_stage2.md).

## Preserved v1 evidence

[Archived report](reports/final_report.pdf), [archived video](reports/project_presentation.mp4), [original fitted model](models/fitted_models.json), [source catalog](data/reference_catalog.csv), [decision log](docs/method_decisions.md) and [TODO](TODO.md) retain the implementation history. V1 covers 1,032 distinct fixtures and twelve eligible coaching-spell profiles; its anonymous movement prototype is appendix evidence rather than the main mining contribution. Its urgency value is conditional on the original grid, with a boundary optimum and an uncertain ADE advantage over constant velocity.

Raw provider data are not redistributed. Wyscout/Figshare, Hudl StatsBomb Open Data and Metrica Sports are acknowledged in manifests and research content; provider terms apply and relevant views retain the StatsBomb logo. The attributed Angry Paul source remains indexed secondary text with unresolved original authentication. Yifei Xu developed the project concept, research objectives and overall design; OpenAI ChatGPT/Codex assisted with elaboration, methods, code, analysis and writing. Software acceptance and course submission remain separate from the accepted research report.

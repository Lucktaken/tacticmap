# tacticmap

Evidence-grounded football tactical modeling across coaches and seasons. SI 671 individual project by Yifei Xu.

**Content review:** the revised research content in [PR18](https://github.com/Lucktaken/tacticmap/pull/18) was reviewed and accepted by the author for merge. The original proposal and v1 report/video are archived unchanged; their conclusions are superseded by the revised research content below. The next stage is inspectable software; this pass strengthens research content and supporting experiments.

## Current review documents

- [Stage 1 report PDF - editorial edition](reports/stage1_report/tacticmap_report_editorial.pdf), [readable report](reports/stage1_report/report.md), and [editable manuscript](reports/stage1_report/manuscript.md): 14-page individual research report based on merged PR18. The author confirmed content review on December 11; the report now uses formal research prose and a contribution statement crediting the author's concept/design and AI-assisted elaboration. PR22 remains unmerged. The named editorial PDF and canonical PDF have identical bytes.
- [Report compliance and review checklist](reports/stage1_report/review_checklist.md), [numerical audit](reports/stage1_report/numeric_audit.csv), and [validation receipt](reports/stage1_report/validation_receipt.json).
- [Citation access audit](reports/stage1_report/reference_access.csv): 21 active references checked by content retrieval or Chrome, with access scope recorded. Unavailable AP01 is retired; the current quadrant account uses explicitly secondary AP04, and the broken R07 PDF is replaced by a public record plus author code.
- [Revised research content and results](reports/revision_v2/research_findings.md)
- [Response to each author comment](docs/review_response.md)
- [Revised model contract](docs/model_contract.md)
- [Stage-two software handoff and acceptance criteria](docs/software_stage2.md)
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

1. [Report #19](https://github.com/Lucktaken/tacticmap/issues/19): revised PDF and editable source for author review in a separate, unmerged PR. The latest submission instructions require 10-15 pages, including this draft's references and appendices.
2. [Software #20](https://github.com/Lucktaken/tacticmap/issues/20): begins after report acceptance; the final report receives actual run/inspection instructions when the artifact exists.
3. [Video #21](https://github.com/Lucktaken/tacticmap/issues/21): a separate five-minute recording following accepted report/software evidence.

Build the report from the accepted derived inputs with `python scripts/build_stage1_report.py`, then run `python scripts/validate_stage1_report.py` using `requirements-tested.txt` (includes pypdf). The builder performs no model fitting, verifies the frozen v1 artifacts, and produces a deterministic PDF, expanded Markdown, figures and evidence hashes. Page-by-page visual review remains necessary after edits. These commands build the report; they do not implement the pending explorer.

## Stage two: software remains to implement

The next deliverable will provide lightweight profile inspection and an offline explorer using approved small tables/models. This research pass exports 1,920 derived profile-summary rows and research model objects, and defines provider/reference/aggregation keys, uncertainty, missing/support behavior and future policy-adapter boundaries. A new `explore` or `profile` command and three-line offline quick start are planned acceptance criteria, not existing functionality.

Continuous raw/conditional profiles should be the primary software representation. Weak clusters stay optional and visibly qualified. A V2 club-profile model cannot be applied to a single match as if it were a club mean; its support rule must be separately validated. Named-coach game controls require evidence beyond club classification and anonymous tracking. See [the stage-two contract](docs/software_stage2.md).

## Preserved v1 evidence

[Archived report](reports/final_report.pdf), [archived video](reports/project_presentation.mp4), [original fitted model](models/fitted_models.json), [source catalog](data/reference_catalog.csv), [decision log](docs/method_decisions.md) and [TODO](TODO.md) retain the implementation history. V1 covers 1,032 distinct fixtures and twelve eligible coaching-spell profiles; its anonymous movement prototype is appendix evidence rather than the main mining contribution. Its urgency value is conditional on the original grid, with a boundary optimum and an uncertain ADE advantage over constant velocity.

Raw provider data are not redistributed. Wyscout/Figshare, Hudl StatsBomb Open Data and Metrica Sports are acknowledged in manifests and research content; provider terms apply and relevant figures retain the StatsBomb logo. The attributed Angry Paul source remains indexed secondary text with unresolved original authentication. OpenAI ChatGPT/Codex assisted with research, code and writing; no expert validation or author acceptance is implied. Course submission has not been performed.

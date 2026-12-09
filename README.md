# tacticmap

Modeling Football Tactical Styles Across Coaches and Seasons

SI 671 individual project by Yifei Xu. The ultimate objective is an evidence-grounded, parameterized model of football tactics that can support football-game behavior. The course project builds a descriptive model from match events, compares coaching spells, and specifies how supported tactical parameters relate to behavior. A four-quadrant view summarizes the representation; executable short-horizon simulation depends on suitable spatial evidence.

## Current status

Implementation is in progress through [PR #15](https://github.com/Lucktaken/tacticmap/pull/15). Official Wyscout inputs, 652 StatsBomb event files, and two anonymous Metrica tracking games have been downloaded and checksum-backed up. Adapters, controlled-possession reconstruction, feature generation, training/evaluation code, and a scoped movement prototype are implemented. Full data rebuilding and the main mining experiments are underway. The source catalog distinguishes reviewed material from metadata-only leads; original-framework provenance remains limited. Checkboxes in [TODO.md](TODO.md) record actual progress.

## Research questions

The main question is how match data and documented tactical concepts can support an interpretable, parameterized model of football tactics across coaches and seasons. The frozen proposal is unpacked into four core RQs and one conditional extension:

1. Which documented attacking and defensive tendencies can be represented by interpretable, measurable parameters?
2. What tactical style structure does hierarchical clustering reveal, and how does it relate to the attributed four-quadrant framework?
3. Which tendencies persist or change across a coach's spells and among coaches with documented professional ties?
4. How stable and discriminative is the fitted representation on unseen matches, relative to a possession-share/forward-pass-share baseline?
5. If suitable spatial data are available, can supported parameters drive a short defensive-transition model that resembles observed behavior?

Material-led interpretation defines concepts and constrains claims. Implemented and evaluated hierarchical clustering supplies the principal data-mining component. The core analysis includes match-level holdouts, uncertainty intervals, and sensitivity checks. See the [RQ/method/evaluation plan](TODO.md#research-questions-and-data-mining-contribution) for outputs and scope.

## Repository guide

| Path | Contents |
|---|---|
| [TODO.md](TODO.md) | Work packages, dependencies, acceptance criteria, and December 9 to 11 schedule |
| [docs/github_issues.md](docs/github_issues.md) | Live issue links, milestones, RQs, priorities and dependencies |
| [docs/model_contract.md](docs/model_contract.md) | Model inputs, fitted objects, inference, outputs, comparisons and validation boundaries |
| [docs/method_decisions.md](docs/method_decisions.md) | Dated implementation decisions and deviations from the frozen proposal |
| [docs/evidence_review.md](docs/evidence_review.md) | Audit of principal materials, prior findings, data boundaries, and implementation implications |
| [data/reference_catalog.csv](data/reference_catalog.csv) | Source IDs, findings, actual reading status, uses, and limitations |
| [docs/references.bib](docs/references.bib) | Importable bibliography for the 22 cataloged sources; review status is retained |
| [data/claim_evidence.csv](data/claim_evidence.csv) | Initial claim ledger, unsupported equivalences, and required follow-up evidence |
| [SI671_Project_Proposal.docx](SI671_Project_Proposal.docx) | Latest local proposal with the author's name |
| [SI671_Project_Proposal.pdf](SI671_Project_Proposal.pdf) | Existing proposal PDF |
| [docs/proposal.md](docs/proposal.md) | Searchable text extracted from the DOCX at initialization |
| [configs/analysis.json](configs/analysis.json) | Proposed thresholds, split policy, and analysis settings |
| [data/source_manifest.csv](data/source_manifest.csv) | Candidate coaching spells and data audit status |
| [data/feature_dictionary.csv](data/feature_dictionary.csv) | Sixteen proposed observable features and their definitions |
| [tactical_parameters_v0.json](tactical_parameters_v0.json) | Earlier simulation parameter design with unestimated values |
| [tactical_model_design.md](tactical_model_design.md) | Earlier exploratory design notes |

The proposal defines the frozen proposed scope; TODO records subsequent implementation reviews and deviations. Existing numerical settings and the earlier design notes are proposed choices pending evidence review. The simulation dictionary records proposed controls and evidence requirements. Estimated coach profiles will be stored separately when experiments produce them.

## Reproduction plan

Current commands, from the repository root with Python 3.12:

```text
python -m pip install -e ".[dev]"
tacticmap acquire --backup-root ../research_backups/tacticmap-data
tacticmap build
tacticmap audit
tacticmap train
tacticmap evaluate
```

Run source/construct review and declare protocol decisions before `train`, then freeze models before `evaluate`. Acquisition and normalization have been exercised; the main training/evaluation stages are implemented and still being verified. `requirements-tested.txt` records the local tested environment. The separate `simulate` command requires the Metrica tracking inputs; a public acquisition entry point and final end-to-end reproduction instructions are being completed.

Downloaded raw data, processed event tables, environment files, and temporary outputs are ignored by Git. The download manifest will record source versions, checksums, retrieval dates, and applicable terms. Small final summary tables and figures can be committed under `reports/` after review.

## Attribution

The four-quadrant idea is attributed to the commentator Angry Paul through the repost cited in the proposal. His articles and videos are the principal materials for interpreting the framework. The [source audit](docs/evidence_review.md) distinguishes this attribution from verified original publication: recording metadata has been checked, but speech content and timestamps remain pending. Research papers supply comparison methods and prior findings; event datasets supply empirical observations. Each source's scope and each dataset's citation and distribution requirements must be recorded before use or redistribution.

OpenAI ChatGPT and Codex assisted with project planning, proposal drafting, and repository preparation. The project author reviews the work and is responsible for the submitted material.

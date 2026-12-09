# tacticmap

Modeling Football Tactical Styles Across Coaches and Seasons

SI 671 individual project by Yifei Xu. The ultimate objective is an evidence-grounded, parameterized model of football tactics that can support football-game behavior. The course project builds a descriptive model from match events, compares coaching spells, and specifies how supported tactical parameters relate to behavior. A four-quadrant view summarizes the representation; executable short-horizon simulation depends on suitable evidence and time.

## Current status

The repository contains the frozen proposal, an implementation checklist, proposed settings, and an initial evidence audit. The [research review](docs/evidence_review_zh.md) records 22 sources and their reading/provenance limits. Original-material verification, data acquisition, feature extraction, and experiments are pending. Checkboxes in [TODO.md](TODO.md) record actual progress. Main indicators require the material and prior-work review in M0A before interpretation.

## Research questions

1. Do transition reliance and defensive activity height place the four 2017/18 Premier League cases in their expected quadrants?
2. Which similarities and differences appear across a coach's clubs and seasons and among coaches with documented professional ties?
3. What additional structure does clustering reveal in a representation with 12 to 16 event features?

The core analysis includes match-level holdouts, uncertainty intervals, and sensitivity checks. A short simulation of defensive transition is an extension with its own data and time requirements.

## Repository guide

| Path | Contents |
|---|---|
| [TODO.md](TODO.md) | Work packages, dependencies, acceptance criteria, and December 9 to 11 schedule |
| [docs/evidence_review_zh.md](docs/evidence_review_zh.md) | Chinese audit of principal materials, prior findings, data boundaries, and implementation implications |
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
| [tactical_model_design_zh.md](tactical_model_design_zh.md) | Earlier exploratory design notes |

The proposal defines the frozen proposed scope; TODO records subsequent implementation reviews and deviations. Existing numerical settings and the earlier design notes are proposed choices pending evidence review. The simulation dictionary records proposed controls and evidence requirements. Estimated coach profiles will be stored separately when experiments produce them.

## Reproduction plan

The implementation will provide a sequence of commands for downloading data, normalizing events, building features, fitting profiles, evaluating held-out matches, and exporting figures. The exact commands and dependency versions will be documented here as each stage becomes runnable.

Downloaded raw data, processed event tables, environment files, and temporary outputs are ignored by Git. The download manifest will record source versions, checksums, retrieval dates, and applicable terms. Small final summary tables and figures can be committed under `reports/` after review.

## Attribution

The four-quadrant idea is attributed to the commentator Angry Paul through the repost cited in the proposal. His articles and videos are the principal materials for interpreting the framework. The [source audit](docs/evidence_review_zh.md) distinguishes this attribution from verified original publication: recording metadata has been checked, but speech content and timestamps remain pending. Research papers supply comparison methods and prior findings; event datasets supply empirical observations. Each source's scope and each dataset's citation and distribution requirements must be recorded before use or redistribution.

OpenAI ChatGPT and Codex assisted with project planning, proposal drafting, and repository preparation. The project author reviews the work and is responsible for the submitted material.

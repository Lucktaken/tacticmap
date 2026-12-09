# tacticmap

Modeling Football Tactical Styles Across Coaches and Seasons

SI 671 individual project by Yifei Xu. The project uses match events to describe attacking and defensive styles, compare coaching spells, and examine a four-quadrant interpretation of tactical schools.

## Current status

The initial revision contains the proposal, a detailed implementation checklist, an analysis configuration, and data and feature inventories. Data acquisition, feature extraction, and experiments are pending. Checkboxes in [TODO.md](TODO.md) record actual progress.

## Research questions

1. Do transition reliance and defensive activity height place the four 2017/18 Premier League cases in their expected quadrants?
2. Which similarities and differences appear across a coach's clubs and seasons and among coaches with documented professional ties?
3. What additional structure does clustering reveal in a representation with 12 to 16 event features?

The core analysis includes match-level holdouts, uncertainty intervals, and sensitivity checks. A short simulation of defensive transition is an extension with its own data and time requirements.

## Repository guide

| Path | Contents |
|---|---|
| [TODO.md](TODO.md) | Work packages, dependencies, acceptance criteria, and December 9 to 11 schedule |
| [SI671_Project_Proposal.docx](SI671_Project_Proposal.docx) | Latest local proposal with the author's name |
| [SI671_Project_Proposal.pdf](SI671_Project_Proposal.pdf) | Existing proposal PDF |
| [docs/proposal.md](docs/proposal.md) | Searchable text extracted from the DOCX at initialization |
| [configs/analysis.json](configs/analysis.json) | Proposed thresholds, split policy, and analysis settings |
| [data/source_manifest.csv](data/source_manifest.csv) | Candidate coaching spells and data audit status |
| [data/feature_dictionary.csv](data/feature_dictionary.csv) | Sixteen proposed observable features and their definitions |
| [tactical_parameters_v0.json](tactical_parameters_v0.json) | Earlier simulation parameter design with unestimated values |
| [tactical_model_design_zh.md](tactical_model_design_zh.md) | Earlier exploratory design notes |

The proposal and TODO define the course scope. The earlier design notes retain broader ideas for later development. The simulation dictionary records proposed controls and evidence requirements. Estimated coach profiles will be stored separately when experiments produce them.

## Reproduction plan

The implementation will provide a sequence of commands for downloading data, normalizing events, building features, fitting profiles, evaluating held-out matches, and exporting figures. The exact commands and dependency versions will be documented here as each stage becomes runnable.

Downloaded raw data, processed event tables, environment files, and temporary outputs are ignored by Git. The download manifest will record source versions, checksums, retrieval dates, and applicable terms. Small final summary tables and figures can be committed under `reports/` after review.

## Attribution

The four-quadrant idea is attributed to the commentator Angry Paul through the transcript cited in the proposal. Source provenance and the original video remain part of the research checklist. Event data candidates include [Wyscout's research dataset](https://doi.org/10.1038/s41597-019-0247-7) and [StatsBomb Open Data](https://github.com/hudl/open-data). Each dataset's citation and distribution requirements must be recorded before use or redistribution.

OpenAI ChatGPT and Codex assisted with project planning, proposal drafting, and repository preparation. The project author reviews the work and is responsible for the submitted material.

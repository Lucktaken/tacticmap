# tacticmap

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

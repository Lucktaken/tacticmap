# Reproduction and preservation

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

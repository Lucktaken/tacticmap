# tacticmap 0.2.0: offline tactical profile explorer

Unzip the portable release and open `software/tacticmap-explorer.html` in a current browser. It contains its data, styles and code in one file; no account, server, download or installation is required. The same file is available directly in the repository. The interactive display is English.

## Three-line command quick start

From the extracted folder or repository root, with Python 3.11 or newer:

```text
python tacticmap.py verify
python tacticmap.py profile --provider wyscout --team "Manchester City" --season 2017/2018 --population club_season
python tacticmap.py explore
```

The first command validates bundle integrity, the second prints the full-season pooled profile, and the third writes and opens an offline HTML file. These commands use only Python's standard library; they also work with `python -S`, without site packages. Use `--no-open --output my-explorer.html` for noninteractive export. The full research environment is optional for browsing and queries.

## Explore the evidence

- **Profiles & comparison:** choose provider/reference, complete club season or verified coaching spell, and training/later/full period. Expand an observable to inspect its definition and conceptual sources. CSV/JSON exports preserve values and units. Pooling counts differs from averaging match rates; numerator/denominator populations make that distinction visible.
- **Raw and conditional:** raw pooled profiles cover 156 samples (40 reference clubs and 12 coaching spells over three periods). Saved raw/adjusted club means are available only for complete reference clubs in the training period. Invalid combinations display an explanation rather than substituted values. The four headline cards remain raw pooled context.
- **Historical comparisons:** choose verified coaching spells to compare Guardiola's Barcelona with City; only five parity-screened fields and their saved marginal intervals are shown. The World Cup parity screen does not remove era/provider/competition confounding. Wenger 2003/04-2015/16 and Guardiola-Alonso intervals use their original later-period subsets. Other comparisons show raw deltas with intervals labeled not estimated.
- **Tactical map:** see all twenty club seasons, verified-coach overlays where available, fixed training references, separate marginal intervals and boundary mass. Full-season descriptions are not predictive evaluation; bootstrap frequencies are not posterior school probabilities.
- **Learned structure:** inspect Ward/k-means training groups, medoids, standardized representative profiles, silhouette, ARI, possession associations and approximate Gaussian diagnostics. Group IDs are local to a provider/representation/model and do not denote validated tactical schools. Medoid assignments approximate the fitted groups and can disagree.
- **Mining evidence:** examine all classifier representations and temporal stability, including paired gains and conservative multiplicity diagnostics. Club recognition is not coach recognition or tactical truth.

## Precise CLI inspection

List available IDs, then select a complete record:

```text
python tacticmap.py profile --list --json
python tacticmap.py profile --provider wyscout --team Liverpool --season 2017/2018 --population verified_coach_spell --coach "Jurgen Klopp" --period full_descriptive --json
python tacticmap.py profile --provider wyscout --team Liverpool --season 2017/2018 --population club_season --period train --representation possession_adjusted_15 --output liverpool.json
python tacticmap.py structure --provider wyscout --representation possession_adjusted_15 --algorithm ward_euclidean
```

Profile IDs include provider, competition-season, population/cohort and period. Comparison deltas are **right minus left**:

```text
python tacticmap.py compare --left "statsbomb|La Liga_2010/2011|guardiola_barcelona_2010|full_descriptive" --right "wyscout|England_2017/2018|guardiola_city_2017|full_descriptive" --output guardiola.json
```

Mixed population/period, unsupported provider pairs, cross-provider unapproved fields, composite distances, single-match club-model queries and new-reference-season queries are rejected. Missing measurements stay null with a reason. No generic interval is invented. No current command predicts coach identity, labels a school, applies a forest metadata export, or transfers the archived v1 distance threshold.

## Bundle and reproduction

The JSON manifest pins schema/research/model versions, input hashes and the curated bundle hash. Every CLI operation verifies that hash. The portable ZIP includes the standard-library module, HTML template, aggregate bundle and schema; it contains no event rows, player traces or pickle artifacts. `release_manifest.json` records distribution hashes. Provider attributions and terms are in THIRD_PARTY.md and in the app.

Full acquisition/research reproduction remains documented in `docs/reproduction.md` in the repository. With the preserved research environment and feature table available, `python scripts/build_software_bundle.py` curates the bundle and checks all 1,920 approved reference values; `python scripts/package_software.py` rebuilds the HTML and deterministic ZIP. These are developer/reproduction steps, not prerequisites for normal use.

In the repository, behavioral tests run with `python -m pytest -q`; test tools and the research pipeline are not included in the minimal ZIP. The optional browser suite uses the pinned `requirements-browser.txt`, isolated Chrome/Chromium and disabled network. Clean-package verification and screenshots are retained in `reports/software_v1/`. All results remain retrospective exploratory evidence. The longer-term state/action/policy adapter is explicitly versioned and unestimated.

"""Curate derived research summaries for the dependency-free offline explorer.

This build reads the preserved feature table to expose sufficient-statistic
counts and historical profiles. It performs no new fitting or inference.
"""
from __future__ import annotations

import base64
import csv
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from tacticmap.features import FEATURES, pool

DEST = ROOT / "src/tacticmap/demo"
INPUTS = {}
RESEARCH = "2.0.0-research-review"
REFERENCES = {"wyscout": "England_2017/2018", "statsbomb": "Premier League_2015/2016"}
COUNTS = {
    "quick_progression_rate": ("quick_progressions_10", "eligible_recoveries"),
    "transition_shot_share": ("transition_shots_10", "shots"),
    "possession_share": ("controlled_seconds", "both_controlled_seconds"),
    "forward_pass_share": ("forward_passes", "valid_endpoint_passes"),
    "long_pass_share": ("long_passes", "valid_endpoint_passes"),
    "pass_completion_rate": ("completed_passes", "known_outcome_passes"),
    "passes_per_possession": ("pass_attempts", "possessions"),
    "wide_pass_share": ("wide_passes", "valid_endpoint_passes"),
    "attacking_third_entry_rate": ("third_entries", "possessions"),
    "shots_per_100_possessions": ("shots", "possessions"),
    "quick_recovery_rate": ("quick_regains_10", "observed_losses_10"),
    "recovery_to_shot_rate": ("recovery_shot_possessions_10", "recoveries"),
}


def hashed(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def src(name):
    path = ROOT / name
    INPUTS[name] = hashed(path)
    return path


def csvrows(name):
    return list(csv.DictReader(src(name).open(encoding="utf-8")))


def clean(value):
    if isinstance(value, dict):
        return {k: clean(v) for k, v in value.items()}
    if isinstance(value, (tuple, list, np.ndarray)):
        return [clean(v) for v in value]
    if isinstance(value, (np.integer, np.floating)):
        value = value.item()
    if isinstance(value, float) and not np.isfinite(value):
        return None
    return value


def table(name):
    return clean(pd.read_csv(src(name)).to_dict("records"))


def main():
    DEST.mkdir(parents=True, exist_ok=True)
    frame = pd.read_parquet(src("data/processed/team_match_features.parquet"))
    frame = frame[frame.context.eq("all")].copy()
    cohorts = json.loads(src("configs/cohorts.json").read_text())["profiles"]
    definitions = csvrows("data/feature_dictionary.csv")
    for row in definitions:
        # AP01 is a retired discovery source, not an active authority.
        row["source_ids"] = row["source_ids"].replace("AP01", "AP04 (secondary)")
    profiles = []

    def add_profile(rows, population, coach, cohort_id):
        for period in ["train", "holdout", "full_descriptive"]:
            subset = rows if period == "full_descriptive" else rows[rows.split.eq(period)]
            if subset.empty:
                continue
            s = pool(subset)
            values = {}
            for feature in FEATURES:
                numerator, denominator = None, None
                if feature in COUNTS:
                    a, b = COUNTS[feature]
                    numerator, denominator = float(s[a]), float(s[b])
                elif feature in ["defensive_activity_height", "high_defensive_action_share"]:
                    denominator = len(s["def_x"])
                    if feature == "high_defensive_action_share":
                        numerator = sum(x >= 100*2/3 for x in s["def_x"])
                elif feature == "ball_use_width":
                    denominator = len(s["ball_y"])
                elif feature == "progression_speed":
                    denominator = len(s["progression_speeds"])
                values[feature] = {"value": s[feature], "numerator": numerator, "denominator": denominator,
                    "valid_matches": int(subset[feature].notna().sum()), "low": None, "high": None,
                    "missing_reason": "Insufficient observable opportunities" if not np.isfinite(s[feature]) else None,
                    "uncertainty_scope": "No per-feature interval estimated for this pooled summary. Saved axes and historical contrasts have separate intervals."}
            profiles.append({"id": f"{s['provider']}|{s['competition_season']}|{cohort_id}|{period}",
                "cohort_id": cohort_id, "provider": s["provider"], "competition_season": s["competition_season"],
                "team": s["team"], "coach_filter": coach, "population_kind": population,
                "period_selection": period, "context": "all", "aggregation": "pooled_sufficient_statistics",
                "model_version": RESEARCH, "matches": len(subset), "first_date": str(subset.date.min())[:10],
                "last_date": str(subset.date.max())[:10], "values": values,
                "source_reference": "D01" if s["provider"] == "wyscout" else "D02"})

    for provider, season in REFERENCES.items():
        for team, rows in frame[frame.provider.eq(provider) & frame.competition_season.eq(season)].groupby("team", sort=True):
            add_profile(rows, "club_season", None, "club:"+team)
    for spec in cohorts:
        rows = frame[frame.provider.eq(spec["provider"]) & frame.competition_season.eq(spec["competition_season"]) &
                     frame.team.eq(spec["team"]) & frame.coach.eq(spec["coach"])]
        assert len(rows) >= 15, spec["id"]
        add_profile(rows, "verified_coach_spell", spec["coach"], spec["id"])
    assert len(profiles) == 156

    # Every pre-existing reference summary remains numerically identical.
    approved = csvrows("reports/revision_v2/software_profile_summaries.csv")
    lookup = {(p["provider"], p["team"], p["period_selection"]): p for p in profiles if p["population_kind"] == "club_season"}
    for row in approved:
        value = lookup[(row["provider"], row["team"], row["period_selection"])]["values"][row["feature"]]["value"]
        assert abs(value-float(row["value"])) < 1e-10

    diagnostics, club_means, axes, reliability, classification, permutation = [], [], [], [], [], []
    models = {}
    axis_models = {}
    for provider in REFERENCES:
        prefix = f"reports/revision_v2/{provider}"
        diagnostics.extend(table(prefix+"_clubunit_cluster_diagnostics.csv"))
        club_means.extend(table(prefix+"_clubunit_cluster_profiles.csv"))
        axes.extend(table(prefix+"_full_season_axes.csv"))
        reliability.extend(table(prefix+"_feature_reliability.csv"))
        classification.extend(table(prefix+"_classification.csv"))
        permutation.extend(table(prefix+"_permutation_importance.csv"))
        models[provider] = json.loads(src(f"reports/revision_v2/fitted/{provider}_clubunit_cluster_models.json").read_text())
        axis_models[provider] = json.loads(src(f"reports/revision_v2/fitted/{provider}_axis_reference.json").read_text())

    for p in profiles:
        if p["population_kind"] != "club_season" or p["period_selection"] != "train":
            continue
        conditional = {}
        for representation in ["raw_16", "possession_adjusted_15", "context_adjusted_15"]:
            fields = [r for r in club_means if r["provider"] == p["provider"] and r["team"] == p["team"]
                      and r["representation"] == representation and r["algorithm"] == "ward_euclidean"]
            conditional[representation] = {r["feature"]: r["profile_mean"] for r in fields}
        p["club_mean_representations"] = conditional

    boundary = table("reports/revision_v2/axis_boundary_audit.csv")
    for axis in axes:
        match = [r for r in boundary if r["provider"] == axis["provider"] and r["id"] == axis["population_id"]
                 and r["representation"] == axis["representation"] and r["source_table"] == "full_season_axes"]
        assert len(match) == 1
        axis["p_boundary"] = match[0]["p_boundary"]
    sources = csvrows("data/reference_catalog.csv")
    sources = [r for r in sources if r["id"] in ["D01", "D02", "AP02", "AP04", "R09", "R10"]]
    raw_logo = src("assets/statsbomb-logo.png").read_bytes()
    payload = clean({"schema_version": "1.0.0", "software_version": "0.2.0", "research_version": RESEARCH,
        "research_commit": "5e7ab765ee5a201b50ecd4de970d8ed6eb071221",
        "report_commit": "3830bfcdd90af1b8b9355de62123c0bac6489a86",
        "references": REFERENCES, "features": definitions, "profiles": profiles, "axes": axes,
        "axis_models": axis_models, "cluster_models": models, "cluster_profiles": club_means,
        "cluster_diagnostics": diagnostics, "classification": classification, "reliability": reliability,
        "paired_classification": table("reports/revision_v2/paired_classification_with_holm.csv"),
        "permutation_importance": permutation, "provider_parity": table("reports/provider_parity.csv"),
        "historical_guardiola": table("reports/revision_v2/guardiola_barcelona_city.csv"),
        "historical_core": table("reports/core_case_comparison.csv"),
        "coverage": table("reports/historical_coverage.csv"), "sources": sources,
        "inference_scope": "Retrospective exploratory evidence. Club identity is not coach identity or a validated tactical school.",
        "policy_interface": {"version": "1.0.0", "status": "unestimated", "estimated_coach_controls": {},
            "input_contract": ["state", "candidate_actions", "player_constraints", "opponent_context", "observable_profile"],
            "output_contract": ["action_scores", "movement_targets"],
            "reason": "Event summaries do not identify coach policies. A separately calibrated adapter requires coach-linked tracking."},
        "statsbomb_logo": "data:image/png;base64,"+base64.b64encode(raw_logo).decode(),
        "terms": {"purpose": "Noncommercial academic analysis; aggregate derived results only.",
            "statsbomb": "StatsBomb source attribution and logo are included. Provider terms apply; no raw events are distributed.",
            "wyscout": "Cite Pappalardo et al. (2019), Scientific Data 6:236. Figshare license fields were null at acquisition; no raw-data redistribution rights are inferred.",
            "urls": ["https://github.com/hudl/open-data", "https://doi.org/10.1038/s41597-019-0247-7"]}})
    path = DEST / "bundle.json"
    path.write_text(json.dumps(payload, separators=(",", ":"), allow_nan=False)+"\n", encoding="utf-8", newline="\n")
    # Never carry source match rows, coordinates, traces or pickles into this bundle.
    manifest = {"schema_version": "1.0.0", "software_version": "0.2.0", "bundle_sha256": hashed(path),
        "inputs_sha256": INPUTS, "builder_sha256": hashed(Path(__file__)),
        "profiles": len(profiles), "feature_measurements": sum(len(p["values"]) for p in profiles),
        "approved_summary_values_verified": len(approved), "raw_records_included": False,
        "models": "Club-unit medoid/adjustment JSON for reference diagnostics. No forest pickle, match prediction or new-season assignment is offered."}
    (DEST / "manifest.json").write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf-8", newline="\n")
    print(f"Curated {len(profiles)} profiles; checked {len(approved)} approved values; bundle {path.stat().st_size:,} bytes.")


if __name__ == "__main__":
    main()

"""Prespecified sensitivity, contextual cases and parameter evidence outputs."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from .evaluate import axes, profile_rows
from .features import FEATURES, pool, from_stats
from .storage import write_json


def run_analyses(root: Path):
    models = json.loads((root / "artifacts/model/models.json").read_text(encoding="utf-8"))
    cohorts = json.loads((root / "configs/cohorts.json").read_text(encoding="utf-8"))
    table = pd.read_parquet(root / "data/processed/team_match_features.parquet")
    profiles = pd.read_csv(root / "reports/profile_summary.csv")
    bootstrap = np.load(root / "artifacts/evaluation/bootstrap.npz")
    id_index = {s: i for i, s in enumerate(bootstrap["profile_ids"])}
    specs = [s for s in cohorts["profiles"] if s["id"] in id_index]
    protocol = json.loads((root / "configs/model_protocol.json").read_text(encoding="utf-8"))
    metadata = json.loads((root / "data/processed/match_metadata.json").read_text(encoding="utf-8"))
    opponent_strength = {}
    strength_rows = []
    for provider, competition in protocol["references"].items():
        matches = sorted([m for m in metadata if m["provider"] == provider and m["competition_season"] == competition], key=lambda m: (m["date"], m["match_id"]))
        history = {}
        for match in matches:
            teams = match["teams"]
            for team in teams:
                opponent = next(t for t in teams if t != team)
                previous_points, previous_matches = history.get(opponent, (0, 0))
                strength = previous_points / previous_matches if previous_matches >= protocol["opponent_context_minimum_prior_matches"] else np.nan
                opponent_strength[(match["match_id"], team)] = strength
                strength_rows.append({"match_id": match["match_id"], "team_id": team, "opponent_previous_matches": previous_matches, "opponent_prematch_ppg": strength})
            for team in teams:
                opponent = next(t for t in teams if t != team)
                own_score, other_score = teams[team]["final_score"], teams[opponent]["final_score"]
                points = 3 if own_score > other_score else 1 if own_score == other_score else 0
                old_points, old_matches = history.get(team, (0, 0))
                history[team] = (old_points + points, old_matches + 1)
    pd.DataFrame(strength_rows).to_csv(root / "reports/opponent_strength.csv", index=False)
    sensitivity, context_rows = [], []
    for spec in specs:
        provider = spec["provider"]
        held = profile_rows(table, spec, "holdout")
        strengths = np.asarray([opponent_strength.get((m, str(t)), np.nan) for m, t in zip(held.match_id, held.team_id)])
        stats = pool(held)
        for variant in models[provider]["axis_variants"]:
            features = from_stats(stats, variant["window"])
            locations = stats[{"combined": "def_x", "tackle": "tackle_x", "interception": "interception_x"}[variant["defense_source"]]]
            features["defensive_activity_height"] = float(np.median(locations)) if len(locations) >= 5 else np.nan
            attack, defense = axes(features, variant, variant["weights"])
            sensitivity.append({"id": spec["id"], "provider": provider, "window_seconds": variant["window"],
                "progression_weight": variant["weights"][0], "shot_weight": variant["weights"][1],
                "defense_source": variant["defense_source"], "transition_index": attack, "defensive_index": defense,
                "quadrant": ("transition" if attack > 0 else "organized") + ("_high" if defense > 0 else "_deep") if np.isfinite([attack, defense]).all() else "unsupported"})
        contexts = [("all", held), ("drawing_11v11", profile_rows(table, spec, "holdout", "drawing_11v11")),
                    ("home", held[held.home]), ("away", held[~held.home])]
        if np.isfinite(strengths).any():
            threshold = protocol["opponent_context_strong_threshold_ppg"]
            contexts += [("opponent_lower_prior_ppg", held[np.isfinite(strengths) & (strengths < threshold)]),
                         ("opponent_higher_prior_ppg", held[np.isfinite(strengths) & (strengths >= threshold)])]
        else:
            context_rows.append({"id": spec["id"], "context": "opponent_strength", "matches": len(held),
                                 "status": "unavailable_full_opponent_schedule", "note": "Selected historical team matches do not provide a full opponent league history."})
        for context, subset in contexts:
            selected = subset[subset.possessions > 0]
            if selected.empty:
                context_rows.append({"id": spec["id"], "context": context, "matches": 0, "status": "unsupported"})
                continue
            pooled = pool(selected)
            attack, defense = axes(pooled, models[provider]["axis_reference"])
            context_rows.append({"id": spec["id"], "context": context, "matches": len(selected),
                "status": "descriptive_small_sample" if len(selected) < 5 else "descriptive", "transition_index": attack,
                "defensive_index": defense, "possessions": pooled["possessions"], "defensive_events": len(pooled["def_x"]),
                "note": "Source/event estimates of context; not randomized or fully matched causal comparisons."})
    pd.DataFrame(sensitivity).to_csv(root / "reports/sensitivity.csv", index=False)
    pd.DataFrame(context_rows).to_csv(root / "reports/context_checks.csv", index=False)
    # Pair differences use the already generated joint-fixture held-out draws.
    cases = []
    for pair in cohorts["core_pairs"]:
        if pair["a"] not in id_index or pair["b"] not in id_index:
            continue
        a, b = profiles[(profiles.id == pair["a"]) & (profiles.split == "holdout")].iloc[0], profiles[(profiles.id == pair["b"]) & (profiles.split == "holdout")].iloc[0]
        provider = a.provider
        reference = models[provider]["variants"]["full_hierarchical"]["transform"]
        for f in FEATURES:
            j = FEATURES.index(f)
            draws = bootstrap["features"][:, id_index[pair["b"]], j] - bootstrap["features"][:, id_index[pair["a"]], j]
            finite = draws[np.isfinite(draws)]
            lo, hi = np.quantile(finite, [.025, .975]) if len(finite) else (np.nan, np.nan)
            scale = reference["scale"][reference["features"].index(f)] if f in reference["features"] else np.nan
            cases.append({"profile_a": pair["a"], "profile_b": pair["b"], "relation": pair["type"], "feature": f,
                          "a_heldout_matches": int(a.matches), "b_heldout_matches": int(b.matches),
                          "b_minus_a": float(b[f] - a[f]), "low": lo, "high": hi,
                          "difference_in_reference_sd": float((b[f] - a[f]) / scale),
                          "scope": "Descriptive same-provider comparison; era, squad and competition remain confounded; marginal feature intervals, no causal inheritance claim."})
    pd.DataFrame(cases).to_csv(root / "reports/core_case_comparison.csv", index=False)
    # Evidence-linked dictionary; event summaries are never silently relabeled as utility weights.
    dictionary = json.loads((root / "tactical_parameters_v0.json").read_text(encoding="utf-8"))
    simulation_path = root / "reports/simulation_summary.json"
    simulation = json.loads(simulation_path.read_text(encoding="utf-8")) if simulation_path.exists() else None
    proxy_map = {"pass_directness": ["forward_pass_share"], "long_pass_bias": ["long_pass_share"],
                 "attacking_width": ["ball_use_width"], "defensive_line_height": ["defensive_activity_height"],
                 "counterattack_bias": ["quick_progression_rate", "transition_shot_share"],
                 "counterpress_bias": ["quick_recovery_rate"]}
    entries = []
    for original in dictionary["parameters"]:
        p = dict(original)
        p.update(observable_proxy_features=proxy_map.get(p["id"], []), coach_policy_estimate=None,
                 direct_event_to_policy_estimator=False, source_ids=[], included_in_executable_prototype=False,
                 evidence_status="engineering_candidate_awaiting_material_support", calibrated_example=None)
        if p["id"] in ["counterattack_bias", "counterattack_window"]:
            p["source_ids"] = ["AP01", "R08"]
            p["evidence_status"] = "source_informed_candidate_not_identified_from_event_rates"
        if p["id"] in ["counterpress_bias", "counterpress_duration", "recovery_urgency", "press_intensity"]:
            p["source_ids"] = ["R08", "I02"]
            p["evidence_status"] = "source_informed_mechanism_with_spatial_evidence_requirement"
        if p["id"] in ["counterpress_duration", "recovery_urgency"] and simulation:
            p["included_in_executable_prototype"] = True
            p["calibrated_example"] = {"estimate": simulation["selected_parameters"][p["id"]],
                                      "scope": "Metrica anonymous game 1 eligible segments only; not a named-coach value",
                                      "estimator": "predeclared grid search minimizing training mean outfield ADE",
                                      "uncertainty": "finite grid and single-game calibration; selected urgency reaches grid boundary; no population parameter interval"}
        entries.append(p)
    write_json(root / "reports/parameter_spec.json", {"schema_version": "0.2.0", "entries": entries,
        "learned_style_representation": "reports/model_spec.json and reports/profile_summary.csv",
        "behavioral_driver": "src/tacticmap/simulation.py:simulate",
        "boundary": "No learned coach-to-movement-controller transfer has been established. Observed event summaries and anonymous calibrated controls have distinct meanings."})
    proxies = []
    for spec in specs:
        observed = profiles[(profiles.id == spec["id"]) & (profiles.split == "holdout")].iloc[0]
        for j, f in enumerate(FEATURES):
            draws = bootstrap["features"][:, id_index[spec["id"]], j]
            finite = draws[np.isfinite(draws)]
            lo, hi = np.quantile(finite, [.025, .975]) if len(finite) else (np.nan, np.nan)
            proxies.append({"profile_id": spec["id"], "observable_feature": f, "estimate": observed[f], "low": lo, "high": hi,
                            "status": "event_statistic_not_policy_weight"})
    pd.DataFrame(proxies).to_csv(root / "reports/observed_parameter_proxies.csv", index=False)

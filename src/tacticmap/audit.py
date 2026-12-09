"""Coverage and same-match provider comparison, separate from target holdouts."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from .features import FEATURES
from .storage import write_json


def provider_parity(root: Path, table: pd.DataFrame) -> pd.DataFrame:
    protocol = json.loads((root / "configs/model_protocol.json").read_text(encoding="utf-8"))
    parity = protocol["provider_parity"]
    samples = table[(table.context == "all") & table.competition_season.str.contains("2018") &
                    table.competition_season.str.contains("World|Cup", regex=True)].copy()
    aliases = {"Korea Republic": "South Korea", "IR Iran": "Iran", "Korea, Republic of": "South Korea"}
    for field in ["team", "opponent"]:
        samples[field + "_key"] = samples[field].replace(aliases).str.lower().str.replace(r"[^a-z]", "", regex=True)
    left = samples[samples.provider == "wyscout"]
    right = samples[samples.provider == "statsbomb"]
    pairs = left.merge(right, on=["date", "team_key", "opponent_key"], suffixes=("_wy", "_sb"), validate="one_to_one")
    training = table[(table.provider == "wyscout") & (table.competition_season == "England_2017/2018") & (table.context == "all") & (table.split == "train")]
    rows = []
    for feature in FEATURES:
        x, y = pairs[feature + "_wy"].to_numpy(dtype=float), pairs[feature + "_sb"].to_numpy(dtype=float)
        valid = np.isfinite(x) & np.isfinite(y)
        rho = float(spearmanr(x[valid], y[valid]).statistic) if valid.sum() >= 3 else np.nan
        diff = float(np.median(y[valid] - x[valid])) if valid.any() else np.nan
        sd = float(training[feature].std(ddof=0))
        bias = diff / sd if sd > 0 else np.nan
        passed = bool(valid.sum() >= parity["minimum_paired_team_matches"] and rho >= parity["minimum_spearman"] and abs(bias) <= parity["maximum_median_bias_in_wyscout_training_sd"])
        rows.append({"feature": feature, "paired_team_matches": int(valid.sum()), "spearman": rho,
                     "median_statsbomb_minus_wyscout": diff, "bias_in_reference_sd": bias, "screen_pass": passed})
    result = pd.DataFrame(rows)
    result.to_csv(root / "reports/provider_parity.csv", index=False)
    pairs[["date", "team_wy", "opponent_wy", "match_id_wy", "match_id_sb"]].to_csv(root / "reports/provider_pair_inventory.csv", index=False)
    return result


def coverage(root: Path, table: pd.DataFrame) -> pd.DataFrame:
    declared = json.loads((root / "configs/cohorts.json").read_text(encoding="utf-8"))["profiles"]
    all_rows = table[table.context == "all"]
    all_rows[["provider", "match_id", "date", "competition_season", "team", "coach", "split"]].to_csv(root / "data/coach_spells.csv", index=False)
    rows = []
    for spec in declared:
        selected = all_rows[(all_rows.provider == spec["provider"]) & (all_rows.competition_season == spec["competition_season"]) & (all_rows.team == spec["team"]) & (all_rows.coach == spec["coach"])]
        n_train = int(selected.split.eq("train").sum())
        n_holdout = int(selected.split.eq("holdout").sum())
        rows.append({**spec, "matches": len(selected), "training_matches": n_train, "heldout_matches": n_holdout,
                     "eligible": len(selected) >= 15 and n_train >= 10 and n_holdout >= 5,
                     "first_date": selected.date.min() if len(selected) else "", "last_date": selected.date.max() if len(selected) else ""})
    result = pd.DataFrame(rows)
    result.to_csv(root / "reports/historical_coverage.csv", index=False)
    return result


def run_audits(root: Path):
    table = pd.read_parquet(root / "data/processed/team_match_features.parquet")
    parity = provider_parity(root, table)
    profiles = coverage(root, table)
    quality = pd.read_csv(root / "reports/data_quality.csv")
    paired_inventory = pd.read_csv(root / "reports/provider_pair_inventory.csv")
    shared_matches = int(paired_inventory.match_id_wy.nunique())
    summary = {"matches": int(quality.match_id.nunique()), "normalized_events": int(quality.events.sum()),
               "provider_match_records": int(quality.match_id.nunique()), "matched_shared_fixtures": shared_matches,
               "distinct_fixtures": int(quality.match_id.nunique()) - shared_matches,
               "score_mismatches": int((~quality.score_matches).sum()), "nonmonotonic_clocks": int((~quality.clock_monotonic).sum()),
               "duplicate_source_ids": int(quality.duplicate_source_ids.sum()),
               "eligible_declared_profiles": int(profiles.eligible.sum()), "declared_profiles": len(profiles),
               "provider_features_passing_screen": int(parity.screen_pass.sum()), "provider_features_screened": len(parity),
               "common_reference_permitted": bool(parity.screen_pass.all()),
               "note": "Parity cutoffs are predeclared engineering screens; separate provider references are retained when any feature fails."}
    write_json(root / "reports/data_audit_summary.json", summary)
    print(json.dumps(summary), flush=True)
    return summary

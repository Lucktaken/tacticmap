"""Publish actual inclusion/exclusion counts without imputing unknown coaches."""

import csv
import json
from pathlib import Path

import pandas as pd

root = Path(__file__).resolve().parents[1]
table = pd.read_parquet(root / "data/processed/team_match_features.parquet")
table = table[table.context.eq("all")]
coverage = pd.read_csv(root / "reports/historical_coverage.csv")
rows, exclusions = [], []
for _, spec in coverage.iterrows():
    raw_team = table[(table.provider == spec.provider) & (table.competition_season == spec.competition_season) & (table.team == spec.team)]
    unknown = raw_team[raw_team.coach.eq("Unknown")]
    priority = "P0" if spec.role in ["focal_quadrant", "core_cross_spell", "core_relation_comparison"] else "P1"
    rows.append({"profile_id": spec.id, "provider": spec.provider, "competition": spec.competition_season.rsplit("_", 1)[0],
                 "season": spec.competition_season.rsplit("_", 1)[1], "team": spec.team, "coach": spec.coach,
                 "source_url": "https://doi.org/10.1038/s41597-019-0247-7" if spec.provider == "wyscout" else "https://github.com/hudl/open-data",
                 "priority": priority, "status": "analyzed_with_recorded_coach", "downloaded_matches": len(raw_team),
                 "usable_matches": int(spec.matches), "audit_note": f"Train {spec.training_matches}, holdout {spec.heldout_matches}; {len(unknown)} unknown-coach team matches excluded from this profile, not imputed."})
    for _, row in unknown.iterrows():
        exclusions.append({"profile_id": spec.id, "match_id": row.match_id, "date": row.date, "reason": "provider_coach_identity_unknown_no_imputation"})
for candidate in json.loads((root / "configs/cohorts.json").read_text(encoding="utf-8"))["exclusions_to_verify"]:
    rows.append({"profile_id": candidate["candidate"], "provider": "audited_candidates", "competition": "", "season": "", "team": "", "coach": "",
                 "source_url": "", "priority": "P1", "status": "excluded_or_unestablished", "downloaded_matches": "", "usable_matches": "", "audit_note": candidate["reason"]})
with (root / "data/source_manifest.csv").open("w", encoding="utf-8", newline="") as stream:
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader();writer.writerows(rows)
pd.DataFrame(exclusions).to_csv(root / "reports/coach_identity_exclusions.csv", index=False)
spec = root / "reports/model_spec.json"
value = json.loads(spec.read_text(encoding="utf-8"))
value["status"] = "fitted_on_training_only_evaluation_reported_separately"
from tacticmap.storage import write_json
write_json(spec, value)
print("Updated actual source inventory and", len(exclusions), "unknown-coach exclusions.")

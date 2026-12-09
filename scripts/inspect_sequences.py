"""Export training-only event snippets for transparent AI-assisted inspection."""

import json
from pathlib import Path
import sys

import pandas as pd

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "src"))
from tacticmap.possessions import reconstruct
from tacticmap.storage import write_json

metadata = []
for path in (root / "data/interim/wyscout").glob("*.meta.json"):
    m = json.loads(path.read_text(encoding="utf-8"))
    if m["competition_season"] == "England_2017/2018":
        metadata.append(m)
metadata.sort(key=lambda m: (m["date"], m["match_id"]))
samples = {}
category_counts = {}
used_positions = set()
for m in metadata[:30]:
    frame = pd.read_parquet(root / "data/interim/wyscout" / (m["match_id"] + ".parquet"))
    frame, possessions = reconstruct(frame)
    rows = frame.to_dict("records")
    match_samples = 0
    for p in possessions:
        if match_samples >= 2:
            break
        controls = [rows[i] for i in p["controlled_indices"]]
        if not controls:
            continue
        reach = next((r["clock"] - p["start"] for r in controls if r["x"] >= 100 * 2 / 3), None)
        categories = []
        if p["recovery"]:
            if p["start_x"] >= 100 * 2 / 3:
                categories.append("high_start_recovery")
            elif reach is not None and reach <= 10:
                categories.append("rapid_progression")
            elif reach is not None:
                categories.append("slow_progression")
            else:
                categories.append("no_final_third_reach")
        if p["restart_origin"]:
            categories.append("restart_origin")
        if any(rows[i]["kind"] == "duel" for i in p["event_indices"]):
            categories.append("contested_duel")
        if p["closed_by"] == "goal":
            categories.append("goal_boundary")
        if p["closed_by"] in ["censored", "period_end"]:
            categories.append("period_or_unobserved_boundary")
        for category in categories:
            if category_counts.get(category, 0) >= 2 or (m["match_id"], p["possession_id"]) in used_positions:
                continue
            snippets = [{k: rows[i][k] for k in ["source_event_id", "period", "seconds", "clock", "team_id", "source_kind", "x", "y", "controlled", "restart", "stoppage", "goal"]} for i in p["event_indices"][:24]]
            category_counts[category] = category_counts.get(category, 0) + 1
            case_id = category + "_" + str(category_counts[category])
            samples[case_id] = {"case": case_id, "match_id": m["match_id"], "date": m["date"],
                "start_event": controls[0]["source_event_id"], "start_seconds": controls[0]["seconds"],
                "team_id": p["team_id"], "start_x": p["start_x"], "recovery": p["recovery"],
                "set_piece": p["set_piece"], "reach_seconds": reach, "closed_by": p["closed_by"], "events": snippets}
            used_positions.add((m["match_id"], p["possession_id"]))
            match_samples += 1
            break
write_json(root / "artifacts/pilot_sequences.json", {"selection": "first qualifying cases by structural category among first 30 chronologically ordered England fixtures; all precede the 70 percent cutoff", "samples": list(samples.values())})
for c in samples.values():
    print(json.dumps({k: v for k, v in c.items() if k != "events"}))
    print([(e["seconds"], e["team_id"], e["source_kind"], e["x"], e["controlled"], e["restart"]) for e in c["events"][:12]])

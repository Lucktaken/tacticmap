"""Conservative controlled-possession reconstruction shared by both providers."""

from __future__ import annotations

import numpy as np
import pandas as pd


def reconstruct(frame: pd.DataFrame, gap_cap: float = 10.0) -> tuple[pd.DataFrame, list[dict]]:
    rows = frame.to_dict("records")
    possessions = []
    active = None
    previous_period = None
    live_owner = None
    set_piece = False
    awaiting_kickoff = True
    for i, row in enumerate(rows):
        row["restart_inferred"] = False
        if row["period"] != previous_period:
            if active:
                active["closed_by"] = "period_end"
            active = None
            live_owner = None
            set_piece = False
            previous_period = row["period"]
            awaiting_kickoff = True
        if row["controlled"] and awaiting_kickoff:
            if (not row["restart"] and row["kind"] == "pass" and row["provider"] == "wyscout" and
                    45 <= row["x"] <= 55 and 40 <= row["y"] <= 60):
                row["restart"] = True
                row["restart_type"] = "kick_off"
                row["restart_inferred"] = True
            awaiting_kickoff = False
        if row["restart"]:
            if active:
                active["closed_by"] = "restart"
                active["end"] = row["clock"]
            active = None
            live_owner = None
            set_piece = row["restart_type"] in ["corner", "free_kick", "penalty"]
        if row["controlled"] and row["team_id"] and np.isfinite(row["x"]):
            if active is None or active["team_id"] != row["team_id"]:
                recovery = live_owner is not None and live_owner != row["team_id"] and not row["restart"]
                if recovery:
                    set_piece = False
                active = {"possession_id": len(possessions), "team_id": row["team_id"], "period": row["period"],
                          "start": row["clock"], "end": row["clock"], "start_x": row["x"],
                          "recovery": recovery, "restart_origin": row["restart"], "set_piece": set_piece,
                          "event_indices": [], "controlled_indices": [], "closed_by": "censored"}
                if possessions and possessions[-1]["closed_by"] == "censored" and possessions[-1]["period"] == row["period"] and recovery:
                    possessions[-1]["closed_by"] = "live_turnover"
                    possessions[-1]["loss_time"] = row["clock"]
                possessions.append(active)
            active["controlled_indices"].append(i)
            live_owner = row["team_id"]
        row["possession_id"] = active["possession_id"] if active else -1
        row["owner_id"] = active["team_id"] if active else ""
        row["open_play"] = bool(active and not active["set_piece"] and not row["restart"])
        # Initial period kickoff is excluded as a live recovery by the period reset.
        if active:
            active["event_indices"].append(i)
            active["end"] = row["clock"]
        row["interval_seconds"] = 0.0
        if active and row["open_play"] and not row["stoppage"] and not row["goal"] and i + 1 < len(rows):
            following = rows[i + 1]
            if following["period"] == row["period"]:
                row["interval_seconds"] = min(max(following["clock"] - row["clock"], 0.0), gap_cap)
        if row["stoppage"] or row["goal"]:
            if active:
                active["closed_by"] = "goal" if row["goal"] else "stoppage"
                active["end"] = row["clock"]
            active = None
            live_owner = None
            set_piece = False
            awaiting_kickoff = bool(row["goal"])
    if active:
        active["closed_by"] = "period_end"
    result = pd.DataFrame(rows)
    return result, possessions

"""Match sufficient statistics and interpretable tactical features."""

from __future__ import annotations

import math
import numpy as np
import pandas as pd

FEATURES = ["quick_progression_rate", "transition_shot_share", "defensive_activity_height",
            "possession_share", "forward_pass_share", "long_pass_share", "pass_completion_rate",
            "passes_per_possession", "progression_speed", "ball_use_width", "wide_pass_share",
            "attacking_third_entry_rate", "shots_per_100_possessions", "high_defensive_action_share",
            "quick_recovery_rate", "recovery_to_shot_rate"]
FAMILIES = {"attack_progression": ["quick_progression_rate", "transition_shot_share", "progression_speed",
               "attacking_third_entry_rate", "shots_per_100_possessions", "recovery_to_shot_rate"],
            "passing": ["possession_share", "forward_pass_share", "long_pass_share", "pass_completion_rate",
                        "passes_per_possession", "ball_use_width", "wide_pass_share"],
            "defense": ["defensive_activity_height", "high_defensive_action_share", "quick_recovery_rate"]}
WINDOWS = (5, 10, 15)


def ratio(a: float, b: float) -> float:
    return a / b if b > 0 else float("nan")


def from_stats(s: dict, window: int = 10) -> dict:
    def_x = np.asarray(s["def_x"], dtype=float)
    ball_y = np.asarray(s["ball_y"], dtype=float)
    speeds = np.asarray(s["progression_speeds"], dtype=float)
    return {"quick_progression_rate": ratio(s[f"quick_progressions_{window}"], s["eligible_recoveries"]),
            "transition_shot_share": ratio(s[f"transition_shots_{window}"], s["shots"]),
            "defensive_activity_height": float(np.median(def_x)) if len(def_x) >= 5 else np.nan,
            "possession_share": ratio(s["controlled_seconds"], s["both_controlled_seconds"]),
            "forward_pass_share": ratio(s["forward_passes"], s["valid_endpoint_passes"]),
            "long_pass_share": ratio(s["long_passes"], s["valid_endpoint_passes"]),
            "pass_completion_rate": ratio(s["completed_passes"], s["known_outcome_passes"]),
            "passes_per_possession": ratio(s["pass_attempts"], s["possessions"]),
            "progression_speed": float(np.median(speeds)) if len(speeds) else np.nan,
            "ball_use_width": float(np.quantile(ball_y, .9) - np.quantile(ball_y, .1)) if len(ball_y) >= 5 else np.nan,
            "wide_pass_share": ratio(s["wide_passes"], s["valid_endpoint_passes"]),
            "attacking_third_entry_rate": 100 * ratio(s["third_entries"], s["possessions"]),
            "shots_per_100_possessions": 100 * ratio(s["shots"], s["possessions"]),
            "high_defensive_action_share": float(np.mean(def_x >= 100 * 2 / 3)) if len(def_x) >= 5 else np.nan,
            "quick_recovery_rate": ratio(s[f"quick_regains_{window}"], s[f"observed_losses_{window}"]),
            "recovery_to_shot_rate": ratio(s[f"recovery_shot_possessions_{window}"], s["recoveries"])}


def sufficient_statistics(events: pd.DataFrame, possessions: list[dict], metadata: dict,
                          context: str = "all") -> list[dict]:
    """Full-match or contextual statistics; possession selection is based on its start."""
    if any(p["possession_id"] != i for i, p in enumerate(possessions)):
        raise ValueError("Possession IDs must match their ordered list positions for quick-regain traversal")
    records = events.to_dict("records")
    context_mask = np.ones(len(events), dtype=bool)
    if context == "drawing_11v11":
        context_mask = ((events.score_diff == 0) & (events.players_for == 11) & (events.players_against == 11)).to_numpy()
    rows = []
    allowed_pos = {p["possession_id"] for p in possessions if p["controlled_indices"] and context_mask[p["controlled_indices"][0]]}
    event_open = events.open_play.to_numpy() & context_mask
    total_duration = float(events.loc[event_open, "interval_seconds"].sum())
    for team_id, info in metadata["teams"].items():
        own = events.team_id.eq(team_id).to_numpy()
        playable = event_open & own
        passes = events.loc[playable & events.kind.eq("pass").to_numpy()]
        valid = passes.x.between(0, 100) & passes.y.between(0, 100) & passes.end_x.between(0, 100) & passes.end_y.between(0, 100)
        vp = passes.loc[valid]
        dx = vp.end_x - vp.x
        lengths = np.hypot(dx * 1.05, (vp.end_y - vp.y) * .68)
        defense = events.loc[playable & events.defensive.to_numpy() & events.x.between(0, 100).to_numpy()]
        shots = events.loc[playable & events.kind.eq("shot").to_numpy() & events.native_open_play_shot.to_numpy()]
        ball = events.loc[playable & events.kind.isin(["pass", "shot"]).to_numpy() & events.y.between(0, 100).to_numpy()]
        own_pos = [p for p in possessions if p["team_id"] == team_id and not p["set_piece"] and p["possession_id"] in allowed_pos and any(records[i]["open_play"] for i in p["event_indices"])]
        s = {"provider": metadata["provider"], "match_id": metadata["match_id"], "team_id": team_id,
             "team": info["name"], "coach": info["coach"], "coach_id": info["coach_id"], "home": info["home"],
             "opponent": next(v["name"] for k, v in metadata["teams"].items() if k != team_id),
             "date": metadata["date"], "season": metadata["season"], "competition_season": metadata["competition_season"],
             "context": context, "score_matches": metadata["score_matches"],
             "controlled_seconds": float(events.loc[event_open & events.owner_id.eq(team_id).to_numpy(), "interval_seconds"].sum()),
             "both_controlled_seconds": total_duration, "pass_attempts": len(passes), "valid_endpoint_passes": len(vp),
             "known_outcome_passes": int(passes.outcome_known.sum()), "completed_passes": int((passes.accurate & passes.outcome_known).sum()),
             "forward_passes": int((dx > 1.0).sum()), "long_passes": int((lengths >= 30).sum()),
             "wide_passes": int(((vp.end_y <= 20) | (vp.end_y >= 80)).sum()),
             "shots": len(shots), "possessions": len(own_pos), "recoveries": 0, "eligible_recoveries": 0,
             "third_entries": 0, "def_x": defense.x.tolist(), "tackle_x": defense.loc[defense.tackle, "x"].tolist(),
             "interception_x": defense.loc[defense.interception, "x"].tolist(), "ball_y": ball.y.tolist(),
             "progression_speeds": [], "pressure_attempts": int(events.loc[playable, "pressure"].sum()),
             "provider_counterpress_actions": int(events.loc[playable, "counterpress_labeled"].sum())}
        for window in WINDOWS:
            for field in ["quick_progressions", "transition_shots", "recovery_shot_possessions", "quick_regains", "observed_losses"]:
                s[f"{field}_{window}"] = 0
        for p in own_pos:
            controlled = [records[i] for i in p["controlled_indices"] if context_mask[i]]
            if not controlled:
                continue
            # Locations are observed controlled-action starts, avoiding fictitious pass flight durations.
            reached = [r["clock"] for r in controlled if r["x"] >= 100 * 2 / 3]
            if p["start_x"] < 100 * 2 / 3 and reached:
                s["third_entries"] += 1
            duration = controlled[-1]["clock"] - controlled[0]["clock"]
            if duration > 0:
                s["progression_speeds"].append(max(controlled[-1]["x"] - controlled[0]["x"], 0) / duration)
            shot_times = [records[i]["clock"] for i in p["event_indices"] if records[i]["team_id"] == team_id and records[i]["kind"] == "shot" and records[i]["native_open_play_shot"] and context_mask[i]]
            if p["recovery"]:
                s["recoveries"] += 1
                eligible = p["start_x"] < 100 * 2 / 3
                s["eligible_recoveries"] += int(eligible)
                for window in WINDOWS:
                    s[f"quick_progressions_{window}"] += int(eligible and bool(reached) and min(reached) - p["start"] <= window)
                    fast_shots = sum(t - p["start"] <= window for t in shot_times)
                    s[f"transition_shots_{window}"] += fast_shots
                    s[f"recovery_shot_possessions_{window}"] += int(fast_shots > 0)
            if p["closed_by"] == "live_turnover":
                loss_time = p["loss_time"]
                following = possessions[p["possession_id"] + 1:]
                back = None
                observed_until = loss_time
                for other in following:
                    if other["period"] != p["period"]:
                        break
                    if not other["controlled_indices"] or not context_mask[other["controlled_indices"][0]]:
                        break
                    observable_indices = [i for i in other["event_indices"] if context_mask[i]]
                    observed_until = max((records[i]["clock"] for i in observable_indices), default=loss_time)
                    if other["team_id"] == team_id and other["recovery"]:
                        back = other["start"] - loss_time
                        break
                    if other["closed_by"] != "live_turnover":
                        break
                for window in WINDOWS:
                    success = back is not None and back <= window
                    observable = success or observed_until - loss_time >= window
                    s[f"observed_losses_{window}"] += int(observable)
                    s[f"quick_regains_{window}"] += int(success)
        s.update(from_stats(s))
        s["missing_feature_count"] = sum(not math.isfinite(s[f]) for f in FEATURES)
        rows.append(s)
    return rows


def pool(rows: pd.DataFrame, window: int = 10) -> dict:
    """Pool sufficient statistics, including raw positions for quantile summaries."""
    if rows.empty:
        raise ValueError("Cannot pool an empty set of matches")
    sample = rows.iloc[0].to_dict()
    fields = ["controlled_seconds", "both_controlled_seconds", "pass_attempts", "valid_endpoint_passes", "known_outcome_passes",
              "completed_passes", "forward_passes", "long_passes", "wide_passes", "shots", "possessions", "recoveries",
              "eligible_recoveries", "third_entries"] + [f"{field}_{w}" for field in ["quick_progressions", "transition_shots", "recovery_shot_possessions", "quick_regains", "observed_losses"] for w in WINDOWS]
    for field in fields:
        sample[field] = float(rows[field].sum())
    for field in ["def_x", "tackle_x", "interception_x", "ball_y", "progression_speeds"]:
        sample[field] = np.concatenate([np.asarray(v, dtype=float) for v in rows[field]]).tolist()
    sample.update(from_stats(sample, window))
    return sample

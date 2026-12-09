"""Evidence-scoped short-horizon movement model on anonymous tracking data."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial.distance import jensenshannon

from .storage import sha256, write_json


def read_tracking(path: Path) -> dict:
    frame = pd.read_csv(path, skiprows=2)
    columns = list(frame.columns)
    ball = columns.index("Ball")
    starts = list(range(3, ball, 2))
    positions = np.stack([frame.iloc[:, [j, j + 1]].to_numpy(dtype=float) for j in starts], axis=1)
    positions *= np.asarray([105.0, 68.0])
    return {"frames": frame.Frame.to_numpy(dtype=int), "period": frame.Period.to_numpy(dtype=int),
            "times": frame["Time [s]"].to_numpy(dtype=float), "positions": positions,
            "players": [columns[j].replace(" ", "") for j in starts],
            "ball": frame.iloc[:, [ball, ball + 1]].to_numpy(dtype=float) * [105.0, 68.0]}


def segments(root: Path, game: int, protocol: dict) -> tuple[list[dict], dict]:
    raw = root / "data/raw/metrica"
    events = pd.read_csv(raw / f"Sample_Game_{game}_RawEventsData.csv")
    tracking = {side: read_tracking(raw / f"Sample_Game_{game}_RawTrackingData_{side}_Team.csv") for side in ["Home", "Away"]}
    indices = {int(f): i for i, f in enumerate(tracking["Home"]["frames"])}
    horizon = protocol["horizon_seconds"]
    step = protocol["step_seconds"]
    offsets = np.rint(np.arange(0, horizon + 1e-6, step) * 25).astype(int)
    histories = int(protocol["initial_velocity_history_seconds"] * 25)
    accepted = []
    rejected = {"no_opposing_recovery": 0, "interrupted": 0, "tracking_incomplete": 0, "overlap": 0}
    last_anchor = -1e9
    for _, loss in events[events.Type.eq("BALL LOST")].sort_values("Start Frame").iterrows():
        future = events[(events["Start Frame"] >= loss["Start Frame"]) & (events.Period == loss.Period)]
        recovery = future[(future.Type == "RECOVERY") & (future.Team != loss.Team) &
                          (future["Start Time [s]"] <= loss["Start Time [s]"] + 2)]
        if recovery.empty:
            rejected["no_opposing_recovery"] += 1
            continue
        recovery = recovery.iloc[0]
        anchor_frame = int(recovery["Start Frame"])
        anchor_time = float(recovery["Start Time [s]"])
        if anchor_time < last_anchor + protocol["minimum_segment_separation_seconds"]:
            rejected["overlap"] += 1
            continue
        later = events[(events["Start Frame"] > anchor_frame) & (events["Start Time [s]"] <= anchor_time + horizon) & (events.Period == loss.Period)]
        if later.Type.isin(["BALL OUT", "SET PIECE", "FAULT RECEIVED", "SHOT"]).any():
            rejected["interrupted"] += 1
            continue
        required = [anchor_frame + o for o in offsets]
        if any(f not in indices for f in required) or anchor_frame - histories not in indices:
            rejected["tracking_incomplete"] += 1
            continue
        rows = np.asarray([indices[f] for f in required])
        prior = indices[anchor_frame - histories]
        side = loss.Team
        opponent = "Away" if side == "Home" else "Home"
        own, other = tracking[side], tracking[opponent]
        active = np.flatnonzero(np.isfinite(own["positions"][rows[0]]).all(axis=1))
        other_active = np.flatnonzero(np.isfinite(other["positions"][rows[0]]).all(axis=1))
        if len(active) != 11 or len(other_active) != 11 or not np.isfinite(own["positions"][rows][:, active]).all() or not np.isfinite(own["positions"][prior, active]).all() or not np.isfinite(own["ball"][rows]).all():
            rejected["tracking_incomplete"] += 1
            continue
        if not np.all(own["period"][rows] == loss.Period):
            rejected["tracking_incomplete"] += 1
            continue
        initial = own["positions"][rows[0], active]
        velocities = (initial - own["positions"][prior, active]) / protocol["initial_velocity_history_seconds"]
        ball = own["ball"][rows[0]]
        carrier_id = str(recovery["From"]).replace(" ", "")
        if carrier_id in other["players"]:
            carrier = other["players"].index(carrier_id)
        else:
            carrier = int(other_active[np.argmin(np.linalg.norm(other["positions"][rows[0], other_active] - ball, axis=1))])
        carrier_start = other["positions"][rows[0], carrier]
        carrier_velocity = (carrier_start - other["positions"][prior, carrier]) / protocol["initial_velocity_history_seconds"]
        if not np.isfinite(carrier_velocity).all():
            rejected["tracking_incomplete"] += 1
            continue
        # The sample header lists the goalkeeper first; retain this explicit role assumption.
        goalkeeper = int(np.flatnonzero(active == 0)[0]) if 0 in active else int(np.argmin(initial[:, 0]))
        goal_x = 0.0 if initial[goalkeeper, 0] < 52.5 else 105.0
        accepted.append({"game": game, "side": side, "anchor_frame": anchor_frame, "anchor_time": anchor_time,
                         "period": int(loss.Period), "initial": initial, "velocities": velocities,
                         "observed": own["positions"][rows][:, active], "carrier_start": carrier_start,
                         "carrier_velocity": carrier_velocity, "goal_x": goal_x, "goalkeeper": goalkeeper,
                         "ball_observed": own["ball"][rows]})
        last_anchor = anchor_time
    return accepted, {"game": game, "loss_events": int(events.Type.eq("BALL LOST").sum()), "eligible_segments": len(accepted), "rejected": rejected}


def _clip_velocity(v: np.ndarray, maximum: float) -> np.ndarray:
    speed = np.linalg.norm(v, axis=-1, keepdims=True)
    return v * np.minimum(1, maximum / np.maximum(speed, 1e-12))


def simulate(segment: dict, duration: float, urgency: float, protocol: dict, constant_velocity=False) -> np.ndarray:
    step = protocol["step_seconds"]
    times = np.arange(0, protocol["horizon_seconds"] + 1e-6, step)
    initial = segment["initial"].copy()
    velocity = _clip_velocity(segment["velocities"].copy(), protocol["maximum_speed_m_s"])
    pos = initial.copy()
    anchor = initial.copy()
    direction = -1.0 if segment["goal_x"] == 0 else 1.0
    anchor[:, 0] = np.clip(anchor[:, 0] + direction * protocol["retreat_anchor_shift_m"], 0, 105)
    anchor[:, 1] = np.clip(anchor[:, 1] + .15 * (segment["carrier_start"][1] - initial[:, 1].mean()), 0, 68)
    anchor[segment["goalkeeper"]] = initial[segment["goalkeeper"]]
    candidates = [i for i in range(len(initial)) if i != segment["goalkeeper"]]
    pressers = sorted(candidates, key=lambda i: np.linalg.norm(initial[i] - segment["carrier_start"]))[:protocol["nearest_pressing_players"]]
    trajectory = [pos.copy()]
    for time in times[1:]:
        if not constant_velocity:
            target = anchor.copy()
            speed = np.full(len(pos), protocol["maximum_speed_m_s"] * urgency)
            if time <= duration:
                carrier = np.clip(segment["carrier_start"] + segment["carrier_velocity"] * time, [0, 0], [105, 68])
                for rank, player in enumerate(pressers):
                    target[player] = carrier + np.asarray([direction * rank * 2.0, (-1) ** rank * .5])
                    speed[player] = protocol["maximum_speed_m_s"] * .85
            delta = target - pos
            norm = np.linalg.norm(delta, axis=1, keepdims=True)
            desired = delta / np.maximum(norm, 1e-12) * np.minimum(speed[:, None], norm / step)
            alpha = step / (step + protocol["velocity_smoothing_seconds"])
            velocity = _clip_velocity((1 - alpha) * velocity + alpha * desired, protocol["maximum_speed_m_s"])
        pos = np.clip(pos + velocity * step, [0, 0], [105, 68])
        trajectory.append(pos.copy())
    return np.asarray(trajectory)


def measure(predicted: np.ndarray, segment: dict) -> dict:
    observed = segment["observed"]
    mask = np.arange(len(segment["initial"])) != segment["goalkeeper"]
    error = np.linalg.norm(predicted[1:, mask] - observed[1:, mask], axis=-1)
    pred_delta = predicted[-1, mask] - predicted[0, mask]
    true_delta = observed[-1, mask] - observed[0, mask]
    true_norm = np.linalg.norm(true_delta, axis=1)
    pred_norm = np.linalg.norm(pred_delta, axis=1)
    movable = true_norm > 1
    cosines = np.sum(pred_delta * true_delta, axis=1) / np.maximum(pred_norm * true_norm, 1e-12)
    def occupancy(points):
        h = np.histogram2d(points[..., 0].ravel(), points[..., 1].ravel(), bins=[7, 5], range=[[0, 105], [0, 68]])[0] + .01
        return (h / h.sum()).ravel()
    return {"ade_m": float(error.mean()), "fde_m": float(error[-1].mean()),
            "direction_cosine": float(cosines[movable].mean()) if movable.any() else np.nan,
            "occupancy_js_distance": float(jensenshannon(occupancy(predicted[:, mask]), occupancy(observed[:, mask])))}


def run_simulation(root: Path) -> dict:
    path = root / "configs/simulation_protocol.json"
    protocol = json.loads(path.read_text(encoding="utf-8"))
    lock_path = root / "reports/simulation_lock.json"
    if lock_path.exists():
        previous = json.loads(lock_path.read_text(encoding="utf-8"))
        if previous["protocol_sha256"] != sha256(path):
            raise ValueError("Simulation protocol changed after test access; use an explicitly versioned follow-up run.")
    train, train_coverage = segments(root, protocol["training_game"], protocol)
    if len(train) < 10:
        raise ValueError("Insufficient eligible training segments")
    candidates, losses = [], []
    for duration in protocol["candidate_counterpress_seconds"]:
        for urgency in protocol["candidate_recovery_urgency"]:
            errors = [measure(simulate(s, duration, urgency, protocol), s)["ade_m"] for s in train]
            candidates.append({"counterpress_duration": duration, "recovery_urgency": urgency, "training_mean_ade_m": float(np.mean(errors))})
            losses.append(errors)
    best = min(row["training_mean_ade_m"] for row in candidates)
    tied = [r for r in candidates if r["training_mean_ade_m"] <= best + .01]
    chosen = min(tied, key=lambda r: (r["counterpress_duration"], abs(r["recovery_urgency"] - .5)))
    for row in candidates:
        row["selected"] = row is chosen
    pd.DataFrame(candidates).to_csv(root / "reports/simulation_training_grid.csv", index=False)
    write_json(root / "reports/simulation_lock.json", {"protocol_sha256": sha256(path), "training_game": protocol["training_game"],
               "heldout_game": protocol["heldout_game"], "selected_before_test_trajectory_evaluation": chosen,
               "note": "Training game calibration only; short open-loop movement model, not a coach estimate."})
    test, test_coverage = segments(root, protocol["heldout_game"], protocol)
    if len(test) < 5:
        raise ValueError("Insufficient independent-game test segments")
    rows = []
    for split, samples in [("train", train), ("holdout", test)]:
        for i, segment in enumerate(samples):
            for method in ["calibrated_counterpress_retreat", "retreat_to_shape", "constant_velocity"]:
                duration = chosen["counterpress_duration"] if method == "calibrated_counterpress_retreat" else 0
                urgency = chosen["recovery_urgency"] if method == "calibrated_counterpress_retreat" else .5
                predicted = simulate(segment, duration, urgency, protocol, method == "constant_velocity")
                rows.append({"split": split, "game": segment["game"], "segment": i, "side": segment["side"],
                             "anchor_frame": segment["anchor_frame"], "method": method, **measure(predicted, segment)})
    frame = pd.DataFrame(rows)
    frame.to_csv(root / "reports/simulation_segments.csv", index=False)
    rng = np.random.default_rng(671)
    summaries = []
    for (split, method), group in frame.groupby(["split", "method"], sort=True):
        indices = rng.integers(0, len(group), size=(2000, len(group)))
        for metric in ["ade_m", "fde_m", "direction_cosine", "occupancy_js_distance"]:
            values = group[metric].to_numpy(dtype=float)
            means = np.nanmean(values[indices], axis=1)
            low, high = np.nanquantile(means, [.025, .975])
            summaries.append({"split": split, "method": method, "metric": metric, "segments": len(group),
                              "mean": float(np.nanmean(values)), "low": low, "high": high,
                              "interval_scope": "conditional segment bootstrap within one match"})
    pd.DataFrame(summaries).to_csv(root / "reports/simulation_metrics.csv", index=False)
    comparisons = []
    test_rows = frame[frame.split == "holdout"]
    paired_rng = np.random.default_rng(671)
    for metric in ["ade_m", "fde_m", "direction_cosine", "occupancy_js_distance"]:
        paired = test_rows.pivot(index="segment", columns="method", values=metric)
        for baseline in ["retreat_to_shape", "constant_velocity"]:
            differences = (paired.calibrated_counterpress_retreat - paired[baseline]).to_numpy(dtype=float)
            draw_indices = paired_rng.integers(0, len(differences), size=(2000, len(differences)))
            lo, hi = np.nanquantile(np.nanmean(differences[draw_indices], axis=1), [.025, .975])
            comparisons.append({"metric": metric, "baseline": baseline, "segments": len(differences),
                                "mean_calibrated_minus_baseline": float(np.nanmean(differences)), "low": lo, "high": hi,
                                "interval_scope": "paired segment bootstrap conditional on held-out game 2"})
    pd.DataFrame(comparisons).to_csv(root / "reports/simulation_comparison.csv", index=False)
    sample = test[0]
    predictions = simulate(sample, chosen["counterpress_duration"], chosen["recovery_urgency"], protocol)
    (root / "artifacts/simulation").mkdir(parents=True, exist_ok=True)
    np.savez_compressed(root / "artifacts/simulation/representative.npz", predicted=predictions, observed=sample["observed"],
                        ball_observed=sample["ball_observed"], game=sample["game"], anchor_frame=sample["anchor_frame"])
    output = {"training_coverage": train_coverage, "heldout_coverage": test_coverage, "selected_parameters": chosen,
              "interpretation": protocol["interpretation"], "representative_rule": "first eligible held-out segment, not selected by error"}
    write_json(root / "reports/simulation_summary.json", output)
    print(json.dumps(output), flush=True)
    return output

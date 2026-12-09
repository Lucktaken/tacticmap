"""Frozen held-out evaluation with joint-fixture bootstrap uncertainty."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial.distance import cdist, jensenshannon

from .features import FEATURES, pool
from .model import assign, transform
from .storage import sha256, utc_now, write_json


def profile_rows(table: pd.DataFrame, spec: dict, split: str = "all", context: str = "all") -> pd.DataFrame:
    result = table[(table.provider == spec["provider"]) & (table.competition_season == spec["competition_season"]) &
                   (table.team == spec["team"]) & (table.coach == spec["coach"]) & (table.context == context)]
    return result if split == "all" else result[result.split == split]


def axes(features: dict, reference: dict, weights=(.5, .5), defense_key="defensive_activity_height") -> tuple[float, float]:
    x = np.asarray([features[c] for c in reference["components"]], dtype=float)
    attack = float(np.dot((x - reference["means"]) / reference["scale"], weights) - reference["transition_cutoff"]) if np.isfinite(x).all() else np.nan
    return attack, float(features[defense_key] - reference["defense_cutoff"])


def mixture(frame: pd.DataFrame, model: dict) -> np.ndarray:
    labels, _, accepted = assign(frame, model)
    # Include an explicit unknown bin instead of quietly removing rejected records.
    counts = np.bincount(labels[accepted], minlength=model["groups"]).astype(float)
    counts = np.append(counts, (~accepted).sum())
    return counts / counts.sum() if counts.sum() else np.full(model["groups"] + 1, np.nan)


def ranking(distances: np.ndarray, target: int) -> tuple[np.ndarray, np.ndarray]:
    own = distances[..., target]
    ties = np.isclose(distances, own[..., None], rtol=1e-10, atol=1e-12)
    lower = ((distances < own[..., None]) & ~ties).sum(axis=-1)
    ranks = 1 + lower + (ties.sum(axis=-1) - 1) / 2
    top = np.where(lower == 0, 1 / np.maximum(ties.sum(axis=-1), 1), 0)
    valid = np.isfinite(distances).all(axis=-1)
    return np.where(valid, ranks, np.nan), np.where(valid, top, np.nan)


def evaluate(root: Path) -> dict:
    model_path = root / "artifacts/model/models.json"
    models = json.loads(model_path.read_text(encoding="utf-8"))
    protocol = json.loads((root / "configs/model_protocol.json").read_text(encoding="utf-8"))
    specs = json.loads((root / "configs/cohorts.json").read_text(encoding="utf-8"))["profiles"]
    table = pd.read_parquet(root / "data/processed/team_match_features.parquet")
    coverage = pd.read_csv(root / "reports/historical_coverage.csv")
    eligible_ids = set(coverage.loc[coverage.eligible, "id"])
    specs = [s for s in specs if s["id"] in eligible_ids]
    lock = {"model_sha256": sha256(model_path), "protocol_sha256": sha256(root / "configs/model_protocol.json"),
            "cohort_sha256": sha256(root / "configs/cohorts.json"), "features_sha256": sha256(root / "data/processed/team_match_features.parquet")}
    lock_path = root / "reports/evaluation_lock.json"
    if lock_path.exists():
        previous = json.loads(lock_path.read_text(encoding="utf-8"))
        if previous["hashes"] != lock:
            raise ValueError("Inputs changed after holdout access. Record a deviation and use a new explicitly versioned run; do not overwrite the lock.")
    else:
        write_json(lock_path, {"first_evaluation_at_utc": utc_now(), "hashes": lock,
                              "note": "All model/variant selection was training-only. Bug fixes with unchanged inputs must be documented."})
    records, profile_sets, pooled = [], {}, {}
    for spec in specs:
        provider = spec["provider"]
        model = models[provider]["variants"]["full_hierarchical"]
        for split in ["train", "holdout", "all"]:
            selected = profile_rows(table, spec, split)
            profile_sets[(spec["id"], split)] = selected
            stats = pool(selected)
            pooled[(spec["id"], split)] = stats
            attack, defense = axes(stats, models[provider]["axis_reference"])
            labels, distances, accepted = assign(selected, model)
            record = {**spec, "split": split, "matches": len(selected), "defensive_events": len(stats["def_x"]),
                "recoveries": stats["recoveries"], "eligible_recoveries": stats["eligible_recoveries"], "shots": stats["shots"],
                "transition_index": attack, "defensive_index": defense, "out_of_support_matches": int((~accepted).sum()),
                "accepted_fraction": float(accepted.mean()), "median_prototype_distance": float(np.median(distances)),
                "style_distribution": json.dumps(mixture(selected, model).tolist()),
                **{f: stats[f] for f in FEATURES}}
            records.append(record)
    profiles = pd.DataFrame(records)
    profiles.to_csv(root / "reports/profile_summary.csv", index=False)
    rng = np.random.default_rng(protocol["seed"])
    boot_count = protocol["holdout_bootstraps"]
    boot = np.full((boot_count, len(specs), len(FEATURES)), np.nan)
    boot_axes = np.full((boot_count, len(specs), 2), np.nan)
    # Generate one resample per competition/season and bootstrap iteration, shared by opponents.
    fixture_groups = {}
    all_holdout = table[(table.context == "all") & (table.split == "holdout")]
    for key, rows in all_holdout.groupby(["provider", "competition_season"], sort=True):
        ids = sorted(rows.match_id.unique())
        fixture_groups[key] = (ids, rng.multinomial(len(ids), np.full(len(ids), 1 / len(ids)), size=boot_count))
    boot_mixtures = {}
    for index, spec in enumerate(specs):
        rows = profile_sets[(spec["id"], "holdout")].reset_index(drop=True)
        ids, counts = fixture_groups[(spec["provider"], spec["competition_season"])]
        columns = {m: i for i, m in enumerate(ids)}
        weights = counts[:, [columns[m] for m in rows.match_id]]
        for variant in ["full_hierarchical", "full_kmeans"]:
            model = models[spec["provider"]]["variants"][variant]
            labels, _, accepted = assign(rows, model)
            bins = np.where(accepted, labels, model["groups"])
            one_hot = np.eye(model["groups"] + 1)[bins]
            values = weights @ one_hot
            denominator = values.sum(axis=1, keepdims=True)
            boot_mixtures[(spec["id"], variant)] = np.divide(values, denominator, out=np.full_like(values, np.nan), where=denominator > 0)
        for b in range(boot_count):
            indices = np.repeat(np.arange(len(rows)), weights[b])
            if not len(indices):
                continue
            stats = pool(rows.iloc[indices])
            boot[b, index] = [stats[f] for f in FEATURES]
            boot_axes[b, index] = axes(stats, models[spec["provider"]]["axis_reference"])
        print(f"Bootstrapped {spec['id']}: {boot_count} shared-fixture resamples", flush=True)
    (root / "artifacts/evaluation").mkdir(parents=True, exist_ok=True)
    np.savez_compressed(root / "artifacts/evaluation/bootstrap.npz", features=boot, axes=boot_axes,
                        profile_ids=np.asarray([s["id"] for s in specs]), feature_names=np.asarray(FEATURES))
    expected = {"Pep Guardiola": (-1, 1), "Jurgen Klopp": (1, 1), "Jose Mourinho": (1, -1), "Arsene Wenger": (-1, -1)}
    intervals = []
    for i, spec in enumerate(specs):
        values = boot_axes[:, i]
        valid = np.isfinite(values).all(axis=1)
        lower, upper = np.quantile(values[valid], [.025, .975], axis=0)
        signs = expected.get(spec["coach"])
        status = "not_predeclared"
        if spec["role"] == "focal_quadrant" and signs:
            entirely_expected = [lower[j] > 0 if signs[j] > 0 else upper[j] < 0 for j in range(2)]
            entirely_opposite = [upper[j] < 0 if signs[j] > 0 else lower[j] > 0 for j in range(2)]
            status = "supported_under_proxy_rule" if all(entirely_expected) else "contrary_under_proxy_rule" if any(entirely_opposite) else "uncertain"
        row = {"id": spec["id"], "attack_low": lower[0], "attack_high": upper[0], "defense_low": lower[1], "defense_high": upper[1],
               "valid_bootstraps": int(valid.sum()), "status": status}
        for a, d, label in [(1, 1, "transition_high"), (1, -1, "transition_deep"), (-1, 1, "organized_high"), (-1, -1, "organized_deep")]:
            row["p_" + label] = float(np.mean((values[valid, 0] * a > 0) & (values[valid, 1] * d > 0)))
        intervals.append(row)
    interval_frame = pd.DataFrame(intervals)
    interval_frame.to_csv(root / "reports/axis_intervals.csv", index=False)
    metrics, boot_metric_rows = [], []
    for provider in models:
        selected_indices = [i for i, s in enumerate(specs) if s["provider"] == provider]
        provider_specs = [specs[i] for i in selected_indices]
        train_raw = pd.DataFrame([pooled[(s["id"], "train")] for s in provider_specs])
        test_raw = pd.DataFrame([pooled[(s["id"], "holdout")] for s in provider_specs])
        methods = ["full_feature_profile", "two_feature_baseline"] + list(models[provider]["variants"])
        for method in methods:
            variant = models[provider]["variants"].get(method, models[provider]["variants"]["full_hierarchical"])
            if method.startswith("full_") and method in ["full_hierarchical", "full_kmeans"]:
                train_values = np.asarray([mixture(profile_sets[(s["id"], "train")], variant) for s in provider_specs])
                test_values = np.asarray([mixture(profile_sets[(s["id"], "holdout")], variant) for s in provider_specs])
                distances = cdist(test_values, train_values, metric=jensenshannon)
                draws = np.stack([boot_mixtures[(s["id"], method)] for s in provider_specs], axis=1)
                dimension = variant["groups"] + 1
            else:
                if method == "two_feature_baseline":
                    fields = ["possession_share", "forward_pass_share"]
                    original = variant["transform"]
                    ix = [original["features"].index(f) for f in fields]
                    variant = {"transform": {"features": fields, **{k: [original[k][j] for j in ix] for k in ["means", "medians", "scale"]}}}
                train_values, test_values = transform(train_raw, variant), transform(test_raw, variant)
                distances = cdist(test_values, train_values)
                fields = variant["transform"]["features"]
                raw_draws = boot[:, selected_indices][:, :, [FEATURES.index(f) for f in fields]]
                t = variant["transform"]
                draws = (np.where(np.isfinite(raw_draws), raw_draws, np.asarray(t["medians"])) - t["means"]) / t["scale"]
                draws[~np.isfinite(raw_draws).any(axis=2)] = np.nan
                dimension = len(fields)
            rank_draws, top_draws = [], []
            for i, spec in enumerate(provider_specs):
                rank, top = ranking(distances[i], i)
                if method in ["full_hierarchical", "full_kmeans"]:
                    boot_distance = np.asarray([[jensenshannon(q, r) for r in train_values] for q in draws[:, i]])
                else:
                    boot_distance = cdist(draws[:, i], train_values)
                ranks, tops = ranking(boot_distance, i)
                metrics.append({"provider": provider, "profile_id": spec["id"], "method": method, "dimensions": dimension,
                                "candidate_profiles": len(provider_specs), "self_rank": float(rank), "fractional_top1": float(top),
                                "reciprocal_rank": float(1 / rank), "self_distance": float(distances[i, i])})
                rank_draws.append(ranks)
                top_draws.append(tops)
            top_draws, rank_draws = np.asarray(top_draws).T, np.asarray(rank_draws).T
            valid = np.isfinite(top_draws).all(axis=1) & np.isfinite(rank_draws).all(axis=1)
            draws_top = top_draws[valid].mean(axis=1)
            draws_mrr = (1 / rank_draws[valid]).mean(axis=1)
            point_rows = [r for r in metrics if r["provider"] == provider and r["method"] == method]
            low_top, high_top = np.quantile(draws_top, [.025, .975])
            low_mrr, high_mrr = np.quantile(draws_mrr, [.025, .975])
            boot_metric_rows.append({"provider": provider, "method": method, "profiles": len(provider_specs),
                "fractional_top1": float(np.mean([r["fractional_top1"] for r in point_rows])), "top1_low": low_top, "top1_high": high_top,
                "mrr": float(np.mean([r["reciprocal_rank"] for r in point_rows])), "mrr_low": low_mrr, "mrr_high": high_mrr,
                "valid_bootstraps": int(valid.sum())})
    pd.DataFrame(metrics).to_csv(root / "reports/profile_identification.csv", index=False)
    pd.DataFrame(boot_metric_rows).to_csv(root / "reports/holdout_metrics.csv", index=False)
    status_counts = interval_frame[interval_frame.id.isin([s["id"] for s in specs if s["role"] == "focal_quadrant"])].status.value_counts().to_dict()
    summary = {"eligible_profiles": len(specs), "focal_proxy_outcomes": status_counts, "bootstraps": boot_count,
               "inference": "Descriptive support under specified proxies; no global theory validation, causal coach identification, or simulation claim."}
    write_json(root / "reports/evaluation_summary.json", summary)
    return summary

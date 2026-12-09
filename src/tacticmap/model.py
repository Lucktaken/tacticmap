"""Training-only hierarchical discovery and explicit prototype inference."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial.distance import cdist
from sklearn.cluster import AgglomerativeClustering, KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score
from threadpoolctl import threadpool_limits

from .features import FEATURES, FAMILIES
from .storage import sha256, write_json


def transformation(frame: pd.DataFrame, features: list[str]) -> dict:
    x = frame[features].to_numpy(dtype=float)
    medians = np.nanmedian(x, axis=0)
    medians = np.nan_to_num(medians)
    filled = np.where(np.isfinite(x), x, medians)
    means = filled.mean(axis=0)
    scale = filled.std(axis=0)
    scale[scale < 1e-12] = 1.0
    return {"features": features, "medians": medians.tolist(), "means": means.tolist(), "scale": scale.tolist()}


def transform(frame: pd.DataFrame, model: dict) -> np.ndarray:
    t = model["transform"]
    x = frame[t["features"]].to_numpy(dtype=float)
    x = np.where(np.isfinite(x), x, np.asarray(t["medians"]))
    return (x - np.asarray(t["means"])) / np.asarray(t["scale"])


def assign(frame: pd.DataFrame, model: dict) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    x = transform(frame, model)
    distance = cdist(x, np.asarray(model["prototypes"]))
    labels = distance.argmin(axis=1)
    nearest = distance[np.arange(len(x)), labels]
    observed = np.isfinite(frame[model["transform"]["features"]].to_numpy(dtype=float)).mean(axis=1)
    accepted = (nearest <= model["rejection_distance"]) & (observed >= model["minimum_observed_fraction"])
    return labels, nearest, accepted


def fit(frame: pd.DataFrame, features: list[str], algorithm: str, k: int,
        seed: int = 671, n_init: int = 20) -> tuple[dict, np.ndarray, np.ndarray]:
    t = transformation(frame, features)
    x = transform(frame, {"transform": t})
    with threadpool_limits(limits=1):
        if algorithm == "hierarchical":
            estimator = AgglomerativeClustering(n_clusters=k, linkage="ward", metric="euclidean", compute_distances=True)
        elif algorithm == "kmeans":
            estimator = KMeans(n_clusters=k, random_state=seed, n_init=n_init, max_iter=300)
        else:
            raise ValueError("Unknown algorithm: " + algorithm)
        labels = estimator.fit_predict(x)
    prototype_indices = []
    for label in range(k):
        idx = np.flatnonzero(labels == label)
        if not len(idx):
            raise ValueError("Empty cluster")
        distances = cdist(x[idx], x[idx])
        prototype_indices.append(int(idx[np.argmin(distances.sum(axis=1))]))
    model = {"algorithm": algorithm, "groups": k, "transform": t,
             "prototypes": x[prototype_indices].tolist(), "prototype_indices": prototype_indices,
             "prototype_match_ids": frame.iloc[prototype_indices].match_id.tolist(),
             "prototype_team_ids": frame.iloc[prototype_indices].team_id.astype(str).tolist(),
             "minimum_observed_fraction": .8, "rejection_distance": float("inf")}
    prototype_labels, nearest, _ = assign(frame, model)
    model["rejection_distance"] = float(np.quantile(nearest, .99))
    model["training_assignment_fidelity"] = float(np.mean(labels == prototype_labels))
    if algorithm == "hierarchical":
        model["hierarchy_children"] = estimator.children_.tolist()
        model["hierarchy_distances"] = estimator.distances_.tolist()
    return model, labels, x


def discovery_stability(frame: pd.DataFrame, model: dict, protocol: dict) -> list[float]:
    rng = np.random.default_rng(protocol["seed"] + model["groups"])
    groups = list(frame.groupby("match_id", sort=True).indices.values())
    original_labels = assign(frame, model)[0]
    scores = []
    for b in range(protocol["clustering"]["training_pipeline_bootstraps"]):
        indices = np.concatenate([groups[i] for i in rng.integers(0, len(groups), len(groups))])
        sample = frame.iloc[indices].reset_index(drop=True)
        fitted, _, _ = fit(sample, model["transform"]["features"], model["algorithm"], model["groups"],
                           protocol["seed"] + b, protocol["clustering"]["kmeans_n_init"])
        scores.append(float(adjusted_rand_score(original_labels, assign(frame, fitted)[0])))
    return scores


def select_model(frame: pd.DataFrame, features: list[str], algorithm: str, protocol: dict) -> tuple[dict, list[dict]]:
    candidates = []
    for k in protocol["clustering"]["candidate_groups"]:
        if len(frame) <= k:
            continue
        model, labels, x = fit(frame, features, algorithm, k, protocol["seed"], protocol["clustering"]["kmeans_n_init"])
        sizes = np.bincount(labels, minlength=k)
        feasible = int(sizes.min()) >= protocol["clustering"]["minimum_group_size"]
        stability = discovery_stability(frame, model, protocol) if feasible else []
        score = float(silhouette_score(x, labels))
        summary = {"algorithm": algorithm, "groups": k, "training_rows": len(frame), "dimensions": len(features),
                   "minimum_group_size": int(sizes.min()), "feasible": feasible, "silhouette": score,
                   "stability_median_ari": float(np.median(stability)) if stability else np.nan,
                   "stability_p10_ari": float(np.quantile(stability, .1)) if stability else np.nan,
                   "assignment_fidelity": model["training_assignment_fidelity"]}
        candidates.append((model, summary))
    feasible = [(m, s) for m, s in candidates if s["feasible"]]
    if not feasible:
        raise ValueError("No feasible training grouping; report this instead of forcing a model")
    best_silhouette = max(s["silhouette"] for _, s in feasible)
    tied = [(m, s) for m, s in feasible if s["silhouette"] >= best_silhouette - .01]
    model, selected = max(tied, key=lambda pair: (pair[1]["stability_median_ari"], -pair[1]["groups"]))
    summaries = []
    for _, summary in candidates:
        summary["selected"] = summary is selected
        summaries.append(summary)
    return model, summaries


def axis_reference(train: pd.DataFrame) -> dict:
    columns = ["quick_progression_rate", "transition_shot_share"]
    x = train[columns].to_numpy(dtype=float)
    means = np.nanmean(x, axis=0)
    scale = np.nanstd(x, axis=0)
    scale[scale < 1e-12] = 1
    index = np.nanmean((x - means) / scale, axis=1)
    # An axis is unsupported if either component is missing; do not silently reweight it.
    index[~np.isfinite(x).all(axis=1)] = np.nan
    return {"components": columns, "means": means.tolist(), "scale": scale.tolist(),
            "transition_cutoff": float(np.nanmedian(index)),
            "defense_cutoff": float(np.nanmedian(train.defensive_activity_height))}


def axis_variants(train: pd.DataFrame) -> list[dict]:
    variants = []
    for window in [5, 10, 15]:
        rates = np.column_stack([np.divide(train[f"quick_progressions_{window}"], train.eligible_recoveries,
                                           out=np.full(len(train), np.nan), where=train.eligible_recoveries.to_numpy() > 0),
                                 np.divide(train[f"transition_shots_{window}"], train.shots,
                                           out=np.full(len(train), np.nan), where=train.shots.to_numpy() > 0)])
        means, scale = np.nanmean(rates, axis=0), np.nanstd(rates, axis=0)
        scale[scale < 1e-12] = 1
        for weights in [[.25, .75], [.5, .5], [.75, .25]]:
            attack = ((rates - means) / scale) @ weights
            for defense in ["combined", "tackle", "interception"]:
                field = {"combined": "def_x", "tackle": "tackle_x", "interception": "interception_x"}[defense]
                heights = [np.median(v) if len(v) >= 5 else np.nan for v in train[field]]
                variants.append({"window": window, "weights": weights, "defense_source": defense,
                                 "components": ["quick_progression_rate", "transition_shot_share"],
                                 "means": means.tolist(), "scale": scale.tolist(), "transition_cutoff": float(np.nanmedian(attack)),
                                 "defense_cutoff": float(np.nanmedian(heights))})
    return variants


def train_all(root: Path) -> dict:
    protocol = json.loads((root / "configs/model_protocol.json").read_text(encoding="utf-8"))
    table = pd.read_parquet(root / "data/processed/team_match_features.parquet")
    models, selection, summaries, quality = {}, [], [], []
    for provider, reference in protocol["references"].items():
        training = table[(table.provider == provider) & (table.competition_season == reference) &
                         (table.context == "all") & (table.split == "train")].reset_index(drop=True)
        if training.empty:
            raise ValueError("Missing reference training data: " + provider)
        eligible = []
        for f in FEATURES:
            coverage = float(training[f].notna().mean())
            variance = float(training[f].var())
            retained = coverage >= protocol["training_feature_coverage"] and variance > 1e-12
            quality.append({"provider": provider, "feature": f, "training_coverage": coverage, "variance": variance, "retained": retained})
            if retained:
                eligible.append(f)
        observed = training[eligible].notna().mean(axis=1)
        training = training.loc[(observed >= protocol["minimum_observed_feature_fraction"]) & (training.possessions >= 5)].reset_index(drop=True)
        variants = [("full", "hierarchical", eligible), ("full", "kmeans", eligible)]
        variants += [("without_" + family, "hierarchical", [f for f in eligible if f not in fields]) for family, fields in FAMILIES.items()]
        models[provider] = {"reference": reference, "axis_reference": axis_reference(training),
                            "axis_variants": axis_variants(training), "variants": {}}
        for variant, algorithm, fields in variants:
            key = variant + "_" + algorithm
            print(f"Training {provider} {key}: {len(training)} rows, {len(fields)} features", flush=True)
            model, rows = select_model(training, fields, algorithm, protocol)
            model.update(provider=provider, reference=reference, variant=variant, seed=protocol["seed"],
                         training_match_ids=sorted(training.match_id.unique().tolist()),
                         training_observation_keys=[f"{m}:{t}" for m, t in zip(training.match_id, training.team_id)],
                         protocol_sha256=sha256(root / "configs/model_protocol.json"))
            models[provider]["variants"][key] = model
            for row in rows:
                row.update(provider=provider, variant=variant)
                selection.append(row)
            labels = assign(training, model)[0]
            for group in range(model["groups"]):
                group_frame = training.loc[labels == group]
                for f in fields:
                    summaries.append({"provider": provider, "variant": variant, "algorithm": algorithm, "group": group,
                                      "assigned_training_rows": len(group_frame), "feature": f,
                                      "mean": float(group_frame[f].mean()), "median": float(group_frame[f].median())})
            write_json(root / "artifacts/model" / f"{provider}_{key}.json", model)
        write_json(root / "artifacts/model/models.json", models)
    write_json(root / "artifacts/model/models.json", models)
    write_json(root / "reports/model_spec.json", {"status": "fitted_on_training_only_evaluation_reported_separately", "protocol": protocol,
        "sources": {"protocol_sha256": sha256(root / "configs/model_protocol.json"), "cohorts_sha256": sha256(root / "configs/cohorts.json")},
        "models": {p: {"reference": v["reference"], "axis_reference": v["axis_reference"],
                   "variants": {k: {q: m[q] for q in ["algorithm", "groups", "transform", "prototype_match_ids", "prototype_team_ids", "rejection_distance", "training_assignment_fidelity", "protocol_sha256"]} for k, m in v["variants"].items()}} for p, v in models.items()}})
    pd.DataFrame(selection).to_csv(root / "reports/training_selection.csv", index=False)
    pd.DataFrame(summaries).to_csv(root / "reports/cluster_summary.csv", index=False)
    pd.DataFrame(quality).to_csv(root / "reports/feature_quality.csv", index=False)
    return models

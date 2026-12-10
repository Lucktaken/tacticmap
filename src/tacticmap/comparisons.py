"""Paired diagnostics from frozen bootstrap features, without refitting models."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial.distance import cdist

from .evaluate import profile_rows, ranking
from .features import FEATURES, pool
from .model import assign, transform


def paired_comparisons(root: Path):
    models = json.loads((root / "artifacts/model/models.json").read_text(encoding="utf-8"))
    bootstrap = np.load(root / "artifacts/evaluation/bootstrap.npz")
    profiles = pd.read_csv(root / "reports/profile_summary.csv")
    table = pd.read_parquet(root / "data/processed/team_match_features.parquet")
    specs = json.loads((root / "configs/cohorts.json").read_text(encoding="utf-8"))["profiles"]
    ids = list(bootstrap["profile_ids"])
    output, accepted_rows, exclusions = [], [], []
    for provider, family in models.items():
        provider_ids = [i for i in ids if profiles.loc[profiles.id.eq(i), "provider"].iloc[0] == provider]
        ix = [ids.index(i) for i in provider_ids]
        train = profiles[(profiles.provider == provider) & (profiles.split == "train")].set_index("id").loc[provider_ids]
        methods = {}
        for method in ["full_feature_profile", "two_feature_baseline", "without_attack_progression_hierarchical", "without_passing_hierarchical", "without_defense_hierarchical"]:
            model = family["variants"].get(method, family["variants"]["full_hierarchical"])
            t = model["transform"]
            if method == "two_feature_baseline":
                fields = ["possession_share", "forward_pass_share"]
                jx = [t["features"].index(f) for f in fields]
                model = {"transform": {"features": fields, **{k: [t[k][j] for j in jx] for k in ["means", "medians", "scale"]}}}
                t = model["transform"]
            values = bootstrap["features"][:, ix][:, :, [FEATURES.index(f) for f in t["features"]]]
            unsupported = ~np.isfinite(values).any(axis=2)
            values = (np.where(np.isfinite(values), values, t["medians"]) - t["means"]) / t["scale"]
            values[unsupported] = np.nan
            candidates = transform(train, model)
            ranks, tops = [], []
            for j in range(len(provider_ids)):
                r, a = ranking(cdist(values[:, j], candidates), j)
                ranks.append(r); tops.append(a)
            methods[method] = {"fractional_top1": np.asarray(tops).T, "mrr": 1 / np.asarray(ranks).T}
        full = methods["full_feature_profile"]
        for method, data in methods.items():
            if method == "full_feature_profile":
                continue
            for metric in ["fractional_top1", "mrr"]:
                valid = np.isfinite(full[metric]).all(axis=1) & np.isfinite(data[metric]).all(axis=1)
                difference = (full[metric][valid] - data[metric][valid]).mean(axis=1)
                lo, hi = np.quantile(difference, [.025, .975])
                output.append({"provider": provider, "metric": metric, "comparison": "full_feature_profile_minus_" + method,
                               "bootstrap_mean_difference": float(difference.mean()), "low": lo, "high": hi,
                               "profiles": len(provider_ids), "valid_bootstraps": int(valid.sum()),
                               "scope": "Paired conditional fixture bootstrap; no independent coach-classification accuracy or post-holdout tuning."})
        selected_specs = [s for s in specs if s["id"] in provider_ids]
        accepted_train, accepted_test, accepted_specs = [], [], []
        model = family["variants"]["full_hierarchical"]
        for spec in selected_specs:
            source_train = profile_rows(table, spec, "train")
            source_test = profile_rows(table, spec, "holdout")
            good_train = source_train.loc[assign(source_train, model)[2]]
            good_test = source_test.loc[assign(source_test, model)[2]]
            allowed = len(good_train) >= 10 and len(good_test) >= 5 and len(good_train) + len(good_test) >= 15
            exclusions.append({"id": spec["id"], "accepted_train": len(good_train), "accepted_holdout": len(good_test), "accepted_only_eligible": allowed})
            if allowed:
                accepted_specs.append(spec); accepted_train.append(pool(good_train)); accepted_test.append(pool(good_test))
        if accepted_specs:
            tr, te = pd.DataFrame(accepted_train), pd.DataFrame(accepted_test)
            for method in ["full_feature_profile", "two_feature_baseline"]:
                selected_model = model
                if method == "two_feature_baseline":
                    t = model["transform"];fields = ["possession_share", "forward_pass_share"];jx = [t["features"].index(f) for f in fields]
                    selected_model = {"transform": {"features": fields, **{k: [t[k][j] for j in jx] for k in ["means", "medians", "scale"]}}}
                distance = cdist(transform(te, selected_model), transform(tr, selected_model))
                for j, spec in enumerate(accepted_specs):
                    rank, top = ranking(distance[j], j)
                    accepted_rows.append({"provider": provider, "id": spec["id"], "method": method, "profiles": len(accepted_specs),
                                          "self_rank": float(rank), "fractional_top1": float(top),
                                          "scope": "Accepted-only diagnostic; different selection population, not replacement of all-eligible primary results."})
    pd.DataFrame(output).to_csv(root / "reports/paired_model_comparisons.csv", index=False)
    pd.DataFrame(exclusions).to_csv(root / "reports/accepted_only_coverage.csv", index=False)
    pd.DataFrame(accepted_rows).to_csv(root / "reports/accepted_only_identification.csv", index=False)

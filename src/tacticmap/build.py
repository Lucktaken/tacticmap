"""Build auditable match tables and cached normalized events."""

from __future__ import annotations

from collections import defaultdict
import json
from pathlib import Path

import pandas as pd

from .events import normalize_statsbomb, normalize_wyscout, statsbomb_metadata, wyscout_metadata
from .features import sufficient_statistics
from .possessions import reconstruct
from .storage import write_json

BUILD_VERSION = {"wyscout": "0.1.7", "statsbomb": "0.1.5"}


def build(root: Path, providers: tuple[str, ...] = ("wyscout", "statsbomb")) -> pd.DataFrame:
    (root / "reports").mkdir(exist_ok=True)
    (root / "data/processed").mkdir(parents=True, exist_ok=True)
    outputs, quality, all_metadata = [], [], []
    def process(events, metadata, provider):
        cache = root / "data/interim" / provider / (metadata["match_id"] + ".parquet")
        stats_path = cache.with_suffix(".stats.json")
        meta_path = cache.with_suffix(".meta.json")
        if cache.exists() and stats_path.exists() and meta_path.exists():
            stats = json.loads(stats_path.read_text(encoding="utf-8"))
            old_meta = json.loads(meta_path.read_text(encoding="utf-8"))
            if old_meta.get("build_version") == BUILD_VERSION[provider]:
                outputs.extend(stats)
                all_metadata.append(old_meta)
                quality.append(old_meta["quality"])
                return
        frame = normalize_wyscout(events, metadata) if provider == "wyscout" else normalize_statsbomb(events, metadata)
        duplicate_count = int(frame.source_event_id.duplicated().sum())
        frame = frame.drop_duplicates("source_event_id", keep="first").reset_index(drop=True)
        frame, possessions = reconstruct(frame)
        stats = sufficient_statistics(frame, possessions, metadata)
        stats += sufficient_statistics(frame, possessions, metadata, "drawing_11v11")
        q = {"provider": provider, "match_id": metadata["match_id"], "date": metadata["date"], "events": len(frame),
             "duplicate_source_ids": duplicate_count, "missing_xy": int((frame.x.isna() | frame.y.isna()).sum()),
             "invalid_start_xy": int(((frame.x.notna() & ~frame.x.between(0, 100)) | (frame.y.notna() & ~frame.y.between(0, 100))).sum()),
             "possessions": len(possessions), "recoveries": sum(p["recovery"] for p in possessions),
             "clock_monotonic": bool(frame.clock.is_monotonic_increasing), "score_matches": metadata["score_matches"],
             "inferred_score_events": int(frame.get("goal_inferred", pd.Series(False, index=frame.index)).sum()),
             "inferred_kickoffs": int(frame.restart_inferred.sum()),
             "source_score": ":".join(str(v["final_score"]) for v in metadata["teams"].values()),
             "reconstructed_score": ":".join(str(metadata["reconstructed_score"][t]) for t in metadata["teams"])}
        metadata.update(build_version=BUILD_VERSION[provider], quality=q)
        cache.parent.mkdir(parents=True, exist_ok=True)
        frame.to_parquet(cache, index=False)
        write_json(stats_path, stats)
        write_json(meta_path, metadata)
        quality.append(q)
        all_metadata.append(metadata)
        outputs.extend(stats)
    if "wyscout" in providers:
        raw = root / "data/raw/wyscout"
        for country, season in [("England", "2017/2018"), ("World_Cup", "2018")]:
            metadata, by_id = wyscout_metadata(raw, country, season)
            grouped = defaultdict(list)
            for event in json.loads((raw / "extracted" / f"events_{country}.json").read_text(encoding="utf-8")):
                grouped[event["matchId"]].append(event)
            for i, match in enumerate(metadata, 1):
                process(grouped[match["source_match_id"]], match, "wyscout")
                if i % 50 == 0:
                    print(f"Normalized Wyscout {country}: {i}/{len(metadata)}", flush=True)
    if "statsbomb" in providers:
        raw = root / "data/raw/statsbomb"
        metadata = statsbomb_metadata(raw)
        for i, match in enumerate(metadata, 1):
            path = raw / "events" / f"{match['source_match_id']}.json"
            if not path.exists():
                raise FileNotFoundError(f"Acquire StatsBomb events before building: {path.name}")
            process(json.loads(path.read_text(encoding="utf-8")), match, "statsbomb")
            if i % 50 == 0:
                print(f"Normalized StatsBomb: {i}/{len(metadata)}", flush=True)
    features = pd.DataFrame(outputs)
    # Fixtures share assignments across teams and contextual views.
    metadata_df = pd.DataFrame([{k: m[k] for k in ["match_id", "provider", "competition_season", "date"]} for m in all_metadata])
    splits = []
    for _, group in metadata_df.groupby(["provider", "competition_season"], sort=True):
        ordered = group.sort_values(["date", "match_id"]).copy()
        n_train = int(len(ordered) * .7)
        ordered["split"] = ["train"] * n_train + ["holdout"] * (len(ordered) - n_train)
        splits.append(ordered)
    splits = pd.concat(splits, ignore_index=True)
    features = features.merge(splits[["match_id", "split"]], on="match_id", validate="many_to_one")
    features.to_parquet(root / "data/processed/team_match_features.parquet", index=False)
    splits.to_csv(root / "data/processed/splits.csv", index=False)
    pd.DataFrame(quality).to_csv(root / "reports/data_quality.csv", index=False)
    write_json(root / "data/processed/match_metadata.json", all_metadata)
    spells = features[features.context.eq("all")].groupby(["provider", "competition_season", "season", "team", "coach", "coach_id", "split"]).agg(matches=("match_id", "nunique"), first_date=("date", "min"), last_date=("date", "max")).reset_index()
    spells.to_csv(root / "data/coach_spells.csv", index=False)
    return features

"""Official-source retrieval with immutable version and backup records."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path

from .storage import backup_file, download, extract_checked, read_json_url, utc_now, write_json

FIGSHARE = {"events": 7770599, "matches": 7770422, "teams": 7765310,
            "players": 7765196, "coaches": 8082650, "event_names": 11743836,
            "tag_names": 11743818}
FIGSHARE_VERSIONS = {"events": 1, "matches": 1, "teams": 3, "players": 3,
                     "coaches": 1, "event_names": 1, "tag_names": 1}
STATSBOMB_REVISION = "4b73468fc5b0f1950f9f66fada70ad3a4f9327cb"
SB_BASE = f"https://raw.githubusercontent.com/hudl/open-data/{STATSBOMB_REVISION}"
METRICA_REVISION = "e706dd506b360d69d9d123d5b8026e7294b13996"


def acquire_wyscout(root: Path, backup_root: Path) -> dict:
    raw = root / "data/raw/wyscout"
    raw.mkdir(parents=True, exist_ok=True)
    existing_manifest = root / "data/download_manifest.json"
    pinned_hashes = {}
    if existing_manifest.exists():
        pinned_hashes = {r["provider_file_id"]: r["sha256"] for r in json.loads(existing_manifest.read_text(encoding="utf-8"))["files"]}
    def fetch_item(pair):
        name, article_id = pair
        meta = read_json_url(f"https://api.figshare.com/v2/articles/{article_id}/versions/{FIGSHARE_VERSIONS[name]}")
        write_json(raw / f"{name}_metadata.json", meta)
        records = []
        for item in meta["files"]:
            record = download(item["download_url"], raw / item["name"], item["size"], item.get("computed_md5"), pinned_hashes.get(item["id"]))
            record.update(provider="wyscout", article_id=article_id, article_version=meta["version"],
                          license=meta.get("license"), provider_file_id=item["id"])
            records.append(record)
            if item["name"].lower().endswith(".zip"):
                extract_checked(raw / item["name"], raw / "extracted")
        return records
    records = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        for result in pool.map(fetch_item, FIGSHARE.items()):
            records.extend(result)
    backups = [backup_file(Path(r["path"]), root, backup_root) for r in records]
    manifest = {"retrieved_at_utc": utc_now(), "collection": "https://figshare.com/collections/Soccer_match_event_dataset/4415000",
                "files": records, "backup_files": backups, "backup_directory": str(backup_root)}
    write_json(root / "data/download_manifest.json", manifest)
    backup_file(root / "data/download_manifest.json", root, backup_root)
    return manifest


def acquire_statsbomb_metadata(root: Path) -> dict:
    raw = root / "data/raw/statsbomb"
    raw.mkdir(parents=True, exist_ok=True)
    download(SB_BASE + "/LICENSE.pdf", raw / "LICENSE.pdf")
    download(SB_BASE + "/README.md", raw / "README.md")
    record = download(SB_BASE + "/data/competitions.json", raw / "competitions.json")
    competitions = __import__("json").loads((raw / "competitions.json").read_text(encoding="utf-8"))
    selected = [c for c in competitions if c["competition_gender"] == "male" and
                ((c["competition_id"] == 2 and c["season_name"] in ["2003/2004", "2015/2016"]) or
                 (c["competition_id"] == 11 and c["season_name"] in ["2008/2009", "2009/2010", "2010/2011", "2011/2012"]) or
                 (c["competition_id"] == 9 and c["season_name"] in ["2015/2016", "2023/2024"]))]
    records = [record]
    for c in selected:
        path = f"data/matches/{c['competition_id']}/{c['season_id']}.json"
        records.append(download(SB_BASE + "/" + path, raw / "matches" / f"{c['competition_id']}_{c['season_id']}.json"))
    result = {"revision": STATSBOMB_REVISION, "competitions": selected, "files": records}
    write_json(raw / "metadata_manifest.json", result)
    return result


def acquire_statsbomb_events(root: Path, backup_root: Path) -> dict:
    """Retrieve full reference league plus declared historical and parity cohorts."""
    raw = root / "data/raw/statsbomb"
    meta = acquire_statsbomb_metadata(root)
    wc = download(SB_BASE + "/data/matches/43/3.json", raw / "matches/43_3.json")
    selection = []
    for path in sorted((raw / "matches").glob("*.json")):
        if path.name.endswith(".download.json"):
            continue
        # Bayern's two 2015/16 matches cannot form an eligible profile.
        if path.stem == "9_27":
            continue
        selection.extend(json.loads(path.read_text(encoding="utf-8")))
    matches = {m["match_id"]: m for m in selection}
    def retrieve(match_id):
        rec = download(SB_BASE + f"/data/events/{match_id}.json", raw / "events" / f"{match_id}.json")
        backup_file(Path(rec["path"]), root, backup_root)
        rec["path"] = Path(rec["path"]).relative_to(root).as_posix()
        return rec
    records = []
    with ThreadPoolExecutor(max_workers=10) as pool:
        for index, rec in enumerate(pool.map(retrieve, sorted(matches)), 1):
            records.append(rec)
            if index % 50 == 0:
                print(f"StatsBomb cached and backed up: {index}/{len(matches)}", flush=True)
    result = {"provider": "statsbomb", "revision": STATSBOMB_REVISION, "retrieved_at_utc": utc_now(),
              "files": records, "matches": len(matches), "world_cup_metadata": wc,
              "backup_directory": str(backup_root)}
    write_json(root / "data/statsbomb_download_manifest.json", result)
    for path in (raw / "matches").glob("*.json"):
        if path.name.endswith(".download.json"):
            continue
        backup_file(path, root, backup_root)
    for path in [raw / "competitions.json", raw / "LICENSE.pdf", raw / "README.md", root / "data/statsbomb_download_manifest.json"]:
        backup_file(path, root, backup_root)
    return result


def acquire_tracking(root: Path, backup_root: Path) -> dict:
    base = f"https://raw.githubusercontent.com/metrica-sports/sample-data/{METRICA_REVISION}"
    records = []
    for game in [1, 2]:
        for suffix in ["RawEventsData.csv", "RawTrackingData_Home_Team.csv", "RawTrackingData_Away_Team.csv"]:
            name = f"Sample_Game_{game}_{suffix}"
            path = root / "data/raw/metrica" / name
            record = download(base + f"/data/Sample_Game_{game}/" + name, path)
            backup_file(path, root, backup_root)
            record["path"] = path.relative_to(root).as_posix()
            records.append(record)
    download(base + "/README.md", root / "data/raw/metrica/README.md")
    result = {"provider": "Metrica Sports sample data", "revision": METRICA_REVISION, "files": records,
              "scope": "Anonymous synchronized examples; not named-coach data"}
    write_json(root / "data/tracking_download_manifest.json", result)
    backup_file(root / "data/tracking_download_manifest.json", root, backup_root)
    return result

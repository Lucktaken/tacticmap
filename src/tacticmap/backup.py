"""Verified persistent copies and safe restoration of project-generated data."""

import json
import os
from pathlib import Path
import shutil

from .storage import backup_file, sha256, utc_now, write_json


def backup(root: Path, destination: Path) -> dict:
    records = []
    paths = []
    for folder in ["data/raw", "data/processed", "artifacts/model", "artifacts/evaluation", "artifacts/simulation", "reports"]:
        base = root / folder
        if base.exists():
            paths.extend(p for p in base.rglob("*") if p.is_file())
    paths.extend(p for p in (root / "data").glob("*manifest.json") if p.is_file())
    for path in sorted(set(paths)):
        rel = path.relative_to(root).as_posix()
        if path.name.endswith(".partial") or path.name == "backup_manifest.json" or "wyscout/extracted/" in rel:
            continue
        records.append(backup_file(path, root, destination))
    result = {"verified_at_utc": utc_now(), "files": records, "file_count": len(records),
              "total_bytes": sum(r["size_bytes"] for r in records),
              "scope": "Separate local tree on the same drive; not protection against drive failure. Extracted Wyscout copies are regenerable from preserved archives."}
    write_json(root / "data/backup_manifest.json", result)
    write_json(destination / "backup_manifest.json", result)
    print(f"Checksum-verified persistent backups: {len(records)} files", flush=True)
    return result


def restore(destination: Path, backup_root: Path) -> int:
    manifest = json.loads((backup_root / "backup_manifest.json").read_text(encoding="utf-8"))
    destination = destination.resolve()
    count = 0
    for record in manifest["files"]:
        relative = Path(record["relative_path"])
        source = (backup_root / relative).resolve()
        target = (destination / relative).resolve()
        if not source.is_relative_to(backup_root.resolve()) or not target.is_relative_to(destination):
            raise ValueError("Unsafe path in backup manifest")
        if sha256(source) != record["sha256"]:
            raise ValueError("Corrupt backup: " + str(relative))
        if target.exists():
            if sha256(target) == record["sha256"]:
                continue
            raise FileExistsError("Refusing to overwrite a different existing file: " + str(relative))
        target.parent.mkdir(parents=True, exist_ok=True)
        temporary = target.with_name(target.name + ".partial")
        shutil.copy2(source, temporary)
        if sha256(temporary) != record["sha256"]:
            raise ValueError("Restoration checksum mismatch")
        os.replace(temporary, target)
        count += 1
    return count

"""Atomic downloads, content checksums, and persistent backup support."""

from __future__ import annotations

import hashlib
import json
import math
import numbers
import os
import shutil
import time
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_json(path: Path, value: object) -> None:
    def clean(obj):
        if isinstance(obj, dict):
            return {str(k): clean(v) for k, v in obj.items()}
        if isinstance(obj, (list, tuple)):
            return [clean(v) for v in obj]
        if isinstance(obj, bool):
            return obj
        if isinstance(obj, numbers.Integral):
            return int(obj)
        if isinstance(obj, numbers.Real):
            return float(obj) if math.isfinite(obj) else None
        return obj
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + ".partial")
    temp.write_text(json.dumps(clean(value), ensure_ascii=True, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    os.replace(temp, path)


def read_json_url(url: str) -> object:
    request = urllib.request.Request(url, headers={"User-Agent": "tacticmap-research/0.1"})
    with urllib.request.urlopen(request, timeout=90) as response:
        return json.load(response)


def download(url: str, destination: Path, expected_size: int | None = None,
             expected_md5: str | None = None, expected_sha256: str | None = None) -> dict:
    destination.parent.mkdir(parents=True, exist_ok=True)
    receipt = destination.with_name(destination.name + ".download.json")
    saved = json.loads(receipt.read_text(encoding="utf-8")) if receipt.exists() else {}
    valid = destination.exists() and saved.get("url") == url and (expected_size is None or destination.stat().st_size == expected_size)
    if valid:
        valid = sha256(destination) == saved.get("sha256")
    if valid and expected_sha256:
        valid = sha256(destination) == expected_sha256
    if valid and expected_md5:
        valid = hashlib.md5(destination.read_bytes()).hexdigest() == expected_md5
    if not valid:
        temporary = destination.with_name(destination.name + ".partial")
        for attempt in range(4):
            try:
                request = urllib.request.Request(url, headers={"User-Agent": "tacticmap-research/0.1"})
                with urllib.request.urlopen(request, timeout=180) as response, temporary.open("wb") as output:
                    shutil.copyfileobj(response, output, 1024 * 1024)
                if expected_size is not None and temporary.stat().st_size != expected_size:
                    raise ValueError("Download size mismatch: " + destination.name)
                if expected_md5 and hashlib.md5(temporary.read_bytes()).hexdigest() != expected_md5:
                    raise ValueError("Provider MD5 mismatch: " + destination.name)
                if expected_sha256 and sha256(temporary) != expected_sha256:
                    raise ValueError("Pinned SHA-256 mismatch: " + destination.name)
                os.replace(temporary, destination)
                break
            except Exception:
                if attempt == 3:
                    raise
                time.sleep(min(2 ** attempt, 4))
    result = {"url": url, "path": destination.as_posix(), "size_bytes": destination.stat().st_size,
              "sha256": sha256(destination), "checked_at_utc": utc_now(), "cache_reused": valid}
    write_json(receipt, result)
    return result


def extract_checked(archive: Path, destination: Path) -> None:
    destination.mkdir(parents=True, exist_ok=True)
    base = destination.resolve()
    with zipfile.ZipFile(archive) as bundle:
        for member in bundle.infolist():
            target = (base / member.filename).resolve()
            if not target.is_relative_to(base):
                raise ValueError("Unsafe archive path: " + member.filename)
        bundle.extractall(destination)


def backup_file(path: Path, root: Path, backup_root: Path) -> dict:
    """Copy to a separate persistent tree and verify the complete file hash."""
    relative = path.resolve().relative_to(root.resolve())
    target = backup_root / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    source_hash = sha256(path)
    if not target.exists() or sha256(target) != source_hash:
        temporary = target.with_name(target.name + ".partial")
        shutil.copy2(path, temporary)
        if sha256(temporary) != source_hash:
            raise ValueError("Backup checksum mismatch: " + str(relative))
        os.replace(temporary, target)
    return {"relative_path": relative.as_posix(), "sha256": source_hash,
            "size_bytes": path.stat().st_size, "verified_at_utc": utc_now()}

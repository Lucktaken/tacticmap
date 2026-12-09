import zipfile

import pytest

from tacticmap.storage import backup_file, download, extract_checked, sha256, write_json


def test_download_detects_modified_cache(tmp_path):
    original = tmp_path / "source.txt"
    original.write_text("verified", encoding="utf-8")
    destination = tmp_path / "cache" / "data.txt"
    first = download(original.as_uri(), destination)
    destination.write_text("tampered", encoding="utf-8")
    second = download(original.as_uri(), destination)
    assert destination.read_text(encoding="utf-8") == "verified"
    assert first["sha256"] == second["sha256"]
    assert not second["cache_reused"]


def test_archive_cannot_escape_destination(tmp_path):
    archive = tmp_path / "unsafe.zip"
    with zipfile.ZipFile(archive, "w") as bundle:
        bundle.writestr("../outside.txt", "invalid")
    with pytest.raises(ValueError, match="Unsafe archive"):
        extract_checked(archive, tmp_path / "safe")
    assert not (tmp_path / "outside.txt").exists()


def test_backup_verifies_and_restores_changed_destination(tmp_path):
    root = tmp_path / "workspace"
    root.mkdir()
    source = root / "important.json"
    source.write_text('{"result": 1}', encoding="utf-8")
    backup = tmp_path / "backup"
    record = backup_file(source, root, backup)
    (backup / source.name).write_text("corrupted", encoding="utf-8")
    backup_file(source, root, backup)
    assert sha256(backup / source.name) == record["sha256"] == sha256(source)


def test_missing_numeric_values_are_standard_json_null(tmp_path):
    import json
    path = tmp_path / "stats.json"
    write_json(path, {"a": float("nan"), "b": [float("inf")]})
    assert json.loads(path.read_text(encoding="utf-8")) == {"a": None, "b": [None]}

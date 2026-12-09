import json

import pytest

from tacticmap.backup import backup, restore


def test_verified_restore_is_idempotent_and_never_overwrites_other_content(tmp_path):
    root = tmp_path / "source"
    (root / "reports").mkdir(parents=True)
    (root / "data").mkdir()
    (root / "reports/result.csv").write_text("value\n1\n", encoding="utf-8")
    backup_root = tmp_path / "backup"
    manifest = backup(root, backup_root)
    assert manifest["file_count"] == 1
    destination = tmp_path / "restored"
    assert restore(destination, backup_root) == 1
    assert restore(destination, backup_root) == 0
    (destination / "reports/result.csv").write_text("different", encoding="utf-8")
    with pytest.raises(FileExistsError):
        restore(destination, backup_root)


def test_restore_rejects_traversal_before_reading_source(tmp_path):
    folder = tmp_path / "backup"
    folder.mkdir()
    (folder / "backup_manifest.json").write_text(json.dumps({"files": [{"relative_path": "../escape.txt", "sha256": "invalid"}]}), encoding="utf-8")
    with pytest.raises(ValueError, match="Unsafe path"):
        restore(tmp_path / "destination", folder)

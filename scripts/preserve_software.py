"""Preserve the inspectable release, sources, evidence and synchronized report."""
import hashlib
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    release = json.loads((ROOT/"software/release_manifest.json").read_text())
    archive = ROOT/"software"/release["archive"]
    assert sha(archive) == release["archive_sha256"]
    backup = (ROOT.parent/"research_backups/tacticmap-software-v0.2.0"/release["archive_sha256"][:12]).resolve()
    assert backup.is_relative_to(ROOT.parent.resolve())
    paths = set()
    for folder in ["software", "src/tacticmap/demo", "src/tacticmap/explorer_assets", "reports/software_v1", "reports/stage1_report"]:
        paths.update(p for p in (ROOT/folder).rglob("*") if p.is_file() and p.name != "preservation_manifest.json")
    names = ["tacticmap.py", "src/tacticmap/explorer.py", "src/tacticmap/__init__.py", "src/tacticmap/cli.py",
        "scripts/build_software_bundle.py", "scripts/package_software.py", "scripts/verify_software.py",
        "scripts/test_explorer_browser.py", "scripts/preserve_software.py", "scripts/build_stage1_report.py",
        "scripts/validate_stage1_report.py", "scripts/preserve_stage1_report.py", "tests/test_explorer.py",
        "requirements-browser.txt", "pyproject.toml", ".gitattributes", "scripts/check_repo.py", ".github/workflows/checks.yml", "README.md", "TODO.md",
        "docs/software_schema.md", "docs/software_stage2.md", "docs/github_issues.md"]
    paths.update(ROOT/p for p in names)
    records = {}
    for path in sorted(paths):
        relative = path.relative_to(ROOT)
        target = backup/relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
        assert sha(path) == sha(target), relative
        records[relative.as_posix()] = sha(path)
    receipt = {"software_version": "0.2.0", "backup_path": backup.as_posix(), "files_verified": len(records),
        "bytes": sum(p.stat().st_size for p in paths), "archive_sha256": sha(archive),
        "files_sha256": records,
        "scope": "Software source/bundle/release/tests/evidence plus synchronized report. Raw data and fitted research inputs have separate preserved snapshots."}
    content = json.dumps(receipt, indent=2)+"\n"
    (backup/"backup_manifest.json").write_text(content, encoding="utf-8", newline="\n")
    (ROOT/"reports/software_v1/preservation_manifest.json").write_text(content, encoding="utf-8", newline="\n")
    print(f"Preserved and verified {len(records)} files in {backup}")


if __name__ == "__main__":
    main()

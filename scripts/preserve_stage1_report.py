"""Preserve the report and its build/audit sources in a verified local snapshot."""
import json
from pathlib import Path
import shutil

from build_stage1_report import OUT, ROOT, sha


def main():
    pdf_hash = sha(OUT / "tacticmap_report.pdf")
    backup = ROOT.parent / "research_backups/tacticmap-stage1-report" / pdf_hash[:12]
    backup = backup.resolve()
    assert backup.is_relative_to(ROOT.parent.resolve())
    paths = [p for p in OUT.rglob("*") if p.is_file() and p.name != "preservation_manifest.json"]
    paths += [ROOT / p for p in ["scripts/build_stage1_report.py", "scripts/validate_stage1_report.py",
                                 "scripts/preserve_stage1_report.py", "README.md", "TODO.md", "docs/github_issues.md",
                                 "data/reference_catalog.csv", "docs/references.bib", "docs/source_provenance.md"]]
    records = {}
    for path in sorted(paths):
        relative = path.relative_to(ROOT)
        destination = backup / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, destination)
        assert sha(path) == sha(destination), relative
        records[relative.as_posix()] = sha(path)
    manifest = {"backup_path": backup.as_posix(), "files_verified": len(records),
                "bytes": sum(p.stat().st_size for p in paths), "pdf_sha256": pdf_hash,
                "files_sha256": records,
                "scope": "Report/build/audit snapshot; raw data and accepted research have separate backups"}
    content = json.dumps(manifest, indent=2) + "\n"
    (backup / "backup_manifest.json").write_text(content, encoding="utf-8", newline="\n")
    (OUT / "preservation_manifest.json").write_text(content, encoding="utf-8", newline="\n")
    print(f"Verified {len(records)} files in {backup}")


if __name__ == "__main__":
    main()

"""Build the offline HTML and a deterministic, no-install portable ZIP."""
import hashlib
import json
from pathlib import Path
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from tacticmap.explorer import load_bundle, render_html


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    dest = ROOT / "software"
    dest.mkdir(exist_ok=True)
    bundle = load_bundle()
    html = dest / "tacticmap-explorer.html"
    html.write_text(render_html(bundle), encoding="utf-8", newline="\n")
    files = [ROOT / p for p in ["tacticmap.py", "src/tacticmap/__init__.py", "src/tacticmap/explorer.py",
        "src/tacticmap/demo/bundle.json", "src/tacticmap/demo/manifest.json", "src/tacticmap/explorer_assets/explorer.html",
        "software/tacticmap-explorer.html", "software/README.md", "software/THIRD_PARTY.md", "docs/software_schema.md"]]
    archive = dest / "tacticmap-0.2.0.zip"
    hashes = {p.relative_to(ROOT).as_posix(): sha(p) for p in files}
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for path in files:
            info = zipfile.ZipInfo(path.relative_to(ROOT).as_posix(), date_time=(2026, 12, 11, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = 0o644 << 16
            z.writestr(info, path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    receipt = {"software_version": "0.2.0", "schema_version": bundle["schema_version"],
        "archive": archive.name, "archive_sha256": sha(archive), "archive_bytes": archive.stat().st_size,
        "html_sha256": sha(html), "html_bytes": html.stat().st_size, "files_sha256": hashes,
        "requirements": "Browser for direct HTML; Python >=3.11 standard library for CLI. No network/raw data needed.",
        "model_scope": "Saved reference profiles and club-unit models for inspection; no live coach/club prediction or simulator calibration."}
    (dest/"release_manifest.json").write_text(json.dumps(receipt, indent=2)+"\n", encoding="utf-8", newline="\n")
    print(f"Packaged {archive.name}: {archive.stat().st_size:,} bytes; offline HTML {html.stat().st_size:,} bytes.")


if __name__ == "__main__":
    main()

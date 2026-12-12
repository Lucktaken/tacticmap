"""Verify distribution integrity and exercise an isolated no-dependency release."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import venv
import zipfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports/software_v1"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    OUT.mkdir(exist_ok=True)
    release = json.loads((ROOT / "software/release_manifest.json").read_text())
    archive = ROOT / "software" / release["archive"]
    assert digest(archive) == release["archive_sha256"]
    for name, expected in release["files_sha256"].items():
        assert digest(ROOT/name) == expected, name
    provenance = json.loads((ROOT/"src/tacticmap/demo/manifest.json").read_text())["inputs_sha256"]
    source_checked, source_absent = [], []
    for name, expected in provenance.items():
        if (ROOT/name).exists():
            assert digest(ROOT/name) == expected, "Producer input hash mismatch: " + name
            source_checked.append(name)
        else:
            source_absent.append(name)
    checks = []
    with tempfile.TemporaryDirectory(prefix="tacticmap-clean-") as temp:
        clean = Path(temp)
        with zipfile.ZipFile(archive) as z:
            assert all(not Path(name).is_absolute() and ".." not in Path(name).parts for name in z.namelist())
            z.extractall(clean)
        venv.EnvBuilder(with_pip=False, system_site_packages=False).create(clean/"env")
        python = clean/"env"/("Scripts/python.exe" if os.name == "nt" else "bin/python")
        env = os.environ.copy()
        env.pop("PYTHONPATH", None)
        env["PYTHONNOUSERSITE"] = "1"

        def run(args, code=0):
            result = subprocess.run([str(python), "-I", "-S", str(clean/"tacticmap.py"), *args], cwd=clean,
                                    env=env, capture_output=True, text=True, encoding="utf-8", timeout=20)
            assert result.returncode == code, (args, result.stdout, result.stderr)
            assert "Traceback" not in result.stderr
            display_args = [str(a).replace(str(clean), "<isolated-release>") for a in args]
            checks.append({"arguments": display_args, "exit_code": result.returncode})
            return result

        verified = json.loads(run(["verify"]).stdout)
        assert verified["profiles"] == 156
        listed = json.loads(run(["profile", "--list", "--json"]).stdout)
        assert len(listed) == 156
        p = json.loads(run(["profile", "--provider", "wyscout", "--team", "Manchester City", "--season", "2017/2018",
                           "--population", "club_season", "--json"]).stdout)
        assert p["matches"] == 38 and len(p["measurements"]) == 16
        assert next(r["value"] for r in p["measurements"] if r["feature"] == "passes_per_possession") == 6.353272532188841
        run(["profile", "--team", "Ancelotti", "--json"], 2)
        run(["profile", "--provider", "wyscout", "--team", "Liverpool", "--population", "club_season",
             "--representation", "possession_adjusted_15"], 2)
        run(["structure", "--provider", "wyscout", "--unit", "team_match"], 2)
        run(["structure", "--provider", "wyscout", "--season", "England_2023/2024"], 2)
        run(["explore", "--no-open", "--output", str(clean/"rebuilt.html")])
        assert digest(clean/"rebuilt.html") == digest(clean/"software/tacticmap-explorer.html")
        files = [p.relative_to(clean).as_posix() for p in clean.rglob("*") if p.is_file() and "env" not in p.parts]
        assert not any("data/raw" in p or p.endswith((".parquet", ".joblib", ".pkl")) for p in files)
    protected = json.loads((ROOT/"reports/revision_v2/revision_lock.json").read_text())["protected_v1_sha256"]
    checked, absent = [], []
    for name, expected in protected.items():
        if (ROOT/name).exists():
            assert digest(ROOT/name) == expected, name
            checked.append(name)
        else:
            absent.append(name)
    receipt = {"software_version": "0.2.0", "archive_sha256": release["archive_sha256"], "profiles": 156,
        "isolated_environment": "Fresh venv with no pip/site packages; Python -I -S; release ZIP only, no research inputs",
        "commands": checks, "generated_html_matches_distribution": True, "raw_data_or_pickle_in_package": False,
        "protected_v1_files_unchanged": len(checked), "protected_local_inputs_absent": absent, "network_required": False,
        "producer_inputs_verified": len(source_checked), "producer_local_inputs_absent": source_absent,
        "scope": "Release/CLI verification; browser behavior and screenshots are recorded separately."}
    (OUT/"clean_environment.json").write_text(json.dumps(receipt, indent=2)+"\n", encoding="utf-8", newline="\n")
    print(f"Verified portable release in a fresh dependency-free environment: {len(checks)} commands; HTML byte-identical.")


if __name__ == "__main__":
    main()

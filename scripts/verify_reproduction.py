"""Rebuild all numerical stages in an isolated clone and compare outputs."""
import json
from pathlib import Path
import subprocess
import sys
import time

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLONE = ROOT / "tmp/repro_clean"
PYTHON = ROOT / "artifacts/repro_env/Scripts/python.exe"


def main():
    started = time.time()
    subprocess.run([str(PYTHON), "-m", "pip", "install", "-e", str(CLONE), "--no-deps", "--no-build-isolation"], check=True)
    raw = CLONE / "data/raw"
    if not raw.exists():
        raw.parent.mkdir(exist_ok=True)
        subprocess.run(["powershell", "-NoProfile", "-Command", f"New-Item -ItemType Junction -Path '{raw}' -Target '{ROOT / 'data/raw'}'"], check=True)
    assert raw.resolve() == (ROOT / "data/raw").resolve()
    log = ROOT / "artifacts/reproduction.log"
    with log.open("w", encoding="utf-8") as output:
        for stage in ["build", "audit", "train", "evaluate", "analyze", "simulate"]:
            print("Reproducing", stage, flush=True)
            subprocess.run([str(PYTHON), "-m", "tacticmap.cli", stage], cwd=CLONE, stdout=output, stderr=subprocess.STDOUT, check=True)
    comparisons = []
    names = ["data_quality.csv", "historical_coverage.csv", "provider_parity.csv", "training_selection.csv", "profile_summary.csv", "holdout_metrics.csv", "axis_intervals.csv", "sensitivity.csv", "core_case_comparison.csv", "paired_model_comparisons.csv", "simulation_metrics.csv", "simulation_comparison.csv"]
    for name in names:
        a, b = [pd.read_csv(base / "reports" / name) for base in [ROOT, CLONE]]
        pd.testing.assert_frame_equal(a, b, check_exact=False, rtol=1e-9, atol=1e-10)
        comparisons.append({"file": "reports/" + name, "rows": len(a), "equal_within_rtol_1e_9_atol_1e_10": True})
    a, b = [pd.read_parquet(base / "data/processed/team_match_features.parquet") for base in [ROOT, CLONE]]
    pd.testing.assert_frame_equal(a, b, check_exact=False, rtol=1e-9, atol=1e-10)
    model_same = (ROOT / "artifacts/model/models.json").read_bytes() == (CLONE / "artifacts/model/models.json").read_bytes()
    assert model_same
    result = {"status": "passed", "source_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=CLONE, text=True).strip(), "environment": "Independent Python venv without system site packages", "inputs": "Same checksum-pinned raw inputs accessed via local directory junction; no intermediate caches copied", "feature_rows": len(a), "model_json_byte_identical": model_same, "comparisons": comparisons, "elapsed_seconds": time.time() - started}
    (ROOT / "reports/reproduction_check.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2), flush=True)


if __name__ == "__main__":
    main()

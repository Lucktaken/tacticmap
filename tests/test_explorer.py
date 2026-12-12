"""Behavioral checks for filtering, compatible comparisons and saved model units."""
import copy
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import pytest

from tacticmap.explorer import ExplorerError, compare_profiles, load_bundle, profile_view, select_profile, structure_view

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def bundle():
    return load_bundle()


def focal(bundle, cohort, period="full_descriptive"):
    return next(p for p in bundle["profiles"] if p["cohort_id"] == cohort and p["period_selection"] == period)


def test_coach_subsets_do_not_silently_include_unknown_identity(bundle):
    club = select_profile(bundle, provider="wyscout", team="Liverpool", season="2017/2018", population="club_season")
    coach = focal(bundle, "klopp_liverpool_2017")
    assert club["matches"] == 38 and coach["matches"] == 35
    assert club["values"]["possession_share"]["value"] != coach["values"]["possession_share"]["value"]
    with pytest.raises(ExplorerError, match="Ambiguous"):
        select_profile(bundle, provider="wyscout", team="Liverpool", season="2017/2018")
    with pytest.raises(ExplorerError, match="No supported profile"):
        select_profile(bundle, team="Arsenal", coach="Mikel Arteta")


def test_all_published_reference_values_match_approved_table(bundle):
    lookup = {(p["provider"], p["team"], p["period_selection"]): p for p in bundle["profiles"] if p["population_kind"] == "club_season"}
    rows = list(csv.DictReader((ROOT / "reports/revision_v2/software_profile_summaries.csv").open(encoding="utf-8")))
    assert len(rows) == 1920
    for r in rows:
        p = lookup[(r["provider"], r["team"], r["period_selection"])]
        assert p["values"][r["feature"]]["value"] == pytest.approx(float(r["value"]), abs=1e-10)
        assert p["matches"] == int(r["matches"])


def test_profile_counts_explain_ratios_and_missing_intervals(bundle):
    p = focal(bundle, "guardiola_city_2017")
    view = profile_view(bundle, p)
    assert len(view["measurements"]) == 16
    for r in view["measurements"]:
        assert r["low"] is None and r["high"] is None and r["uncertainty_scope"]
        if r["numerator"] is not None:
            multiplier = 100 if r["unit"] == "per_100_possessions" else 1
            assert r["value"] == pytest.approx(multiplier*r["numerator"]/r["denominator"])
    sparse = copy.deepcopy(p)
    sparse["values"]["transition_shot_share"].update(value=None, denominator=0, missing_reason="No observed shots")
    row = next(r for r in profile_view(bundle, sparse)["measurements"] if r["feature"] == "transition_shot_share")
    assert row["value"] is None and row["missing_reason"] == "No observed shots"


def test_conditional_profiles_require_matching_training_club_unit(bundle):
    p = select_profile(bundle, provider="wyscout", team="Liverpool", season="2017/2018", population="club_season", period="train")
    view = profile_view(bundle, p, "possession_adjusted_15")
    assert view["aggregation"] == "mean_match_features" and len(view["measurements"]) == 15
    assert "possession_share" not in [r["feature"] for r in view["measurements"]]
    expected = [r for r in bundle["cluster_profiles"] if r["provider"] == "wyscout" and r["team"] == "Liverpool" and
                r["representation"] == "possession_adjusted_15" and r["algorithm"] == "ward_euclidean"]
    assert {r["feature"]: r["value"] for r in view["measurements"]} == {r["feature"]: r["profile_mean"] for r in expected}
    for unsupported in [focal(bundle, "klopp_liverpool_2017", "train"), focal(bundle, "klopp_liverpool_2017")]:
        with pytest.raises(ExplorerError, match="require a reference club"):
            profile_view(bundle, unsupported, "possession_adjusted_15")


def test_screened_cross_provider_differences_and_reverse_intervals(bundle):
    a, b = focal(bundle, "guardiola_barcelona_2010"), focal(bundle, "guardiola_city_2017")
    result = compare_profiles(bundle, a, b)
    reverse = compare_profiles(bundle, b, a)
    assert len(result["measurements"]) == 5
    for row, rev in zip(result["measurements"], reverse["measurements"]):
        assert row["right_minus_left"] == pytest.approx(-rev["right_minus_left"])
        assert row["low"] == -rev["high"] and row["high"] == -rev["low"]
    wide = next(r for r in result["measurements"] if r["feature"] == "wide_pass_share")
    assert wide["right_minus_left"] == pytest.approx(.0493205, abs=1e-7)
    assert wide["low"] > 0 and "transportability" in result["scope"]
    with pytest.raises(ExplorerError, match="five parity-screened"):
        compare_profiles(bundle, a, b, features=["long_pass_share"])
    with pytest.raises(ExplorerError, match="composite tactical distance"):
        compare_profiles(bundle, a, b, metric="composite")
    with pytest.raises(ExplorerError, match="No supported cross-provider"):
        compare_profiles(bundle, a, focal(bundle, "klopp_liverpool_2017"))


def test_original_pair_uses_heldout_intervals_and_rejects_mixed_periods(bundle):
    a, b = focal(bundle, "wenger_arsenal_2003", "holdout"), focal(bundle, "wenger_arsenal_2015", "holdout")
    result = compare_profiles(bundle, a, b)
    row = next(r for r in result["measurements"] if r["feature"] == "passes_per_possession")
    assert a["matches"] == 11 and b["matches"] == 12
    assert row["right_minus_left"] == pytest.approx(.96485, abs=1e-5) and row["low"] > 0
    full = compare_profiles(bundle, focal(bundle, "wenger_arsenal_2003"), focal(bundle, "wenger_arsenal_2015"))
    assert all(r["low"] is None for r in full["measurements"])
    with pytest.raises(ExplorerError, match="matching periods"):
        compare_profiles(bundle, a, focal(bundle, "wenger_arsenal_2015"))


def test_saved_model_unit_provider_and_reference_guardrails(bundle):
    result = structure_view(bundle, "wyscout", "possession_adjusted_15")
    assert result["diagnostics"]["bootstrap_median_ari"] == pytest.approx(.19715334148782387)
    assert result["model"]["adjustment_unit"] == "club_profile"
    with pytest.raises(ExplorerError, match="Single-match"):
        structure_view(bundle, "wyscout", "raw_16", unit="team_match")
    with pytest.raises(ExplorerError, match="season mismatch"):
        structure_view(bundle, "wyscout", "raw_16", season="England_2023/2024")


def test_boundary_mass_kept_separate_from_four_quadrants(bundle):
    for r in bundle["axes"]:
        probabilities = [r["p_"+key] for key in ["transition_high", "transition_deep", "organized_high", "organized_deep"]]
        assert sum(probabilities)+r["p_boundary"] == pytest.approx(1)
    klopp = next(r for r in bundle["axes"] if r["population_id"] == "klopp_liverpool_2017" and r["representation"] == "possession_adjusted_axis")
    assert klopp["defense_low"] == pytest.approx(.0912752, abs=1e-7)


def test_corrupt_bundle_is_refused_before_loading(tmp_path):
    (tmp_path/"bundle.json").write_text('{"schema_version":"1.0.0"}')
    (tmp_path/"manifest.json").write_text(json.dumps({"schema_version":"1.0.0", "bundle_sha256":"bad"}))
    with pytest.raises(ExplorerError, match="checksum mismatch"):
        load_bundle(tmp_path)


def test_no_runtime_dependencies_needed_and_actionable_cli_error(tmp_path):
    result = subprocess.run([sys.executable, "-S", str(ROOT/"tacticmap.py"), "verify"], cwd=tmp_path, text=True, capture_output=True)
    assert result.returncode == 0 and json.loads(result.stdout)["profiles"] == 156
    invalid = subprocess.run([sys.executable, "-S", str(ROOT/"tacticmap.py"), "profile", "--team", "Unknown"], cwd=tmp_path, text=True, capture_output=True)
    assert invalid.returncode == 2 and "profile --list" in invalid.stderr and "Traceback" not in invalid.stderr

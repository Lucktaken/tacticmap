"""Dependency-free inspection of the approved aggregate research bundle."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import sys
import webbrowser

VERSION = "0.2.0"
DATA = Path(__file__).with_name("demo")
ASSETS = Path(__file__).with_name("explorer_assets")
REPRESENTATIONS = ["raw_pooled", "raw_16", "possession_adjusted_15", "context_adjusted_15"]


class ExplorerError(ValueError):
    """An actionable input, compatibility or integrity error."""


def load_bundle(directory=None):
    directory = Path(directory or DATA)
    try:
        raw = (directory / "bundle.json").read_bytes()
        manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ExplorerError("Bundle not readable. Restore bundle.json and manifest.json from the software package.") from exc
    if hashlib.sha256(raw).hexdigest() != manifest.get("bundle_sha256"):
        raise ExplorerError("Bundle checksum mismatch. Restore the verified bundle; do not mix software/data versions.")
    bundle = json.loads(raw)
    if bundle.get("schema_version") != "1.0.0" or manifest.get("schema_version") != "1.0.0":
        raise ExplorerError("Unsupported bundle schema; use the matching tacticmap release.")
    return bundle


def select_profile(bundle, *, profile_id=None, provider=None, team=None, season=None,
                   coach=None, population=None, period="full_descriptive"):
    matches = bundle["profiles"]
    filters = {"id": profile_id} if profile_id else {"provider": provider, "team": team,
        "competition_season": season, "coach_filter": coach, "population_kind": population,
        "period_selection": period}
    for key, value in filters.items():
        if value is not None:
            matches = [p for p in matches if str(p.get(key, "")).casefold() == str(value).casefold() or
                       (key == "competition_season" and str(p[key]).split("_")[-1].casefold() == str(value).casefold())]
    if not matches:
        raise ExplorerError("No supported profile matches these filters. Use 'profile --list' for available teams, seasons, coaches and periods.")
    if len(matches) > 1:
        options = "; ".join(p["id"] for p in matches[:6])
        raise ExplorerError("Ambiguous profile. Add --provider, --season and --population/--coach, or use --id. Candidates: " + options)
    return matches[0]


def profile_view(bundle, profile, representation="raw_pooled"):
    if representation not in REPRESENTATIONS:
        raise ExplorerError("Unknown representation: " + representation)
    result = {k: v for k, v in profile.items() if k not in ["values", "club_mean_representations"]}
    result["representation"] = representation
    result["reference_season"] = bundle["references"][profile["provider"]]
    definitions = {f["feature"]: f for f in bundle["features"]}
    if representation == "raw_pooled":
        values = profile["values"]
    else:
        available = profile.get("club_mean_representations", {})
        if representation not in available:
            raise ExplorerError("Club-mean representations require a reference club season in the training period. Select --population club_season --period train; coach subsets and later/full-period assignment are unvalidated.")
        result["aggregation"] = "mean_match_features"
        values = {feature: {"value": value, "numerator": None, "denominator": None, "low": None, "high": None,
                           "missing_reason": None if value is not None else "Unavailable fitted summary",
                           "uncertainty_scope": "Mean/residual profile; pooled opportunity counts and per-feature intervals do not apply."}
                  for feature, value in available[representation].items()}
    result["measurements"] = [{"feature": key, "unit": definitions[key]["unit"],
        "definition": definitions[key]["numerator_or_statistic"], "source_ids": definitions[key]["source_ids"], **value}
        for key, value in values.items()]
    result["interpretation"] = ("Pooled event observables; not coach decision-policy coefficients." if representation == "raw_pooled" else
        "Training club means. Adjusted values are linear residuals in the feature's original unit, not true coach style; possession can itself be tactical.")
    return result


def compare_profiles(bundle, left, right, *, representation="raw_pooled", features=None, metric="difference"):
    if metric != "difference":
        raise ExplorerError("A composite tactical distance is not validated. Compare individual observables in their own units.")
    a, b = profile_view(bundle, left, representation), profile_view(bundle, right, representation)
    if a["period_selection"] != b["period_selection"] or a["population_kind"] != b["population_kind"]:
        raise ExplorerError("Comparison requires matching periods and population kinds. Club seasons and verified-coach subsets are distinct research objects.")
    x, y = {r["feature"]: r for r in a["measurements"]}, {r["feature"]: r for r in b["measurements"]}
    selected = list(features or x)
    cross = a["provider"] != b["provider"]
    sign, saved = 1, None
    caveat = "Descriptive differences; context, roster and season remain confounded. No generic paired interval is estimated."
    if cross:
        if representation != "raw_pooled" or a["period_selection"] != "full_descriptive":
            raise ExplorerError("Cross-provider comparison supports only saved Guardiola full-season raw observables.")
        for barca, city, multiplier in [(a, b, 1), (b, a, -1)]:
            rows = [r for r in bundle["historical_guardiola"] if r["barcelona_profile"] == barca["cohort_id"] and r["city_profile"] == city["cohort_id"]]
            if rows:
                saved, sign = rows, multiplier
        if not saved:
            raise ExplorerError("No supported cross-provider comparison for these profiles. Only the screened Guardiola Barcelona-City cases are available.")
        allowed = {r["feature"] for r in saved}
        if features and set(selected)-allowed:
            raise ExplorerError("Cross-provider comparison is restricted to five parity-screened fields; incompatible features: " + ", ".join(sorted(set(selected)-allowed)))
        selected = [r["feature"] for r in saved] if not features else selected
        caveat = saved[0]["scope"]
    elif representation == "raw_pooled" and a["period_selection"] == "holdout":
        for first, second, multiplier in [(a, b, 1), (b, a, -1)]:
            rows = [r for r in bundle["historical_core"] if r["profile_a"] == first["cohort_id"] and r["profile_b"] == second["cohort_id"]]
            if rows:
                saved, sign = rows, multiplier
                caveat = rows[0]["scope"]
    saved_lookup = {r["feature"]: r for r in (saved or [])}
    rows = []
    for feature in selected:
        if feature not in x or feature not in y:
            raise ExplorerError("Feature is unavailable in this representation: " + feature)
        if x[feature]["unit"] != y[feature]["unit"]:
            raise ExplorerError("Feature units are incompatible: " + feature)
        av, bv = x[feature]["value"], y[feature]["value"]
        row = {"feature": feature, "unit": x[feature]["unit"], "left": av, "right": bv,
               "right_minus_left": bv-av if av is not None and bv is not None else None,
               "low": None, "high": None, "interval_scope": "Not estimated for this comparison"}
        if feature in saved_lookup:
            record = saved_lookup[feature]
            row.update(low=record["low"] if sign == 1 else -record["high"],
                       high=record["high"] if sign == 1 else -record["low"], interval_scope=caveat)
        rows.append(row)
    return {"left_id": a["id"], "right_id": b["id"], "representation": representation,
            "aggregation": a["aggregation"], "difference_direction": "right minus left", "measurements": rows, "scope": caveat}


def structure_view(bundle, provider, representation, algorithm="ward_euclidean", unit="club_profile", season=None):
    if unit != "club_profile":
        raise ExplorerError("This model describes training club means. Single-match assignment is unsupported.")
    if provider not in bundle["references"]:
        raise ExplorerError("Unknown provider; choose wyscout or statsbomb.")
    if season and season != bundle["references"][provider]:
        raise ExplorerError("Model/reference season mismatch. New-season support has not been calibrated.")
    key = representation + "__" + algorithm
    if key not in bundle["cluster_models"][provider]:
        raise ExplorerError("No fitted club model for this representation/algorithm.")
    diagnostic = next(r for r in bundle["cluster_diagnostics"] if r["provider"] == provider and
                      r["representation"] == representation and r["algorithm"] == algorithm)
    return {"provider": provider, "reference_season": bundle["references"][provider], "unit": unit,
            "model_version": bundle["research_version"], "diagnostics": diagnostic,
            "model": bundle["cluster_models"][provider][key],
            "scope": "Reference-only exploratory groups. Group IDs are local to provider/model; no school labels or new-season support threshold."}


def render_html(bundle, template=None):
    template = template or (ASSETS / "explorer.html").read_text(encoding="utf-8")
    encoded = json.dumps(bundle, separators=(",", ":"), allow_nan=False).replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    if template.count("__TACTICMAP_BUNDLE__") != 1:
        raise ExplorerError("Explorer template is missing its unique bundle marker.")
    return template.replace("__TACTICMAP_BUNDLE__", encoded)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Offline football tactical profile explorer")
    parser.add_argument("command", choices=["profile", "compare", "structure", "explore", "verify"])
    parser.add_argument("--bundle", type=Path, help="Directory with verified bundle.json and manifest.json")
    parser.add_argument("--id")
    parser.add_argument("--team")
    parser.add_argument("--provider", choices=["wyscout", "statsbomb"])
    parser.add_argument("--season")
    parser.add_argument("--coach")
    parser.add_argument("--population", choices=["club_season", "verified_coach_spell"])
    parser.add_argument("--period", choices=["train", "holdout", "full_descriptive"], default="full_descriptive")
    parser.add_argument("--representation", choices=REPRESENTATIONS, default="raw_pooled")
    parser.add_argument("--list", action="store_true", help="List available profile IDs")
    parser.add_argument("--left", help="Left profile ID")
    parser.add_argument("--right", help="Right profile ID")
    parser.add_argument("--features", nargs="+")
    parser.add_argument("--metric", choices=["difference", "composite"], default="difference")
    parser.add_argument("--algorithm", choices=["ward_euclidean", "kmeans"], default="ward_euclidean")
    parser.add_argument("--unit", default="club_profile")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--no-open", action="store_true")
    args = parser.parse_args(argv)
    try:
        bundle = load_bundle(args.bundle)
        if args.command == "verify":
            result = {"status": "verified", "schema_version": bundle["schema_version"],
                      "software_version": VERSION, "profiles": len(bundle["profiles"]), "raw_data_required": False}
        elif args.command == "profile":
            if args.list:
                result = [{k: p[k] for k in ["id", "team", "competition_season", "coach_filter", "population_kind", "period_selection"]}
                          for p in bundle["profiles"] if (not args.provider or p["provider"] == args.provider)]
            else:
                p = select_profile(bundle, profile_id=args.id, provider=args.provider, team=args.team,
                                   season=args.season, coach=args.coach, population=args.population, period=args.period)
                result = profile_view(bundle, p, args.representation)
        elif args.command == "compare":
            if not args.left or not args.right:
                raise ExplorerError("compare requires --left and --right profile IDs; use profile --list.")
            result = compare_profiles(bundle, select_profile(bundle, profile_id=args.left), select_profile(bundle, profile_id=args.right),
                                      representation=args.representation, features=args.features, metric=args.metric)
        elif args.command == "structure":
            if not args.provider:
                raise ExplorerError("structure requires --provider.")
            result = structure_view(bundle, args.provider, "raw_16" if args.representation == "raw_pooled" else args.representation,
                                    args.algorithm, args.unit, args.season)
        else:
            path = (args.output or Path("tacticmap-explorer.html")).resolve()
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(render_html(bundle), encoding="utf-8", newline="\n")
            if not args.no_open:
                webbrowser.open(path.as_uri())
            print(f"Saved offline explorer to {path}")
            return 0
        if args.json or args.output or args.command != "profile" or args.list:
            rendered = json.dumps(result, indent=2, allow_nan=False)+"\n"
        else:
            rendered = (f"{result['team']} | {result['competition_season']} | {result['population_kind']}\n"
                        f"Coach: {result['coach_filter'] or 'not filtered'} | {result['period_selection']} | {result['matches']} matches\n"
                        f"{result['representation']} / {result['aggregation']}\n"+"\n".join(
                            f"{r['feature']:<32} {r['value'] if r['value'] is not None else 'Unavailable'}  {r['unit']}"
                            for r in result["measurements"])+"\n"+result["interpretation"]+"\n")
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(rendered, encoding="utf-8", newline="\n")
            print(f"Saved {args.output}")
        else:
            print(rendered, end="")
        return 0
    except (ExplorerError, OSError, ValueError) as exc:
        print("tacticmap: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

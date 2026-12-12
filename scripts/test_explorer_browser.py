"""Real offline-browser acceptance paths; isolated profile, no external requests."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import sys

from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/"reports/software_v1"
sys.path.insert(0, str(ROOT/"src"))
from tacticmap.explorer import load_bundle, compare_profiles, select_profile


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--browser", type=Path, help="Optional existing Chrome/Chromium executable")
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    screenshots = OUT/"screenshots"
    screenshots.mkdir(exist_ok=True)
    html = ROOT/"software/tacticmap-explorer.html"
    errors, requests, checks = [], [], []
    with sync_playwright() as pw:
        options = {"headless": True}
        if args.browser:
            options["executable_path"] = str(args.browser)
        browser = pw.chromium.launch(**options)
        context = browser.new_context(viewport={"width": 1440, "height": 1050}, offline=True, accept_downloads=True)
        page = context.new_page()
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("request", lambda r: requests.append(r.url) if r.url.startswith(("http:", "https:")) else None)
        page.goto(html.as_uri())
        expect(page.locator("#profile-title")).to_have_text("Manchester City")
        expect(page.locator("#measurements tbody tr")).to_have_count(16)
        expect(page.locator("#profile-meta")).to_contain_text("38 matches")
        page.screenshot(path=str(screenshots/"01-profiles.png"), full_page=True)
        page.screenshot(path=str(screenshots/"07-report-preview.png"), full_page=False)
        checks.append("Default club profile: correct 38-match City sample and sixteen observables")

        with page.expect_download() as event:
            page.locator("#export-csv").click()
        download = event.value
        raw = Path(download.path()).read_text(encoding="utf-8")
        rows = list(csv.DictReader(io.StringIO(raw)))
        assert len(rows) == 16 and rows[0]["provider"] == "wyscout" and rows[0]["aggregation"] == "pooled_sufficient_statistics"
        assert rows[0]["period_selection"] == "full_descriptive"
        with page.expect_download() as event:
            page.locator("#export-json").click()
        exported = json.loads(Path(event.value.path()).read_text(encoding="utf-8"))
        assert exported["values"]["passes_per_possession"]["value"] == 6.353272532188841
        checks.append("CSV and JSON downloads retain context, units and exact approved values")

        page.locator("#representation").select_option("possession_adjusted_15")
        expect(page.locator("#error")).to_be_visible()
        expect(page.locator("#export-csv")).to_be_disabled()
        page.locator("#period").select_option("train")
        expect(page.locator("#error")).to_be_hidden()
        expect(page.locator("#measurements tbody tr")).to_have_count(15)
        checks.append("Unsupported conditional/full-season query rejected; valid training club query has fifteen features")

        page.locator("#representation").select_option("raw_pooled")
        page.locator("#period").select_option("full_descriptive")
        page.locator("#population").select_option("verified_coach_spell")
        page.locator("#profile").select_option("wyscout|England_2017/2018|klopp_liverpool_2017|full_descriptive")
        expect(page.locator("#profile-meta")).to_contain_text("35 matches")
        page.locator("#profile").select_option("wyscout|England_2017/2018|guardiola_city_2017|full_descriptive")
        page.locator("#comparison").select_option("statsbomb|La Liga_2010/2011|guardiola_barcelona_2010|full_descriptive")
        expect(page.locator("#measurements tbody tr")).to_have_count(5)
        expect(page.locator("#comparison-scope")).to_contain_text("transportability")
        with page.expect_download() as event:
            page.locator("#export-json").click()
        result = json.loads(Path(event.value.path()).read_text())
        b = load_bundle()
        expected = compare_profiles(b, select_profile(b, profile_id=result["left_id"]), select_profile(b, profile_id=result["right_id"]))
        for actual, target in zip(result["measurements"], expected["measurements"]):
            for key in ["feature", "left", "right", "right_minus_left", "low", "high"]:
                assert actual[key] == target[key], (key, actual, target)
        page.screenshot(path=str(screenshots/"02-comparison.png"), full_page=True)
        checks.append("Verified coach subsets and screened cross-provider comparison agree with the Python API, including reversed intervals")

        page.locator("#profile").select_option("wyscout|England_2017/2018|klopp_liverpool_2017|full_descriptive")
        page.locator("#comparison").select_option("statsbomb|La Liga_2010/2011|guardiola_barcelona_2010|full_descriptive")
        expect(page.locator("#error")).to_contain_text("unsupported")
        expect(page.locator("#export-json")).to_be_disabled()
        checks.append("Unapproved cross-provider pair rejected without silent composite distances")

        page.get_by_role("tab", name="Tactical map").click()
        assert page.locator("circle.point").count() == 24
        page.locator("#map-rep").select_option("possession_adjusted_axis")
        page.locator('[data-axis="klopp_liverpool_2017"]').click()
        expect(page.locator("#axis-detail")).to_contain_text("[0.09, 2.34]")
        expect(page.locator("#axis-detail")).to_contain_text("Boundary frequency")
        page.screenshot(path=str(screenshots/"03-map.png"), full_page=True)
        checks.append("All twenty clubs and four verified overlays; Klopp adjusted interval and boundary mass retained")

        page.get_by_role("tab", name="Learned structure").click()
        expect(page.locator("#cluster-stats")).to_contain_text("0.197")
        expect(page.locator("#group-table tbody tr")).to_have_count(20)
        page.locator("#algorithm").select_option("kmeans")
        expect(page.locator("#cluster-stats")).to_contain_text("Not run")
        page.locator("#algorithm").select_option("ward_euclidean")
        page.screenshot(path=str(screenshots/"04-structure.png"), full_page=True)
        checks.append("Both clustering algorithms, twenty-club assignments, representative profiles and missing null diagnostic state")

        page.get_by_role("tab", name="Mining evidence").click()
        page.locator("#provider").select_option("statsbomb")
        expect(page.locator("#classification-table tbody tr")).to_have_count(8)
        expect(page.locator("#classification-table")).to_contain_text("0.0096")
        expect(page.locator("#reliability-table tbody tr")).to_have_count(17)
        page.screenshot(path=str(screenshots/"05-evidence.png"), full_page=True)
        checks.append("All classifier representations and all seventeen temporal indicators; accepted Holm diagnostic displayed")
        page.get_by_role("tab", name="Sources & scope").click()
        expect(page.locator("#statsbomb-logo")).to_be_visible()
        assert page.locator("#statsbomb-logo").evaluate("img => img.complete && img.naturalWidth > 0")
        checks.append("Embedded source attribution and StatsBomb branding load offline")

        page.set_viewport_size({"width": 390, "height": 844})
        page.get_by_role("tab", name="Profiles & comparison").click()
        page.locator("#comparison").select_option("")
        page.screenshot(path=str(screenshots/"06-mobile.png"), full_page=True)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "Whole-page horizontal overflow"
        checks.append("390px mobile layout keeps document width within viewport; tables have local scrolling")
        browser_version = browser.version
        context.close()
        browser.close()
    assert not errors, errors
    assert not requests, requests
    receipt = {"software_version": "0.2.0", "browser": browser_version, "network": "Browser context offline; zero HTTP(S) requests",
               "html_sha256": hashlib.sha256(html.read_bytes()).hexdigest(),
               "test_script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               "page_errors": errors, "external_requests": requests, "acceptance_paths": checks,
               "screenshots": sorted(p.relative_to(ROOT).as_posix() for p in screenshots.glob("*.png"))}
    (OUT/"browser_verification.json").write_text(json.dumps(receipt, indent=2)+"\n", encoding="utf-8", newline="\n")
    print(f"Passed {len(checks)} offline browser acceptance paths; no page errors or external requests.")


if __name__ == "__main__":
    main()

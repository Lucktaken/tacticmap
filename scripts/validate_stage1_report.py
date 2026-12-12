"""Audit the rendered stage-one artifact against accepted numerical inputs."""
import csv
import hashlib
import json
from pathlib import Path
import re

import pandas as pd
from pypdf import PdfReader

import build_stage1_report as build

ROOT = build.ROOT
OUT = build.OUT


def main():
    manifest = json.loads((OUT / "evidence_manifest.json").read_text())
    for kind in ["inputs_sha256", "outputs_sha256"]:
        for path, expected in manifest[kind].items():
            assert build.sha(ROOT / path) == expected, path
    assert build.sha(ROOT / "scripts/build_stage1_report.py") == manifest["builder_sha256"]
    lock = json.loads((ROOT / "reports/revision_v2/revision_lock.json").read_text())
    for path, expected in lock["protected_v1_sha256"].items():
        assert build.sha(ROOT / path) == expected, path

    pdf = PdfReader(OUT / "tacticmap_report.pdf")
    assert (OUT / "tacticmap_report_editorial.pdf").read_bytes() == (OUT / "tacticmap_report.pdf").read_bytes()
    assert len(pdf.pages) == 15, "Manual page plan changed; review cross-references and layout."
    assert 10 <= len(pdf.pages) <= 15
    text = "\n".join(p.extract_text() for p in pdf.pages)
    markdown = (OUT / "report.md").read_text(encoding="utf-8")
    assert not re.search(r"[\u3400-\u9fff\ufffd\u25a0]", text)
    assert ":::" not in text and ":::" not in markdown
    normalized_text = re.sub(r"\s+", " ", text).lower()
    process_patterns = [r"\bproject owner\b", r"\bmust\b", r"\bpending\b", r"\bawaits?\b",
                        r"\bplease\b", r"\bdraft\b", r"\bstage [123]\b", r"\bhandoff\b",
                        r"author.review", r"before submission", r"teaching.team", r"submitted to canvas",
                        r"this version", r"no unassisted authorship", r"inspect this report"]
    for pattern in process_patterns:
        assert not re.search(pattern, normalized_text), "Process language in report: " + pattern
    assert "yifei xu developed the project idea, research objectives and overall study design" in normalized_text
    assert "openai codex [ai01] assisted with developing these ideas in greater detail" in normalized_text
    assert pdf.metadata.author == "Yifei Xu"
    assert "Modeling Football Tactical Style" in pdf.metadata.title
    assert all(len(p.extract_text()) > (800 if i == 12 else 1500) for i,p in enumerate(pdf.pages)), "Sparse overflow page."
    headings = ["ABSTRACT", "2. Sources", "3. Data", "4. Representation", "5. Data-mining",
                "6. Results", "7. Results", "8. Robustness", "9. Across", "10. Conclusions",
                "Appendix A.", "Appendix B.", "Appendix D.", "References (1", "References (2"]
    for p, h in zip(pdf.pages, headings):
        assert h in p.extract_text(), h
    links = [str(a.get_object().get("/A", {}).get("/URI", "")) for p in pdf.pages for a in p.get("/Annots", [])]
    assert "https://github.com/Lucktaken/tacticmap." not in links
    assert "https://github.com/Lucktaken/tacticmap" in links
    assert len(links) >= 23
    embedded = set()
    for p in pdf.pages:
        for font in p["/Resources"]["/Font"].get_object().values():
            font = font.get_object()
            desc = font.get("/FontDescriptor")
            if desc and "/FontFile2" in desc.get_object():
                embedded.add(str(font["/BaseFont"]))
    assert len(embedded) >= 4

    build.table_data()
    row_count = 0
    for key, (_, rows, _) in build.TABLES.items():
        assert rows, key
        for row in rows:
            expected = "| " + " | ".join(map(str, row)) + " |"
            assert expected in markdown, (key, expected)
            for cell in row:
                for number in re.findall(r"-?\d+\.\d{3,4}", str(cell)):
                    assert number in text, (key, number)
            row_count += 1

    audit = []
    def check(name, rel, filters, column, digits=3):
        frame = pd.read_csv(ROOT / rel)
        for k, v in filters.items():
            frame = frame[frame[k] == v]
        assert len(frame) == 1, (name, len(frame))
        value = float(frame.iloc[0][column])
        rendered = f"{value:.{digits}f}"
        assert rendered in text, (name, rendered)
        audit.append({"claim": name, "source": rel, "filter": json.dumps(filters, sort_keys=True),
                      "column": column, "source_value": value, "reported_rounding": rendered, "status": "matched"})

    for feature in ["defensive_activity_height", "original_attack_index"]:
        check("Wyscout dominance: " + feature, "reports/revision_v2/wyscout_dominance_audit.csv",
              {"unit": "pooled_training_club", "feature": feature}, "possession_pearson")
    for p in build.PROVIDERS:
        for column in ["silhouette", "bootstrap_median_ari", "gaussian_null_p"]:
            check(p + " adjusted Ward " + column, f"reports/revision_v2/{p}_clubunit_cluster_diagnostics.csv",
                  {"algorithm": "ward_euclidean", "representation": "possession_adjusted_15"}, column)
        for rep in ["two_feature_baseline", "raw_16"]:
            check(p + " forest accuracy " + rep, f"reports/revision_v2/{p}_classification.csv",
                  {"algorithm": "random_forest", "representation": rep}, "accuracy")
        for field in ["long_pass_share", "wide_pass_share", "family:passing"]:
            check(p + " forest permutation " + field, f"reports/revision_v2/{p}_permutation_importance.csv",
                  {"algorithm": "random_forest", "representation": "raw_16", "feature_or_family": field}, "accuracy_drop_mean")
    for column in ["accuracy_difference", "low", "high", "holm_p_across_12"]:
        check("StatsBomb raw forest paired " + column, "reports/revision_v2/paired_classification_with_holm.csv",
              {"provider": "statsbomb", "algorithm": "random_forest", "comparison": "raw_16_minus_two_feature_baseline"},
              column, 4 if column == "holm_p_across_12" else 3)
    for coach in ["Pep Guardiola", "Jurgen Klopp", "Jose Mourinho", "Arsene Wenger"]:
        for column in ["attack", "attack_low", "attack_high"]:
            check(coach + " full original " + column, "reports/revision_v2/wyscout_legacy_full_season_axes.csv",
                  {"coach": coach, "cutoffs": "original_v1_cutoffs"}, column)
    for coach in ["Pep Guardiola", "Jurgen Klopp"]:
        for column in ["defense", "defense_low", "defense_high"]:
            check(coach + " adjusted " + column, "reports/revision_v2/wyscout_full_season_axes.csv",
                  {"coach": coach, "representation": "possession_adjusted_axis"}, column, 2)
    for baseline in ["retreat_to_shape", "constant_velocity"]:
        for column in ["mean_calibrated_minus_baseline", "low", "high"]:
            check("Simulation paired ADE " + baseline + " " + column, "reports/simulation_comparison.csv",
                  {"metric": "ade_m", "baseline": baseline}, column)
    dq = pd.read_csv(ROOT / "reports/data_quality.csv")
    assert len(dq) == 1096 and dq.events.sum() == 3065879
    assert dq.duplicate_source_ids.sum() == 0 and dq.clock_monotonic.all() and dq.score_matches.all()
    assert "1,096" in text and "3,065,879" in text and "1,032" in text

    old = pd.read_csv(ROOT / "reports/revision_v2/original_holdout_point_patterns.csv")
    full = pd.read_csv(ROOT / "reports/revision_v2/wyscout_legacy_full_season_axes.csv")
    revised = pd.read_csv(ROOT / "reports/revision_v2/wyscout_full_season_axes.csv")
    def pattern(row, expected):
        return " / ".join("B" if row[k] == 0 else "A" if np.sign(row[k]) == s else "O"
                          for k, s in zip(["attack", "defense"], expected))
    import numpy as np
    for table_row, (coach, expected) in zip(build.TABLES["robustness"][1], [
        ("Pep Guardiola", (-1, 1)), ("Jurgen Klopp", (1, 1)),
        ("Jose Mourinho", (1, -1)), ("Arsene Wenger", (-1, -1)),
    ]):
        selected = [old[old.coach == coach].iloc[0],
                    full[(full.coach == coach) & (full.cutoffs == "original_v1_cutoffs")].iloc[0]]
        selected.extend(revised[(revised.coach == coach) & (revised.representation == rep)].iloc[0]
                        for rep in ["raw_recovery_axis", "possession_adjusted_axis"])
        assert [pattern(r, expected) for r in selected] == table_row[1:], coach

    # Every citation key resolves; ranges such as R08-R10 expand explicitly.
    cited = set()
    for group in re.findall(r"\[([A-Z][^\]\n]*)\]", markdown.split("## References")[0]):
        for token in group.split(","):
            token = token.strip()
            match = re.fullmatch(r"([A-Z]+)(\d+)-([A-Z]+)(\d+)", token)
            if match:
                a, lo, b, hi = match.groups()
                assert a == b
                cited.update(f"{a}{i:02d}" for i in range(int(lo), int(hi)+1))
            elif re.fullmatch(r"[A-Z]+\d+", token):
                cited.add(token)
    bibliography = set(re.findall(r"^\[([A-Z]+\d+)\]", markdown, re.M))
    assert cited == bibliography, (cited-bibliography, bibliography-cited)
    access = pd.read_csv(OUT / "reference_access.csv", keep_default_na=False)
    active = access[access.active_report.eq(True)]
    assert set(active.id) == bibliography and len(active) == 21
    assert all(url in links for url in active.selected_url), "Citation URL does not match the access-checked entry point."
    assert "AP01" not in bibliography and "https://tcbd8888.cn/tiyuzixun/9589.html" not in links
    assert all(active.verification_method.str.len() > 0) and all(active.access_scope.str.len() > 0)
    with (OUT / "numeric_audit.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(audit[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(audit)
    receipt = {"pages": len(pdf.pages), "permitted_pages": [10, 15], "generated_table_rows_checked": row_count,
               "independent_prose_value_checks": len(audit), "citations_resolved": len(cited),
               "clickable_links": len(links), "embedded_fonts": sorted(embedded),
               "active_reference_access_records": len(active), "retired_unavailable_reference": "AP01",
               "template": "editorial-1.0", "named_editorial_pdf_matches_canonical": True,
               "formal_report_tone_scan": "passed", "author_concept_and_ai_assistance_attribution": "passed",
               "frozen_v1_files_unchanged": len(lock["protected_v1_sha256"]),
               "pdf_sha256": build.sha(OUT / "tacticmap_report.pdf"),
               "scope": "Artifact, source and numerical checks; not expert validation, author approval or teaching-team access verification"}
    (OUT / "validation_receipt.json").write_text(json.dumps(receipt, indent=2)+"\n", encoding="utf-8", newline="\n")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()

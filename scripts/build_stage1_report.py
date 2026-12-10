"""Build the stage-one manuscript from accepted outputs, without fitting models.

The Markdown manuscript controls prose and page boundaries. Named includes below
read the accepted CSVs and produce both a self-contained Markdown and a PDF.
"""
from __future__ import annotations

import csv
import hashlib
import html
import json
from pathlib import Path
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from reportlab import rl_config
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports/stage1_report"
REV = ROOT / "reports/revision_v2"
WIDTH = 504
INPUTS: set[Path] = set()
rl_config.invariant = 1
TABLES: dict[str, tuple[list[str], list[list[str]], list[float] | None]] = {}
FIGURES: dict[str, Path] = {}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source(rel: str) -> Path:
    path = ROOT / rel
    INPUTS.add(path)
    return path


def read(rel: str) -> pd.DataFrame:
    return pd.read_csv(source(rel))


def rread(name: str) -> pd.DataFrame:
    return read("reports/revision_v2/" + name + ".csv")


def f(x, digits=3):
    return f"{float(x):.{digits}f}"


def interval(row, value="accuracy_difference", low="low", high="high"):
    return f"{f(row[value])} [{f(row[low])}, {f(row[high])}]"


NAMES = {
    "quick_progression_rate": "Quick progression",
    "transition_shot_share": "Transition-shot share",
    "defensive_activity_height": "Defensive activity height",
    "possession_share": "Possession share",
    "forward_pass_share": "Forward-pass share",
    "long_pass_share": "Long-pass share",
    "pass_completion_rate": "Pass completion",
    "passes_per_possession": "Passes per possession",
    "progression_speed": "Progression speed",
    "ball_use_width": "Ball-use width",
    "wide_pass_share": "Wide-pass share",
    "attacking_third_entry_rate": "Third entries / 100 possessions",
    "shots_per_100_possessions": "Shots / 100 possessions",
    "high_defensive_action_share": "High defensive-action share",
    "quick_recovery_rate": "Quick-regain rate",
    "recovery_to_shot_rate": "Recovery-to-shot rate",
    "original_attack_index": "Original attack index",
}
REPS = ["two_feature_baseline", "raw_16", "possession_adjusted_15", "context_adjusted_15"]
ALGOS = ["multinomial_logistic", "random_forest"]
PROVIDERS = ["wyscout", "statsbomb"]


def table_data():
    TABLES["questions"] = (["Question", "Empirical task"], [
        ["RQ1: Measurement", "Which observables repeat, and how strongly do they track dominance?"],
        ["RQ2: Discovery", "Does coherent discrete structure survive adjustment at the profile unit?"],
        ["RQ3: Comparison", "What persists or changes across available coaching spells?"],
        ["RQ4: Repeatability", "Do richer features add club-identification signal beyond a simple baseline?"],
        ["RQ5: Mechanism", "Can a supported control execute a short anonymous defensive transition?"],
    ], [110, 394])
    cov = read("reports/historical_coverage.csv")
    cov = cov[cov.eligible.eq(True)]
    TABLES["coverage"] = (["Coaching spell", "Provider", "Total", "Train / later"], [
        [f"{r.coach.split()[-1]} - {r.team}, {r.competition_season.split('_')[-1]}",
         "Wy" if r.provider == "wyscout" else "SB", str(r.matches),
         f"{r.training_matches} / {r.heldout_matches}"] for r in cov.itertuples()
    ], [320, 50, 45, 89])
    definitions = [
        ("Quick progression", "Fraction", "Recoveries starting outside the final third and reaching it within 10 s / eligible recoveries."),
        ("Transition-shot share", "Fraction", "Open-play shots within 10 s of a same-possession recovery / all open-play shots."),
        ("Defensive activity height", "x units", "Median recorded tackle/defensive-duel/interception x; at least five actions."),
        ("Possession share", "Fraction", "Estimated controlled open-play duration / duration for both teams."),
        ("Forward-pass share", "Fraction", "Passes with longitudinal displacement >1 / valid-endpoint passes."),
        ("Long-pass share", "Fraction", "Passes at least 30 m / valid-endpoint passes."),
        ("Pass completion", "Fraction", "Completed passes / passes with known outcomes."),
        ("Passes per possession", "Count", "Open-play pass attempts / eligible controlled open-play possessions."),
        ("Progression speed", "x units/s", "Median nonnegative net x change / positive observed possession span."),
        ("Ball-use width", "y units", "90th minus 10th percentile of pass/shot start y; at least five observations."),
        ("Wide-pass share", "Fraction", "Passes ending at y<=20 or y>=80 / valid-endpoint passes."),
        ("Third-entry rate", "Per 100", "At most one controlled final-third entry per possession / possessions, times 100."),
        ("Shot rate", "Per 100", "Open-play shot attempts / possessions, times 100."),
        ("High defensive-action share", "Fraction", "Defensive actions at x>=66.667 / eligible defensive actions; minimum five."),
        ("Quick-regain rate", "Fraction", "Regains within 10 s / observable live-ball losses."),
        ("Recovery-to-shot rate", "Fraction", "Recovery possessions yielding a shot within 10 s / recoveries."),
    ]
    source("data/feature_dictionary.csv")
    source("src/tacticmap/features.py")
    TABLES["features"] = (["Observable", "Unit", "Implemented summary (open play)"], definitions, [132, 57, 315])

    rel = {p: rread(p + "_feature_reliability") for p in PROVIDERS}
    relrows = []
    for feat in rel["wyscout"].feature.drop_duplicates():
        vals = []
        for p in PROVIDERS:
            for split in ["original_train_vs_holdout", "chronological_early_half_vs_late_half"]:
                vals.append(f(rel[p].loc[(rel[p].feature == feat) & (rel[p].split_comparison == split), "pearson"].iloc[0]))
        relrows.append([NAMES.get(feat, feat)] + vals)
    TABLES["reliability"] = (["Indicator", "Wy later", "Wy halves", "SB later", "SB halves"], relrows, [220, 71, 71, 71, 71])
    cluster = pd.concat([rread(p + "_clubunit_cluster_diagnostics") for p in PROVIDERS])
    rep_label = {"raw_16": "Raw", "possession_adjusted_15": "Possession", "context_adjusted_15": "Context"}
    ward = cluster[cluster.algorithm == "ward_euclidean"]
    TABLES["clusters"] = (["Provider", "Representation", "K", "Silhouette", "Median ARI", "Null diag."], [
        ["Wy" if r.provider == "wyscout" else "SB", rep_label[r.representation], str(r.selected_k),
         f(r.silhouette), f(r.bootstrap_median_ari), f(r.gaussian_null_p)] for r in ward.itertuples()
    ], [62, 115, 30, 95, 110, 92])
    TABLES["allclusters"] = (["Provider", "Rep.", "Algorithm", "K", "S", "ARI"], [
        ["Wy" if r.provider == "wyscout" else "SB", {"raw_16":"R", "possession_adjusted_15":"P", "context_adjusted_15":"C"}[r.representation],
         "Ward" if r.algorithm == "ward_euclidean" else "k-means", str(r.selected_k), f(r.silhouette), f(r.bootstrap_median_ari)]
        for r in cluster.itertuples()
    ], [75, 45, 120, 45, 110, 109])
    paired = rread("paired_classification_with_holm")
    paired = paired[~paired.comparison.str.startswith("context")]
    TABLES["paired"] = (["Provider", "Learner", "Representation", "Accuracy gain [95%]", "Holm p"], [
        ["Wy" if r.provider == "wyscout" else "SB", "LR" if r.algorithm == ALGOS[0] else "RF",
         "Raw" if r.comparison.startswith("raw") else "Possession", interval(r._asdict()), f(r.holm_p_across_12, 4)]
        for r in paired.itertuples()
    ], [55, 52, 100, 217, 80])
    metrics = pd.concat([rread(p + "_classification") for p in PROVIDERS])
    TABLES["fullmetrics"] = (["Provider", "Learner", "Rep.", "Acc", "BA", "F1", "LL"], [
        ["Wy" if r.provider == "wyscout" else "SB", "LR" if r.algorithm == ALGOS[0] else "RF",
         ["B", "R", "P", "C"][REPS.index(r.representation)], f(r.accuracy), f(r.balanced_accuracy), f(r.macro_f1), f(r.log_loss)]
        for r in metrics.itertuples()
    ], [70, 60, 50, 81, 81, 81, 81])
    TABLES["robustness"] = (["Coach: expected", "H", "F", "R", "P"], [
        ["Guardiola: organized / high", "A / A", "O / A", "O / A", "O / A"],
        ["Klopp: transition / high", "A / A", "A / A", "A / A", "O / A"],
        ["Mourinho: transition / deep", "O / B", "A / O", "A / O", "A / O"],
        ["Wenger: organized / deep", "A / O", "A / O", "O / O", "A / A"],
    ], [224, 70, 70, 70, 70])
    source("reports/revision_v2/research_findings.md")
    g = rread("guardiola_barcelona_city")
    g = g[g.barcelona_profile == "guardiola_barcelona_2010"]
    assert len(g) == 5
    TABLES["guardiola"] = (["Observable", "Barcelona", "City", "Difference [95%]"], [
        [NAMES[r.feature], f(r.barcelona_value), f(r.city_value), interval(r._asdict(), "city_minus_barcelona")]
        for r in g.itertuples()
    ], [165, 65, 65, 209])
    sim = read("reports/simulation_metrics.csv")
    test = sim[sim.split == "holdout"].pivot(index="method", columns="metric", values="mean")
    assert len(test) == 3
    TABLES["simulation"] = (["Controller", "ADE (m)", "FDE (m)", "Occupancy JS"], [
        [name.replace("_", " "), f(r.ade_m), f(r.fde_m), f(r.occupancy_js_distance)]
        for name, r in test.iterrows()
    ], [220, 90, 90, 104])
    return metrics


def figures(metrics):
    dest = OUT / "figures"
    dest.mkdir(exist_ok=True)
    plt.rcParams.update({"font.size": 9, "axes.titlesize": 10, "axes.spines.top": False,
                         "axes.spines.right": False, "savefig.dpi": 190})
    fig, axes = plt.subplots(1, 2, figsize=(7, 2.65), sharey=True)
    palette = ["#7f8b95", "#146b82", "#bb6c28", "#745c9e"]
    for ax, p in zip(axes, PROVIDERS):
        for i, algo in enumerate(ALGOS):
            for j, rep in enumerate(REPS):
                row = metrics[(metrics.provider == p) & (metrics.algorithm == algo) & (metrics.representation == rep)].iloc[0]
                x = i + (j-1.5)*.18
                ax.bar(x, row.accuracy, width=.17, color=palette[j], label=["Baseline", "Raw", "Possession", "Context"][j] if i == 0 else None)
                ax.errorbar(x, row.accuracy, yerr=[[row.accuracy-row.accuracy_low], [row.accuracy_high-row.accuracy]], fmt="none", color="#25313b", capsize=2, lw=.8)
        ax.set(title="Wyscout 2017/18" if p == "wyscout" else "StatsBomb 2015/16", xticks=[0, 1], xticklabels=["Logistic", "Forest"], ylim=(0, .32))
        ax.grid(axis="y", alpha=.18)
    axes[0].set_ylabel("Club-recognition accuracy")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", ncol=4, frameon=False, bbox_to_anchor=(.52, -.02))
    fig.tight_layout(rect=(0, .08, 1, 1))
    path = dest / "classification.png"
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    FIGURES["classification"] = path

    q = rread("wyscout_full_season_axes")
    fig, axes = plt.subplots(1, 2, figsize=(7, 2.65), sharey=True)
    for ax, rep, title in zip(axes, ["raw_recovery_axis", "possession_adjusted_axis"], ["Recovery-only, raw", "Possession-adjusted"]):
        subset = q[q.representation == rep]
        bg = subset[subset.kind == "club_season"]
        assert len(bg) == 20
        ax.scatter(bg.attack, bg.defense, color="#a7adb3", s=22, label="20 club seasons")
        focal = subset[subset.kind != "club_season"]
        assert len(focal) == 4
        for (_, r), color in zip(focal.iterrows(), ["#126c85", "#b05237", "#6751a0", "#52804d"]):
            ax.scatter(r.attack, r.defense, color=color, s=38, edgecolors="white", linewidths=.5)
            label = r.coach.split()[-1]
            offsets = {"Guardiola": (7, 5), "Klopp": (-5, 13), "Mourinho": (7, -10), "Wenger": (5, -12)}
            if rep == "raw_recovery_axis":
                offsets["Mourinho"] = (7, 8)
            ax.annotate(label, (r.attack, r.defense), xytext=offsets.get(label, (5, 5)),
                        ha="right" if label == "Klopp" else "left", textcoords="offset points", fontsize=8, color=color)
        ax.axhline(0, color="#626a70", lw=.7)
        ax.axvline(0, color="#626a70", lw=.7)
        ax.set(title=title, xlabel="Attack proxy (reference SD)")
        ax.margins(.28)
    axes[0].set_ylabel("Defensive activity (reference SD)")
    fig.tight_layout()
    path = dest / "quadrants.png"
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    FIGURES["quadrants"] = path

    h = read("reports/core_case_comparison.csv")
    fig, axes = plt.subplots(1, 2, figsize=(7, 3.1), sharey=True)
    groups = list(h.groupby(["profile_a", "profile_b"], sort=False))
    for ax, (_, group), title in zip(axes, groups, ["Wenger: 2015 minus 2003", "Alonso minus Guardiola"]):
        y = np.arange(len(group))
        delta = group.b_minus_a.to_numpy()
        dsd = group.difference_in_reference_sd.to_numpy()
        scale = np.divide(delta, dsd, out=np.ones_like(delta), where=np.abs(dsd)>1e-10)
        low = group.low.to_numpy()/scale
        high = group.high.to_numpy()/scale
        ax.errorbar(dsd, y, xerr=[dsd-low, high-dsd], fmt="o", color="#146b82", ms=3, lw=.8, capsize=1.5)
        ax.axvline(0, color="#7c8387", lw=.7)
        ax.set(title=title, xlabel="Difference (reference SD)", yticks=y,
               yticklabels=[NAMES[x] for x in group.feature])
        ax.grid(axis="x", alpha=.15)
    axes[0].invert_yaxis()
    fig.tight_layout(w_pad=1.3)
    path = dest / "historical.png"
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    FIGURES["historical"] = path


def setup_styles():
    font_dir = Path(matplotlib.get_data_path()) / "fonts/ttf"
    for name, filename in [("Body", "DejaVuSerif.ttf"), ("BodyBold", "DejaVuSerif-Bold.ttf"),
                           ("BodyItalic", "DejaVuSerif-Italic.ttf"), ("Sans", "DejaVuSans.ttf"),
                           ("SansBold", "DejaVuSans-Bold.ttf"), ("Mono", "DejaVuSansMono.ttf")]:
        pdfmetrics.registerFont(TTFont(name, str(font_dir / filename)))
    pdfmetrics.registerFontFamily("Body", normal="Body", bold="BodyBold", italic="BodyItalic", boldItalic="BodyBold")
    pdfmetrics.registerFontFamily("Sans", normal="Sans", bold="SansBold", italic="Sans", boldItalic="SansBold")
    return {
        "body": ParagraphStyle("body", fontName="Body", fontSize=9.5, leading=12.5, spaceAfter=6, textColor=colors.HexColor("#17232e")),
        "h1": ParagraphStyle("h1", fontName="SansBold", fontSize=20, leading=24, spaceAfter=11, textColor=colors.HexColor("#113a50")),
        "h2": ParagraphStyle("h2", fontName="SansBold", fontSize=13.3, leading=17, spaceBefore=5, spaceAfter=10, keepWithNext=True, textColor=colors.HexColor("#113a50")),
        "h3": ParagraphStyle("h3", fontName="SansBold", fontSize=10, leading=14, spaceBefore=5, spaceAfter=5, keepWithNext=True),
        "cell": ParagraphStyle("cell", fontName="Sans", fontSize=8.1, leading=10.1, spaceAfter=0),
        "cellhead": ParagraphStyle("cellhead", fontName="SansBold", fontSize=8.1, leading=10.1, textColor=colors.white),
        "caption": ParagraphStyle("caption", fontName="Sans", fontSize=8, leading=10.6, spaceAfter=8, textColor=colors.HexColor("#48535c")),
        "reference": ParagraphStyle("reference", fontName="Body", fontSize=9, leading=12.4, spaceAfter=12, wordWrap="LTR"),
    }


def inline(text):
    text = html.escape(text)
    text = re.sub(r"`([^`]+)`", lambda m: '<font name="Mono" size="8.1">'+m[1]+"</font>", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    def url_link(match):
        url = match[0].rstrip(".,;")
        return '<link href="'+url+'" color="#146b82">'+url+"</link>"+match[0][len(url):]
    text = re.sub(r"https?://[^\s<]+", url_link, text)
    return text


def render():
    styles = setup_styles()
    catalog = {r["id"]: r for r in csv.DictReader(source("data/reference_catalog.csv").open(encoding="utf-8"))}
    catalog["AI01"] = {"authors": "OpenAI", "year": "2026", "title": "Codex (AI-assisted research, code and writing)",
                       "venue": "Assistance disclosed in Section 10.4; human author responsible for final claims", "url": "https://openai.com/codex/"}
    access = {r["id"]: r for r in csv.DictReader(source("reports/stage1_report/reference_access.csv").open(encoding="utf-8"))}
    manuscript = source("reports/stage1_report/manuscript.md").read_text(encoding="utf-8")
    assert manuscript.count("<!-- pagebreak -->") == 13
    story, expanded, paragraph = [], [], []

    def flush():
        if paragraph:
            txt = " ".join(paragraph)
            kind = "caption" if re.match(r"(?:Figure |Table |StatsBomb open)", txt) else "body"
            story.append(Paragraph(inline(txt), styles[kind]))
            expanded.extend([txt, ""])
            paragraph.clear()

    for line in manuscript.splitlines():
        if not line.strip():
            flush()
        elif line.startswith("<!-- pagebreak"):
            flush()
            story.append(PageBreak())
            expanded.extend(["---", ""])
        elif line.startswith("#"):
            flush()
            n = len(line)-len(line.lstrip("#"))
            story.append(Paragraph(inline(line[n:].strip()), styles[f"h{n}"]))
            expanded.extend([line, ""])
        elif line.startswith("::: table "):
            flush()
            key = line.split()[-1]
            headers, rows, widths = TABLES[key]
            cells = [[Paragraph(inline(str(x)), styles["cellhead" if i == 0 else "cell"]) for x in row] for i, row in enumerate([headers]+list(rows))]
            tab = Table(cells, colWidths=widths, repeatRows=1, hAlign="LEFT")
            tab.setStyle(TableStyle([
                ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#153e52")),
                ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.HexColor("#f0f4f6"), colors.white]),
                ("VALIGN", (0,0), (-1,-1), "TOP"),
                ("LEFTPADDING", (0,0), (-1,-1), 5), ("RIGHTPADDING", (0,0), (-1,-1), 5),
                ("TOPPADDING", (0,0), (-1,-1), 2.6), ("BOTTOMPADDING", (0,0), (-1,-1), 2.6),
                ("LINEBELOW", (0,-1), (-1,-1), .4, colors.HexColor("#a7b5bd")),
            ]))
            story.extend([tab, Spacer(1, 8)])
            expanded.append("| " + " | ".join(headers) + " |")
            expanded.append("| " + " | ".join(["---"]*len(headers)) + " |")
            expanded.extend("| " + " | ".join(map(str, row)) + " |" for row in rows)
            expanded.append("")
        elif line.startswith("::: figure "):
            flush()
            path = FIGURES[line.split()[-1]]
            img = Image(str(path))
            img.drawHeight *= WIDTH/img.drawWidth
            img.drawWidth = WIDTH
            story.extend([img, Spacer(1, 5)])
            expanded.extend([f"![{path.stem}](figures/{path.name})", ""])
        elif line.startswith("::: references "):
            flush()
            for key in line.split()[2:]:
                r = catalog[key]
                assert access[key]["active_report"] == "true", "Unavailable reference cannot enter the active bibliography: " + key
                assert r["url"] == access[key]["selected_url"]
                ref = f"[{key}] {r['authors']} ({r['year']}). {r['title']}. {r['venue']}. {r['url']}"
                if key == "R07":
                    ref += " Public record; author implementation: " + access[key]["fallback_url"] + ". Old paper PDF unavailable."
                if key == "R11":
                    ref += " Author preprint (2023): " + access[key]["fallback_url"] + "."
                if key == "AI01":
                    ref += " This report was produced with assistance; no unassisted authorship is claimed."
                story.append(Paragraph(inline(ref), styles["reference"]))
                expanded.extend([ref, ""])
        elif line.startswith("::: logo "):
            flush()
            logo = source("assets/statsbomb-logo.png")
            img = Image(str(logo))
            img.drawHeight *= 115/img.drawWidth
            img.drawWidth = 115
            img.hAlign = "LEFT"
            story.extend([img, Spacer(1, 10)])
            expanded.extend(["![StatsBomb attribution](../../assets/statsbomb-logo.png)", ""])
        else:
            paragraph.append(line)
    flush()

    def footer(canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor("#d0d9df"))
        canvas.line(54, 39, 558, 39)
        canvas.setFont("Sans", 7.3)
        canvas.setFillColor(colors.HexColor("#58656f"))
        canvas.drawString(54, 27, "tacticmap | SI 671 | Stage 1 author-review draft")
        canvas.drawRightString(558, 27, str(doc.page))
        canvas.restoreState()

    pdf = OUT / "tacticmap_report.pdf"
    doc = SimpleDocTemplate(str(pdf), pagesize=letter, rightMargin=54, leftMargin=54,
                            topMargin=43, bottomMargin=52, title="tacticmap: Modeling Football Tactical Style from Event Data",
                            author="Yifei Xu", pageCompression=1)
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    (OUT / "report.md").write_text("\n".join(expanded), encoding="utf-8", newline="\n")


def main():
    OUT.mkdir(exist_ok=True)
    lock = json.loads(source("reports/revision_v2/revision_lock.json").read_text())
    for name, expected in lock["protected_v1_sha256"].items():
        assert sha(ROOT / name) == expected, "Frozen input changed: " + name
    for rel in ["configs/research_revision_v2.json", "configs/research_unit_sensitivity.json",
                "reports/revision_v2/rq_evidence.csv", "reports/data_quality.csv", "reports/coach_identity_exclusions.csv",
                "docs/source_provenance.md", "data/material_codes.csv",
                "reports/revision_v2/wyscout_dominance_audit.csv", "reports/revision_v2/wyscout_opportunity_counts.csv",
                "reports/revision_v2/original_holdout_point_patterns.csv", "reports/revision_v2/wyscout_legacy_full_season_axes.csv",
                "reports/revision_v2/axis_boundary_audit.csv", "reports/provider_parity.csv", "reports/simulation_comparison.csv",
                "reports/simulation_summary.json", "reports/simulation_training_grid.csv",
                "reports/revision_v2/wyscout_permutation_importance.csv", "reports/revision_v2/statsbomb_permutation_importance.csv"]:
        source(rel)
    metrics = table_data()
    figures(metrics)
    render()
    for name, expected in lock["protected_v1_sha256"].items():
        assert sha(ROOT / name) == expected, name
    manifest = {
        "stage": "Stage 1 report; author review pending; no software interface implementation",
        "research_base_commit": "5e7ab765ee5a201b50ecd4de970d8ed6eb071221",
        "submission_constraint": "10-15 pages inclusive, including references and appendices; latest author-supplied guide overrides earlier incomplete PDF",
        "inference_scope": lock["inference_scope"],
        "build_command": "python scripts/build_stage1_report.py",
        "inputs_sha256": {str(p.relative_to(ROOT)).replace('\\', '/'): sha(p) for p in sorted(INPUTS)},
        "builder_sha256": sha(Path(__file__)),
        "outputs_sha256": {str(p.relative_to(ROOT)).replace('\\', '/'): sha(p) for p in sorted([OUT / "tacticmap_report.pdf", OUT / "report.md"] + list(FIGURES.values()))},
        "frozen_v1_verified": len(lock["protected_v1_sha256"]),
        "include_sources": {
            "questions": "reports/revision_v2/rq_evidence.csv",
            "coverage": "reports/historical_coverage.csv",
            "features": "data/feature_dictionary.csv; src/tacticmap/features.py",
            "reliability": "reports/revision_v2/*_feature_reliability.csv",
            "clusters/allclusters": "reports/revision_v2/*_clubunit_cluster_diagnostics.csv",
            "paired": "reports/revision_v2/paired_classification_with_holm.csv",
            "fullmetrics/classification": "reports/revision_v2/*_classification.csv",
            "robustness": "reports/revision_v2/research_findings.md; original_holdout_point_patterns.csv; wyscout_legacy_full_season_axes.csv; wyscout_full_season_axes.csv",
            "quadrants": "reports/revision_v2/wyscout_full_season_axes.csv",
            "guardiola": "reports/revision_v2/guardiola_barcelona_city.csv",
            "historical": "reports/core_case_comparison.csv",
            "simulation": "reports/simulation_metrics.csv; reports/simulation_comparison.csv",
            "references": "data/reference_catalog.csv; AI disclosure",
        },
    }
    (OUT / "evidence_manifest.json").write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf-8", newline="\n")
    print("Built stage-one PDF, expanded Markdown, three figures and evidence manifest.")


if __name__ == "__main__":
    main()

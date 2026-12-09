"""Publication-style figures generated exclusively from saved results."""

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
import numpy as np
import pandas as pd

from .evaluate import axes
from .features import FEATURES, pool

LABELS = {"quick_progression_rate": "Quick progression", "transition_shot_share": "Transition shot share",
          "defensive_activity_height": "Defensive activity height", "possession_share": "Possession share",
          "forward_pass_share": "Forward pass share", "long_pass_share": "Long pass share",
          "pass_completion_rate": "Pass completion", "passes_per_possession": "Passes / possession",
          "progression_speed": "Net progression speed", "ball_use_width": "Ball-use width",
          "wide_pass_share": "Wide pass share", "attacking_third_entry_rate": "Third entries / 100 poss.",
          "shots_per_100_possessions": "Shots / 100 poss.", "high_defensive_action_share": "High defensive action share",
          "quick_recovery_rate": "Quick recovery success", "recovery_to_shot_rate": "Recovery-to-shot rate"}
COLORS = ["#146c94", "#db6b25", "#7754a3", "#43844d"]


def save(fig, root: Path, name: str):
    folder = root / "reports/figures"
    folder.mkdir(parents=True, exist_ok=True)
    if name not in ["quadrants", "simulation_fidelity"]:
        logo = root / "assets/statsbomb-logo.png"
        if logo.exists():
            brand = fig.add_axes([.88, -.04, .1, .055])
            brand.imshow(plt.imread(logo));brand.axis("off")
    fig.savefig(folder / (name + ".png"), dpi=180, bbox_inches="tight", facecolor="white")
    fig.savefig(folder / (name + ".pdf"), bbox_inches="tight", facecolor="white")
    plt.close(fig)


def render_figures(root: Path):
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.titleweight": "bold", "savefig.facecolor": "white"})
    reports = root / "reports"
    profiles = pd.read_csv(reports / "profile_summary.csv")
    intervals = pd.read_csv(reports / "axis_intervals.csv")
    held = profiles[profiles.split.eq("holdout")].merge(intervals, on="id", validate="one_to_one")
    models = json.loads((root / "artifacts/model/models.json").read_text(encoding="utf-8"))
    table = pd.read_parquet(root / "data/processed/team_match_features.parquet")
    # Main quadrant: training reference background and held-out named cases.
    fig, ax = plt.subplots(figsize=(8.8, 5.5))
    reference = models["wyscout"]["axis_reference"]
    background = table[(table.provider == "wyscout") & (table.competition_season == "England_2017/2018") & (table.context == "all") & (table.split == "train")]
    for _, rows in background.groupby(["team", "coach"]):
        if len(rows) >= 10:
            x, y = axes(pool(rows), reference)
            ax.scatter(x, y, c="#b9c2c9", s=20, alpha=.55, zorder=1)
    for color, (_, row) in zip(COLORS, held[held.role.eq("focal_quadrant")].iterrows()):
        ax.errorbar(row.transition_index, row.defensive_index,
                    xerr=[[row.transition_index - row.attack_low], [row.attack_high - row.transition_index]],
                    yerr=[[row.defensive_index - row.defense_low], [row.defense_high - row.defensive_index]],
                    fmt="o", color=color, capsize=3, markersize=7, linewidth=1.4,
                    label=f"{row.coach.split()[-1]}: {row.team} (n={row.matches})", zorder=3)
    ax.axvline(0, color="#56616b", lw=.8); ax.axhline(0, color="#56616b", lw=.8)
    ax.set(xlabel="Quick-transition index (centered training z composite)",
           ylabel="Defensive activity height minus training median\n(normalized pitch x units)",
           title="Four focal profiles: all uncertain under the predeclared interval rule")
    ax.legend(loc="upper left", fontsize=8, frameon=False)
    ax.text(.02, .02, "Organized / deeper", transform=ax.transAxes, color="#68747e")
    ax.text(.98, .02, "Transition / deeper", ha="right", transform=ax.transAxes, color="#68747e")
    fig.text(.12, -.01, "Bars: separate 95% whole-fixture bootstrap intervals; gray: eligible training profiles.\nSource: Wyscout research events. Activity locations do not identify the whole defensive line.", fontsize=8)
    fig.tight_layout(); save(fig, root, "quadrants")
    # Provider parity in the exact same matches.
    parity = pd.read_csv(reports / "provider_parity.csv")
    fig, axes_ = plt.subplots(1, 2, figsize=(10, 6.5), sharey=True)
    yy = np.arange(len(parity))
    colors = np.where(parity.screen_pass, "#43844d", "#b45d4f")
    axes_[0].barh(yy, parity.spearman, color=colors); axes_[0].axvline(.7, color="#333333", ls="--", lw=.8)
    axes_[1].barh(yy, parity.bias_in_reference_sd, color=colors)
    axes_[1].axvspan(-.25, .25, color="#43844d", alpha=.08)
    for value in [-.25, .25]: axes_[1].axvline(value, color="#333333", ls="--", lw=.8)
    axes_[0].set_yticks(yy, [LABELS[f] for f in parity.feature]); axes_[0].invert_yaxis()
    axes_[0].set(xlabel="Paired Spearman correlation", xlim=(0, 1.03))
    axes_[1].set(xlabel="Median StatsBomb - Wyscout\n(in England training standard deviations)")
    fig.suptitle("Same-match World Cup audit: 5 of 16 features pass the declared screen", fontweight="bold")
    fig.text(.14, .015, "128 paired team-match records (127 for transition shot share). Green passes both criteria.\nEngineering screens, not formal equivalence tests. Data: Wyscout and StatsBomb.", fontsize=8)
    fig.tight_layout(rect=(0, .06, 1, .94)); save(fig, root, "provider_parity")
    # Clustering diagnostics, within the full representation only.
    selected = pd.read_csv(reports / "training_selection.csv")
    fig, axes_ = plt.subplots(2, 2, figsize=(9, 6), sharex=True)
    for i, provider in enumerate(["wyscout", "statsbomb"]):
        for algorithm, color in [("hierarchical", COLORS[0]), ("kmeans", COLORS[1])]:
            r = selected[(selected.provider == provider) & (selected.variant == "full") & (selected.algorithm == algorithm)]
            axes_[i, 0].plot(r.groups, r.silhouette, "o-", color=color, label=algorithm)
            axes_[i, 1].plot(r.groups, r.stability_median_ari, "o-", color=color, label=algorithm)
        axes_[i, 0].set(ylabel=f"{provider.title()}\nTraining silhouette")
        axes_[i, 1].set(ylabel="Median discovery ARI", ylim=(0, 1))
        for ax in axes_[i]: ax.set_xticks([2, 3, 4, 5, 6]); ax.grid(alpha=.15)
    for ax in axes_[1]: ax.set_xlabel("Number of groups")
    axes_[0, 0].legend(frameon=False)
    fig.suptitle("Training-only structure selection and full-pipeline fixture resampling", fontweight="bold")
    fig.tight_layout(); save(fig, root, "cluster_selection")
    # Cluster profiles: separate reference standardizations.
    summary = pd.read_csv(reports / "cluster_summary.csv")
    fig, axes_ = plt.subplots(2, 1, figsize=(11, 4.8))
    for ax, provider in zip(axes_, ["wyscout", "statsbomb"]):
        r = summary[(summary.provider == provider) & (summary.variant == "full") & (summary.algorithm == "hierarchical")]
        matrix = r.pivot(index="group", columns="feature", values="mean").reindex(columns=FEATURES)
        t = models[provider]["variants"]["full_hierarchical"]["transform"]
        z = (matrix.to_numpy() - np.asarray(t["means"])) / np.asarray(t["scale"])
        image = ax.imshow(z, cmap="RdBu_r", vmin=-1.5, vmax=1.5, aspect="auto")
        ax.set_yticks(range(len(matrix)), [f"Group {int(g)}" for g in matrix.index])
        ax.set_xticks(range(len(FEATURES)), [LABELS[f] for f in FEATURES], rotation=42, ha="right", fontsize=7)
        ax.set_title(provider.title() + ": training group means in its own reference standardization", loc="left", fontsize=10)
    fig.subplots_adjust(hspace=1.1, right=.91, bottom=.23, top=.93)
    cax = fig.add_axes([.93, .3, .015, .5]);fig.colorbar(image, cax=cax, label="Reference z units")
    save(fig, root, "cluster_heatmap")
    # Primary held-out comparisons.
    metrics = pd.read_csv(reports / "holdout_metrics.csv")
    methods = ["full_feature_profile", "two_feature_baseline", "full_hierarchical", "full_kmeans"]
    titles = ["16-feature\nprofile", "2-feature\nbaseline", "Hierarchy\nstyle mixture", "k-means\nstyle mixture"]
    fig, axes_ = plt.subplots(1, 2, figsize=(9, 4.5), sharey=True)
    for ax, provider in zip(axes_, ["wyscout", "statsbomb"]):
        r = metrics[metrics.provider.eq(provider)].set_index("method").loc[methods]
        for i, (_, row) in enumerate(r.iterrows()):
            ax.bar(i, row.fractional_top1, width=.6, color=COLORS[i], alpha=.8)
            ax.vlines(i, row.top1_low, row.top1_high, color="#202830", linewidth=1.4)
            ax.scatter(i, row.fractional_top1, c="#202830", s=14)
        ax.set_xticks(range(4), titles, fontsize=8)
        ax.set(title=f"{provider.title()}: {int(r.profiles.iloc[0])} profiles", ylim=(0, 1.08))
        ax.grid(axis="y", alpha=.15)
    axes_[0].set_ylabel("Fractional top-1 self-profile identification")
    fig.suptitle("Held-out discrimination: a diagnostic, not independent coach accuracy", fontweight="bold", fontsize=11)
    fig.text(.1, .015, "Separate 95% conditional fixture-bootstrap intervals. Style mixtures include an unassigned bin.\nDifferent provider panels use separate fitted models. Paired difference intervals are reported separately.", fontsize=8)
    fig.tight_layout(rect=(0, .1, 1, .95));save(fig, root, "holdout_stability")
    # All 12 profiles as source-specific summaries.
    fig, axes_ = plt.subplots(1, 2, figsize=(10.5, 5.5))
    for ax, provider in zip(axes_, ["wyscout", "statsbomb"]):
        r = held[held.provider.eq(provider)]
        for i, (_, row) in enumerate(r.iterrows()):
            ax.scatter(row.transition_index, row.defensive_index, s=35, c=COLORS[i % 4])
            label = row.coach.split()[-1] + " " + row.id.rsplit("_", 1)[-1]
            offset = {"guardiola_barcelona_2009": (4, -16), "alonso_leverkusen_2023": (4, 10)}.get(row.id, (4, 4 + (i % 2) * 6))
            ax.annotate(label, (row.transition_index, row.defensive_index), xytext=offset, textcoords="offset points", fontsize=7)
        if provider == "statsbomb":
            pep = r[r.coach.eq("Pep Guardiola")].sort_values("id")
            ax.plot(pep.transition_index, pep.defensive_index, color=COLORS[0], alpha=.35, lw=1)
        ax.axhline(0, color="gray", lw=.7);ax.axvline(0, color="gray", lw=.7)
        ax.set(xlabel="Source-specific transition index", ylabel="Source-specific defensive activity index", title=provider.title())
    fig.suptitle("Covered coaching spells: source-specific coordinates", fontweight="bold")
    fig.text(.1, .01, "The panels have different reference populations; distances across panels are not comparable.\nLines join Barcelona periods descriptively and do not imply causal continuity.", fontsize=8)
    fig.tight_layout(rect=(0, .08, 1, .95));save(fig, root, "style_evolution")
    # Core paired case differences in a common within-provider scale.
    cases = pd.read_csv(reports / "core_case_comparison.csv")
    fig, axes_ = plt.subplots(1, 2, figsize=(11, 6), sharey=True)
    for ax, (_, r) in zip(axes_, cases.groupby(["profile_a", "profile_b"], sort=True)):
        r = r.set_index("feature").loc[FEATURES]
        scale = np.divide(r.b_minus_a, r.difference_in_reference_sd, out=np.full(len(r), np.nan), where=r.difference_in_reference_sd.to_numpy() != 0)
        lower, upper = r.low / scale, r.high / scale
        ax.hlines(range(len(r)), lower, upper, color=COLORS[0])
        ax.scatter(r.difference_in_reference_sd, range(len(r)), c=COLORS[0], s=22)
        ax.axvline(0, c="gray", lw=.8)
        ax.set(xlabel="B - A in StatsBomb reference SD", title=r.profile_a.iloc[0].replace("_", " ") + "\nvs " + r.profile_b.iloc[0].replace("_", " "))
    axes_[0].set_yticks(range(len(FEATURES)), [LABELS[f] for f in FEATURES]);axes_[0].invert_yaxis()
    fig.text(.12, .005, "Separate marginal 95% paired-fixture bootstrap intervals, not multiplicity-corrected simultaneous tests.\nSame-provider comparisons remain confounded by era, squad and competition; no causal inheritance claim.", fontsize=8)
    fig.tight_layout(rect=(0, .07, 1, 1));save(fig, root, "profile_comparison")
    # Simulation fidelity across the two prescribed baselines.
    sim = pd.read_csv(reports / "simulation_metrics.csv")
    sim = sim[sim.split.eq("holdout")]
    methods = ["calibrated_counterpress_retreat", "retreat_to_shape", "constant_velocity"]
    fig, axes_ = plt.subplots(2, 2, figsize=(9, 6))
    for ax, metric, title in zip(axes_.ravel(), ["ade_m", "fde_m", "direction_cosine", "occupancy_js_distance"],
                                 ["Average displacement error (m; lower)", "Final displacement error (m; lower)", "Movement direction cosine (higher)", "Occupancy JS distance (lower)"]):
        r = sim[sim.metric.eq(metric)].set_index("method").loc[methods]
        for i, (_, row) in enumerate(r.iterrows()):
            ax.bar(i, row["mean"], color=COLORS[i], width=.6)
            ax.vlines(i, row.low, row.high, color="#303030", lw=1.3)
        ax.set_xticks(range(3), ["Calibrated", "Retreat", "Constant v"], fontsize=8)
        ax.set_title(title, fontsize=10)
    fig.suptitle("Five-second movement fidelity: 71 segments from held-out game 2", fontweight="bold")
    fig.text(.1, .01, "Metrica Sports anonymous samples. Bars: means; intervals: conditional segment bootstrap in one match.\nParameters calibrated on 82 segments from game 1. Results do not identify any named coach's policy.", fontsize=8)
    fig.tight_layout(rect=(0, .08, 1, .95));save(fig, root, "simulation_fidelity")
    # First eligible held-out example, never selected for a flattering error.
    demo = np.load(root / "artifacts/simulation/representative.npz")
    observed, predicted, ball = demo["observed"], demo["predicted"], demo["ball_observed"]
    fig, ax = plt.subplots(figsize=(8, 5.3))
    ax.set(xlim=(0, 105), ylim=(0, 68), aspect="equal", xlabel="Pitch x (m)", ylabel="Pitch y (m)")
    ax.plot([0,105,105,0,0],[0,0,68,68,0],c="#889388",lw=1)
    real = ax.scatter([], [], c="#9099a0", s=45, label="Observed defenders")
    pred = ax.scatter([], [], facecolors="none", edgecolors=COLORS[0], s=80, linewidths=1.5, label="Model")
    b = ax.scatter([], [], c=COLORS[1], s=25, label="Observed ball (display only)")
    ax.legend(loc="upper center", bbox_to_anchor=(.5,1.16), ncol=3, fontsize=8)
    title = ax.set_title("")
    def update(i):
        real.set_offsets(observed[i]);pred.set_offsets(predicted[i]);b.set_offsets(ball[i:i+1])
        title.set_text(f"Anonymous held-out segment: t = {i * .2:.1f} s")
        return real,pred,b,title
    fig.text(.1,.01,"Metrica Sports sample data. Observed future ball is visualized, not supplied to the model.",fontsize=8)
    animation = FuncAnimation(fig,update,frames=len(observed),interval=200,blit=False)
    animation.save(root / "reports/figures/defensive_transition.gif",writer=PillowWriter(fps=5))
    plt.close(fig)

"""Generate the research report from frozen result tables and source records."""
from pathlib import Path
import json
from xml.sax.saxutils import escape

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak


def render_report(root: Path):
    output = root / "reports/final_report.pdf"
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="Body", fontName="Helvetica", fontSize=9.4, leading=13.2, spaceAfter=7))
    styles.add(ParagraphStyle(name="SmallBody", parent=styles["Body"], fontSize=7.8, leading=10.2, spaceAfter=5))
    styles.add(ParagraphStyle(name="ReportTitle", fontName="Helvetica-Bold", fontSize=24, leading=28, spaceAfter=15))
    styles["Heading1"].fontSize = 16
    styles["Heading1"].leading = 20
    styles["Heading1"].spaceAfter = 11
    styles["Heading2"].fontSize = 11
    styles["Heading2"].spaceBefore = 6
    styles["Heading2"].spaceAfter = 6
    story = []
    def p(text, small=False):
        story.append(Paragraph(text, styles["SmallBody" if small else "Body"]))
    def h(text):
        story.append(Paragraph(text, styles["Heading1"]))
    def sub(text):
        story.append(Paragraph(text, styles["Heading2"]))
    def page():
        story.append(PageBreak())
    def table(headers, rows, widths=None, size=7.5, padding=5):
        cellstyle = ParagraphStyle("cell", fontName="Helvetica", fontSize=size, leading=size+2.5)
        data = [[Paragraph(escape(str(x)), cellstyle) for x in row] for row in [headers] + rows]
        t = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
        t.setStyle(TableStyle([("BACKGROUND", (0,0),(-1,0),colors.HexColor("#e9eef5")), ("VALIGN",(0,0),(-1,-1),"TOP"), ("LINEBELOW",(0,0),(-1,0),.7,colors.HexColor("#56718c")), ("LINEBELOW",(0,1),(-1,-1),.3,colors.HexColor("#d9e0e8")), ("LEFTPADDING",(0,0),(-1,-1),5), ("RIGHTPADDING",(0,0),(-1,-1),5), ("TOPPADDING",(0,0),(-1,-1),padding), ("BOTTOMPADDING",(0,0),(-1,-1),padding)]))
        story.append(t)
        story.append(Spacer(1,9))
    def figure(name, width=500, caption=""):
        from PIL import Image as PILImage
        path = root / "reports/figures" / (name + ".png")
        with PILImage.open(path) as im:
            w, ht = im.size
        story.append(Image(str(path), width=width, height=width*ht/w, hAlign="CENTER"))
        if caption:
            p(caption, True)
    def load(name):
        return pd.read_csv(root / "reports" / (name + ".csv"))
    audit = json.loads((root / "reports/data_audit_summary.json").read_text())
    coverage = load("historical_coverage")
    metrics = load("holdout_metrics")
    selected = load("training_selection")
    selected = selected[selected.selected & selected.variant.eq("full")]
    profiles = load("profile_summary")
    intervals = load("axis_intervals")
    core = load("core_case_comparison")
    sim = load("simulation_metrics")
    refs = pd.read_csv(root / "data/reference_catalog.csv").fillna("")

    story.append(Paragraph("tacticmap", styles["ReportTitle"]))
    h("An evidence-grounded model of football tactical styles")
    p("Yifei Xu | SI 671 individual project | Research release: December 9, 2026")
    p("<b>Abstract.</b> Can match events support interpretable tactical profiles that also inform executable behavior? This project connects an attributed commentary framework to 16 observable indicators, fits Ward hierarchical clustering, and tests frozen profiles on later matches. The analysis contains 1,032 distinct fixtures, 12 eligible coaching-spell profiles, and two anonymous tracking games. A paired provider audit permits a common reference for only five indicators, so the main models retain separate provider references. Both full hierarchical models select two groups. All four named quadrant cases remain uncertain under the declared interval rule. Full-feature profile identification reaches 0.75 within each provider, but paired intervals do not establish improvement over the two-feature baseline. A two-control, five-second movement prototype improves average displacement error over fixed retreat on one held-out game; its advantage over constant velocity remains uncertain. The contribution is a reproducible measurement and modeling pipeline with explicit limits on tactical interpretation and policy identification.")
    sub("Research questions")
    table(["RQ", "Question and implemented layer"], [
        ["1", "Which source-grounded attacking and defensive tendencies can be measured? Observable representation and parameter specification."],
        ["2", "What structure does hierarchical clustering discover, and how does it relate to the attributed four-quadrant view?"],
        ["3", "Which tendencies persist or change across coaching spells and documented professional ties?"],
        ["4", "How stable and discriminative are frozen representations on unseen matches, relative to a simple baseline?"],
        ["5", "Can identifiable controls generate plausible short defensive-transition movement on held-out tracking segments?"]], [28,472])
    sub("Contribution and scope")
    p("The learned object is a descriptive match-style model: training transformations, hierarchical groups, representative match medoids, and an explicit assignment/support rule. Coaching spells are pooled observable profiles and distributions over these groups. A separate interface specifies possible behavioral controls. Event frequencies do not identify a coach's action-selection utility; the two calibrated movement controls belong to anonymous tracking examples. No learned transfer from a named-coach profile to an executable policy has been established.")
    p("The proposal remains frozen. Implementation decisions, coverage-based exclusions, the source-specific references, and the conditional simulation are recorded in TODO.md and docs/method_decisions.md. The repository preserves configuration, source manifests, fitted objects, numerical tables, figures, and tests.")

    page(); h("1. Materials and related work")
    sub("A provisional conceptual source, with an auditable boundary")
    p("The four-school framework attributed to the commentator Angry Paul separates attacking organization versus rapid transition from the defensive emphasis on forward recovery versus deeper recovery [AP01]. The indexed repost's introduction, definition passages, and conclusion were reviewed; seven claims have passage descriptors in data/material_codes.csv. The direct page was unavailable. Public recording metadata establish a third-party 780-second video [AP02], but no subtitles or accessible audio were obtained. AP03 is metadata only, and AP04 is a separately authored analogy article. Original authorship, exact original wording, video equivalence, and applicability to each 2017/18 spell remain unresolved. The framework supplies provisional hypotheses rather than labeled tactical ground truth.")
    sub("From playing styles to an observable representation")
    p("Fernandez-Navarro et al. [R02] report six factors and twelve style poles from 19 indicators in 97 matches. This supports a multidimensional treatment, although only abstract/indexed manuscript information was reviewed. Gollan et al. [R03] show why venue and opponent context matter. Passing-motif work [R04] and tactical-pattern discovery [R05] motivate behavior-based descriptions beyond possession totals; this implementation uses match summaries rather than claiming to reproduce either sequence method.")
    p("SoccerMix [R06, methods 2.1-2.4] models action types, locations, and directions with distributions and learned mixtures. In contrast, tacticmap fits Ward clustering on standardized team-match indicators and extends it through medoids. The closest same-data study [R09, sections 3-4 and Algorithm 2] extracts four-player movement chains from Wyscout, clusters 70 patterns with k-medoids, and learns six styles with LDA. Its sequence representation and stability analysis are distinct from this project's aggregate representation. This project contributes a source/measurement audit and coaching-spell application, not a new clustering algorithm or a reproduction of those studies.")
    sub("What counterpressing and simulation evidence can support")
    p("Bauer and Anzer [R08, sections 2.1.2, 2.3.2 and Appendix A] distinguish counterpressing attempts from regains and outcomes using tracking-informed expert labels. Their expert-selected windows do not validate this project's ten-second event proxy. FIFA definitions and coaching material [I01-I02] likewise describe collective behavior and cover, which sparse event locations cannot fully observe. Davis et al. [R10, sections 4.3.2 and 5.2-5.5] motivate checking indicator validity separately from predictive or statistical performance.")
    p("TacticAI [R11] concerns corner kicks, with expert evaluation; it is not evidence that a full tactical style or match engine has been validated. The TacSIm preprint [R13] is a benchmark lead for spatial/directional evaluation, not a reproduced result. Here, movement error, direction, and occupancy are measured on a deliberately limited defensive-transition scenario.")
    table(["Evidence layer", "Used for", "Still unresolved"], [
        ["Attributed commentary", "Provisional concepts and four named expectations", "Authenticated original and season-specific applicability"],
        ["Papers and institutional material", "Representation, context and validation principles", "Exact project thresholds remain engineering choices"],
        ["Event/tracking records", "Observed behavior and held-out comparisons", "Intent, causal coach effects and complete off-ball tactics"]], [105,185,210])

    page(); h("2. Data, coverage and reconstruction")
    p(f"Pinned public inputs contain {audit['provider_match_records']:,} provider-match records and {audit['normalized_events']:,} normalized provider events. The 64 World Cup 2018 fixtures appear in both providers, yielding {audit['distinct_fixtures']:,} distinct fixtures. These are provider records, not 3.07 million distinct physical actions. Wyscout England 2017/18 and StatsBomb Premier League 2015/16 supply full-league references; other covered seasons supply selected-team historical profiles [D01-D02].")
    table(["Coaching spell", "Provider", "All", "Train", "Hold"], [[r.coach+" / "+r.team+" / "+r.competition_season.split("_")[-1], "Wy" if r.provider=="wyscout" else "SB",r.matches,r.training_matches,r.heldout_matches] for r in coverage.itertuples()], [323,35,42,50,50], 7.1)
    p("Profiles require at least 15 total, 10 training and five held-out matches with recorded coach identity. Fourteen target-team appearances with unknown coach are excluded from named profiles and remain in the unsupervised league background; identity is not imputed. Guardiola's Bayern sample contains only two appearances; Mourinho's Chelsea spell cannot meet five later matches under the global split; no eligible Ancelotti spell was established; audited Arsenal seasons predate Arteta's tenure. Exclusions follow coverage rather than desired results.")
    sub("Normalization and possession boundaries")
    p("Both sources already orient coordinates in the acting team's attacking direction. Coordinates are rescaled to 0-100 without a halftime reflection. Period clocks preserve source order and do not bridge possessions across halves. Controlled passes, shots and carries establish possession; contested duels do not manufacture a turnover. Plain Wyscout touches do not prove control, and interception touches require follow-up control before a stoppage. Central post-goal/period kickoffs inferred from the event log are flagged. Corners, free kicks and penalties exclude the whole set-piece possession; throw-ins and goal kicks exclude the restart action only.")
    p("The score audit has zero final-score mismatches, duplicate source IDs or nonmonotonic normalized clocks. One Chelsea-Manchester City score is recovered from a keeper-only goal record and explicitly flagged; no shot is invented. Lineups/substitutions prevent a bench red card from reducing the on-field player count. Sixteen deliberately selected boundary sequences from eight early training fixtures informed rule fixes and regression checks. This AI-assisted event-log review is neither human expert video coding nor independent inter-rater validation.")
    p("Data versions and hashes are in the three download manifests. StatsBomb revision: 4b73468fc5b0f1950f9f66fada70ad3a4f9327cb. Metrica revision: e706dd506b360d69d9d123d5b8026e7294b13996. Figshare article versions are pinned separately. Raw files are not redistributed; provider terms and attribution are preserved.", True)

    page(); h("3. Representation and mining protocol")
    sub("Sixteen observable indicators")
    dictionary = pd.read_csv(root / "data/feature_dictionary.csv").fillna("")
    table(["Indicator", "Unit", "Statistic / denominator"], [[r.feature.replace("_"," "),r.unit,r.numerator_or_statistic+" / "+r.denominator_or_population] for r in dictionary.itertuples()], [135,65,300], 7, 3.5)
    p("Spell rates pool underlying counts; medians pool the underlying recorded locations, rather than averaging match medians. A missing denominator remains missing. Defensive activity height describes recorded defending actions, not the whole defensive line. Ball-use width describes observed ball-action locations. Quick regain is not the probability of attempting a counterpress. All exact thresholds and formulas are project operationalizations informed by the cited concepts.", True)
    sub("Training and inference")
    p("Within each provider/competition-season, fixtures are sorted chronologically and split 70/30, with both teams and both contexts kept together. Training-only median imputation and z scaling are fitted separately for each provider's complete reference league (532 team-match observations each). Ward/Euclidean clustering evaluates K=2-6 with minimum group size five. Selection maximizes training silhouette; solutions within 0.01 prefer higher median full-pipeline bootstrap ARI, then fewer groups. Thirty whole-fixture bootstraps refit transformations, grouping and medoids. Seeded k-means (20 starts) is the comparator.")
    p("Actual training medoids support nearest-medoid assignment on new matches. A fixed 99th-percentile training-distance cutoff and at least 80% observed features define support. Rejected observations retain an explicit unknown bin in spell mixtures. These assignments extend the trained hierarchy; they do not refit it on held-out matches. Frozen fitted JSON objects and evaluation locks preserve the training/holdout boundary.")

    page(); h("4. Provider comparability and discovered structure")
    p("The 64 common World Cup fixtures supply 128 paired team-match observations (127 for transition-shot share). A predeclared engineering screen requires at least 60 pairs, Spearman correlation at least 0.70, and absolute median bias no more than 0.25 Wyscout training standard deviations. Only five of 16 indicators pass: possession share, forward-pass share, passes per possession, wide-pass share, and shots per 100 possessions. Passing the screen is not proof of equivalence.")
    figure("provider_parity", 485, "Figure 1. Matched-provider audit. The full multivariate model retains separate reference populations because most indicators fail the declared screen.")
    table(["Reference / full model", "K", "Silhouette", "Median ARI", "Medoid fidelity"], [[r.provider+" / "+r.algorithm,r.groups,f"{r.silhouette:.3f}",f"{r.stability_median_ari:.3f}",f"{r.assignment_fidelity:.3f}"] for r in selected.itertuples()], [205,30,75,85,105])
    p("Both full hierarchical solutions select two groups. Their summaries primarily differentiate observed ball use and progression; these are descriptive groups, not four named schools. K-means selects two groups as well. The fitted medoid extension has less than perfect training fidelity, which is reported because a prototype assignment need not reproduce every hierarchical membership. Cluster summaries and all candidate scores are exported. Feature-family ablations remove attack/progression, passing, or defense, refit training transformations and clustering, and retain identical held-out comparison cases.")

    page(); h("5. Held-out stability and discrimination")
    p("A held-out spell profile is compared with every eligible training spell profile within the same provider. Fractional top-1 credit handles tied distances; reciprocal rank summarizes the full ranking. This is identification among four Wyscout or eight StatsBomb profiles, not independent accuracy for identifying coaches. The baseline uses possession share and forward-pass share with the same splits, cases and training-only scaling. Distributions over the learned groups include out-of-support observations as unknown.")
    wanted = metrics[metrics.method.isin(["full_feature_profile","two_feature_baseline","full_hierarchical","full_kmeans"])]
    table(["Provider / representation", "Top-1 [95% interval]", "MRR"], [[r.provider+" / "+r.method.replace("_"," "),f"{r.fractional_top1:.3f} [{r.top1_low:.3f}, {r.top1_high:.3f}]",f"{r.mrr:.3f}"] for r in wanted.itertuples()], [275,165,60])
    p("Full-feature point identification is 0.75 in both providers. The baseline is 0.75 for Wyscout and 0.625 for StatsBomb. Paired conditional fixture-bootstrap intervals for the top-1 difference are [-0.50, 0.50] and [-0.125, 0.375], respectively. Neither establishes superiority. Coarse group mixtures lose fine profile identity: hierarchical top-1 is 0.25 and 0.3125. The useful role of the groups is a low-dimensional behavioral summary, not a replacement for every profile feature.")
    figure("holdout_stability", 480, "Figure 2. Frozen holdout comparisons. Intervals resample whole fixtures jointly, preserving opposing-team dependence; fitted transformations, cutoffs and models stay fixed.")
    p("Uncertainty uses 2,000 joint fixture resamples. This differs from the 30 refitted training bootstraps used for discovery stability. Twelve-by-27 sensitivity combinations vary progression/recovery windows (5/10/15 seconds), transition weights (0.25/0.50/0.75), and defensive action source. Separate checks cover drawing 11-v-11, home/away and prior opponent points per game where full schedules exist. Historical partial schedules receive explicit unavailable flags. Accepted-only results are supplementary; primary all-eligible results preserve coverage failures.", True)

    page(); h("6. The four-quadrant comparison")
    p("The attacking axis averages two training-standardized rates: quick progression following eligible recoveries and the share of shots soon after recovery. It is centered on the reference league's training median. The defensive axis is median recorded defending-action x minus its fixed training median. Positive attack denotes more measured rapid transition; positive defense denotes actions farther forward. Equal weights, ten seconds and median cutoffs are declared engineering choices, not definitions verified from the original commentary.")
    figure("quadrants", 495, "Figure 3. Four 2017/18 focal cases with separate marginal 95% intervals and fixed Wyscout England training cutoffs. The underlying hypotheses are provisional interpretations of the attributed framework.")
    focal = profiles[profiles.split.eq("holdout") & profiles.role.eq("focal_quadrant")].merge(intervals,on="id")
    table(["Case", "Attack [95% interval]", "Defense [95% interval]", "Result"], [[r.coach,f"{r.transition_index:.3f} [{r.attack_low:.3f}, {r.attack_high:.3f}]",f"{r.defensive_index:.1f} [{r.defense_low:.1f}, {r.defense_high:.1f}]",r.status] for r in focal.itertuples()], [100,160,160,80])
    p("Clear support requires both marginal intervals to remain on their expected sides. All four cases are uncertain: every attack interval crosses zero, and several defensive intervals do too. Klopp's measured defensive activity is clearly above the cutoff, but that alone does not establish the full quadrant. Bootstrap quadrant fractions are resampling frequencies, not posterior probabilities that a school is true. No contrary or supported case is fabricated for a balanced narrative. Ambiguous measurement and uncertain source applicability prevent treating a mismatch as a decisive falsification of the framework.")

    page(); h("7. Coaching continuity and adaptation")
    p("Two core pairs were fixed from coverage before feature inspection: Wenger's Arsenal 2003/04 versus 2015/16, and Guardiola's Barcelona 2010/11 versus Alonso's Leverkusen 2023/24. UEFA documents Alonso joining Guardiola at Bayern in 2014 [S01]. The compared coaching samples occur elsewhere and years apart; the tie documents a relationship, not causal tactical inheritance. Both pair analyses use StatsBomb with its Premier League 2015/16 training scale. Each delta below is later/second spell minus first, in reference standard deviations.")
    pairs = list(core.groupby(["profile_a","profile_b"],sort=False))
    first, second = [g.set_index("feature") for _,g in pairs]
    # Keep declared order even if file sorting changes.
    wenger = core[core.relation.eq("same_coach_cross_spell")].set_index("feature")
    tie = core[core.relation.eq("documented_professional_tie")].set_index("feature")
    scale = json.loads((root / "artifacts/model/models.json").read_text())["statsbomb"]["variants"]["full_hierarchical"]["transform"]
    # Raw intervals divided by the same scale as the exported standardized delta.
    def standardized(row):
        factor = row.difference_in_reference_sd / row.b_minus_a if abs(row.b_minus_a) > 1e-14 else None
        return f"{row.difference_in_reference_sd:.2f} [{row.low*factor:.2f}, {row.high*factor:.2f}]" if factor is not None else "0.00; see raw interval"
    table(["Feature", "Wenger: 2015 - 2003", "Alonso 2023 - Guardiola 2010"], [[f.replace("_"," "),standardized(wenger.loc[f]),standardized(tie.loc[f])] for f in wenger.index], [190,150,160],7.1)
    p("For example, Wenger's later sample has a lower long-pass share (raw delta -0.025, marginal interval [-0.045, -0.005]) and more passes per possession (+0.965, [0.055, 1.843]). All 16 differences are shown to avoid selecting only favorable features. These are descriptive marginal intervals without multiplicity adjustment; many include zero. The professional-tie pair also differs on several observed features. Similarity or change cannot isolate the effects of coach, squad, opponent, league or era.")
    p("Twelve profiles expand the initial four-case design, including four Guardiola Barcelona seasons and two additional Wenger/Klopp spells. Context checks are stratified descriptions, not fully matched counterfactuals. Out-of-support flags are substantial in some historical spells: only five of eleven Alonso held-out matches and five of nine Barcelona 2010/11 matches fall within the full reference-model distance threshold. Cross-era conclusions must be read with this extrapolation warning.")

    page(); h("8. Behavioral interface and local simulation")
    p("The machine-readable specification contains 56 candidate controls with units, behavioral effects, required evidence and estimation status. Unsupported coach-policy values remain null. Observable estimates and intervals are stored separately. Two controls actually run in the prototype: counterpress duration and recovery urgency. Their calibrated examples are anonymous tracking parameters, not inferred presets for Guardiola, Klopp, Wenger or Mourinho.")
    p("Metrica game 1 supplies 82 eligible training segments from 257 loss events; game 2 supplies 71 held-out segments from 233. Eligibility requires an opposing recovery within two seconds, five continuous visible seconds without out/restart/foul/shot, a common period and separated anchors. These restrictions select continuous-play situations. Initial positions and 0.4 seconds of velocity history are the only trajectory inputs; future observed ball positions are not fed to the model. The first listed player is treated as goalkeeper and excluded from error.")
    p("At 0.2-second steps over five seconds, the two nearest initial outfield players pursue a constant-initial-velocity opponent carrier for duration tau, while others retreat toward a shape target. Speed is capped at 7 m/s, velocity smoothing is 0.5 seconds and retreat depth is 8 m. These are engineering mechanisms. The training grid tau in {0,1,2,3,5} and urgency in {0.25,0.5,0.75,1} selects tau=1 second and urgency=0.25 by mean displacement error. The urgency optimum lies at the grid boundary; unique policy identification is not established.")
    held = sim[sim.split.eq("holdout")]
    pivot = held.pivot(index="method",columns="metric",values="mean")
    table(["Held-out model", "ADE (m)", "FDE (m)", "Direction cosine", "Occupancy JS"], [[name.replace("_"," "),f"{r.ade_m:.3f}",f"{r.fde_m:.3f}",f"{r.direction_cosine:.3f}",f"{r.occupancy_js_distance:.3f}"] for name,r in pivot.iterrows()], [200,65,65,85,85])
    figure("simulation_fidelity", 410, "Figure 4. Held-out movement comparisons. Lower displacement and occupancy distance are better; higher direction cosine is better. Intervals are conditional on segments in one held-out match.")
    p("Calibrated-minus-retreat ADE is -1.284 m, paired interval [-1.512, -1.069]. Against constant velocity it is -0.502 m, [-1.043, 0.074], so average-error superiority remains uncertain. Final-position error improves over constant velocity, but direction and occupancy do not establish clear superiority; occupancy's point estimate is slightly worse. This is restricted open-loop movement fidelity, not tactical effectiveness, a full football engine or a validated coach-to-controller link.", True)

    page(); h("9. Interpretation, limitations and reproducibility")
    table(["RQ", "What the evidence supports", "Remaining gap"], [
        ["1", "Sixteen reproducible event observables; evidence-linked control schema", "Intent and most policy controls are not identified"],
        ["2", "Two provider-specific hierarchical groups; four quadrant cases uncertain", "Original source authentication and tactical construct validation"],
        ["3", "Twelve profiles and two declared descriptive pair comparisons", "Coach effects confounded with squad, era and competition"],
        ["4", "Frozen holdout/baseline, ablations and uncertainty", "No clear multifeature superiority; small profile candidate sets"],
        ["5", "Two-control executable local movement model; retreat-baseline improvement", "Only one held-out game; no learned coach-policy transfer"]], [25,240,235])
    sub("Reproducible software and persistent evidence")
    repro_path = root / "reports/reproduction_check.json"
    repro = json.loads(repro_path.read_text()) if repro_path.exists() else {}
    repro_text = ("The clean-clone rebuild passed in an independent virtual environment: 4,384 feature rows and twelve core result tables agree within declared numerical tolerances, and the fitted model JSON is byte-identical. The receipt is reports/reproduction_check.json." if repro.get("status") == "passed" else "The independent raw-input rebuild result must be checked in reports/reproduction_check.json; no success is assumed.")
    p("The CLI acquires pinned sources, reconstructs events, builds sufficient statistics, audits providers, trains models, evaluates, runs context/pair analyses, calibrates simulation and renders figures/report. Configurations, fitted medoids, transformation parameters, split keys, source hashes and seeds are saved. Tests cover possession boundaries, provider semantics, data safety, model serialization/support, ranking ties and movement controls. " + repro_text)
    p("Important raw inputs, processed data, model artifacts and results have a SHA-256-verified backup in a separate persistent local tree. Archives preserve regenerable Wyscout extracts. Restore validates paths and checksums and refuses to overwrite a different existing file. This is a same-drive copy, not offsite protection. Raw provider data remain ignored by Git; the public-facing code and small results carry source citations. StatsBomb use is restricted by its research/noncommercial and brand terms; the logo appears on relevant figures. Figshare's retrieved API license fields were null, so no unsupported raw-data redistribution license is asserted.")
    sub("Limits that change the interpretation")
    p("Event definitions differ even after coordinate normalization. Possession reconstruction cannot reveal every deflection, off-ball run, collective pressing attempt or defensive shape. Coaching identities are incomplete. Historical coverage is often selected-team rather than full-league; source-specific normalization reduces one confound without removing selection or era effects. Small held-out spells and many out-of-support matches limit ranking precision. Separate marginal intervals do not provide joint quadrant confidence or familywise inference. Frozen-model resampling does not include every form of data/source uncertainty.")
    p("The principal framework is accessed through attributed secondary material. Human expert validation and authenticated original-source locators would be the next necessary evidence improvements. Richer tracking with known coaches and repeated games is needed before calibrating coach-conditioned controllers. A future policy model would require observed states, available actions and player/ball responses, with held-out closed-loop validation; summary rates alone are insufficient.")
    sub("AI assistance and authorship")
    p("OpenAI ChatGPT/Codex assisted with planning, source discovery, operational definitions, code, event-log inspection, analysis and writing. The sequence pilot is explicitly AI-assisted. The accompanying walkthrough uses synthetic English narration and captions. Source access and empirical outcomes are recorded rather than inferred from titles. Yifei Xu is the project author and must review the submitted analysis. No original video speech, expert agreement, causal tactical inheritance or complete simulation validity is claimed.")

    page(); h("Appendix: concept and evidence provenance")
    p("This map connects the conceptual material to available fields and implementation decisions. Exact project thresholds remain operational choices. The source catalog, feature dictionary, material codes and decision log preserve more detailed scope and locators.")
    table(["Concept / source", "Observed field or model", "Limit / decision"], [
        ["Organization versus transition [AP01, M01]", "Controlled recoveries; locations, clocks and shots; quick progression and transition-shot share", "Timing does not reveal intended preference. Equal weights, ten seconds and median cutoffs are project choices (D008)."],
        ["Forward versus deeper recovery [AP01, M02]", "Defending-duel/tackle and interception locations; median action x", "Sparse actions do not identify the whole defensive line. Provider definitions differ (D009)."],
        ["Four named combinations [AP01, M03-M06]", "Provisional expected signs for four 2017/18 spells; frozen axes and intervals", "Coach exemplars do not establish season labels. All four outcomes uncertain; original source unauthenticated."],
        ["Multidimensional style [R02, R06, R09]", "16-indicator match vectors; Ward hierarchy; spell distributions", "Aggregate hierarchy differs from factor analysis, action mixtures and sequence/LDA methods. No claimed reproduction."],
        ["Counterpressing [R08, I02]", "Event quick-regain proxy; anonymous tracking pursuit and retreat", "Regains do not enumerate attempts. Two prototype controls do not identify a coach policy (D006, D013)."],
        ["Context and validity [R03, R10]", "Drawing/player count, venue and prior opponent strength; support flags", "Historical schedule gaps flagged. Stable statistics do not prove tactical construct validity (D005)."],
        ["Professional tie [S01]", "Guardiola-Alonso relationship recorded at Bayern in 2014", "Compared coaching spells occur elsewhere and years apart; no causal inheritance."],
        ["Movement fidelity [D03, R13 lead]", "Observed outfield trajectories; displacement, direction, occupancy", "Restricted continuous-play subset, one held-out match; preprint benchmark not reproduced (D013)."]], [118,190,192],7.6)
    sub("Protocol deviations and source access")
    p("The proposal's England-centric comparison was retained for its Wyscout focal cases. Historical modeling uses a separate StatsBomb reference after paired measurements failed parity on eleven indicators. Coverage exclusions replace unsupported named-coach samples; missing coach identities are not filled. A second provider and anonymous tracking support broader descriptive and movement tests, but do not authenticate the commentary or identify famous-coach controls. These changes are implementation decisions recorded from TODO rather than edits to the frozen proposal.")
    p("The training pilot found deflected interception touches and unannotated kickoffs, leading to explicit control/restart fixes before the model fit. Subsequent evaluation retained uncertain quadrant results and paired baseline intervals crossing zero. No holdout-driven cutoff change or favorable cluster count was introduced. Full source-authentication and expert validation remain unresolved, and are reported as evidence gaps rather than positive results.")

    page(); h("References and source access")
    p("IDs match the catalog and claim ledger. Reading scope matters: metadata-only leads are not substantive evidence. URLs and DOIs below identify the exact accessed version or lead; the full catalog preserves access dates and limitations.", True)
    for index, row in enumerate(refs.itertuples()):
        if index == 12:
            page()
            h("References and source access (continued)")
        title = escape(str(row.title))
        url = escape(str(row.url), {'"':'&quot;'})
        text = f"<b>[{row.id}]</b> {escape(str(row.authors))} ({row.year}). {title}. {escape(str(row.venue))}."
        if row.doi:
            text += " DOI: " + escape(str(row.doi)) + "."
        text += f' <link href="{url}" color="#245b8a">Source</link>. Access: {escape(str(row.access).replace("_"," "))}.'
        if row.id.startswith("AP") or row.id in ["R09","R10","S01"]:
            text += " Locator: " + escape(str(row.locator)) + "."
        p(text,True)

    def footer(canvas, doc):
        canvas.setStrokeColor(colors.HexColor("#ccd5df"))
        canvas.line(48,37,564,37)
        canvas.setFont("Helvetica",7)
        canvas.setFillColor(colors.HexColor("#506273"))
        canvas.drawString(48,25,"tacticmap | SI 671 | Yifei Xu | 2026-12-09 research release")
        canvas.drawRightString(564,25,str(doc.page))
    doc = SimpleDocTemplate(str(output), pagesize=(612,792), leftMargin=56,rightMargin=56,topMargin=43,bottomMargin=49,title="tacticmap: An evidence-grounded model of football tactical styles",author="Yifei Xu")
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
    print("Saved", output)
    return output

# tacticmap: Modeling Football Tactical Style from Event Data

Yifei Xu | SI 671: Data Mining Methods and Applications | December 11, 2026

## Abstract

This project examines whether football tactics can be represented by measurable parameters without treating familiar coaching labels as ground truth. It builds contextual team profiles from open event data and tests their temporal stability, discrete structure and predictive information. Two complete English league seasons provide twenty clubs each; additional historical spells support qualified comparisons. Sixteen observables cover passing, progression, attacking opportunities and recorded defensive activity. Ward clustering and k-means are evaluated before and after possession/context adjustment, while multinomial logistic regression and random forests test twenty-class club recognition against a two-feature baseline.

Passing structure is comparatively stable, but raw groups largely reflect possession-related dominance. After adjustment at the club-profile unit, Ward bootstrap median adjusted Rand index falls to 0.197 and 0.216 across the two providers. Richer features nevertheless contain repeatable club information: StatsBomb raw-forest accuracy is 0.224 versus 0.110 for the baseline, with a paired difference of 0.114 [0.057, 0.175]. These exploratory results favor continuous tactical descriptions over robust discrete schools in this sample. They do not identify a coach's decision policy. An attributed four-quadrant framework motivates the questions but is not validated by event proxies, and an anonymous movement experiment illustrates only a limited route toward executable behavior.

## 1. Problem and objective

Football discussion often describes Guardiola, Klopp, Mourinho and Wenger as representatives of distinct tactical traditions. A useful model should explain what such labels refer to, which differences are observable, and how much survives changes in opposition, possession and season. This also matters for football games: a setting called "pressing" needs an explicit behavioral meaning rather than a name attached to a club.

The long-term objective is an evidence-grounded, parameterized model of football tactics that can inform executable behavior. The present study addresses the measurement and data-mining part of that objective. Its learned objects are contextual team/coaching-spell profiles and statistical diagnostics. Event frequencies cannot, by themselves, recover preferences, off-ball rules or a complete match engine.

| Question | Empirical task |
| --- | --- |
| RQ1: Measurement | Which observables repeat, and how strongly do they track dominance? |
| RQ2: Discovery | Does coherent discrete structure survive adjustment at the profile unit? |
| RQ3: Comparison | What persists or changes across available coaching spells? |
| RQ4: Repeatability | Do richer features add club-identification signal beyond a simple baseline? |
| RQ5: Mechanism | Can a supported control execute a short anonymous defensive transition? |

The contribution is an evaluated chain from source concepts to observables, conditional structure discovery and supervised repeatability using established data-mining algorithms. RQ5 concerns the conditional movement experiment in Appendix B.

---

## 2. Sources, prior findings and model choices

### 2.1 The principal tactical material

The conceptual starting point is the four-school account associated with Angry Paul. Salvatore-zz's secondary article [AP04] credits the commentator and describes attacking intent alongside the location of defensive recovery. It associates Guardiola, Klopp, Mourinho and Wenger with the resulting four combinations. These expectations define hypotheses for comparison rather than training labels or authenticated wording from the original speaker.

The textual evidence is secondary: an indexed repost is unavailable, and its passage codes do not constitute independently verifiable primary evidence. The Bilibili recording page [AP02] establishes the recording's public metadata, but the complete speech and its equivalence to the original explanation are unverified. Accordingly, the term "attributed framework" denotes a secondary account whose correspondence to the speaker's complete theory remains uncertain.

### 2.2 Related empirical findings

Style has been studied as recurring, multidimensional patterns rather than one universal label [R01, R12]. Fernandez-Navarro et al. report factor analysis of nineteen indicators from 97 matches, yielding six factors and twelve style poles [R02]. Context also matters: Gollan et al. examine associations with venue and opponent characteristics [R03]. These findings motivate multiple observables and context sensitivity, not an assumption that possession is merely noise.

Several data-mining representations preserve more local structure than this project. Passing motifs characterize repeated interaction patterns [R04]; automatic tactic discovery groups spatio-temporal patterns [R05]. SoccerMix models action type, location and direction through mixture components [R06], while Markov-style descriptions address transitions between states [R07]. The closest same-source comparison uses four-player chains, k-medoids and LDA on Wyscout data to derive six styles [R09]. This report does not reproduce those models: it tests aggregate profiles and their conditional stability. Its conclusions therefore concern that representation, not the impossibility of sequence-based styles.

Bauer and Anzer's counterpressing work uses expert-labeled sequences and richer features [R08]. A quick regain measures an outcome, whereas a pressing attempt can fail; neither is interchangeable with defensive intent. FIFA's definitions and coaching material also distinguish phases and tactical actions [I01, I02]. These distinctions explain why the event-derived recovery indicators below are labeled proxies. TacticAI demonstrates a much narrower tactical task, corner-kick assistance, with a different representation and validation setting [R11]; its success does not validate a whole-game style model.

### 2.3 Evaluation stance

Sports-analytics methodology stresses the distinction between an indicator and the validity of the model built from it, as well as contextual and dependent observations [R10]. Here that leads to fixture-level splits and resampling, separate provider references, and a distinction between club recognition and tactical interpretation. The particular OLS adjustment, algorithms and thresholds are this project's engineering choices, not prescriptions attributed to that paper.

---

## 3. Data, coverage and preparation

Wyscout [D01] and Hudl StatsBomb [D02] provide 1,096 provider-match records, 1,032 distinct fixtures and 3,065,879 provider events. Sixty-four World Cup fixtures appear in both providers; events are not unique physical actions. The complete reference leagues, Wyscout England 2017/18 and StatsBomb Premier League 2015/16, each contain 380 fixtures and twenty clubs.

### 3.1 Samples and coaching identity

Each complete league retains its original chronological 70/30 division: 266 training fixtures and 114 later fixtures, yielding 532 and 228 team-match rows. Both opponents always share a split or resampling draw. Historical selected-team seasons are not treated as complete league populations. A named coaching profile requires at least fifteen total, ten training and five later appearances with verified coach identity.

| Coaching spell | Provider | Total | Train / later |
| --- | --- | --- | --- |
| Guardiola - Manchester City, 2017/2018 | Wy | 38 | 27 / 11 |
| Klopp - Liverpool, 2017/2018 | Wy | 35 | 24 / 11 |
| Mourinho - Manchester United, 2017/2018 | Wy | 36 | 24 / 12 |
| Wenger - Arsenal, 2017/2018 | Wy | 35 | 25 / 10 |
| Guardiola - Barcelona, 2008/2009 | SB | 29 | 20 / 9 |
| Guardiola - Barcelona, 2009/2010 | SB | 34 | 23 / 11 |
| Guardiola - Barcelona, 2010/2011 | SB | 32 | 23 / 9 |
| Guardiola - Barcelona, 2011/2012 | SB | 37 | 25 / 12 |
| Wenger - Arsenal, 2003/2004 | SB | 36 | 25 / 11 |
| Wenger - Arsenal, 2015/2016 | SB | 38 | 26 / 12 |
| Klopp - Liverpool, 2015/2016 | SB | 30 | 18 / 12 |
| Alonso - Bayer Leverkusen, 2023/2024 | SB | 34 | 23 / 11 |

Table 1. Eligible verified-coach samples; Wy = Wyscout, SB = StatsBomb.

Fourteen target-team appearances with unknown coach identity are excluded from named-spell estimates but remain in the all-club background. Guardiola's Bayern sample has only two available matches; Mourinho's Chelsea spell does not reach the global later period; no eligible Ancelotti sample was established. Audited Arsenal seasons before Arteta's tenure cannot stand in for Arteta. These gaps constrain the question rather than being filled with assumed identities.

### 3.2 Reconstruction and quality controls

Coordinates are normalized to an acting-team 0-100 frame; the source conventions already orient play, so halves are not flipped again. Control is reconstructed from controlled actions, with contested events distinguished from ownership. Period changes, restarts, inferred kickoffs and recovery eligibility are explicit. A keeper-only scoring record is handled without inventing a shot. The final audits have zero score mismatches, duplicate event IDs or nonmonotonic clocks. A structural pilot inspected sixteen boundary sequences from eight early training fixtures and informed corrections; it was not expert video validation or an inter-rater study.

### 3.3 Cross-provider comparability

The 64 shared World Cup fixtures give 128 paired team records (127 for transition-shot share). A feature passes the engineering screen with at least sixty pairs, Spearman correlation at least 0.70 and absolute median provider bias no greater than 0.25 Wyscout training standard deviations. Only possession share, forward-pass share, passes per possession, wide-pass share and shots per 100 possessions pass. This is limited evidence of mapping agreement, not equivalence or historical transportability. All sixteen-dimensional models therefore retain provider-specific references.

---

## 4. Representation: observables before policy parameters

The sixteen features below are calculated from traceable events and possession statistics. Positive x points toward the opponent's goal; x and y run from 0 to 100. "Final third" begins at x=66.667. Lengths use a nominal 105 by 68 m pitch. Missing opportunities produce missing values rather than fabricated zero rates.

| Observable | Unit | Implemented summary (open play) |
| --- | --- | --- |
| Quick progression | Fraction | Recoveries starting outside the final third and reaching it within 10 s / eligible recoveries. |
| Transition-shot share | Fraction | Open-play shots within 10 s of a same-possession recovery / all open-play shots. |
| Defensive activity height | x units | Median recorded tackle/defensive-duel/interception x; at least five actions. |
| Possession share | Fraction | Estimated controlled open-play duration / duration for both teams. |
| Forward-pass share | Fraction | Passes with longitudinal displacement >1 / valid-endpoint passes. |
| Long-pass share | Fraction | Passes at least 30 m / valid-endpoint passes. |
| Pass completion | Fraction | Completed passes / passes with known outcomes. |
| Passes per possession | Count | Open-play pass attempts / eligible controlled open-play possessions. |
| Progression speed | x units/s | Median nonnegative net x change / positive observed possession span. |
| Ball-use width | y units | 90th minus 10th percentile of pass/shot start y; at least five observations. |
| Wide-pass share | Fraction | Passes ending at y<=20 or y>=80 / valid-endpoint passes. |
| Third-entry rate | Per 100 | At most one controlled final-third entry per possession / possessions, times 100. |
| Shot rate | Per 100 | Open-play shot attempts / possessions, times 100. |
| High defensive-action share | Fraction | Defensive actions at x>=66.667 / eligible defensive actions; minimum five. |
| Quick-regain rate | Fraction | Regains within 10 s / observable live-ball losses. |
| Recovery-to-shot rate | Fraction | Recovery possessions yielding a shot within 10 s / recoveries. |

Table 2. Project operational definitions; sources [AP04, R06, R08-R10, I01] inform concepts, not these exact formulas or thresholds.

### 4.1 Aggregation and interpretation

Descriptive season/spell rates pool their numerators and denominators, and location summaries pool the underlying locations. An average of match percentages is a different estimator. The clustering task deliberately uses each club's arithmetic mean of match features; its nuisance fit uses that same unit. This distinction is preserved in output keys and figure captions.

For the two-component quadrants, attack is the equal-weight mean of training-standardized quick progression and transition-shot share, centered at the original cutoff; defense is recorded defensive-action height relative to its fixed cutoff. A recovery-only sensitivity uses quick progression alone. These summaries do not directly estimate organized attacking intent or the back line's position.

An event table records where a tackle or interception happened, not where all eleven players stood. It cannot identify compactness, line height, man-marking rules or pressing triggers without additional evidence. The separate dictionary of 56 candidate controls is a requirements/evidence interface. Unsupported coefficients remain null; it is not a fitted 56-parameter policy. Only the two anonymous controls in Appendix B actually execute in the current movement prototype.

---

## 5. Data-mining methods and evaluation

### 5.1 Temporal stability and nuisance adjustment

For RQ1, pooled profiles of all twenty clubs are compared across the original training/later periods and across chronological halves. Pearson and Spearman correlations are retained; 2,000 club-profile bootstraps provide descriptive intervals. The correlations mix measurement variation with genuine change and are not pure test-retest reliability. Opportunity counts and possession associations accompany them.

For each feature j other than possession, OLS is fitted with an intercept on training units: x_ij = a_j + b_j' c_i + e_ij. The primary context c is possession; a sensitivity adds pre-match opponent points per game and home venue. Training medians handle missing targets/context. Adjusted features are residuals, standardized using training parameters; possession itself is excluded, leaving fifteen features. Clustering fits this model to twenty training club means. Classification fits it to training team-match rows, including separately within every inner fold.

Nuisance adjustment is evaluated at both the team-match and club-profile units. Adjusting match rows before aggregation can remove a match-level association while retaining a between-club one. The primary clustering analysis therefore fits the nuisance relationship to club means; the match-level alternative measures sensitivity to that choice. Residual orthogonality to possession at the fitting unit is algebraic, not proof of "true style." Possession can itself be an important tactical choice, so both raw and adjusted results are shown.

### 5.2 Unsupervised discovery (RQ2)

Ward/Euclidean and seeded k-means (twenty initializations) are compared on raw sixteen-feature and two adjusted fifteen-feature representations. Candidate K ranges from two to six, with at least two clubs per group. The largest training silhouette determines K, with smaller K preferred within 0.01. Neither expected coach labels nor later classification accuracy enters this selection. Medoids provide interpretable representative club profiles.

One hundred joint-fixture bootstraps refit aggregation, nuisance regression, scaling, K selection and medoids. Adjusted Rand index (ARI) compares prototype-induced group assignments on the reference profiles. It measures stability of this procedure, not agreement with expert tactical labels. A regularized Ledoit-Wolf Gaussian null generates twenty-profile samples and repeats scaling and best-K selection. Two hundred attempts yield 197-200 feasible Ward replicates. The tail diagnostic asks whether the observed selected silhouette is unusual under a unimodal elliptical reference; it is not a universal test for tactical schools.

### 5.3 Supervised repeatability (RQ4)

The supervised task predicts twenty club identities from a single team-match row. The baseline contains possession and forward-pass share. Raw and adjusted features are compared using multinomial logistic regression (C=0.1, 1, 10) and 300-tree random forests (depth 5 or unrestricted; minimum leaf 3 or 8). Three expanding inner splits train on the first 40%, 60% and 80% of training fixtures and validate on the following 20%. Every transformation is refitted inside each fold. Mean accuracy selects settings; declared order breaks ties.

Each fitted model is evaluated on the same 228 later rows. Accuracy is primary; balanced accuracy, macro-F1 and log loss are secondary. Two thousand paired fixture bootstraps estimate accuracy differences; 10,000 fixture sign flips give diagnostics. A supplementary Holm correction covers twelve learner/representation/provider contrasts. Twenty paired-fixture permutations of individual features or complete feature families probe fixed-model sensitivity. Correlation can distribute importance across features; drops are not causal effects.

**Exploratory interpretation.** The representations and adjustment analyses were developed after the initial later-period results had been inspected. Training-only fitting avoids direct fitting leakage, but the resulting estimates are retrospective exploratory evidence rather than fresh confirmatory tests. Confirmation would require a separately reserved season.

---

## 6. Results: measurement and conditional structure

### 6.1 Temporal stability (RQ1)

| Indicator | Wy later | Wy halves | SB later | SB halves |
| --- | --- | --- | --- | --- |
| Quick progression | 0.561 | 0.857 | 0.647 | 0.595 |
| Transition-shot share | 0.481 | 0.481 | 0.178 | 0.438 |
| Defensive activity height | 0.785 | 0.730 | 0.547 | 0.440 |
| Possession share | 0.888 | 0.914 | 0.813 | 0.828 |
| Forward-pass share | 0.739 | 0.739 | 0.714 | 0.736 |
| Long-pass share | 0.902 | 0.936 | 0.889 | 0.899 |
| Pass completion | 0.920 | 0.944 | 0.865 | 0.872 |
| Passes per possession | 0.943 | 0.964 | 0.912 | 0.861 |
| Progression speed | 0.665 | 0.657 | 0.657 | 0.692 |
| Ball-use width | 0.555 | 0.600 | 0.640 | 0.723 |
| Wide-pass share | 0.852 | 0.854 | 0.761 | 0.745 |
| Third entries / 100 possessions | 0.904 | 0.908 | 0.667 | 0.676 |
| Shots / 100 possessions | 0.879 | 0.905 | 0.627 | 0.724 |
| High defensive-action share | 0.789 | 0.841 | 0.460 | 0.565 |
| Quick-regain rate | 0.728 | 0.635 | 0.374 | 0.526 |
| Recovery-to-shot rate | 0.483 | 0.649 | 0.571 | 0.605 |
| Original attack index | 0.452 | 0.531 | 0.617 | 0.522 |

Table 3. Pearson temporal correlations of twenty pooled club profiles; "later" uses the original train/later split. Full intervals and Spearman values remain in the source tables.

In Wyscout training club profiles, recorded defensive height correlates r=0.900 with possession; the original attack index correlates r=0.594. A median training team-match has seven shots but 75 eligible recoveries. The sparse shot component and the modest stability of the combined attack index limit a literal transition/organized interpretation. Passing structure is more consistent, especially long-pass share, completion and passes per possession. A stable rate can still reflect roster, opponent and dominance rather than coaching intent.

### 6.2 Conditional cluster structure (RQ2)

| Provider | Representation | K | Silhouette | Median ARI | Null diag. |
| --- | --- | --- | --- | --- | --- |
| Wy | Raw | 2 | 0.448 | 1.000 | 0.020 |
| Wy | Possession | 2 | 0.155 | 0.197 | 0.483 |
| Wy | Context | 3 | 0.163 | 0.155 | 0.462 |
| SB | Raw | 2 | 0.282 | 0.800 | 0.076 |
| SB | Possession | 2 | 0.234 | 0.216 | 0.114 |
| SB | Context | 2 | 0.202 | 0.055 | 0.226 |

Table 4. Ward results on twenty training club means. Null values are approximate Gaussian geometry diagnostics.

Raw Ward groups are stable but strongly associated with possession (eta-squared 0.775 Wyscout; 0.609 StatsBomb). After possession adjustment, silhouette falls and median ARI is about 0.20 in both leagues; tenth-percentile ARI is slightly negative. The context sensitivity is also unstable. K-means does not rescue a strong common conditional partition. At twenty clubs per league, weak structure and limited power are both plausible explanations. The data do not justify naming these groups universal tactical schools. Appendix A reports both algorithms and the adjustment-unit sensitivity.

---

## 7. Results: incremental match-level information (RQ4)

![classification](figures/classification.png)

Figure 1. Club-recognition accuracy with 95% fixture-bootstrap intervals; twenty classes and 228 later team rows per provider. Baseline uses possession and forward-pass share. Each representation is tuned on training folds only. Complete model metrics appear in Appendix A.

| Provider | Learner | Representation | Accuracy gain [95%] | Holm p |
| --- | --- | --- | --- | --- |
| Wy | LR | Raw | 0.035 [-0.026, 0.096] | 1.0000 |
| Wy | LR | Possession | -0.026 [-0.088, 0.035] | 1.0000 |
| Wy | RF | Raw | 0.079 [0.018, 0.140] | 0.1872 |
| Wy | RF | Possession | 0.066 [0.004, 0.127] | 0.4480 |
| SB | LR | Raw | 0.105 [0.039, 0.171] | 0.0280 |
| SB | LR | Possession | 0.114 [0.053, 0.184] | 0.0187 |
| SB | RF | Raw | 0.114 [0.057, 0.175] | 0.0096 |
| SB | RF | Possession | 0.053 [-0.009, 0.114] | 0.9365 |

Table 5. Paired accuracy gain over the same learner's two-feature baseline for raw and possession-adjusted models. Intervals resample whole fixtures; Holm diagnostics cover all twelve contrasts, including the context models retained in the source table. CI and sign-flip tests answer different resampling questions and need not agree at a threshold.

StatsBomb supports incremental signal most clearly: raw forest accuracy rises from 0.110 to 0.224, and both the raw and possession-adjusted logistic contrasts retain favorable Holm diagnostics. Wyscout gains are smaller and learner-dependent; its raw forest improves from 0.123 to 0.202, but the Holm diagnostic is 0.187. Adjustment does not uniformly improve recognition. A uniform twenty-class random guess would score 0.05; the substantive comparison is the same-case, same-learner baseline, not that chance reference alone.

For raw forests, the largest individual permutation drops include long-pass share (0.059 Wyscout; 0.088 StatsBomb) and wide-pass share (0.057; 0.048). Joint passing-family drops are 0.123 and 0.155. These align with the temporal evidence for passing structure. Complete tables retain negative drops and all families; this ranking neither selects a new model nor estimates a policy weight. Club recognition can arise from squad quality or recurring context, and is not validation of coach identity or tactical schools.

---

## 8. Robustness of the four-quadrant framework

The original held-out display has two complete point-sign agreements (Guardiola and Klopp), one attack-only agreement (Wenger), and Mourinho's opposed attack sign with defense exactly on the boundary. All four cases remain interval-uncertain, but their point-sign patterns differ; the defensive boundary point does not establish a deep-defense placement.

| Coach: expected | H | F | R | P |
| --- | --- | --- | --- | --- |
| Guardiola: organized / high | A / A | O / A | O / A | O / A |
| Klopp: transition / high | A / A | A / A | A / A | O / A |
| Mourinho: transition / deep | O / B | A / O | A / O | A / O |
| Wenger: organized / deep | A / O | A / O | O / O | A / A |

Table 6. Point-sign agreement with each attributed expectation; cells give attack/defense. H = original holdout; F = full season with the same formula and cutoffs; R = recovery-only full-season axes; P = possession-adjusted full-season axes. A = agreement, O = opposed, B = exact boundary. These are sign summaries, not interval support or theory probabilities.

Increasing the sample while retaining the original definition does not settle the attack labels. Full-season attack estimates are Guardiola 0.175 [-0.080, 0.428], Klopp 0.095 [-0.139, 0.293], Mourinho 0.027 [-0.209, 0.255] and Wenger -0.073 [-0.233, 0.063]. Every interval crosses zero. City changes sign from its negative later-period point. A separate sensitivity uses pooled-training-club cutoffs. Changes in the measure or cutoff alter the estimand, so their effects cannot be attributed to sample size alone.

![quadrants](figures/quadrants.png)

Figure 2. Full-season descriptive profiles for all twenty Wyscout clubs (gray), with verified-coach overlays (colored). Axes are centered at training-club reference medians and scaled in training-club units. The left panel uses recovery-only attack; the right conditions on possession. Full-season descriptions are separate from predictive holdout evaluation. Marginal intervals are reported in the text and source tables.

No coach matches both expected signs in every version. Guardiola and Klopp remain on the higher defensive-activity side at the point level. After possession adjustment, Guardiola is 1.14 [-1.01, 3.72], whereas Klopp is 1.28 [0.09, 2.34]. Only Klopp's interval stays above zero: higher recorded defensive activity than the fitted possession relationship predicts. This does not establish back-line height, pressing intent or a causal coach effect. Bootstrap quadrant frequencies are descriptive; draws on either axis form an explicit boundary state, so the four quadrant frequencies alone need not sum to one.

---

## 9. Across clubs, periods and professional ties (RQ3)

### 9.1 Guardiola: Barcelona to Manchester City

Barcelona 2010/11 (32 verified appearances) is compared with City 2017/18 (38) on five provider-screened fields, using independent within-spell bootstraps. Barcelona 2008/09, 2009/10 and 2011/12 remain declared sensitivities in the full comparison table.

| Observable | Barcelona | City | Difference [95%] |
| --- | --- | --- | --- |
| Possession share | 0.665 | 0.686 | 0.022 [-0.009, 0.050] |
| Forward-pass share | 0.561 | 0.565 | 0.004 [-0.009, 0.017] |
| Passes per possession | 5.687 | 6.353 | 0.667 [-0.092, 1.392] |
| Wide-pass share | 0.337 | 0.386 | 0.049 [0.025, 0.072] |
| Shots / 100 possessions | 9.942 | 11.883 | 1.941 [0.226, 3.554] |

Table 7. City minus Barcelona, with marginal 95% bootstrap intervals. Shares are fractions; passes/possession and shots/100 retain their own units. These intervals are not multiplicity-adjusted historical tests.

City has higher observed wide-pass usage and shot density. The other intervals cross zero, not establishing equality. Provider, era, league, squad and opponents change together; World Cup parity cannot isolate a coach effect here. No cross-provider sixteen-feature score is computed.

### 9.2 Same-provider comparisons

The same-provider Wenger and Guardiola-Alonso comparisons retain all sixteen differences and marginal intervals. They use original later-period subsets: Wenger 2003/04 versus 2015/16 has 11/12 matches; Guardiola Barcelona 2010/11 versus Alonso Leverkusen 2023/24 has 9/11.

Wenger's passes per possession increase by 0.965 [0.055, 1.843]; long-pass share changes by -0.025 [-0.045, -0.005]. UEFA verifies Alonso's coach-player tie to Guardiola at Bayern [S01]. The coaching samples occur elsewhere and years apart, so the relationship cannot establish inheritance.

![historical](figures/historical.png)

Figure 3. All sixteen core-pair differences in source-specific training standard-deviation units, with marginal intervals. Raw values remain in reports/core_case_comparison.csv. Zero-crossing intervals are inconclusive, not proof of equivalence.

---

## 10. Conclusions, limits and follow-up

The evidence supports a continuous description of football tactical tendencies. Passing directness, possession length and use of width repeat across periods and contribute club-identification signal. Raw discrete groups are largely possession-related; after unit-aligned adjustment, this sample does not establish stable conditional schools. The attributed two-axis framework is neither confirmed nor refuted because its central intentions are weakly observed by these proxies. Klopp's higher recorded defensive activity is the narrowest robust focal observation.

RQ1 identifies stable passing observables; RQ2 finds weak conditional partitions; RQ3 describes supported spell differences; RQ4 finds incremental club information, strongest in StatsBomb. RQ5 demonstrates an anonymous mechanism. Together they support profiles, not a named-coach policy.

### 10.1 Limits that affect the conclusion

The analyses follow inspection of original later-period results; intervals exclude representation-selection uncertainty. Twenty club profiles limit power, and the null assumes regularized Gaussian geometry. Linear adjustment can remove meaningful possession-based tactics while leaving strength, game-state and opposition effects. Raw and residual profiles are complementary descriptions, not unbiased coach estimates.

Historical coverage is selective and coach identity incomplete. Provider agreement covers five fields screened on one competition. Reconstruction checks do not replace expert coding; the commentary remains unauthenticated against full speech. Anonymous two-game tracking cannot validate named-coach behavior. Universal schools, causal inheritance and runnable coach coefficients remain unsupported.

### 10.2 Specific next studies

A prospective study on a separately reserved season would test the stability and predictive contribution of the same passing dimensions. Complete principal recordings, independently coded passages and expert-labeled transition/pressing attempts would strengthen construct validation. Repeated coach-linked tracking would help estimate off-ball organization and distinguish attempts from outcomes. A sequence-based model, such as chain/topic or state-transition descriptions [R07, R09], could capture structure omitted by aggregate profiles. Further controller studies would combine training-only parameter selection with evaluation on new trajectories.

### 10.3 Research artifacts and software

Research code and derived results are available at https://github.com/Lucktaken/tacticmap. The CSV tables in reports/revision_v2 and the workflow in docs/reproduction.md document the analyses. In the pinned environment, `python scripts/build_stage1_report.py` generates the report from fixed analysis outputs without fitting models. The accompanying evidence manifest links figures and tables to their inputs and hashes.

The accompanying offline explorer compares raw and adjusted profiles, observation coverage, saved uncertainty and learned-structure diagnostics. The portable archive is software/tacticmap-0.2.0.zip; opening software/tacticmap-explorer.html displays the interface without installation or a network connection. A standard-library Python command interface supports inspection and export. Appendix D shows the interface and exact commands. Provider, population, period, aggregation and model keys remain explicit. Club-profile medoids describe aggregated clubs; single-match and new-season assignments remain unvalidated. Observable profiles provide an input layer for future behavioral models without implying identified coach policies.

### 10.4 Author contributions and AI assistance

Yifei Xu developed the project idea, research objectives and overall study design, including the attack-defense framework, comparisons across coaches and seasons, and the connection to game-oriented tactical parameters. OpenAI Codex [AI01] assisted with developing these ideas in greater detail, literature and data-source searches, methodological specification, data processing, coding, experiments, visualization and language editing. Yifei Xu evaluated and revised the resulting analysis and text and determined the interpretations and conclusions presented in this report.

---

## Appendix A. Complete model diagnostics

| Provider | Learner | Rep. | Acc | BA | F1 | LL |
| --- | --- | --- | --- | --- | --- | --- |
| Wy | LR | B | 0.145 | 0.148 | 0.110 | 2.734 |
| Wy | LR | R | 0.180 | 0.180 | 0.164 | 2.521 |
| Wy | LR | P | 0.118 | 0.118 | 0.106 | 2.806 |
| Wy | LR | C | 0.145 | 0.144 | 0.133 | 2.714 |
| Wy | RF | B | 0.123 | 0.123 | 0.112 | 2.769 |
| Wy | RF | R | 0.202 | 0.204 | 0.178 | 2.580 |
| Wy | RF | P | 0.189 | 0.188 | 0.166 | 2.743 |
| Wy | RF | C | 0.162 | 0.161 | 0.147 | 2.762 |
| SB | LR | B | 0.105 | 0.105 | 0.073 | 2.853 |
| SB | LR | R | 0.211 | 0.210 | 0.195 | 2.624 |
| SB | LR | P | 0.219 | 0.220 | 0.213 | 2.771 |
| SB | LR | C | 0.197 | 0.199 | 0.186 | 2.789 |
| SB | RF | B | 0.110 | 0.108 | 0.091 | 2.903 |
| SB | RF | R | 0.224 | 0.222 | 0.206 | 2.534 |
| SB | RF | P | 0.162 | 0.163 | 0.147 | 2.708 |
| SB | RF | C | 0.140 | 0.139 | 0.122 | 2.699 |

Table A1. All sixteen model/representation/provider combinations on 228 later team rows each. Acc = accuracy; BA = balanced accuracy; F1 = macro-F1; LL = log loss. B = two-feature baseline; R = raw sixteen; P = possession-adjusted fifteen; C = context-adjusted fifteen. LR and RF are tuned separately on training folds. Accuracy intervals and selected hyperparameters remain in the source CSVs.

| Provider | Rep. | Algorithm | K | S | ARI |
| --- | --- | --- | --- | --- | --- |
| Wy | R | Ward | 2 | 0.448 | 1.000 |
| Wy | R | k-means | 2 | 0.484 | 1.000 |
| Wy | P | Ward | 2 | 0.155 | 0.197 |
| Wy | P | k-means | 2 | 0.146 | 0.211 |
| Wy | C | Ward | 3 | 0.163 | 0.155 |
| Wy | C | k-means | 2 | 0.160 | 0.117 |
| SB | R | Ward | 2 | 0.282 | 0.800 |
| SB | R | k-means | 2 | 0.270 | 0.800 |
| SB | P | Ward | 2 | 0.234 | 0.216 |
| SB | P | k-means | 2 | 0.188 | 0.210 |
| SB | C | Ward | 2 | 0.202 | 0.055 |
| SB | C | k-means | 2 | 0.231 | 0.217 |

Table A2. Both algorithms and all representations at the twenty-club unit. S = silhouette; ARI = median refitted-bootstrap adjusted Rand index; K is selected on training profiles. Gaussian diagnostics are evaluated for Ward: raw/P/C = 0.020/0.483/0.462 (Wyscout), 0.076/0.114/0.226 (StatsBomb). They are approximate geometry sensitivities, not confirmation of a school count.

Wyscout match-level adjustment leaves a PC1-possession correlation of 0.730 after club aggregation. The club-unit nuisance fit makes that linear association approximately zero at the fitted unit by construction. The difference illustrates sensitivity to the adjustment unit rather than independent confirmation of a preferred representation. Prototype assignment fidelity is an in-reference approximation, not unseen-season accuracy. Candidate scores and bootstrap draws accompany the model summaries.

---

## Appendix B. Conditional movement experiment (RQ5)

Metrica's anonymous synchronized sample tracking [D03] supplies two 25 Hz games on a 105 by 68 m pitch. Calibration uses game 1 and evaluation uses game 2. Eligibility requires an opposing recovery within two seconds of a loss, a continuous five-second interval without a shot, foul, restart or out-of-play interruption, visible eleven-player teams, a shared period and six-second segment separation. This leaves 82 of 257 candidate losses for training and 71 of 233 for testing.

The mechanism moves two nearest outfield defenders toward an extrapolated carrier, while the others retreat toward a target eight meters back. It uses a 0.2-second step, a 0.4-second velocity history, 7 m/s maximum speed and 0.5 velocity smoothing. The carrier follows its initial constant velocity inside pitch bounds; no future observed ball location is fed to the controller. The first-listed goalkeeper assumption is excluded from trajectory error. The experiment therefore evaluates short-horizon defender motion under fixed opponent extrapolation.

Training searches pursuit duration {0, 1, 2, 3, 5} seconds and recovery urgency {0.25, 0.5, 0.75, 1}. Minimum training average displacement error (ADE) selects duration 1 and urgency 0.25, with a declared simplicity rule for ties within 0.01 m. Urgency is at the grid boundary. This identifies a winner among tested settings, not a well-identified behavioral coefficient or an interior optimum.

| Controller | ADE (m) | FDE (m) | Occupancy JS |
| --- | --- | --- | --- |
| calibrated counterpress retreat | 5.084 | 9.646 | 0.278 |
| constant velocity | 5.585 | 12.820 | 0.272 |
| retreat to shape | 6.368 | 10.029 | 0.302 |

Table B1. Game-2 trajectory results. ADE and final displacement error (FDE) are meters; occupancy is Jensen-Shannon distance. Lower is better for these three metrics. Each interval below resamples the 71 eligible segments conditionally within this one held-out game.

Calibrated minus retreat ADE is -1.284 [-1.512, -1.069] m. Against constant velocity it is -0.502 [-1.043, 0.074] m, so the ADE advantage remains uncertain. FDE improves against constant velocity by -3.174 [-4.409, -1.863] m, while occupancy is worse at the point level (0.278 versus 0.272). These mixed metrics and the single-game sample support a bounded mechanism result rather than population-level superiority or named-coach transfer. An expanded training grid and new trajectory samples would test parameter sensitivity and generalization.

## Appendix C. Source scope and reproducibility

The literature supports different levels of detail. R01/R02/R04 support abstract-level findings, R05 introductory context, R06 selected methods, R08/R09 selected methods, and R10 validity and evaluation principles. R07 provides a public bibliographic record and the author's explanatory code repository; its former paper PDF is unavailable. AP02 supplies recording metadata rather than verified speech. The unavailable repost and its passage codes do not supply independently verified primary evidence. Source locations and access scope are documented in data/reference_catalog.csv and reference_access.csv.

The computational record includes protocols, fixture splits, seed 1671, fitted research objects and derived tables. The evidence_manifest.json file maps each generated table and figure to its input files and SHA-256 hashes, enabling numerical traceability. Raw provider records are obtained separately under their respective terms. StatsBomb attribution and branding accompany the derived research outputs [D02]. The repository's reproduction documentation specifies the data preparation and analysis workflow.

---

## Appendix D. Software use and inspection

The software release contains a self-contained browser interface, a dependency-free Python command interface and a versioned JSON bundle. The bundle holds 156 profiles: forty complete club seasons and twelve verified coaching spells, each with training, later-period and full-season selections. Conditional fifteen-feature representations are available for the reference training club means; pooled profiles retain sixteen event observables and their counts. Saved maps, comparison intervals and mining diagnostics use the accepted research outputs.

![software_explorer](figures/software_explorer.png)

Figure D1. Offline explorer, Manchester City 2017/18 complete-club profile. The sample selection, period and measurement estimator remain visible alongside values and units. Feature definitions expand in place; JSON and CSV exports retain observation context.

From the extracted archive root, `python tacticmap.py verify` checks the bundle checksum. `python tacticmap.py profile --provider wyscout --team "Manchester City" --season 2017/2018 --population club_season` prints a profile. `python tacticmap.py explore` opens the browser interface; the included HTML can also be opened directly. Python 3.11 or later is sufficient for these commands; the full research environment is needed only for reproducing the analyses.

The interface presents continuous profiles first, with separate views for the tactical map, learned structure, mining evidence and source scope. Unsupported cross-provider comparisons and mismatched model units return explicit errors. Profile intervals that were not estimated remain labeled accordingly. Clean-environment verification exercised eight commands using the release alone; ten offline browser paths checked filtering, exports, numerical agreement, missing states and responsive layout without external requests. Provider records and tracking traces are obtained separately under their original terms [D01, D02, D03].

---

## References (1 of 2)

The references identify the source versions used in this study. R01 provides a public abstract; R07 provides a bibliographic record and author code; AP02 identifies a recording whose complete speech is unverified. Other entries provide readable papers, secondary text or official resources. Access scope and locations were documented on December 9, 2026 in reference_access.csv.

[AP02] Yingsun__ (third-party uploader); speech attributed to Angry Paul (2022). Angry Paul March 20 livestream, part 2 [translated title]. Bilibili recording uploaded 2022-03-20. https://www.bilibili.com/video/BV1A3411p7ad/

[AP04] Salvatore-zz (2024). If Guardiola opened a database company in China [translated title]. MoTianLun secondary interpretation. https://www.modb.pro/db/1820680570255458304

[R01] Adam Hewitt; Grace Greenham; Kevin Norton (2016). Game style in soccer: what is it and can we quantify it?. International Journal of Performance Analysis in Sport 16, 355-372. https://www.tandfonline.com/doi/abs/10.1080/24748668.2016.11868892

[R02] Javier Fernandez-Navarro; Luis Fradua; Asier Zubillaga; Paul R. Ford; Allistair P. McRobert (2016). Attacking and defensive styles of play in soccer: analysis of Spanish and English elite teams. Journal of Sports Sciences 34(24), 2195-2204. https://researchonline.ljmu.ac.uk/id/eprint/3791/

[R03] Stuart Gollan; Clint Bellenger; Kevin Norton (2020). Contextual Factors Impact Styles of Play in the English Premier League. Journal of Sports Science and Medicine 19, 78-83. https://www.jssm.org/hf.php?id=jssm-19-78.xml

[R04] Laszlo Gyarmati; Haewoon Kwak; Pablo Rodriguez (2014). Searching for a Unique Style in Soccer. KDD Workshop on Large-Scale Sports Analytics; arXiv:1409.0308. https://arxiv.org/abs/1409.0308

[R05] Tom Decroos; Jan Van Haaren; Jesse Davis (2018). Automatic Discovery of Tactics in Spatio-Temporal Soccer Match Data. ACM SIGKDD 2018, 223-232. https://people.cs.kuleuven.be/~jesse.davis/decroos-kdd18.pdf

[R06] Tom Decroos; Maaike Van Roy; Jesse Davis (2020). SoccerMix: Representing Soccer Actions with Mixture Models. ECML PKDD 2020; proceedings published 2021, 459-474. https://tomdecroos.github.io/reports/ecml_2020.pdf

[R07] Jeroen Clijmans; Maaike Van Roy; Jesse Davis (2022). Looking Beyond the Past: Analyzing the Intrinsic Playing Style of Soccer Teams. ECML PKDD 2022; proceedings 370-385. https://mlanthology.org/ecmlpkdd/2022/clijmans2022ecmlpkdd-looking/ Bibliographic record; author implementation: https://github.com/JeroenClijmans/MarkovSoccer. Former paper PDF unavailable.

[R08] Pascal Bauer; Gabriel Anzer (2021). Data-driven detection of counterpressing in professional football. Data Mining and Knowledge Discovery 35, 2009-2049. https://link.springer.com/article/10.1007/s10618-021-00763-7

---

## References (2 of 2)

[R09] Vanja Misuric-Ramljak; Michel van de Velden (2026). Identifying playing styles in football using topic modeling. Journal of Quantitative Analysis in Sports 22(3), 325-335. https://www.degruyterbrill.com/document/doi/10.1515/jqas-2025-0154/html

[R10] Jesse Davis; Lotte Bransen; Laurens Devos; Arne Jaspers; Wannes Meert; Pieter Robberechts; Jan Van Haaren; Maaike Van Roy (2024). Methodology and evaluation in sports analytics: challenges, approaches, and lessons learned. Machine Learning 113, 6977-7010. https://lirias.kuleuven.be/retrieve/179dd2ff-3aff-46da-bd23-7041e4baef3f

[R11] Zhe Wang et al. (2024). TacticAI: an AI assistant for football tactics. Nature Communications 15, 1906. https://www.nature.com/articles/s41467-024-45965-x Author preprint (2023): https://arxiv.org/abs/2310.10553.

[R12] Spyridon Plakias et al. (2023). Identifying Soccer Teams' Styles of Play: A Scoping and Critical Review. Journal of Functional Morphology and Kinesiology 8(2), 39. https://pmc.ncbi.nlm.nih.gov/articles/PMC10123610/

[D01] Luca Pappalardo; Paolo Cintia; Alessio Rossi; Emanuele Massucco; Paolo Ferragina; Dino Pedreschi; Fosca Giannotti (2019). A public data set of spatio-temporal match events in soccer competitions. Scientific Data 6, 236. https://pmc.ncbi.nlm.nih.gov/articles/PMC6817871/

[D02] Hudl StatsBomb (ongoing). StatsBomb Open Data. Official GitHub repository. https://github.com/hudl/open-data

[D03] Metrica Sports (ongoing). Metrica Sports Sample Data. Official GitHub repository. https://github.com/metrica-sports/sample-data

[I01] FIFA High Performance and Football Performance Analysis and Insights (2022). Enhanced Football Intelligence Explanation Document. FIFA official document dated 2022-10-11. https://www.fifatrainingcentre.com/media/native/world-cup-2022/Enhanced%20Football%20Intelligence%20EN.pdf

[I02] Noureddine Boubou; FIFA Training Centre (2022). Noureddine Boubou: Instilling a counter-pressing mind. FIFA Training Centre session dated 2022-07-12. https://www.fifatrainingcentre.com/en/practice/elite-sessions/transition-to-defending/counter-pressing.php

[S01] Phil Rober / UEFA (2014). Alonso adds to Bayern's Spanish influx. UEFA official report dated 2014-08-29. https://www.uefa.com/uefachampionsleague/news/0218-0e8bf56d7797-7ebf54c26d66-1000--alonso-adds-to-bayern-s-spanish-influx/

[AI01] OpenAI (2026). Codex (AI-assisted research, code and writing). Research, programming, analysis and writing assistance; usage described in Section 10.4. https://openai.com/codex/

![StatsBomb attribution](../../assets/statsbomb-logo.png)

StatsBomb open data are used for this research under the provider's published terms. The pinned source commit is 4b73468fc5b0f1950f9f66fada70ad3a4f9327cb; Metrica sample data are pinned at e706dd506b360d69d9d123d5b8026e7294b13996. Wyscout acquisition versions and file hashes are recorded in the repository's source manifests. Public availability does not remove provider conditions, and no permission to redistribute raw records is inferred.

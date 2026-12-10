# tacticmap: Modeling Football Tactical Style from Event Data

Yifei Xu | SI 671: Data Mining Methods and Applications | December 9, 2026

## Abstract

Can football tactics be represented by measurable parameters without turning familiar coaching labels into assumed ground truth? This project builds contextual team profiles from open event data and tests their temporal stability, discrete structure and predictive information. Two complete English league seasons provide twenty clubs each; additional historical spells support qualified comparisons. Sixteen observables cover passing, progression, attacking opportunities and recorded defensive activity. Ward clustering and k-means are evaluated before and after possession/context adjustment, while multinomial logistic regression and random forests test twenty-class club recognition against a two-feature baseline.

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

The contribution is an evaluated chain from source concepts to observables, conditional structure discovery and supervised repeatability. It applies established algorithms to a football modeling question; it does not claim a new clustering or classification algorithm. RQ5 is explicitly conditional and appears in Appendix B.

---

## 2. Sources, prior findings and model choices

### 2.1 The principal tactical material

The project began from the four-school account associated with Angry Paul. The currently readable textual source is Salvatore-zz's secondary article [AP04], which credits the commentator and describes attacking intent alongside the location of defensive recovery. It associates Guardiola, Klopp, Mourinho and Wenger with the resulting four combinations. These expectations motivate inspection; they are not labels used to train the algorithms or authenticated wording from the original speaker.

The earlier indexed repost could not be opened in either HTTPS checks or Chrome and has been removed from the active bibliography. Its historical passage codes remain discovery notes, not independently recheckable primary evidence. A Bilibili recording page and its metadata are accessible [AP02], but complete speech and equivalence to the original explanation have not been verified. The report therefore uses "attributed framework" and clearly identifies its current textual basis as secondary. Recovering and independently coding the complete original material remains necessary for a stronger theoretical claim.

### 2.2 What earlier work establishes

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

For the original quadrants, attack is the equal-weight mean of training-standardized quick progression and transition-shot share, centered at the v1 cutoff; defense is recorded defensive-action height relative to its fixed cutoff. A revised sensitivity uses only quick progression. These summaries do not literally estimate organized attacking intent or the back line's position.

An event table records where a tackle or interception happened, not where all eleven players stood. It cannot identify compactness, line height, man-marking rules or pressing triggers without additional evidence. The separate dictionary of 56 candidate controls is a requirements/evidence interface. Unsupported coefficients remain null; it is not a fitted 56-parameter policy. Only the two anonymous controls in Appendix B actually execute in the current movement prototype.

---

## 5. Data-mining methods and evaluation

### 5.1 Temporal stability and nuisance adjustment

For RQ1, pooled profiles of all twenty clubs are compared across the original training/later periods and across chronological halves. Pearson and Spearman correlations are retained; 2,000 club-profile bootstraps provide descriptive intervals. The correlations mix measurement variation with genuine change and are not pure test-retest reliability. Opportunity counts and possession associations accompany them.

For each feature j other than possession, fit OLS with an intercept on training units: x_ij = a_j + b_j' c_i + e_ij. The primary context c is possession; a sensitivity adds pre-match opponent points per game and home venue. Training medians handle missing targets/context. Adjusted features are residuals, standardized using training parameters; possession itself is excluded, leaving fifteen features. Clustering fits this model to twenty training club means. Classification fits it to training team-match rows, including separately within every inner fold.

The preserved first pass adjusted match rows before club aggregation. This can remove a within-match association while retaining a between-club one. The later unit-aligned analysis is a documented retrospective correction. Residual orthogonality to possession at the fitting unit is algebraic, not proof of "true style." Possession can itself be an important tactical choice, so both raw and adjusted results are shown.

### 5.2 Unsupervised discovery (RQ2)

Compare Ward/Euclidean and seeded k-means (twenty initializations) on raw sixteen-feature and two adjusted fifteen-feature representations. Candidate K ranges from two to six, with at least two clubs per group. Select the largest training silhouette, preferring smaller K within 0.01. Neither expected coach labels nor later classification accuracy selects K. Medoids provide interpretable representative club profiles.

One hundred joint-fixture bootstraps refit aggregation, nuisance regression, scaling, K selection and medoids. Adjusted Rand index (ARI) compares prototype-induced group assignments on the reference profiles. It measures stability of this procedure, not agreement with expert tactical labels. A regularized Ledoit-Wolf Gaussian null generates twenty-profile samples and repeats scaling and best-K selection. Two hundred attempts yield 197-200 feasible Ward replicates. The tail diagnostic asks whether the observed selected silhouette is unusual under a unimodal elliptical reference; it is not a universal test for tactical schools.

### 5.3 Supervised repeatability (RQ4)

Predict twenty club identities from a single team-match row. The baseline contains possession and forward-pass share. Compare raw and adjusted features using multinomial logistic regression (C=0.1, 1, 10) and 300-tree random forests (depth 5 or unrestricted; minimum leaf 3 or 8). Three expanding inner splits train on the first 40%, 60% and 80% of training fixtures and validate on the following 20%. Every transformation is refitted inside each fold. Mean accuracy selects settings; declared order breaks ties.

Evaluate once per fitted model on the same 228 later rows. Accuracy is primary; balanced accuracy, macro-F1 and log loss are secondary. Two thousand paired fixture bootstraps estimate accuracy differences; 10,000 fixture sign flips give diagnostics. A supplementary Holm correction covers twelve learner/representation/provider contrasts. Twenty paired-fixture permutations of individual features or complete feature families probe fixed-model sensitivity. Correlation can distribute importance across features; drops are not causal effects.

**Exploratory boundary.** The author had reviewed v1 later-period results before this revision. Training-only fitting avoids direct fitting leakage, but revised representations and analyses are retrospective. These are not fresh confirmatory tests; a separately reserved season is needed.

---

## 6. Results: measurement and conditional structure

### 6.1 Which indicators repeat? (RQ1)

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

### 6.2 Do stable groups survive adjustment? (RQ2)

| Provider | Representation | K | Silhouette | Median ARI | Null diag. |
| --- | --- | --- | --- | --- | --- |
| Wy | Raw | 2 | 0.448 | 1.000 | 0.020 |
| Wy | Possession | 2 | 0.155 | 0.197 | 0.483 |
| Wy | Context | 3 | 0.163 | 0.155 | 0.462 |
| SB | Raw | 2 | 0.282 | 0.800 | 0.076 |
| SB | Possession | 2 | 0.234 | 0.216 | 0.114 |
| SB | Context | 2 | 0.202 | 0.055 | 0.226 |

Table 4. Ward results on twenty training club means. Null values are approximate Gaussian geometry diagnostics.

Raw Ward groups are stable but strongly associated with possession (eta-squared 0.775 Wyscout; 0.609 StatsBomb). After possession adjustment, silhouette falls and median ARI is about 0.20 in both leagues; tenth-percentile ARI is slightly negative. The context sensitivity is also unstable. K-means does not rescue a strong common conditional partition. At twenty clubs per league, weak structure and limited power are both plausible explanations. The data do not justify naming these groups universal tactical schools. Full algorithm diagnostics, including k-means and the first-pass unit mismatch, appear on page 11.

---

## 7. Results: incremental match-level information (RQ4)

![classification](figures/classification.png)

Figure 1. Club-recognition accuracy with 95% fixture-bootstrap intervals; twenty classes and 228 later team rows per provider. Baseline uses possession and forward-pass share. Each representation is tuned on training folds only. Source: the two revision classification tables; all model metrics are on page 11.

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

## 8. What happens to the four-quadrant account?

The original held-out display has two complete point-sign agreements (Guardiola and Klopp), one attack-only agreement (Wenger), and Mourinho's opposed attack sign with defense exactly on the boundary. All four cases remain interval-uncertain. This is more informative than treating all uncertain cases as identical or counting a boundary point as a deep-defense label.

| Coach: expected | H | F | R | P |
| --- | --- | --- | --- | --- |
| Guardiola: organized / high | A / A | O / A | O / A | O / A |
| Klopp: transition / high | A / A | A / A | A / A | O / A |
| Mourinho: transition / deep | O / B | A / O | A / O | A / O |
| Wenger: organized / deep | A / O | A / O | O / O | A / A |

Table 6. Point-sign agreement with each attributed expectation; cells give attack/defense. H = v1 holdout; F = full season with the same original formula and cutoffs; R = recovery-only full-season axes; P = possession-adjusted full-season axes. A = agreement, O = opposed, B = exact boundary. These are sign summaries, not interval support or theory probabilities.

Increasing the sample while retaining the original definition does not settle the attack labels. Full-season attack estimates are Guardiola 0.175 [-0.080, 0.428], Klopp 0.095 [-0.139, 0.293], Mourinho 0.027 [-0.209, 0.255] and Wenger -0.073 [-0.233, 0.063]. Every interval crosses zero. City changes sign from its negative later-period point. A separate pooled-training-cutoff sensitivity is preserved; changing the measure or cutoff must not be called a pure sample-size improvement.

![quadrants](figures/quadrants.png)

Figure 2. Full-season descriptive profiles for all twenty Wyscout clubs (gray), with verified-coach overlays (colored). Axes are centered at training-club reference medians and scaled in training-club units. The left panel changes to recovery-only attack; the right conditions on possession. No full-season point is reused as predictive holdout evidence. Intervals are reported in the text/source tables rather than hidden by the scatter.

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

### 9.2 Same-provider core pairs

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

Reserve a new season before revising the representation again, then test the stability and predictive contribution of the same passing dimensions. Obtain complete principal recordings and independently coded passages, followed by expert-labeled transition/pressing attempts to assess construct validity. Use repeated coach-linked tracking to estimate off-ball organization and distinguish attempts from outcomes. A sequence-based model, such as chain/topic or state-transition descriptions [R07, R09], is a targeted extension if aggregate profiles miss that structure. Any controller revision needs training-only selection and genuinely new trajectory validation.

### 10.3 Deliverable inspection and the software handoff

The current research artifact is the repository at https://github.com/Lucktaken/tacticmap. Inspect this report's editable manuscript, the CSV tables under reports/revision_v2, and docs/reproduction.md for the full research workflow. The report build command is `python scripts/build_stage1_report.py` in the pinned environment. It reads existing accepted outputs and performs no model fitting. The report evidence manifest records its inputs and hashes.

The Stage 2 deliverable is pending: a small offline profile explorer with raw/adjusted comparisons, uncertainty, missing/support states and provider checks. Its contract is docs/software_stage2.md. Its interface must preserve provider, season, coaching subset, population, period, representation, aggregation and model version. Club-profile medoids cannot classify single matches; the old v1 support threshold cannot be reused for v2 or a new season. Final run commands and screenshots will be added only after that interface works. Teaching-team repository access must be checked or a directly uploaded bundle supplied before submission.

### 10.4 Contributions and AI attribution

This is an individual project by Yifei Xu. OpenAI Codex [AI01] assisted with source discovery, extraction, code, preparation, experiments, diagnostics, figures and drafting. No independent expert annotation is claimed. The author remains responsible for claims, citations and submission. This version awaits author review; it has not been submitted to Canvas.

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

The initial Wyscout match-adjusted clustering retained a PC1-possession correlation of 0.730 after aggregation. The club-unit nuisance fit makes that linear association approximately zero at the fitted unit by construction. The first-pass diagnostics remain archived alongside the aligned sensitivity. This change addresses the estimand mismatch and does not create a fresh holdout. Prototype assignment fidelity is an in-reference approximation, not unseen-season accuracy; all candidates and bootstrap draws remain available.

---

## Appendix B. Conditional movement experiment (RQ5)

Metrica's anonymous synchronized sample tracking [D03] supplies two 25 Hz games on a 105 by 68 m pitch. The locked prototype calibrates on game 1 and evaluates on game 2. Eligibility requires an opposing recovery within two seconds of a loss, a continuous five-second interval without a shot, foul, restart or out-of-play interruption, visible eleven-player teams, a shared period and six-second segment separation. This leaves 82 of 257 candidate losses for training and 71 of 233 for testing.

The mechanism moves two nearest outfield defenders toward an extrapolated carrier, while the others retreat toward a target eight meters back. It uses a 0.2-second step, a 0.4-second velocity history, 7 m/s maximum speed and 0.5 velocity smoothing. The carrier follows its initial constant velocity inside pitch bounds; no future observed ball location is fed to the controller. The first-listed goalkeeper assumption is excluded from trajectory error. These choices deliberately restrict what the experiment can claim.

Training searches pursuit duration {0, 1, 2, 3, 5} seconds and recovery urgency {0.25, 0.5, 0.75, 1}. Minimum training average displacement error (ADE) selects duration 1 and urgency 0.25, with a declared simplicity rule for ties within 0.01 m. Urgency is at the grid boundary. This identifies a winner among tested settings, not a well-identified behavioral coefficient or an interior optimum.

| Controller | ADE (m) | FDE (m) | Occupancy JS |
| --- | --- | --- | --- |
| calibrated counterpress retreat | 5.084 | 9.646 | 0.278 |
| constant velocity | 5.585 | 12.820 | 0.272 |
| retreat to shape | 6.368 | 10.029 | 0.302 |

Table B1. Game-2 trajectory results. ADE and final displacement error (FDE) are meters; occupancy is Jensen-Shannon distance. Lower is better for these three metrics. Each interval below resamples the 71 eligible segments conditionally within this one held-out game.

Calibrated minus retreat ADE is -1.284 [-1.512, -1.069] m. Against constant velocity it is -0.502 [-1.043, 0.074] m, so the ADE advantage remains uncertain. FDE improves against constant velocity by -3.174 [-4.409, -1.863] m, while occupancy is worse at the point level (0.278 versus 0.272). There is no claim of superiority on every metric, game-level population inference or transfer to a named coach. Grid expansion and evaluation on new trajectories are prerequisites for further calibration claims.

## Appendix C. Evidence and reproducibility audit

Source review depth is recorded in data/reference_catalog.csv: R01/R02/R04 support abstract-level claims, R05 selected introductory text, R06 selected methods, R08/R09 selected methods, and R10 selected validity/evaluation sections. R07 now links to a public bibliographic record and the author's explanatory code repository; the old paper PDF is unavailable. AP02 supplies page metadata only. The earlier seven-claim material ledger is retained as a historical discovery record, not verified primary evidence. Current access scope is recorded in reference_access.csv.

The report's evidence_manifest.json maps every generated table/figure to its input files and SHA-256 hashes. Protocols, splits and seed 1671 are retained. The v1 proposal, feature/model locks, archived PDF and video remain unchanged and checksum-checked. Accepted derived outputs and separate persistent backups preserve important data; raw provider records are not redistributed in this report. StatsBomb attribution and branding accompany the report [D02]. Stage 1 produces this PDF and source; Stage 2 supplies inspectable software, and Stage 3 supplies the separate five-minute video. Report approval and actual submission/access checks remain pending.

---

## References (1 of 2)

All 21 active reference entry points were checked on December 9, 2026, using normal HTTPS retrieval or Chrome. Access scope differs: R01 has a public abstract; R07 has a bibliographic record and author code; AP02 has an accessible recording page, without verified playback/full speech. Other entries provide readable papers, secondary text or official resources. Browser checks distinguished real content from automated challenge responses. The failed repost is excluded; reference_access.csv retains its audit trail. This check does not guarantee future availability or subscription-free full text for every entry.

[AP02] Yingsun__ (third-party uploader); speech attributed to Angry Paul (2022). Angry Paul March 20 livestream, part 2 [translated title]. Bilibili recording uploaded 2022-03-20. https://www.bilibili.com/video/BV1A3411p7ad/

[AP04] Salvatore-zz (2024). If Guardiola opened a database company in China [translated title]. MoTianLun secondary interpretation. https://www.modb.pro/db/1820680570255458304

[R01] Adam Hewitt; Grace Greenham; Kevin Norton (2016). Game style in soccer: what is it and can we quantify it?. International Journal of Performance Analysis in Sport 16, 355-372. https://www.tandfonline.com/doi/abs/10.1080/24748668.2016.11868892

[R02] Javier Fernandez-Navarro; Luis Fradua; Asier Zubillaga; Paul R. Ford; Allistair P. McRobert (2016). Attacking and defensive styles of play in soccer: analysis of Spanish and English elite teams. Journal of Sports Sciences 34(24), 2195-2204. https://researchonline.ljmu.ac.uk/id/eprint/3791/

[R03] Stuart Gollan; Clint Bellenger; Kevin Norton (2020). Contextual Factors Impact Styles of Play in the English Premier League. Journal of Sports Science and Medicine 19, 78-83. https://www.jssm.org/hf.php?id=jssm-19-78.xml

[R04] Laszlo Gyarmati; Haewoon Kwak; Pablo Rodriguez (2014). Searching for a Unique Style in Soccer. KDD Workshop on Large-Scale Sports Analytics; arXiv:1409.0308. https://arxiv.org/abs/1409.0308

[R05] Tom Decroos; Jan Van Haaren; Jesse Davis (2018). Automatic Discovery of Tactics in Spatio-Temporal Soccer Match Data. ACM SIGKDD 2018, 223-232. https://people.cs.kuleuven.be/~jesse.davis/decroos-kdd18.pdf

[R06] Tom Decroos; Maaike Van Roy; Jesse Davis (2020). SoccerMix: Representing Soccer Actions with Mixture Models. ECML PKDD 2020; proceedings published 2021, 459-474. https://tomdecroos.github.io/reports/ecml_2020.pdf

[R07] Jeroen Clijmans; Maaike Van Roy; Jesse Davis (2022). Looking Beyond the Past: Analyzing the Intrinsic Playing Style of Soccer Teams. ECML PKDD 2022; proceedings 370-385. https://mlanthology.org/ecmlpkdd/2022/clijmans2022ecmlpkdd-looking/ Public record; author implementation: https://github.com/JeroenClijmans/MarkovSoccer. Old paper PDF unavailable.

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

[AI01] OpenAI (2026). Codex (AI-assisted research, code and writing). Assistance disclosed in Section 10.4; human author responsible for final claims. https://openai.com/codex/ This report was produced with assistance; no unassisted authorship is claimed.

![StatsBomb attribution](../../assets/statsbomb-logo.png)

StatsBomb open data are used for this research under the provider's published terms. The pinned source commit is 4b73468fc5b0f1950f9f66fada70ad3a4f9327cb; Metrica sample data are pinned at e706dd506b360d69d9d123d5b8026e7294b13996. Wyscout acquisition versions and file hashes are recorded in the repository's source manifests. Public availability does not remove provider conditions, and no permission to redistribute raw records is inferred.

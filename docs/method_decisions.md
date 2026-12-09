# Method and scope decisions

Decisions recorded on 2026-12-09 following review of the frozen proposal. These are planning decisions, not fitted results. Implementation must add exact settings and source locators before accessing the holdout.

| ID | Decision | Reason and proposal relationship | Still pending |
|---|---|---|---|
| D001 | Preserve proposal DOCX, PDF and text snapshot | User froze the proposal; changes begin in TODO | Explain substantive deviations in final report |
| D002 | Make team-match hierarchical discovery, saved training prototypes and contextual spell distributions explicit | Makes the proposal's feature representation and clustering model reproducible and usable on unseen records | Source/field review; distance/linkage; training selection rule; rejection thresholds |
| D003 | Add seeded k-means as an algorithm comparator and predeclared feature-family ablations | Review identified insufficient specificity in algorithm evaluation; extends the evaluation plan without changing the frozen proposal | Exact fair comparison and resampling protocol before training comparisons |
| D004 | Treat same-coach cross-spell and documented professional-tie comparisons as RQ3 core P0 | RQ3 was called core while all historical implementation was P1 | Acquire at least one eligible pair for each relation; expand toward 8 to 12 profiles under P1 |
| D005 | Evaluate construct correspondence, discovery stability, generalization and behavioral fidelity separately | Prevents proxy agreement or stable clustering being mistaken for validation of tactical intent or an executable policy | Material coding, training pilot, reproducible experiments |
| D006 | Retain conditional local simulation, with an evidence-linked behavioral parameter specification required in the core | Matches the proposal's simulation/data boundary and the ultimate executable-tactics objective | Spatial-data feasibility and calibrated mechanism implementation |
| D007 | Do not reduce core scope solely because of workload | User explicitly excluded workload as a quality criterion | Track actual deadline separately and report unresolved RQs honestly |
| D008 | Declare executable feature, clustering, comparison, parity and cohort settings in `configs/model_protocol.json` and `configs/cohorts.json` before fitting | Operational details supplement the frozen proposal; numerical screening values are engineering choices, not source definitions | Execute training-only selection, then freeze before holdout evaluation |
| D009 | Use a same-match World Cup 2018 comparison to assess provider effects; retain separate provider references unless all retained features pass the declared screen | Historical samples should not inherit England 2017 cutoffs solely because column names match | Pair matches/teams and report feature-specific agreement and bias |
| D010 | Reconcile extra-time score metadata and missing scoring-action tags explicitly | Two World Cup metadata scores are regulation-only; one England goal is present only on the keeper event | Keep keeper-inferred score changes flagged without inventing a shot; verify all final scores |

Every later change should record its source or engineering rationale, affected RQ/features, decision date, author, and whether training/holdout results had been inspected. Numeric choices in the original configuration remain proposed until reviewed; do not attribute them to literature without an exact supporting passage.

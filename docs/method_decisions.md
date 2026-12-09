# Method and scope decisions

Decisions recorded on 2026-12-09 following review of the frozen proposal. D001-D011 document the pre-evaluation design and reconstruction corrections. D012-D014 record implementation/reporting outcomes after evaluation; they do not retune the frozen model.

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
| D011 | Refine sparse-event control after inspecting training sequences: exclude unqualified touches, keep duels contested, and identify restart/period censoring | A high-field touch immediately followed by the ball leaving play did not establish controlled possession; a pure goalkeeper-time-window rule also duplicated delayed annotations | Regression checks plus full rebuild before fitting; the pilot is AI-assisted event-log inspection, not independent expert/video validation |

Every later change should record its source or engineering rationale, affected RQ/features, decision date, author, and whether training/holdout results had been inspected. Numeric choices in the original configuration remain proposed until reviewed; do not attribute them to literature without an exact supporting passage.

## Evaluation and release record

| ID | Date / author / access state | Decision and evidence | RQ / consequence |
|---|---|---|---|
| D012 | 2026-12-09 / Yifei Xu project, Codex-assisted / holdout inspected | Retain separate provider references after only five of 16 indicators pass the predeclared World Cup screen. Preserve four uncertain quadrant cases and paired full-versus-baseline intervals crossing zero. No threshold, cohort or K retuning. | RQ2-RQ4; report uncertainty and source effects rather than force expected schools or superiority. |
| D013 | 2026-12-09 / Codex-assisted / tracking evaluation inspected | Execute the predeclared two-control mechanism on anonymous Metrica trajectories. Report improvement over fixed retreat, uncertain ADE advantage over constant velocity, and no occupancy superiority. Parameter specification has 56 candidates but only two consumed/calibrated controls. | RQ1/RQ5; no learned named-coach transfer, full-match simulation or uniquely identified true policy. |
| D014 | 2026-12-09 / Codex-assisted / all reported outcomes inspected | Publish result-generated PDF, five-minute synthetic-narration walkthrough, captions, frozen model export and provenance appendix. Independently rebuild numerical stages from raw evidence in a clean clone/environment. Preserve sources/results with checksum-verified backup and actual restore checks. | All RQs; research release remains distinct from author review and Canvas submission. |

Reconstruction bug fixes occurred before the primary fit. The post-evaluation changes add summaries, documentation, figure-label spacing and inference packaging; model/protocol/cohort/input hashes remain unchanged. The proposal files remain unchanged.

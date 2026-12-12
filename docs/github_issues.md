# GitHub issue map

Updated on 2026-12-11. Research issues #1-#13 are closed after the author merged the accepted revision in PR18. Report #19 is accepted through PR22; software #20 is accepted and merged through PR23. Presentation materials are prepared separately under #21; the author records the final video. Parent #14 remains open for final submission. GitHub-facing content is English. See [TODO](../TODO.md), [model contract](model_contract.md), and the historical [machine-readable research packages](issue_plan.json).

| Current stage | Issue | Dependency and acceptance |
|---|---|---|
| Report | [#19](https://github.com/Lucktaken/tacticmap/issues/19) | Accepted and merged by the author through PR22; software instructions synchronized separately |
| Software deliverable | [#20](https://github.com/Lucktaken/tacticmap/issues/20) | Author accepted and merged PR23; complete |
| Five-minute video | [#21](https://github.com/Lucktaken/tacticmap/issues/21) | Slides/script/actions prepared in a separate PR; actual author recording, video review and separate Canvas assignment remain open; report frozen |
| Submission tracker | [#14](https://github.com/Lucktaken/tacticmap/issues/14) | All three stages, instructor access and actual submission receipts |

The report requirement is 10-15 pages. The supplied guide gives December 11, 2026, 11:59 p.m. Eastern. Research completion, report production, author acceptance and Canvas submission are distinct states.

## Historical research work packages

| Work package | GitHub issue | Priority | Milestone | RQs | Prerequisites |
|---|---|---|---|---|---|
| MAT-01 | [#1 [M0A][P0] Verify Angry Paul source provenance and code located tactical claims](https://github.com/Lucktaken/tacticmap/issues/1) | P0 | M0A - Sources and research basis | RQ1, RQ2 | Independent |
| LIT-01 | [#2 [M0A][P0] Review prior methods, map constructs, and pilot sequence coding](https://github.com/Lucktaken/tacticmap/issues/2) | P0 | M0A - Sources and research basis | RQ1, RQ2, RQ4 | [#1](https://github.com/Lucktaken/tacticmap/issues/1), [#4](https://github.com/Lucktaken/tacticmap/issues/4) |
| DATA-01 | [#3 [M1][P0] Acquire Wyscout reference data and audit matches and coaching spells](https://github.com/Lucktaken/tacticmap/issues/3) | P0 | M1 - Data and event adapters | RQ1, RQ3, RQ4 | Independent |
| DATA-02 | [#4 [M1][P0] Normalize events and reconstruct possession and transition sequences](https://github.com/Lucktaken/tacticmap/issues/4) | P0 | M1 - Data and event adapters | RQ1, RQ4 | [#3](https://github.com/Lucktaken/tacticmap/issues/3) |
| MODEL-01 | [#5 [M2][P0] Build tactical features and freeze training splits and model interfaces](https://github.com/Lucktaken/tacticmap/issues/5) | P0 | M2 - Representation and parameters | RQ1, RQ4 | [#2](https://github.com/Lucktaken/tacticmap/issues/2), [#4](https://github.com/Lucktaken/tacticmap/issues/4) |
| MODEL-02 | [#6 [M3][P0] Fit hierarchical style discovery and training prototypes](https://github.com/Lucktaken/tacticmap/issues/6) | P0 | M3 - Model discovery and validation | RQ2, RQ3, RQ4 | [#5](https://github.com/Lucktaken/tacticmap/issues/5) |
| EVAL-01 | [#7 [M3][P0] Compare algorithms and run feature ablations and discovery stability](https://github.com/Lucktaken/tacticmap/issues/7) | P0 | M3 - Model discovery and validation | RQ2, RQ4 | [#6](https://github.com/Lucktaken/tacticmap/issues/6) |
| EVAL-02 | [#8 [M3][P0] Assess quadrant correspondence and tactical construct validity](https://github.com/Lucktaken/tacticmap/issues/8) | P0 | M3 - Model discovery and validation | RQ1, RQ2 | [#1](https://github.com/Lucktaken/tacticmap/issues/1), [#2](https://github.com/Lucktaken/tacticmap/issues/2), [#5](https://github.com/Lucktaken/tacticmap/issues/5) |
| CASE-01 | [#9 [M3][P0] Complete core cross-spell and coaching-relationship comparisons](https://github.com/Lucktaken/tacticmap/issues/9) | P0 | M3 - Model discovery and validation | RQ3 | [#3](https://github.com/Lucktaken/tacticmap/issues/3), [#5](https://github.com/Lucktaken/tacticmap/issues/5), [#6](https://github.com/Lucktaken/tacticmap/issues/6) |
| CASE-02 | [#10 [M3][P1] Expand historical and successor coverage toward 8-12 profiles](https://github.com/Lucktaken/tacticmap/issues/10) | P1 | M3 - Model discovery and validation | RQ3 | [#9](https://github.com/Lucktaken/tacticmap/issues/9) |
| PARAM-01 | [#11 [M2][P0] Specify evidence-linked tactical parameters and behavioral interfaces](https://github.com/Lucktaken/tacticmap/issues/11) | P0 | M2 - Representation and parameters | RQ1, RQ5 | [#2](https://github.com/Lucktaken/tacticmap/issues/2), [#5](https://github.com/Lucktaken/tacticmap/issues/5) |
| EVAL-03 | [#12 [M3][P0] Run frozen holdout, context, uncertainty, and sensitivity evaluation](https://github.com/Lucktaken/tacticmap/issues/12) | P0 | M3 - Model discovery and validation | RQ2, RQ3, RQ4 | [#7](https://github.com/Lucktaken/tacticmap/issues/7), [#8](https://github.com/Lucktaken/tacticmap/issues/8), [#9](https://github.com/Lucktaken/tacticmap/issues/9) |
| SIM-01 | [#13 [M5][P2] Verify spatial evidence and implement local defensive-transition simulation](https://github.com/Lucktaken/tacticmap/issues/13) | P2 | M5 - Local behavioral validation | RQ5 | [#11](https://github.com/Lucktaken/tacticmap/issues/11), [#6](https://github.com/Lucktaken/tacticmap/issues/6) |
| DELIV-01 | [#14 [M4][P0] Deliver reproducible software, RQ report, attribution audit, and presentation](https://github.com/Lucktaken/tacticmap/issues/14) | P0 | M4 - Reproduction and final deliverables | RQ1, RQ2, RQ3, RQ4 | [#7](https://github.com/Lucktaken/tacticmap/issues/7), [#8](https://github.com/Lucktaken/tacticmap/issues/8), [#9](https://github.com/Lucktaken/tacticmap/issues/9), [#11](https://github.com/Lucktaken/tacticmap/issues/11), [#12](https://github.com/Lucktaken/tacticmap/issues/12) |

The core sequence is materials/data → representation → fitted discovery → comparative and construct evaluation → frozen holdout → reproducible delivery. Core RQ3 case work and behavioral parameter specification have explicit acceptance criteria. Historical expansion (P1) and evidence-conditional simulation (P2) are separately tracked.

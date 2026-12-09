# Evidence and prior-work audit

Audit date: 2026-12-09, America/New_York. This supplements implementation planning and does not modify the frozen proposal. See [TODO](../TODO.md), the [source catalog](../data/reference_catalog.csv), and the [bibliography](references.bib). Being listed is not equivalent to full-text review or successful reproduction.

## Identified gap

The proposal cited four sources: an attributed Angry Paul repost, the Wyscout paper, StatsBomb Open Data, and TacSIm. These supported motivation, data candidates, and a simulation direction but did not establish a complete related-work comparison or a concept-to-measurement evidence chain.

The first-pass catalog contains 22 entries: three principal-material leads, thirteen research works, four data sources, and two FIFA materials. Search and selective reading are not a systematic review. Cite sources because they support specific claims rather than to increase the bibliography count.

Searches covered game style, attacking/defensive styles, counterpressing, tactical discovery, topic modeling, tactical imitation, and the commentator's Chinese name and school terminology. We followed original papers, institutional definitions, official repositories, and material leads. Read-status fields distinguish abstract review, selected sections, indexed text, and metadata-only leads.

## Principal materials and provenance

| ID | Material | Actual review | Unresolved |
|---|---|---|---|
| AP01 | [Modern football's four tactical schools, attributed repost](https://tcbd8888.cn/tiyuzixun/9589.html) | Indexed passages reviewed; direct page unavailable; repost dated 2025-05-19 | Original publication, original theory date, and equivalence to a recording |
| AP02 | [Angry Paul March 20 livestream, part 2](https://www.bilibili.com/video/BV1A3411p7ad/) | Live page title, third-party uploader, recording tag and 2022-03-20 upload date checked | Full speech, completeness, provenance and actual timestamps |
| AP03 | [Single pivot and the Wenger school clip](https://www.bilibili.com/video/BV16jTPeaEGL/) | Indexed title/uploader/date only | Speech content and original context; the title proves no tactical claim |

The indexed AP01 text distinguishes attacking organization/transition and defensive recovery focus, including a distinction between intention and recorded actions. The named-school mapping is provisionally the framework presented by that attributed repost. Its account of intellectual origins and an unspecified German transition-time study require separate verification.

Principal-material work must recover the author's intended concepts, not derive them from coach stereotypes. Review actual passages or speech before recording paragraph/timestamp locators. If originals remain unavailable, identify the secondary version used and its limits. Do not fabricate timestamps or treat a repost date as the theory's origin date.

## Prior research and implications

| Sources | Reviewed contribution | Implication and boundary |
|---|---|---|
| R01-R03 | Definitions of game style, multidimensional attack/defense analysis, and contextual associations | Define the object and game phase; venue/opponent context matters; studies do not establish four universal coach types |
| R04 | Passing-network motifs, a KDD workshop contribution | Sequence structure is an alternative but narrower representation of style |
| R05 | KDD 2018 discovery of team-specific offensive event sequences | Acknowledge prior interpretable tactical mining; restart examples do not validate every open-play indicator |
| R06-R07 | Mixture representations of actions and Markov descriptions of offensive tendencies | Compare existing representations; observed frequency and inferred tendency differ; paper coverage is not automatically open-data coverage |
| R08 | Expert-labeled counterpress detection with spatial/events evidence | Separate attempt, recovery success and downstream outcomes; study-specific five-/twenty-second windows do not validate our ten-second composite |
| R09 | Topic-model style mixtures on the same Wyscout 2017/18 domestic data | Closest same-data precedent; contribution is material-led mapping and comparison rather than first discovery of event-based style |
| R10 | Sports-analytics methodology and evaluation | Dependencies, model validation and indicator validity require separate treatment; our split ratio and cutoffs are our choices |
| R11 | TacticAI corner models with expert evaluation | Strong task-specific validation example; corner findings do not establish full-match style or simulator realism |
| R12 | Scoping and critical review of playing-style research | Use it to locate original studies; do not present unread original papers as reviewed |
| R13 | TacSIm short-horizon imitation dataset/benchmark | Conditional simulation reference; no local reproduction at this audit; conference acceptance currently follows author metadata |

Exact titles, links, samples, review status, findings and limitations are in the catalog. Before reusing methods, read and locate the actual variables and steps. FIFA I01 separates possession/pressing/block/transition concepts; I02 explains coordinated counterpressing. A training drill's five-second rule is not a universal empirical match threshold, and event-only data cannot implement every spatial definition.

## Data coverage boundaries

| Source | Role | Required audit |
|---|---|---|
| D01 Wyscout | Shared-season event baseline with match/team/player/coach metadata | Actual files, tags, directions, match counts and terms; no continuous all-player tracking |
| D02 Hudl StatsBomb | Selected historical/recent events, lineups and some 360 snapshots | Per-match coverage and schema; snapshots are not continuous tracking |
| D03 Metrica | Aligned tracking/event examples | Anonymous samples support development, not named historical-coach validation |
| D04 SkillCorner | Current README describes ten 2024/25 Australian A-League matches | Pin version, inspect extrapolation/quality and terms; cohort differs from target historical teams |

At this initial audit, raw downloads and historical case counts had not been verified. Later retrievals must be recorded in the download manifest, not silently attributed to this audit.

## Implementation requirements

1. Link each principal claim to a reviewed version/locator, interpretation, observable behavior, candidate measurement, counterexamples and limitations in the claim ledger.
2. Mark ten-second windows, equal component weights, league medians, 70/30 split, 2,000 bootstrap draws and match thresholds as proposed research choices. Justify or revise them before holdout inspection; never tune to desired coach positions.
3. Defensive-event location is not whole-line height; successful recovery is not every pressure attempt; quick progression alone does not establish intended transition preference. Report opportunities and components.
4. Evaluate construct correspondence, temporal stability, discovery stability and behavioral fidelity separately. A single coder may report delayed recoding, not invented inter-rater or expert agreement.
5. Treat the season applicability of expected schools as a hypothesis. Retain mixed, ambiguous, uncertain and contrary cases.
6. Give each simulation control an evidence/estimation status. Uncalibrated controls support a mechanism demonstration, not a verified named-team simulator.

Record implementation changes and proposal deviations in [method_decisions.md](method_decisions.md). Preserve source disagreements and use primary research for empirical claims, actual dataset revisions for coverage claims, and specific commentator materials for the attributed framework.

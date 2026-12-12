# tacticmap: Five-minute speaking script

Author: Yifei Xu. Planned duration: 300 seconds. Spoken words: 500. Narration is recorded by the author.

Read SAY text only. ACTION cues are not spoken. Slides use manual advance and have no build animations.

## Slide 1: Modeling football tactical style from event data

00:00-00:20; 32 spoken words

**SAY**

My project asks whether we can model football tactics with measurable parameters. I built tacticmap to connect coaching ideas with event data, test what those measurements support, and make the results inspectable.

**ACTION**

- 00:00 START with the cover already in full-screen slideshow. Start speaking after the recording begins.
- 00:18 Finish the opening sentence and take a short breath. At 00:20 CLICK once to slide 2.

**Sources**

- Approved report, abstract and Section 1
- https://github.com/Lucktaken/tacticmap

## Slide 2: Can tactical schools survive a measurement test?

00:20-00:55; 57 spoken words

**SAY**

Football fans often describe Guardiola, Klopp, Mourinho and Wenger as different schools. The four-quadrant account attributed to Angry Paul motivated my question, but I treated it as a hypothesis rather than a label set. I asked which measurements repeat, whether groups survive possession adjustment, how profiles differ across coaching spells, and whether richer features add predictive information.

**ACTION**

- 00:20 SAY the first two sentences while the motivation panel is visible.
- 00:38 POINT across RQ1 to RQ4. No build animation or extra click is needed.
- 00:55 CLICK once to slide 3.

**Sources**

- Approved report, Sections 1 and 2.1; RQ table
- AP04: Salvatore-zz (2024), secondary account of Angry Paul; original full speech remains unverified

## Slide 3: Sixteen observables connect the data to mining tasks

00:55-01:45; 91 spoken words

**SAY**

I used open Wyscout and StatsBomb events, including two complete English league seasons with twenty clubs each, plus twelve verified coaching spells. Sixteen observables describe passing, progression and recorded defensive activity. I measured temporal stability and separated pooled descriptions from the club means used for clustering. Ward clustering and k-means test group structure, with possession and context adjustment. Logistic regression and random forests test twenty-class club recognition against a baseline using possession and forward passing. I split matches chronologically, fit transformations only on training data, and resampled whole fixtures for uncertainty.

**ACTION**

- 00:55 POINT at the two provider-season labels, then the 16-observable stage.
- 01:13 POINT to discovery while naming Ward and k-means. Move to prediction while naming logistic regression and forests.
- 01:35 POINT to the chronological split and whole-fixture evaluation line.
- 01:45 CLICK once to slide 4.

**Sources**

- Approved report, Sections 3-5 and Table 2
- Pappalardo et al. (2019), Scientific Data 6:236; Hudl StatsBomb Open Data
- reports/revision_v2/rq_evidence.csv

## Slide 4: Possession adjustment weakens the discrete groups

01:45-02:25; 67 spoken words

**SAY**

Passing indicators are comparatively stable over time. Raw clusters look stable, but they largely separate teams by possession-related dominance. After possession adjustment, median bootstrap agreement drops to about zero point two in both leagues. Another clustering algorithm does not restore strong conditional structure. With only twenty clubs per league, weak structure and limited power both remain possible. Continuous profiles are the more defensible description in this sample.

**ACTION**

- 01:45 POINT to the raw bars, then to the lower adjusted bars.
- 02:05 Briefly pause after 'both leagues' so viewers can read the values.
- 02:25 CLICK once to slide 5.

**Sources**

- Approved report, Section 6.2, Table 4 and Appendix A
- reports/revision_v2/wyscout_clubunit_cluster_diagnostics.csv
- reports/revision_v2/statsbomb_clubunit_cluster_diagnostics.csv

## Slide 5: Richer features retain repeatable club information

02:25-03:05; 66 spoken words

**SAY**

The richer features still carry repeatable information. In the strongest comparison, the StatsBomb random forest identifies the club in twenty-two point four percent of later matches, versus eleven percent for the baseline. The paired gain is eleven point four percentage points, and its bootstrap interval excludes zero. Wyscout results are weaker and depend on the learner. Club recognition does not establish coach identity or tactical-school validity.

**ACTION**

- 02:25 POINT at the baseline bar, then the raw-feature bar. Say percent for accuracy and percentage points for the gain.
- 02:45 POINT to the paired gain interval. Pause for roughly two seconds after 'excludes zero'.
- 03:05 CLICK once to slide 6.

**Sources**

- Approved report, Section 7, Figure 1 and Table 5
- reports/revision_v2/statsbomb_classification.csv
- reports/revision_v2/paired_classification_with_holm.csv

## Slide 6: Quadrants and historical differences need context

03:05-03:45; 68 spoken words

**SAY**

The quadrant analysis is sensitive to its definition. Klopp remains above zero on the adjusted defensive-activity axis, but the quadrant labels change across definitions. These events describe where actions occur rather than a team's complete off-ball organization. The historical comparison also stays narrow: City's wider passing than Barcelona appears on a screened measure, but provider, era and competition remain confounded. None of this establishes causal inheritance between coaches.

**ACTION**

- 03:05 POINT at the Liverpool marker. Its displayed interval is for the defensive axis only, not a joint confidence region.
- 03:23 POINT to the Barcelona-City wide-pass comparison on the right. These are 2010/11 and 2017/18 samples.
- 03:45 CLICK once to slide 7.

**Sources**

- Approved report, Sections 8 and 9.1, Table 6 and Table 7
- reports/revision_v2/wyscout_full_season_axes.csv
- reports/revision_v2/guardiola_barcelona_city.csv
- Five indicators passed World Cup provider screening; historical transportability is not established

## Slide 7: The offline explorer makes the evidence inspectable

03:45-04:35; 76 spoken words

**SAY**

I packaged the results in an offline explorer. It separates complete club seasons from verified coaching samples and preserves counts, units and missing intervals. Here I switch the map from raw to possession-adjusted coordinates, then select Liverpool. The panel exposes the estimate and its uncertainty rather than assigning a verified school label. Profile comparisons and exports use the same bundle, with cross-provider comparisons restricted to the five screened indicators. No raw download or retraining is needed.

**ACTION**

- BEFORE RECORDING: Open software/tacticmap-explorer.html in Chrome. Choose Tactical map, Wyscout England 2017/18, Recovery-only raw. Leave the browser ready behind PowerPoint. Close unrelated tabs and notifications.
- 03:45 Keep slide 7 visible for the first two sentences.
- 03:54 SWITCH to the prepared browser window (Alt+Tab). The recorder must capture the screen, not only the PowerPoint window.
- 04:03 CLICK Axis definition and choose Possession-adjusted. These are menu clicks, not slide advances.
- 04:13 CLICK the Liverpool / Jurgen Klopp point near x=-0.11, y=1.28. Hover if needed to confirm the tooltip before clicking.
- 04:22 POINT to Defensive activity 1.28 and its [0.09, 2.34] interval. Continue speaking about the bundle and screened comparisons.
- 04:31 SWITCH back to slide 7. At 04:35 CLICK once to slide 8. Do not click through the slideshow while Chrome is active.

**Sources**

- Approved software release 0.2.0, merged PR23
- https://github.com/Lucktaken/tacticmap/pull/23
- software/README.md and src/tacticmap/demo/manifest.json
- reports/software_v1/browser_verification.json

## Slide 8: Continuous profiles are the supported modeling layer

04:35-05:00; 43 spoken words

**SAY**

The main finding is that event data support useful continuous tactical profiles, while these samples offer weak evidence for discrete schools after adjustment. A next step is prospective season validation and coach-linked tracking before estimating behavioral controls for a football game. Thank you.

**ACTION**

- 04:35 Deliver the conclusion slowly. Keep the final slide visible.
- 04:58 Finish 'Thank you'. Hold the final slide silently for two seconds.
- 05:00 STOP recording. No further slide click or recorded reference appendix is needed.

**Sources**

- Approved report, Section 10; limitations and follow-up
- Yifei Xu developed the project idea, research objectives and overall design. OpenAI Codex assisted with elaboration, methods, programming, analysis, visuals and writing. The author records the narration.

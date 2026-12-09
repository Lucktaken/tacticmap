# Five-minute research walkthrough

Author: Yifei Xu. Synthetic English narration using a standard Windows voice. Figures and findings correspond to the December 9, 2026 research release.

## 1. From tactical ideas to a measurable model (35 seconds)

Football tactics are often described through famous coaches and broad schools. My project asks how those descriptions can become an interpretable model grounded in match evidence. The starting point is a four quadrant framework attributed to Angry Paul. Its original provenance is still incomplete, so I treat it as a source of provisional hypotheses. The project connects documented concepts to observable indicators, discovers match styles with hierarchical clustering, and explores a limited executable movement model.

## 2. The evidence covers 1,032 distinct fixtures (40 seconds)

The event analysis includes Wyscout and StatsBomb records, with twelve eligible coaching spell profiles. Sixty four World Cup fixtures are covered by both providers. That overlap lets me check whether the same indicators agree across sources. Only five of sixteen pass the declared comparability screen. I therefore retain separate provider reference populations. Unknown coach identities are excluded from named profiles rather than guessed. The data include multiple Guardiola, Wenger and Klopp seasons, plus Alonso at Leverkusen.

## 3. The mining model learns descriptive match styles (40 seconds)

Each team match has sixteen interpretable features describing progression, passing and defensive activity. Fixtures are split chronologically, keeping both teams together. Imputation and scaling use training data only. Ward hierarchical clustering evaluates two through six groups, using silhouette and refitted bootstrap stability. K means is the comparator. Both full hierarchical models select two groups. Saved training medoids assign new matches, with a fixed distance threshold that flags unsupported observations. These groups summarize observed ball use; they are not automatically the four named tactical schools.

## 4. Holdout results do not establish baseline superiority (35 seconds)

For evaluation, each held out coaching spell profile is ranked against the eligible training profiles from the same provider. Full feature profiles achieve top one identification of seventy five percent in both datasets. The simple possession and forward pass baseline matches that result in Wyscout and reaches sixty two point five percent in StatsBomb. Paired bootstrap intervals for the differences cross zero. The evidence therefore does not establish superiority. Distributions over just two learned groups also lose detailed profile identity.

## 5. All four quadrant cases remain uncertain (35 seconds)

The quadrant view combines a quick transition index with recorded defensive activity height. The cutoffs come from the training league and remain fixed. All four focal cases are uncertain under the declared rule requiring both marginal intervals to stay on their expected sides. Every attacking interval crosses the boundary. Klopp shows higher recorded defensive activity, but that does not identify the whole defensive line or establish the full quadrant. This result motivates better construct validation rather than moving the cutoffs to fit the expected story.

## 6. Coaching comparisons describe adaptation (40 seconds)

The historical analysis includes Wenger across Arsenal seasons and Guardiola compared with Alonso, whose professional connection at Bayern is documented by UEFA. All sixteen feature differences and their uncertainty are exported. Wenger's later sample has fewer long passes and more passes per possession, but many differences remain uncertain. Squad, era, opponent and competition are confounded. Historical observations also often fall outside the reference model's training support. Similarity cannot establish that a coach inherited a tactical system.

## 7. Two controls execute a five-second movement model (45 seconds)

The behavioral extension uses two anonymous Metrica games. A small defensive transition model controls pursuit duration and recovery urgency. It is calibrated on eighty two continuous training segments and tested on seventy one segments from another game. Average displacement error is five point zero eight meters, compared with six point three seven for fixed retreat and five point five nine for constant velocity. The paired advantage over constant velocity remains uncertain, and occupancy is not better. This validates a restricted movement mechanism, not famous coach presets or a full match engine.

## 8. The deliverable is reproducible and explicitly bounded (30 seconds)

The repository saves source versions, checksums, splits, configurations, fitted models and numerical results. Important data have persistent verified backups. The remaining scientific gaps are authenticated original commentary, expert tactical validation and tracking from known coaches across repeated games. This walkthrough uses synthetic English narration. All conclusions should be read within those evidence limits.

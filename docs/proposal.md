# Modeling Football Tactical Styles Across Coaches and Seasons

Source is the current proposal DOCX. Text snapshot prepared on December 9, 2026.

SI 671 Data Mining Project Proposal

Name: Yifei Xu   Individual project

## Motivation and objectives

What interests me about Guardiola and Klopp is that both of their teams can win the ball high up the pitch, yet what happens next can look quite different. Do they go straight toward goal or keep the ball and build another attack? The four-quadrant framework attributed to the football commentator Angry Paul [1] gives me a way to ask that question. It separates how a team builds attacks from where it tries to win the ball back.

I want to see whether match data puts teams coached by Guardiola, Klopp, Mourinho, and Wenger in the places this framework would suggest. Comparing Guardiola's Barcelona and Manchester City also gives me a way to ask what carries over when a coach changes clubs. If the data are available, I would make a similar comparison with Arteta to see where his teams resemble Guardiola's and where they differ.

## Data and scope

The 2017/18 Premier League season in the Wyscout dataset [2] gives me a common setting for the four coaches and a league-wide baseline. For comparisons across seasons, I will check StatsBomb's match lists [3] for Guardiola's Barcelona, Wenger's 2003/04 Arsenal, and Xabi Alonso's 2023/24 Leverkusen. I will consider Ancelotti and Arteta where enough comparable matches are available.

I aim to build 8 to 12 profiles, with at least 15 usable matches per profile. I will check who coached each match and which event fields are available before selecting cases. A single historical final can illustrate a pattern but will be kept separate from season estimates. When comparing teams, I will account for score state, home advantage, opponent strength, and red cards. Coaching ties will guide case selection and interpretation. I will compare matches in similar contexts where possible and interpret differences as patterns of the team during that spell.

## Representation and mining approach

I will align pitch coordinates and event definitions across providers and reconstruct sequences of possession. I will start with about 12 to 16 features covering ball progression, passing, and defensive activity. For example, I will measure how often a team moves the ball into the attacking third within ten seconds of a live-ball recovery, among recoveries that start outside that zone. On defense, I will measure where tackles and interceptions occur and how often a team recovers the ball soon after losing it. Event locations tell me where recorded actions happened. Estimating the position of the whole defensive line would require player tracking.

The transition attack index will average two standardized rates: the share of eligible recoveries that reach the attacking third within ten seconds, and the share of open-play shots taken within ten seconds of a recovery. The defensive activity height index will use the median distance from the team's own goal of its open-play tackles and interceptions. I will center both axes on the training sample medians for the 2017/18 Premier League and use the same cutoffs for held-out matches. Historical profiles will use this reference only where event definitions align. Hierarchical clustering on the full feature set will show whether teams in the same quadrant differ in other ways, such as passing width.

## Evaluation and optional simulation

I will split whole matches before fitting the profiles or setting the cutoffs. For the four Premier League cases, I will report how many land in their predicted quadrant on held-out matches. I will also resample matches to estimate uncertainty on each axis. A case counts as clear support only if its 95% intervals stay on the expected side of both cutoffs. I will check sensitivity to index weights and compare held-out profile distances with a baseline that uses only possession share and forward-pass share.

If suitable tracking data are available, I will prototype one situation: the first five to ten seconds after losing possession. A small two-dimensional simulation could vary the duration of the counterpress and the urgency of the retreat. I would compare player movements with held-out trajectories and a simple retreat-to-shape rule, following the short-horizon evaluation approach in TacSIm [4].

## Deliverables and individual contribution

I will submit a Python pipeline, a match coverage inventory, profile tables and a labeled four-quadrant plot with league cutoffs and uncertainty intervals, and a technical report. I will also provide a machine-readable parameter dictionary for future simulation work. Each entry will specify the behavior it is meant to control, its units, and the data needed to estimate it. For instance, counterpress duration would be measured in seconds, while the share of quick recoveries would be recorded separately as an observed outcome.

I'm working on this project individually and will handle the data collection, coding, evaluation, report, and five-minute video. My plan is to check data coverage in early November, finish building and evaluating the profiles by early December, and complete the report and video by December 11.

## References

[1] Angry Paul. Modern football tactical schools. Attributed transcript repost, 2025. tcbd8888.cn/tiyuzixun/9589.html

[2] Pappalardo et al. A public data set of spatio-temporal match events in soccer competitions. Scientific Data 6, 236, 2019. doi.org/10.1038/s41597-019-0247-7

[3] Hudl StatsBomb. StatsBomb Open Data. github.com/hudl/open-data

[4] Wen, Wang, and Wang. TacSIm A Dataset and Benchmark for Football Tactical Style Imitation. 2026. arxiv.org/abs/2603.25199

AI assistance disclosure. I used OpenAI ChatGPT and Codex to discuss the project scope, find sources, and draft and revise this proposal.

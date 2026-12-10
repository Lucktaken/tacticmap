# Tactical parameter and simulation design

Status: proposed research interface. No full match engine is implemented and no coach parameter estimates have been fitted. Ranges are starting engineering bounds rather than universal limits. The authoritative implementation scope is in TODO and docs/model_contract.md.

## Objects and contextual profiles

Represent coach identity, team/coaching spell, match/segment context, and documented professional relationships separately. A profile is conditional on coach, team, period, score, player-count state, venue, and opponent. A coaching relationship does not imply identical tactics.

## Observations, controls and outcomes

Observed event frequencies constrain possible tactics but do not uniquely identify decision preferences. Outcomes depend on player capabilities, opponents, context and randomness. Keep observed features, inferred preferences and unestimated controls distinct. Display percentiles are not engine physical quantities.

## Proposed parameter dictionary

All entries are proposed and unvalidated; estimates and confidence remain null. Weights change feasible candidate utilities and are not independent probabilities. Evidence codes distinguish event proxies, tracking proxies, mixed evidence, and calibration.

### Build Up

| Parameter | Range / unit | Intended behavior | Evidence |
|---|---|---|---|
| `tempo` | 0 to 1 weight | Shorten the target waiting time before a ball decision as tempo increases. | event_proxy |
| `pass_directness` | 0 to 1 weight | Increase the utility of feasible forward passes relative to lateral and backward passes. | event_proxy |
| `long_pass_bias` | 0 to 1 weight | Increase the utility of feasible long-distance passes. | event_proxy |
| `dribble_bias` | 0 to 1 weight | Increase the utility of carrying or dribbling relative to passing. | event_proxy |
| `risk_tolerance` | 0 to 1 weight | Reduce the utility penalty for estimated turnover risk. | calibration |
| `support_distance` | 3 to 30 m | Set the target distance of nearby supporting players from the ball carrier. | tracking_proxy |
| `recycle_bias` | 0 to 1 weight | Increase the utility of recycling possession when forward routes are blocked. | event_proxy |

### Attacking Space

| Parameter | Range / unit | Intended behavior | Evidence |
|---|---|---|---|
| `attacking_width` | 20 to 68 m | Set the target lateral span of the in-possession team shape. | tracking_proxy |
| `overload_side` | balanced / left / right / ball_side category | Choose the side receiving additional supporting players. | tracking_proxy |
| `switch_bias` | 0 to 1 weight | Increase the utility of feasible passes toward the weak side. | event_proxy |
| `halfspace_bias` | 0 to 1 weight | Increase the utility of support positions in the half-spaces. | mixed |
| `overlap_bias` | 0 to 1 weight | Increase the utility of outside forward runs on the ball side. | tracking_proxy |
| `underlap_bias` | 0 to 1 weight | Increase the utility of inside forward runs on the ball side. | tracking_proxy |
| `box_runners` | 0 to 6 players | Set the target number of extra off-ball attackers entering the box. | tracking_proxy |

### Off Ball

| Parameter | Range / unit | Intended behavior | Evidence |
|---|---|---|---|
| `support_runs` | 0 to 1 weight | Increase movement utility toward available receiving space. | tracking_proxy |
| `penetration_runs` | 0 to 1 weight | Increase movement utility toward space behind the opposing defense. | tracking_proxy |
| `lateral_rotation` | 0 to 1 weight | Increase the utility of exchanging adjacent lateral channels. | tracking_proxy |
| `positional_freedom` | 0 to 1 weight | Relax permitted displacement from phase-specific role anchors. | tracking_proxy |
| `third_man_runs` | 0 to 1 weight | Increase the utility of third-player continuation runs. | tracking_proxy |
| `counterattack_support` | 0 to 1 weight | Increase the share of off-ball players supporting forward after a regain. | tracking_proxy |
| `rest_defenders` | 2 to 6 players | Set a minimum target count behind the ball or in protection zones. | tracking_proxy |

### Defensive Shape

| Parameter | Range / unit | Intended behavior | Evidence |
|---|---|---|---|
| `defensive_line_height` | 10 to 60 m_from_own_goal | Set the longitudinal anchor of the last defensive line in settled defense. | tracking_proxy |
| `block_length` | 15 to 45 m | Set the target longitudinal distance between the last line and first major defensive line. | tracking_proxy |
| `block_width` | 20 to 60 m | Set the target lateral span of the defensive block. | tracking_proxy |
| `engagement_line` | 20 to 95 m_from_own_goal | Enable normal pressure candidates once opponents enter the engagement zone. | tracking_proxy |
| `press_intensity` | 0 to 1 weight | Increase the utility of closing down the carrier when pressure conditions hold. | mixed |
| `marking_distance` | 0.5 to 5 m | Set the target separation from an assigned opponent. | tracking_proxy |
| `man_mark_weight` | 0 to 1 weight | Blend opponent-following targets with zonal anchors. | tracking_proxy |

### Transitions

| Parameter | Range / unit | Intended behavior | Evidence |
|---|---|---|---|
| `counterattack_bias` | 0 to 1 weight | Increase the utility of fast forward plans relative to recycling after a regain. | event_proxy |
| `counterattack_window` | 3 to 20 s | Set the maximum duration of a post-regain fast-attack mode. | calibration |
| `counterpress_bias` | 0 to 1 weight | Increase immediate counterpress-mode utility when post-loss local conditions hold. | mixed |
| `counterpress_duration` | 0 to 12 s | Set a maximum before an unsuccessful counterpress transitions to retreat. | calibration |
| `recovery_urgency` | 0 to 1 weight | Increase the priority of retreating toward defensive anchors; ability still bounds speed. | tracking_proxy |
| `outlet_directness` | 0 to 1 weight | Increase the utility of a forward first action after a regain. | event_proxy |
| `ball_side_shift` | 0 to 1 weight | Scale lateral block movement toward the ball side. | tracking_proxy |

### Actions

| Parameter | Range / unit | Intended behavior | Evidence |
|---|---|---|---|
| `tackle_aggression` | 0 to 1 weight | Increase tackle-attempt utility relative to delaying; outcomes determine foul risk. | mixed |
| `shot_selectivity` | 0 to 1 weight | Raise the advantage threshold required to shoot rather than continue possession. | calibration |
| `cutback_bias` | 0 to 1 weight | Increase the utility of feasible backward passes from near the byline into the box. | event_proxy |
| `lofted_cross_bias` | 0 to 1 weight | Increase the utility of high-cross candidates. | event_proxy |
| `through_ball_bias` | 0 to 1 weight | Increase the utility of feasible passes through the defensive line. | event_proxy |
| `press_trap` | none / toward_touchline / toward_center / toward_left / toward_right category | Choose lane-blocking targets intended to direct opposing buildup. | tracking_proxy |
| `keeper_sweeper_bias` | 0 to 1 weight | Increase feasible goalkeeper sweeping utility subject to safety constraints. | mixed |

### Set Pieces

| Parameter | Range / unit | Intended behavior | Evidence |
|---|---|---|---|
| `corner_delivery` | mixed / inswing / outswing / short category | Choose the default mixture of corner delivery candidates. | event_proxy |
| `corner_target` | mixed / near_post / far_post / central category | Choose relative target weights for corner landing regions. | event_proxy |
| `corner_attackers` | 2 to 8 players | Set the number of attackers assigned to contest the corner. | tracking_proxy |
| `corner_rest_defenders` | 1 to 5 players | Set the number of outfield players protecting against a counterattack. | tracking_proxy |
| `direct_free_kick_bias` | 0 to 1 weight | Increase direct-shot utility from feasible free-kick locations. | event_proxy |
| `throw_in_risk` | 0 to 1 weight | Reduce turnover-risk penalties when selecting a throw-in. | event_proxy |
| `set_piece_marking` | zonal / man / mixed category | Choose zonal, man-oriented, or mixed defensive assignment templates. | tracking_proxy |

### Adaptation

| Parameter | Range / unit | Intended behavior | Evidence |
|---|---|---|---|
| `lead_tempo_delta` | -0.5 to 0.5 delta_weight | Add a bounded offset to base tempo while leading. | mixed |
| `trail_risk_delta` | -0.5 to 0.5 delta_weight | Add an offset to base risk tolerance while trailing. | mixed |
| `lead_line_shift` | -20 to 20 m | Shift the base defensive-line target while leading. | tracking_proxy |
| `trail_line_shift` | -20 to 20 m | Shift the base defensive-line target while trailing. | tracking_proxy |
| `opponent_sensitivity` | 0 to 1 weight | Scale opponent-strength/style adjustments to tactical targets. | calibration |
| `fatigue_press_reduction` | 0 to 1 weight | Reduce pressing commitment as modeled player fatigue rises. | calibration |
| `adaptation_rate` | 0 to 1 weight | Control smoothing toward new tactical targets using an engine-defined time constant. | calibration |

## Behavioral state and engine requirements

A runnable engine needs shared ball/player positions and velocities, possession and phases, time since turnover, score/time, cards, substitutions, fatigue, opponent pressure and restart state. Roles need phase-specific anchors, responsibilities and action/movement preferences. Formation names alone do not determine positions.

Implement feasible-action generation, action selection, movement/collision handling, pass/carry/tackle/shot outcomes, ball movement, relevant rules, player capabilities and seeded progression. The dictionary alone is not an engine. A candidate phase flow is organized attack -> loss transition -> settled defense -> regain transition -> organized attack, with restarts separately modeled. Phase changes depend on control, space and context rather than a timer alone.

After a loss, evaluate local counterpress conditions and available roles. Counterpress preference affects mode utility, roles allocate pressure/cover/protection, and duration sets an upper bound with earlier retreat when conditions fail. Recovery urgency affects retreat priority while capabilities bound speed. Regain success comes from the interaction model, not the control value.

For step-based hazards use p = 1 - exp(-lambda * dt), calibrating lambda separately. Enforce one primary task per player, valid personnel allocation, no duplicate corner roles, in-pitch targets, and bounded context adjustments.

## Estimation and validation

Align provider semantics and directions, extract contextual features, estimate only supported quantities, and compare actual spells with uncertainty. Use discovered groups as an empirical representation and the quadrants as an external interpretation. Freeze initial players, opponents and seeds for parameter-response checks. Compare held-out behavior distributions and spatial trajectories, inspect identifiability, and report multiple settings that yield similar observations.

See docs/model_contract.md, docs/evidence_review.md and data/source_manifest.csv for current coverage and claim limits.

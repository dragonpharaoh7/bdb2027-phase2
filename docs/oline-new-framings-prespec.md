# Pre-specification: new OL framings (branch oline-new-framings), written 2026-12-08 before any of these tests were run

Context. Earlier threads tested POE (pressure over expected) against Combine measures, tracking behavior features, alternative outcomes and unit/position splits. Results were mostly null; the wave push-off link (r -0.27, perm p 0.055) is the one borderline lead and is known to be confounded with team and class. This thread looks for designs that differ in kind, not more variants of the same two-stage correlation. Environment check: `a_validate_poe.py` and `c_link.py` reproduce the earlier primary (r -0.2709, p 0.0548, n 50) in this sandbox.

Rules. Intervals are 95%. Seed 2027. Each angle has one named primary; everything else is labeled secondary or exploratory. Every test is counted in the log (running variant count starts at 0 for this thread; the earlier threads' count, about 98 for the OL pressure link, is not reset). Feasibility counts (no exposure-outcome relation) were looked at first and are recorded in the log. Reliability gate: an outcome or exposure with split-half reliability below 0.60 is reported as reliability only and gets no link test, except where stated.

## NF-1. DL get-off: a drill-translation test on the rusher side
Why: `player_get_off` (seconds, 43,562 DL snaps, 169 DL) is a tracking-derived outcome that is not a pairwise pressure outcome, so team, QB and blocker effects are weaker. Other public entries explore it, so novelty comes from the pre-specified, reliability-gated design.
- Outcome: snap-level `player_get_off`. Player effect = mean residual after regressing on lined-up position (EDGE/INTERIOR), blitzing, pass play, down, distance bucket and defense team-season fixed effects, shrunk by empirical Bayes. Players with 100+ get-off snaps. Reliability by game halves (200 splits, Spearman-Brown).
- Group (for centering): EDGE if `nfl_position` is DE or OLB, else INTERIOR.
- **Named primary:** 40-yard-dash peak acceleration (peak of `a_sg`, mean of reps), group-centered, Pearson r with shrunk get-off effect, bootstrap and permutation (within group x class) intervals.
- Secondary (Holm over 8): official forty, official 10-yard split, 40 peak speed, front-start-wave peak acceleration, pass-rush-drill peak speed, pass-rush-drill peak acceleration, weight, NGS athleticism score. Plus Combine-side reliability of the primary (rep 1 vs rep 2).
- Gate: if get-off reliability is below 0.60, report only reliability.
- Variants: 1 primary + 8 secondary.

## NF-2. Matched-pair within-play design for OL
Why: comparing two cohort linemen of the same team on the same snap removes QB, scheme, defense, down and distance and dropback length. The between-team confounding that drives the two-stage link is removed by design.
- Sample: dropback snaps (same filters as `load_snaps`) with 2+ cohort OL of the same team. Expect about 14,500 pairs, 1,800 discordant on pressure, 83 distinct player pairs.
- 2a (named primary): for every pair on a snap, discordant ones only (one pressured, one not). Logistic regression with no intercept of "player a was the pressured one" on (x_a - x_b), x = wave push-off z within position x class (players with 2+ wave subreps, as in the Phase 3 primary). Inference: permutation of x across players within position x class (2000 draws). Expected sign: negative (more push-off, less pressure).
- 2b secondary: same, same-position pairs only.
- 2c (named primary for movement): within-play difference in in-game `peak_speed` (first 1.5 s set window) regressed (no intercept) on the difference in Combine drop-drill peak speed (PASS_RUSH_DROP, `s_sg`, mean of the two reps), same permutation inference. This is the situation-matched tracking-to-tracking link.
- 2d secondary: `peak_accel_05` and `retreat_depth` vs wave push-off and drop peak speed (4 tests).
- Variants: 2 primary + 5 secondary. Power note: discordant pairs cluster in about 83 player pairs, so effective n is small; a null here is weak evidence and must be reported as such.

## NF-3. In-game lateral-move plays vs Combine pull drills
Why: pull and screen drills have in-game analogues (OL leaving their spot laterally on run plays) that previous work ignored. In-game side uses non-dropback plays, so it avoids pressure outcomes and rusher quality entirely.
- In-game plays: non-dropback snaps where the lineman moves 3.0+ yd laterally (|dy|) between the snap and 1.5 s. Per-play feature: peak `s_sg` in 0 to 2.0 s. Player score = mean residual after team-season and position fixed effects, players with 10+ such plays. Reliability by game halves; gate 0.60.
- **Named primary:** mean of available pull-drill peak speeds (OL_PULL_DRILL_* , at least 2 of 3 drills), position-centered, vs player score. Correlation, bootstrap and permutation intervals.
- Secondary: each pull drill alone (3), screen drill peak speed, 40 peak speed (as a pure-speed comparison).
- Variants: 1 primary + 5 secondary.

## NF-4. Negative control for the existing wave to POE link
Question: does wave push-off predict pressure allowed by a player's teammates on the same snaps (who did not do the drill)? If the link with the player's own POE is no larger than the link with teammates' POE, the lead is team context. Teammate POE = mean residual (same expected model) of the other cohort OL on the same snaps, shrunk. Report r (own), r (teammate), and the difference with a paired bootstrap. Variants: 3.

## NF-5. Matchup interaction (gated, may not run)
Cohort DL (EDGE/INTERIOR lineup) matched to OL by position at the snap: mutual nearest within 2.0 yd lateral and 3.0 yd longitudinal on the other side of the ball. Gate: at least 1,500 matched snaps and at least 25 OL with 40+ matched snaps; otherwise only the counts are reported. If it runs: matched-snap logistic, pressure ~ expected-model offset + OL wave push-off z x DL 40 peak speed z. Variants: 1.

## Not done, by design
Run-block outcomes, QB or ball tracking, opponent identity beyond cohort DL, and any outside data are not in the files or not used.

## NF-6 (added 2026-12-08 after NF-1 to NF-5 results, before it was run). Timing-aware, team-season-stratified survival model
Why: binary pressure discards when pressure happens, and the two-stage link is confounded with team. A Cox model on time to pressure, censored at the end of the dropback, uses timing, and stratifying the baseline hazard by offense team-season removes the team and QB level shifts so only teammates are compared.
- Sample: regular-season OL pass-block snaps in `player_play` with `dropback_duration` and `pass_rushers_encountered` of 1 or more (no removal of early-pressure snaps, because that would truncate the survival times). Time = `time_to_pressure_allowed` if pressured else `dropback_duration`; event = `pressure_allowed`. Players with wave push-off (2+ subreps).
- **Named primary:** stratified (offense team-season) Cox, hazard ratio per SD of wave push-off z (position x class centered), covariates: position, weight, rushers (1 vs 2+). Inference: permutation of the player-level exposure within position x class (500 draws) and a player-cluster bootstrap (200).
- Secondary: unstratified version; stratified by game x team; mirror push-off instead of wave. Variants: 1 primary + 3.

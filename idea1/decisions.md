# Idea 1 (route running): decisions log

Running record of every scope and method choice, with the reason. Built 2026-10-27 night at Logan's request ("now construct the full idea 1"), mirroring the idea 2 pipeline. Tests are written here before they run and logged either way.

## Framing
- Same as idea 2: analysis with a baseline and a better measure, not a predictive model. Draft slot excluded everywhere.
- Logan's original framing (10/20): four route phases, launch, break, ball in the air, YAC. Game tracking has no ball and no defenders, so ball-in-air and YAC can't be measured from movement in games; this build covers launch and break, with separation at pass forward as the outcome.

## Sample
- WR by `nfl_position`, plays with a `route_ran`, regular season, not nullified: 34,889 route plays, 82 WR (62 with 100+ plays).
- Route types: GO 6,752, HITCH 5,640, CROSS 4,406, IN 3,984, POST 3,621, OUT 3,349, CORNER 2,912, SLANT 2,255, SCREEN 969, FLAT 931, WHEEL 51, ANGLE 19.
- Separation at pass forward is filled on 88% of WR route plays (targeted or not); cushion on 95%.
- Play-level dropback duration comes from the OL rows of the same play; time to pass forward comes from the tracking `pass_forward` event.

## Pre-specified tests (written before running)
**Game features per route play** (smoothed speed and acceleration from 01, direction flipped so the offense moves toward +x, glitch tracks dropped, snap to pass forward):
- Launch: `launch_accel` = peak acceleration 0 to 1.0 s; `speed_1s` = speed at 1.0 s.
- Break, only for routes with a break (HITCH, IN, OUT, SLANT, POST, CORNER, CROSS) and pass forward at 1.5 s or later: the break is the 0.4 s span with the largest heading change between 0.5 s and pass forward. `entry_speed` = mean speed in the 0.5 s before it; `break_retention` = minimum speed in the break span divided by entry speed; `reaccel` = peak acceleration in the 0.7 s after the break.
- Reliability: split-half across random halves of each player's plays (players with 100+ plays), within route type where relevant.

**Separation over expected (SOE):** separation at pass forward minus a linear model on route type, cushion, man vs zone, slot vs wide alignment, time to pass forward and play action. Player SOE = mean residual.

**Test A (game):** player-level route features from a random half of plays added to the expected-separation model on the other half; 5-fold CV holding out players; 20 splits. Same design as idea 2 step 7.

**Test B (Combine tracking to SOE):** features from Combine WR route drills (the single-rep route drills, each player's drill values z-scored within drill and averaged): `launch_accel`, `entry_speed`, `break_retention`, `reaccel`, computed the same way as in games with clip start as time 0; plus gauntlet peak speed and tracked 40 peak speed. 6 features, Pearson r with player SOE, Holm across the 6. Reliability of the route composites = split-half across drills.

## Deviation from the pre-specified break definition (logged before any outcome test ran)
- Looking at Combine route clips (positions and headings only, no outcome) showed the breaks are rounded: a dig or speed out turns over 1 to 2 s, not 0.4 s. With a 0.4 s span the detector found only 15 to 27 degrees of turn on 90-degree routes, and the 3.5 s Combine cap cut deep breaks in half (dagger turn runs from about 2.1 to 4.2 s).
- Change: break span 0.8 s (both Combine and games), Combine window capped at 5.0 s instead of 3.5 s. Games stay capped at pass forward. Everything else as specified. No separation or SOE numbers had been computed when this changed.

## Combine route drill features (with the revised break)
- 9 single-rep route drills (8 with a break; GO has launch only), 107 WR. Each drill's values are z-scored within drill and averaged per player.
- Reliability, split-half across drills (200 random drill splits, Spearman-Brown): launch_accel 0.75, entry_speed 0.42, break_retention 0.05, reaccel −0.33. Break quality does not hold up across different routes; launch does. Break retention and re-acceleration are kept in Test B as specified, but with reliability this low they cannot correlate with anything.

## Results (2026-10-27 night)
- Game route features: 34,589 route plays with a clean window; break features on 22,318 break-route plays. Game breaks look shallower than Combine breaks (median turn 20 to 39 degrees over 0.8 s; many routes are thrown before the break finishes, median pass forward 2.7 s).
- Modeling sample: 27,985 plays with separation, cushion, coverage and pass-forward time; 62 WR with 100+ plays.
- **Expected separation** (route, cushion, man vs zone, slot, time to pass forward, play action) explains 24% of play-level variance.
- **Separation over expected is a stable player trait:** split-half reliability 0.78.
- **Game route features are stable too** (split-half, z-scored within route): launch accel 0.95, speed at 1 s 0.95, entry speed 0.73, break retention 0.57, re-accel 0.51.
- **Test A (game route features to SOE for unseen players): null.** Adding them made held-out prediction worse in 19 of 20 splits. Descriptively, on the same plays, WR who enter breaks faster have higher SOE (r 0.38) and speed at 1 s r 0.33, but that does not carry to new players in this design.
- **Test B (Combine tracking to SOE): null after correction.** 6 features, 56 to 62 WR. Tracked 40 peak speed r = +0.32 (p 0.018, Holm p 0.11); re-accel r −0.21; the rest near zero. Combine route-drill composites are not related to SOE; break retention and re-accel were unreliable across drills (0.05 and −0.33), so they could not show a link.

## Break redefinition (2026-11-01)
- Smoothing check (00_smoothing_check): Logan judged SG windows 5, 7 and 9 nearly identical for speed on most plays; breaks are mostly rounded, with no clean speed dip. So the old dip-based break features were not mainly a smoothing artifact.
- Break to be defined by direction instead. Physics in shared/turning.py: velocity and acceleration from SG derivatives of x, y; acceleration split into tangential a_t = dv/dt (braking or speeding up) and normal a_n = v^2 * curvature (turning force, + = left); turn rate = a_n / v. Undefined below 1 yd/s. Checked on a synthetic circle (r = 5 yd, v = 6 yd/s): a_n 7.17 raw, 7.16 at SG 5, 7.06 at SG 9, against 7.2 expected.
- 01_break_physics viewer shows path, speed, a_t, a_n and turn rate for raw and SG 3, 5, 7, 9, to choose the window by eye. Window and break-start/end rule not decided yet.
- Sources: Nguyen and Yurko 2025, arXiv 2507.06122 (turn angle from bearing differences of consecutive x, y; ball carriers only; no curvature or a_n). No sports source found for the a_t / a_n split; it is standard kinematics, stated as our method. No verified "bend" method found.

## Separation link dropped (2026-11-01)
- 02_timing_window: break detected from |a_n| (SG 5, peak >= 3 yd/s^2, start/end at 30% of peak) on WR slant, out, in, corner, post, cross. Expected separation on 9,930 break plays, R2 0.125.
- SOE split-half by window (break end to pass forward, players with 20+ plays): 0.5 s 0.35 (32 players), 0.75 s 0.21 (36), 1.0 s 0.15 (38). All well under the 0.6 bar, and reliability falls as the window widens.
- Logan's call: break = separation is an unproven assumption, and the design was linking too much. Separation leaves the primary question and moves to Discussion as a next step.
- New primary question: does how a receiver turns in Combine route drills show up in how he turns in games? Movement to movement, the "drill translation" example. Gate 1: game break metric reliability (03). Gate 2: Combine break metric reliability (04). Link (05) only if both pass.

## Gate 1: game break reliability (2026-11-01)
- 03_game_break_reliability, 65 WR with 20+ breaks (median 106). Split-half reliability, raw / angle+route adjusted: peak_an 0.61 / 0.73, brake 0.56 / 0.58, retention 0.47 / 0.45, duration 0.40 / 0.43.
- peak_an_adj passes (primary). brake_adj borderline, kept as secondary and labeled as such. retention and duration dropped from the link, reported as limitations.
- Before the Combine side: check that peak_an is not just entry speed (a_n = v x turn rate) by adding entry speed to the adjustment and testing peak turn rate.
- Speed check result: R2 from angle + route + entry speed, peak_an 0.516, peak turn rate 0.739; player-level corr of peak_an_adj with mean entry speed 0.46. Reliability: peak_an_adj 0.73, peak_an_vadj 0.69, peak_om_vadj 0.65, brake_adj 0.58.
- So peak_an carries turning beyond entry speed. Primary game metric: peak_an_vadj (0.69). Secondary: brake_adj (0.58).
- Gate 2 (04_combine_break_reliability): same physics and break rule on the 8 WR Combine break-route drills (5.0 s cap), drill fixed effect plus turn angle plus entry speed adjustment, reliability from random and angle-matched drill halves. Break rule moved to shared/turning.find_break.

## Gate 2: Combine break reliability (2026-11-01)
- 04_combine_break_reliability, 91 WR. peak_an_vadj: random drill halves 0.68, angle-matched halves 0.64. brake_adj: 0.38 / 0.36.
- peak_an_vadj passes on both sides (game 0.69, Combine 0.64). Old dip-based Combine break features were 0.05 and -0.33, so the direction-based physics is what made the Combine side measurable.
- brake dropped from the link (Combine side fails).
- Link (05_link): one pre-specified test, Combine vs game peak_an_vadj, Pearson with Fisher and bootstrap CIs, Spearman check, disattenuated estimate with ceiling sqrt(0.69 x 0.64) = 0.66.

## Link result (2026-11-01)
- 05_link, n = 65 WR with both sides. Combine vs game peak_an_vadj: Pearson r = 0.03, 95% CI [-0.22, 0.27], p = 0.843; bootstrap CI [-0.23, 0.37]; Spearman rho = 0.12, p = 0.346. Ceiling from reliability 0.66; corrected r = 0.04.
- Both sides are reliable, so this is not a measurement failure: the CI rules out a moderate or larger relationship (observed r above about 0.27, corrected above about 0.4).
- Pre-specified single test; no further metrics tried on the link.

## Paper figures (2026-11-02)
- Reran 02 to 05 top to bottom on the real data; all numbers match the 11/1 log (game 0.69, Combine 0.68 / 0.64, r = 0.03).
- Fix: 03 saved game_break_player.parquet before peak_an_vadj existed (worked only from out-of-order execution). Save cell moved to the end. No numbers changed.
- 06_paper_figures.ipynb draws all five write-up figures from 02 to 05 outputs; no metric or test changed.
- New descriptive finding (Fig 2): Combine drill breaks peak near 7.5 yd/s² vs 5.6 in games and turn further (median 87° vs 68°; 683 drill breaks, 10,377 game breaks).
- Next-step feasibility (Fig 5, counts only): WR with 20+ breaks: all 65, zone 63, wide 61, man 45, break done 0.3 s+ before throw 39, targeted 38.

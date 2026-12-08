# Pre-specification: Combine 40 translation to in-game speed, five position groups (branch claude/phase3-leads)

Written 2026-12-08 before any Combine-to-game relation was computed. Committed before the analysis scripts `l2_*` were run. All intervals are 95%. Seed 2027. Everything not listed here is exploratory and will be labeled that way.

## What I had seen before writing this
- Design-stage numbers only: counts per group, test-retest of the Combine 40 (peak speed ICC 0.88 to 0.97 per group; peak acceleration 0.33 DB, 0.63 DL, 0.60 OL, 0.11 TE, -0.05 WR), and split-half reliability of three in-game speed statistics (p90, top-5 mean, max) by group.
- From earlier threads (not re-run): OL Combine 40 peak speed has no link to in-game pass-set peak speed (r 0.06) or to pressure; DL get-off tracks weight and the stopwatch forty but tracking adds nothing beyond weight. These make me expect a weak link for linemen in technique outcomes. They say nothing about top speed in games, which has not been tested.
- I chose p90 of per-play peak speed over top-5 and max after seeing split-half reliability (p90 0.73 to 0.92 by group, top-5 slightly higher, max lower). p90 is declared the primary on robustness grounds. Top-5 is a sensitivity analysis.

## Question
Does a player's top speed in the tracked Combine 40-yard dash predict his top speed in regular-season NFL games, beyond body weight and the official stopwatch forty, and does that translation differ between pass-rushers (DL), pass-blockers (OL) and skill players (WR, TE, DB)?

One drill (the 40), one aspect of movement (top speed), five position groups (Combine position group as defined in `combine_results.combine_position`).

## Data and definitions
- **Combine exposure X:** mean over up to the first two attempts of the tracked 40 peak speed (`s_sg`, yd/s, SG window 7, glitch tracks dropped). Players with no usable 40 rep are excluded.
- **Game outcome Y:** for each regular-season player-play with at least 20 post-snap frames, the peak `s_sg` after the snap. Player Y = 90th percentile of those per-play peaks. Include players with at least 60 such plays. Preseason and playoff games excluded.
- Group-centered versions: X and Y are standardized within Combine position group before pooling.
- Controls: official forty, combine weight, draft class (three levels), and `nfl_position` fixed effects.
- Reliability: X by ICC(A,1) across two reps; Y by split-half over games (random game halves, 200 repeats, Spearman-Brown). Disattenuated correlations use these and are labeled as estimates, not tests.
- Gate: Y reliability at least 0.60 within a group for that group's group-level test. Design-stage values all pass (0.73 DB, 0.92 DL, 0.81 OL, 0.88 TE, 0.91 WR).

## Tests
**P1 (single primary).** Pooled within-group Pearson r between group-standardized X and Y. Player bootstrap 95% interval, permutation p with X permuted within group. Success rule, fixed now: interval excludes 0. No other test is the primary.

**F2 (5 tests, Holm).** The same r within each group.

**F3 (3 tests, Holm).** Incremental value of tracking: OLS of Y on weight and official forty, with group and class effects; add X; report change in R-squared and the X coefficient with player bootstrap interval. One pooled model, plus the same model fitted for OL only and DL only.

**F4 (1 test).** Trench contrast: difference in slope of Y on X (yd/s of game top speed per yd/s of Combine top speed, within-group) between DL and OL, player bootstrap.

**F5 (2 tests, Holm), conditional on a Combine acceleration gate.** Tracked 40 peak acceleration vs in-game peak acceleration in the first 1.5 s after the snap, DL and OL only (the only groups where 40 acceleration ICC is at least 0.5). Run only if split-half reliability of the in-game acceleration measure is at least 0.60 within the group; otherwise reported as a failed gate and not tested.

**Descriptive, no test:** speed utilization = in-game p90 divided by Combine peak speed, by group, with bootstrap intervals. Median ratio per group and the DL minus OL difference.

## Declared sensitivity analyses (not additional tests)
Top-5 mean instead of p90; excluding TE (n about 20); adding log draft pick; team-season fixed effects where estimable; excluding players with fewer than 150 plays; Spearman instead of Pearson.

## Count
Inferential tests declared: 1 + 5 + 3 + 1 + 2 = 12 (F5 may drop to 0). Sensitivity analyses: 6 variants of P1 only. Anything beyond this goes in the log as exploratory with the running count of looks.

## Predictions, written down now
Positive in WR, DB, TE and DL (r about 0.2 to 0.5 within group). Weaker in OL, since linemen rarely approach top speed in games. Incremental value of tracked speed beyond forty and weight near zero for OL because the sensor 40 peak speed and the stopwatch forty correlate about -0.92. If the stopwatch and weight already carry the signal, the honest headline is "the sensor confirms the stopwatch, it does not add to it".

## Known limits (stated before the run)
Game tracking only covers the 2023 to 2025 Combine cohort players, so selection into the sample depends on who stayed on the field. Within-group Combine speed range is narrow for WR and DB (SD about 0.3 yd/s). Game top speed depends on role and play calling, which are only partly controlled. Roughly 60 to 70 players per group have both measures, so a group-level r below about 0.34 is not detectable at 80% power.

# Phase 3 leads: work log (branch claude/phase3-leads, off oline-phase3)

Autonomous session, 2026-12-08, Sonnet 5.5, Logan asked not to be questioned. Pre-spec: `docs/phase3-leads-prespec.md`, committed (5c6ed47) before any Combine-to-game relation was computed. Options memo: `docs/phase3-leads-memo.md`. Code: `idea2/leads/` (l1 build, l2 pre-specified tests, l3 and l4 robustness, l5 figures). Tables: `docs/leads_tables/`. Figures: `figures/leads/`. All intervals 95%.

## Bottom line
1. A Combine-to-game link exists for top speed. Tracked 40 peak speed vs p90 of per-play peak speed in regular-season games, standardized within position group, n 280: **r 0.36 (0.26 to 0.45), permutation p 0.0003** (P1, the one pre-specified primary).
2. It is not uniform. WR r 0.58 (0.44 to 0.71), DL 0.60 (0.46 to 0.71), both Holm p 0.001; TE 0.31 (n 19, interval -0.25 to 0.72); DB 0.14 and OL 0.12 (intervals include 0, Holm p 0.57).
3. **The DL link is body size and role.** Weight correlates -0.84 with DL 40 speed and -0.69 with DL game speed. Holding weight fixed DL r is 0.05 (-0.14 to 0.25); with position (DE, DT, OLB) and weight 0.02. Exploratory subgroup: edge/OLB r 0.46 (n 37), interior 0.07 (n 32). The WR link survives weight, position and log draft pick (0.53 to 0.54).
4. **The sensor does not add much to the stopwatch.** Sensor 40 peak speed correlates -0.89 with the official forty. Adding it to weight and forty: change in R-squared 0.010 (0.0001 to 0.038), coefficient 0.23 SD (0.003 to 0.447), p 0.053, Holm 0.16 (F3 pooled). OL-only and DL-only: no detectable increment. Descriptively weight + sensor R-squared 0.261 vs weight + forty 0.251 (n 280); not a test.
5. **Trench contrast (F4):** DL slope 0.52 yd/s of game top speed per yd/s of Combine speed, OL 0.09; difference 0.43 (0.21 to 0.68). Raw, before weight adjustment, so this contrast is also mostly size and role.
6. **Speed utilization (descriptive):** median game p90 / Combine peak: WR 0.79, TE 0.74, DB 0.71, DL 0.60, OL 0.49. DL minus OL 0.12 (0.10 to 0.13).
7. **Acceleration (F5, gates passed):** 40 peak acceleration vs in-game peak acceleration in the first 1.5 s: DL r 0.44 (0.25 to 0.64, Holm p 0.0005), OL 0.08 (-0.19 to 0.40). Exploratory controls: DL 0.34 with position, 0.07 with weight, 0.19 (0.00 to 0.38) with both; OL unchanged. Same story as speed: mostly size, with a small residual for DL.

## Honest reading
Strongest defensible claim: for receivers, Combine tracked top speed predicts game top speed, robust to size, position and draft capital. For DL the apparent link is mostly weight. For OL and DB no link was detected, with n about 60 per group the data cannot rule out true correlations up to about 0.35. The sensor adds little beyond the stopwatch. This is a validity and translation result, not a talent-discovery result. The within-construct link (sprint speed to game sprint speed) is the expected direction; the novelty is the position-group map and the finding that DL and OL differ mostly through size.

## Design-stage checks (looked at before the prespec)
Counts per group; 40 test-retest ICC (peak speed DB 0.90, DL 0.98, OL 0.92, TE 0.93, WR 0.88; peak acceleration 0.61 DL, 0.68 OL, 0.39 DB, 0.41 TE, -0.21 WR, so acceleration was tested only for DL and OL); split-half reliability of in-game p90 speed (DB 0.74, DL 0.91, OL 0.76, TE 0.88, WR 0.91; Spearman-Brown, 200 game splits); three in-game statistics (p90, top-5, max) were compared on reliability and p90 was fixed as primary.

## Test and look count
Pre-specified inferential tests: P1 1, F2 5, F3 3, F4 1, F5 2 = 12. Pre-declared sensitivity variants of P1: 6 (top-5 0.48, excluding TE 0.36, 150+ plays 0.33, Spearman 0.38, partial for log pick 0.38, partial for team 0.39; all intervals exclude 0). Exploratory after seeing the results (not in the prespec test list, except that `nfl_position` fixed effects were named under Controls): l3 partial correlations (21 group x control cells, pooled 3), DL and OL subgroup splits (4), R-squared comparison (4 models), negative-control exposures hand size and arm length (2, correlations -0.23 and -0.11 with game speed, showing that size measures alone correlate with game speed), l4 acceleration controls (8). About 45 numbers in total beyond the prespec. Earlier OL pressure work (about 130 looks) is not part of this count and is not re-run here.

## Data notes and checks
- Staged from Logan's machine: cleaned combine tracking, game tracking 2023 to 2025, player_play, players, combine_results, games. Regular season only (`games.season_type == REG`). Tracks with glitch flags dropped. Per-play speed is the SG-smoothed `s_sg`, same filter on both sides.
- Combine X uses attempts 1 and 2 only. 418 players have a tracked 40; 401 have game plays; 280 meet 60 or more plays and a usable 40 (WR 63, TE 19, DB 67, OL 62, DL 69).
- The DL group in `combine_position` includes OLB (13) as well as DE (24) and DT (32). This matters for the DL result.
- Combine position group is used for grouping; `nfl_position` only for fixed effects.
- Runtime: l2 takes about 5.5 minutes (bootstrap loops), l3 about 4 minutes.

## Limits
Game tracking covers only the 510 Combine-cohort players who appeared in 2023 to 2025 games, so survivorship in who stayed on the field. Top speed in games depends on route tree, scheme and opportunity, only partly absorbed by position effects and play-count thresholds. WR and DB have a narrow Combine range (SD about 0.3 yd/s). Team and player effects overlap. Interpretation of "tracking adds beyond the stopwatch" is limited by the -0.89 correlation between the two. Wave class protocol shift (earlier thread) does not affect the 40 (peak speed is stable across classes: OL 9.41, 9.40, 9.38).

## Dead ends and process notes
- First l2 run was slow (5.5 min) because bootstrap loops re-standardized by group every draw; left as is for fidelity with the prespec.
- l3 computed the bootstrap interval twice per cell; harmless but doubles the run time.

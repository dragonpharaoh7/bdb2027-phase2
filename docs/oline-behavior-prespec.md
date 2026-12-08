# Pre-specification: tracking-derived OL behavior features (written before any behavior-feature outcome or Combine result was run)

Branch `oline-behavior-features` (off `oline-phase3`). Log: `docs/oline-behavior-log.md`. Builds on `docs/oline-prespec.md` (sample, expected model, POE, 95% intervals, seed 2027 all inherited unchanged).

## What the data allow (checked before writing this)
- `game_tracking_*` holds only the 510 Combine-cohort players, not all 22. Per play there is 1 tracked OL on 74% of snaps, 2 on 21%, 3 on 4%, 4 on 1%. **No defenders, no ball, no unrelated linemen.**
- Consequences: stunt/twist reaction, rusher-relative gap integrity and true first-contact timing **cannot be measured** and are not attempted. Only own-track behavior and, on snaps with 2+ tracked OL, pair geometry.
- Look taken before this spec (not outcome related): adjacent-pair lateral gap at snap is bimodal (about 1.0 to 2.0 yd, a hole at 2.0 to 2.5, then 2.5+). **Adjacent pair = lateral gap at snap < 2.2 yd.**
- Window: `ol_passset_window.parquet` (t -0.3 to 1.5 s, 10 Hz, 19 frames, snaps with no pressure inside 1.5 s). Same snap sample as Phase 3 (0-rusher snaps dropped, 100+ snap players for player statistics).

## Frozen feature definitions
Per snap, x0 and y0 = mean x, y over t < 0; depth d(t) = x0 - x(t) (positive = backward, offense moves toward +x); lateral l(t) = y(t) - y0; speed `s_sg`.
Single-lineman features (S1 to S7):
- S1 `depth_early` = d(0.7)
- S2 `depth_late_rate` = (d(1.5) - d(1.0)) / 0.5, retreat rate in the last half second (small = anchored)
- S3 `anchor_speed` = mean `s_sg` over t in [1.1, 1.5]
- S4 `decel_ratio` = S3 / max `s_sg` over [0, 1.5] (guard: peak >= 1 yd/s, else missing)
- S5 `lateral_drift` = |l(1.5)|
- S6 `path_eff` = |displacement| / path length over [0, 1.5] (path from x, y steps)
- S7 `getoff_latency` = first t >= 0 with d(t) >= 0.5 yd (capped at 1.5)
Reference: `retreat_depth` = d(1.5) (existing), `peak_accel_05` (existing). Not new; included as baseline columns.
Pair features on adjacent pairs (P1 to P3), computed per pair-snap and credited to both linemen:
- P1 `gap_change` = |y_i - y_j|(1.5) - |y_i - y_j|(0)
- P2 `depth_stagger` = |d_i(1.5) - d_j(1.5)|
- P3 `pair_sync` = mean over t in [0.5, 1.5] of |d_i(t) - d_j(t)|
Pair features are secondary and labeled exploratory (fewer snaps, attribution to both players, pair identity not controlled).

## Context adjustment (frozen)
Snap-level residual of each feature from OLS on `nfl_position` + `short_dropback` + `season` + play_action flag (event `play_action` in window). **Not** adjusted for pass rushers encountered or dropback duration, because both are post-snap and could be mediators. Player score = mean residual. Pair features adjusted the same way.

## Block 1: reliability gate
Split-half by game (random half of each player's games, 200 splits), Spearman-Brown, players with 100+ snaps (65; pair features use players with 30+ pair-snaps). **Gate 0.60** (same as Phase 3). Also report split-half by season (2+ seasons) and one-way ICC. A feature that fails the gate is reported and is not carried into Block 2 as a primary test.

## Block 2: outcomes (gated features only)
- O1 (primary, player level): Pearson r of player feature score with shrunk POE (Phase 3 series), position-centered, bootstrap 95% CI (5,000, seed 2027), permutation p two-sided.
- O2 (snap level, within player): logit `EXP_FORM + feature_dev`, where feature_dev = snap residual minus the player mean residual, SEs clustered by player. Tests whether an unusual snap relates to pressure. **Endogeneity warning fixed in advance:** deep or fast retreat can be a result of being beaten, so a positive association is not read as causal.
- O3 (information value): replicate Phase 3 check 4: held-out half-B log loss of expected model + player half-A POE, versus the same plus the player's half-A feature mean (cross-fit over players, 200 game splits). Report mean difference and share of splits that improve.
- Multiplicity: the primary family is O1 over gated features; Holm correction across that family. O2, O3 and everything else labeled secondary and not corrected.

## Block 3: Combine link (gated features only)
Pre-specified Combine measures (all player level, position-centered, Pearson, bootstrap CI): wave push-off (Phase 3 primary), mirror push-off (Phase 3 gated measure), `drop_peak_speed_z` (the OL pass-rush-drop drill, the closest drill analogue of the set), `forty_peak_speed_z`, `wave_peak_accel_z`. Holm over (gated features x 5 measures). Class shift in the wave drill (Phase 3) is carried as a caveat. Link tests are secondary to reliability and not a confirmation of Phase 3.

## Variant ledger
Every definition tried is counted in the log. This spec fixes 7 single-lineman features, 3 pair features, 2 baseline columns. Any change after this point is a dated amendment below with reason, written before the affected test.

## Amendment 1 (written after Block 1 reliability, before any outcome or Combine test was run)
Result that triggered it: with the frozen split-half by game design every single-lineman feature scores 0.79 to 0.88, yet the one-way ICC is only 0.01 to 0.06 per snap and season-to-season correlations are 0.15 to 0.59 (n 17 to 36). Game halves inside a season share team, QB, scheme and role, so the game split rewards stable context, not just the player. The gate as specified would pass everything, which is not informative.
Change: **a feature carries into Block 2 and 3 only if it also clears a player-specific bar**: (i) crossed random-effects decomposition (snap residual ~ player + team-season, REML variance components) with the player share of between-cluster variance, and (ii) season-to-season correlation reported next to it. Bar: season-to-season r >= 0.50 in the larger pair (2024 to 2025) **or** a player variance share of at least 2/3 of (player + team-season) variance. Features that clear only the frozen game-split gate are labeled 'context-stable, not player-specific' and still go through Block 2 O1 and O3 (the primary tests need no new gate) but are reported separately. Reason for not dropping them: the Phase 3 raw pressure rate has the same property and the project wants to know whether behavior carries information the outcome rate does not.

# Pre-specification, OL Phase 3 (written 2026-12-08 before any Phase 3 result was run)

Anything below that changes later is recorded as a dated amendment at the bottom, with the reason, before the affected test runs.

## Frozen definitions
- **Sample:** regular-season OL pass-block snaps, nullified plays dropped, no pressure inside the first 1.5 s (same as 10/27). **New:** snaps with 0 rushers encountered are dropped (2,192 snaps, zero pressures, cause quasi-separation; shown in the 11/8 depth checks). Players with 100+ remaining snaps for player-level statistics.
- **Expected pressure model:** logistic, `y ~ bs(dropback_duration, df=4) + rush(1 vs 2+) + position + combine_weight`. Out-of-sample expected values for validation come from 5-fold CV grouped by player. The reported player metric uses the model fit on all snaps.
- **POE (raw)** = mean(y - expected) per player. **POE (shrunk)** = empirical-Bayes partial pooling toward the grand mean using each player's snap-level variance (as in 11/8 check H, now primary).
- **Intervals:** 95% everywhere (the 11/8 depth checks used 95%; the Phase II paper used 89%, but one convention is enough and 95% is stricter).

## Block A (POE validation). Pass conditions
1. Calibration: grouped-CV decile table, no decile off by more than 2 percentage points; report AUC, log loss, Brier.
2. Shrinkage: report raw vs shrunk, and the share of POE variance that is between-player.
3. Reliability: split-half by game (random half of games, 200 splits) with Spearman-Brown; across seasons for players with 2+ seasons. Bar 0.60.
4. Better than baseline (the key test): predict held-out snaps (half B, same players) from half-A information. Compare held-out log loss of (i) expected model only, (ii) + player raw pressure rate from A, (iii) + player POE from A, (iv) + shrunk POE from A. Coefficients cross-fitted over players (5 folds). 200 random game splits. Report mean log-loss difference and the share of splits where POE beats raw rate. POE counts as better if it wins in a majority of splits and the mean difference is positive.
5. Convergent: correlation of POE with POE built from peak_pressure_probability_allowed.
6. Face validity: top 10 and bottom 10 by shrunk POE with snap counts.
If check 4 fails, POE is presented as a cleaner descriptive measure and nothing more.

## Block B (wave subreps). Gate
- Cut the shuffle part of each wave rep at lateral reversals (`shared/reversals.py`, min_v 0.75). Subrep = one reversal to the next. Reversal push-off = peak smoothed acceleration in the 0.2 to 0.5 s after the reversal crossing.
- No odd/even pairing. Reliability from first half vs second half of subreps and from same-direction (left-going vs right-going out of the reversal) matched pairs, Spearman-Brown. Adjusted for entry lateral speed within player by residualizing.
- Player wave score = mean push-off over shuffle subreps, centered within position. **Gate: split reliability >= 0.60.** If it fails, the Phase II whole-shuffle peak accel (0.52 to 0.57) is the fallback, labeled below the bar.

## Block C (the link). One primary test
- Primary: shrunk POE (all snaps) vs wave push-off score, player level, Pearson r, position-centered, bootstrap 95% CI (5,000 resamples, seed 2027), two-sided permutation p. Directional expectation: negative (harder push-off, less pressure over expected), but p reported two-sided.
- Disattenuation from both reliabilities, reported as an upper reference only.
- Controls: position and combine weight (partial r).
- Forking-path disclosure: the wave lead was found in Phase II as 1 of 11 tests (Holm p 0.041 on the 10/27 spec, 0.075 and 0.14 on the 11/8 variants). The Phase 3 test is not independent of it: same players, same drill, same outcome family. It cannot be called a confirmation.
- Weak replication checks (no new data exist): sign and size by draft class (2023, 2024, 2025), permutation test, POE from game-halves.
- Secondary (labeled): shuffle vs run-out phase; brake; mirror drill.

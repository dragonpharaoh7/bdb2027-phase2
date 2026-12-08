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

## Amendment 1 (2026-12-08, before the link was run; only Combine traces and reliability were looked at, no POE)
Reason: three wave traces showed the shuffle also travels in x (the path is not purely along y), so a y-only sign change misses turns where the athlete reverses along x and detects some that are weak. The prespec named `shared/reversals.py`; that stays as a sensitivity.
- **Primary subrep cut:** speed troughs. Within the shuffle phase (start to the run-out start, Phase II rule: last frame under 2 yd/s before peak speed), a reversal is a local minimum of smoothed speed `s_sg` below 1.2 yd/s with at least 0.8 s between troughs. The start-from-rest and the run-out start are not subreps. A subrep begins at a trough.
- **Per subrep:** push-off = max `a_sg` in the 0.6 s after the trough; brake = min `a_sg` in the 0.6 s before; entry speed = max `s_sg` in the 0.8 s before; exit direction = dominant axis and sign of displacement over the 0.8 s after (4 types: +y, -y, +x, -x).
- **Reliability designs (all position-centered, Spearman-Brown):** (a) first half vs second half of a player's subreps in time order; (b) alternate subreps of the *same type* (rank within type, odd vs even); (c) one-way ICC of the mean. Gate 0.60 on (a) and (b); (c) is reported.
- Not chosen by looking at POE: no definition above was compared against POE. The link run uses whichever of raw or entry-speed-adjusted push-off is declared primary below; **primary = raw push-off (mean over subreps)**, adjusted version secondary.

## Amendment 2 (2026-12-08, after Block B reliability, before the link was run)
- A trough-prominence filter (min prominence 0, 0.5, 1.0, 1.5 yd/s) was tried because the first example trace showed two weak troughs. Stricter filters *lowered* push-off reliability (first vs second half 0.51, 0.41, 0.36, 0.37) because players keep fewer subreps. Decision: keep the Amendment 1 rule with no prominence filter (0). Sweep in docs/phase3_tables/B_results_prom*.json.
- **Gate outcome:** push-off, first half vs second half of subreps 0.51 (n 99, fails 0.60). Same-type alternating pairs 0.69 (but n only 50). The prespec required both; so the wave push-off score is **below the gate**. Per the prespec fallback, the link is still run (the Kaggle rule needs a tested bridge) and labeled as built on a below-gate measure. The Phase II whole-shuffle peak accel (0.57, n 120) is run as a labeled alternative, not as the primary.
- **Primary link, frozen:** mean subrep push-off per player (players with 2+ subreps), centered within position, vs shrunk POE (65 OL with 100+ snaps, 0-rusher snaps dropped, spline expected model). One test. Everything else in c_link.py is labeled secondary or sensitivity and is not corrected for multiplicity.

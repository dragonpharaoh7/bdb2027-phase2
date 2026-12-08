# OL Combine measurement validity: work log

Autonomous session, 2026-12-08 (started about 21:22 UTC, Sonnet 5.5). Branch `oline-measurement`, off `oline-outcomes-units` (which sits on `oline-phase3`). Question: what can the Combine OL sensor drills measure, independent of any game outcome? Frozen plan: `docs/oline-measurement-prespec.md` (committed before any result). Code: `idea2/measurement/` (run from the repo root in order m1 to m7; `mcommon.py` holds helpers). Tables: `docs/measurement_tables/`. Figures: `figures/measurement/`. Writeup section: `docs/oline-measurement-writeup.md`.

## Bottom line
1. **Only the 40-yard dash has true repeat reps.** 84 of 121 OL ran two 40s. Sensor peak speed ICC 0.92 (95% 0.88 to 0.95), 10 to 30 yd split 0.93, tracked time to 30 yd 0.70, to 10 yd 0.56, peak acceleration 0.60 (0.36 to 0.71). The wave and mirror drills have one rep per player; the pass-rush drop has two reps but they go to opposite sides.
2. **Wave push-off is almost entirely class offset plus noise.** Class explains 22% of subrep variance. Single-subrep ICC 0.25 (position only), 0.04 (0 to 0.18) with position and class removed. Mirror push-off ICC 0.46 (0.27 to 0.61), no class effect, about 5 subreps for 0.80.
3. **Protocol drift is real for the 2025 wave drill and not explained by athlete differences.** Shuffle y range 5.9 / 6.2 / 3.7 yd, mean speed 2.25 / 2.04 / 1.40 yd/s (2023 / 2024 / 2025). Controls flat. DL wave shows the same direction. Cause undocumented.
4. **Construct validity: speed yes, in-game movement no.** Sensor 40 speed vs stopwatch 40 r -0.92; wave run-out speed vs 40 0.39; mirror push-off 0.23; wave push-off 0.19 (CI includes 0). Wave push-off vs entry speed 0.63 (pace artifact). No drill score relates to in-game pass-set movement after position and class centering (max |r| 0.17, all 24 intervals span 0).
5. **Power.** With 89 linked OL the observed-r MDE is 0.29. After dividing by reliabilities, smallest detectable latent r vs peak pressure probability: 0.37 (40 peak speed), 0.40 (mirror whole-shuffle accel), 0.44 (mirror push-off), 0.46 (40 peak accel), 0.53 (wave, class offset left in), above 1 for class-centered wave and pass-rush drop acceleration. A true r of 0.30 needs 94 to 260 players for the better measures; 89 exist.
6. **Forking paths calibrate the earlier lead.** At n 50 and no true link, the chance the best of 25 looks has |r| at least 0.27 is 29% (variants correlated 0.8), 52% (0.5) or 76% (independent). The Phase 3 notes count about 25 looks.

## Setup
- Data staged from Logan's local `data/processed` through the device tools (clean/combine_tracking, ol_passset_features, ol_passset_window, player_play, parquet/{combine_results, players, games}, idea2/poe_player). Game tracking not needed. Copied into `data/processed/` (gitignored). pip installed scipy, matplotlib, statsmodels, pyarrow, scikit-learn.
- Subrep extraction re-implemented in `mcommon.subreps` with the Phase 3 Amendment 1 rule. Reproduces 295 wave and 276 mirror subreps exactly.
- Local branch initially tracked `origin/oline-outcomes-units` by accident; upstream unset, no push to that branch.

## Q1 Rep structure (m1_retest.py, M1_coverage.csv)
OL players by drill (121 OL total): wave 120 and mirror 121 (1 rep each, none with two), pass-rush drop 120 (118 with two reps), screen 119, OL pull drills 93 to 119 (1 rep), 40 yd 95 (84 with two), short shuttle 54 (13 with two), 3-cone 48 (7 with two). The `attempt` field is a session counter, not a rep index (2025 values start later: e.g. drop attempts 5 to 7, screen 8 and 9), so it is not used.
Dead end avoided: the pass-rush drop looked like a clean two-rep test-retest (118 players, 2 reps). Checking the lateral displacement showed rep 1 goes toward -y (mean -1.95 yd) and rep 2 toward +y (+1.62 yd) for 111 players. Treated as left vs right (cross-side), not replicates. The first run (rep 1 vs rep 2) gave ICC 0.41 for peak speed and 0.02 for accelerations; the side-paired run gives 0.42 and 0.03.

## Q2 Test-retest where reps exist (M2_retest.csv/json)
40 yd, 84 players with 2 reps, time-order rep 1 vs 2, ICC(A,1), player bootstrap 95%:
- peak speed 0.92 (0.88 to 0.95), SEM 0.10 yd/s, MDC95 0.27 yd/s
- 10 to 30 yd split 0.93 (0.91 to 0.96), SEM 0.018 s, MDC95 0.049 s
- time to 10 yd 0.56 (0.33 to 0.70), to 20 yd 0.63, to 30 yd 0.70, to 40 yd 0.74 (n 55 only: the tracked segment often ends before 40 yd from the detected start)
- peak acceleration 0.60 (0.36 to 0.71), MDC95 1.34 yd/s^2 (1.76 SD of a single rep)
- No systematic rep 2 minus rep 1 shift (about -0.015 s for t40 in every class).
Stopwatch vs sensor: sensor time to 40 yd correlates 0.75 with the stopwatch 40 (n 88) and runs 0.32 s longer on average (start-detection definition); sensor 10 yd vs stopwatch 10 yd split 0.38 (stopwatch 10-yd split is very noisy). Sensor peak speed vs stopwatch 40 r -0.92.
Amendment: the prespec fixed t10, t40, peak speed, peak acceleration. t40 is available for 55 players only, so t20, t30 and the 10 to 30 split were added (labeled; the 10 to 30 split is the most reliable timing summary). Not chosen by outcome.
Pass-rush drop, side-paired (111 players, labeled cross-side agreement): peak speed 0.42 (0.26 to 0.56), acceleration in 0.5 s 0.03 (-0.03 to 0.10), peak acceleration in 1 s 0.03, duration 0.13, depth 0.03.

## Q3 Variance decomposition (m2_variance.py, M3_variance.csv/json, M3_k_curve.csv)
Subrep-level, one-way ICC on residuals, bootstrap over players (1,000).
- Wave push-off (119 players, 295 subreps): 0.25 (0.12 to 0.39) position only; 0.04 (0 to 0.18) position and class; 0.08 with type and order added. Variance shares of raw push-off: class 22.2%, position 0.2%, player (after both) 3.1%, subrep residual 74.6%.
- Wave entry speed ICC 0.09 position only, 0.00 with class; brake 0.07 and 0.00; push-off adjusted for entry speed 0.00.
- Mirror push-off (121 players, 276 subreps): 0.46 (0.26 to 0.62) position; 0.46 (0.27 to 0.61) with class; class explains 0.4% of variance. Brake 0.07, entry 0.07, push-off adjusted for entry 0.12.
- Subreps needed for reliability 0.60 / 0.80 / 0.90 (Spearman-Brown from the single-subrep ICC): mirror 1.8 / 4.8 / 10.7; wave position only 4.4 / 11.8 / 26.5 (not a real player signal, it is class offset); wave position and class 36 / 96 / 217. Median subreps per player is 2 (wave 2.5 mean, mirror 2.3).
- Caveat: subrep ICC assumes subreps are exchangeable. Within one rep they share fatigue, pace and set-up, so these numbers are upper bounds on the repeat-day reliability. The 40 gives the only calibration: its peak acceleration repeats at 0.60 across reps.

## Q4 Protocol drift (m3_drift.py, m3b_wave_geometry.py; M4_drift_all.csv, M4b, M4c)
- Full family: 419 drill by position group by descriptor cells with at least 10 players per class (9 descriptors: duration, path length, net displacement, start x and y, trough count, peak speed, peak acceleration, mean speed). 245 cells have BH q below 0.05. Class differences in clip length and set-up are the rule, not the exception (all five position groups), so the family on its own does not isolate the wave. Tested drills include wave (7 of 9 OL cells), screen (7/9), pass-rush drop (6/9), mirror (5/9), 40 (4/8: start x, tracked distance, net displacement and peak acceleration; peak speed and duration unchanged), 3-cone 0/9.
- Wave geometry in the shuffle phase (OL, 36 / 46 / 38 players): y range 5.94 / 6.22 / 3.71 yd, x range 5.24 / 4.46 / 3.42, mean speed 2.25 / 2.04 / 1.40, peak speed 3.93 / 3.86 / 2.81, peak acceleration 4.92 / 4.75 / 3.99, trough rate 0.33 / 0.37 / 0.50 per second, shuffle duration 11.4 / 12.9 / 9.1 s, run-out peak speed 7.25 / 7.43 / 7.41.
- Controls by class (OL): weight 313 / 314 / 316 lb, 40 sensor peak speed 9.41 / 9.40 / 9.39, 10 to 30 yd split 2.28 / 2.29 / 2.28, stopwatch 40 5.19 / 5.14 / 5.14, height +0.5 SD in 2025, sensor 40 peak acceleration -0.5 SD in 2025 (p 0.017).
- DL front-start wave drill (different drill name, DL only): path length 41.8 / 51.0 / 31.0 yd, mean speed 3.55 / 3.80 / 3.16, peak acceleration 5.96 / 6.24 / 5.54. Same direction as the OL wave in 2025, smaller. TE, WR and DB rows are in M4_drift_all.csv.
- Mirror drill also changed: y range 3.10 / 2.96 / 3.91 yd, trough count 4.6 / 4.4 / 3.9, shuffle duration 7.2 / 6.7 / 6.3 s, but push-off class offsets are about nil (class R^2 0.4%), so the mirror push-off is not a casualty.
- Reading: the 2025 wave was a shorter shuffle at lower speed with similar run-out speed. It looks like a change in cone spacing, drill instructions or recording window. No documentation available, so it stays an inference. Wave push-off cannot be compared across classes without centering, and centering removes most of its reliable variance (Q3).

## Q5 Construct validity (m4_construct.py; M5_construct_corr.csv, M5_extra_pairs.csv, M5_ingame_reliability.json)
- Player-level means, correlations after centering on position (and on position-by-class), Fisher intervals. In-game movement: player means of peak speed, peak acceleration in 0.5 s and retreat depth over pass-set snaps with at least 30 snaps (74 players); game-split reliability 0.91 / 0.95 / 0.95 (random half of games, 200 splits).
- Speed construct: sensor 40 peak speed vs stopwatch 40 -0.92 (n 95), 10 to 30 yd split 0.96; wave run-out peak speed 0.39 (n 94); mirror push-off 0.23 (n 95; interval 0.02 to 0.43); wave push-off 0.19 (n 93; -0.02 to 0.40) vs 40 speed (signed so faster is positive).
- Artifact: wave push-off vs wave entry speed 0.63, mirror 0.70. Wave vs mirror push-off 0.11 (n 119).
- Size: weight vs stopwatch 40 r 0.12 (OL range is narrow, 300 to 320 lb typical).
- In-game movement: 24 drill-score by in-game cells; with position and class centering max |r| 0.17 and no interval excludes 0; with position-only centering one of 24 does (wave push-off vs in-game acceleration 0.24, driven by class offset, expected 1 in 24 by chance). Sensor 40 peak speed vs in-game peak speed 0.06 (n 60, -0.22 to 0.33); sensor 40 peak acceleration vs in-game acceleration -0.13 (n 60).
- Read: the drill scores that repeat track speed, the construct they should track. Nothing in the drill set shows detectable convergent validity with pass-set movement, but the power at n 60 to 74 is only enough for |r| of about 0.33, and the constructs differ (top-end speed vs a 0.5 s pass-set burst).

## Exploration: which summaries repeat? (m5_alternatives.py, M6_alternatives.csv; exploratory, 24 metrics)
Labeled exploratory; no link to outcome was computed with any of them.
- 40: peak speed 0.92, speed at 2 s 0.69, distance at 3 s 0.62, speed at 1 s 0.56, mean acceleration 0 to 2 s 0.57, peak acceleration 0.60.
- Pass-rush drop (cross-side): peak speed 0.42, everything else 0.00 to 0.06 (speed at 1 and 1.5 s, distance, time to 3 yd of depth, mean speed in 2 s, acceleration).
- Mirror (halves of the shuffle, Spearman-Brown, position and class centered): peak acceleration 0.80, top-3 acceleration 0.79, peak speed 0.75, mean absolute acceleration 0.75, path rate 0.60, mean speed 0.60.
- Wave (same design): peak speed 0.45, mean absolute acceleration 0.35, top-3 acceleration 0.34, peak acceleration 0.27, mean speed 0.17, path rate 0.11.
- Pattern: speed-based summaries repeat better in the 40 and the wave, acceleration-based ones repeat as well in the mirror. There is no universal rule that acceleration is worse; it depends on the drill and on how steady the protocol is. Mirror numbers are within-rep and optimistic.

## Q6 Minimum detectable effects (m6_power.py; M7_mde.csv, M7_n_needed.csv, M7_sim.json)
- Observed-r MDE (80% power, alpha 0.05 two-sided) by n: 50 0.39, 65 0.34, 74 0.32, 89 0.29, 121 0.25, 200 0.20, 400 0.14.
- Reliabilities used: Combine side from Q2 and Q3 (wave class-centered 0.09, wave position only 0.46, mirror push-off 0.66, mirror whole-shuffle halves 0.80, 40 peak speed 0.96 as two-rep Spearman-Brown, 40 peak acceleration 0.60, drop acceleration 0.03); game side POE 0.51, peak pressure probability 0.67, in-game movement 0.95 (all from the earlier logs or Q5).
- Smallest detectable latent correlation, 89 linked OL, vs peak pressure probability: 0.37, 0.40, 0.44, 0.46, 0.53, then above 1 for the class-centered wave and the drop acceleration. With the 65-player POE sample vs POE: 0.49 (40 speed), 0.53, 0.59 (mirror), 0.62, 0.71, above 1.
- n needed for a true correlation of 0.30 (80% power) vs peak pressure probability: 134 (40 peak speed), 161 (mirror whole-shuffle accel), 195 (mirror push-off), 215 (40 peak acceleration), 281 (wave, class offset inside), 1,445 (wave, class-centered), 4,337 (drop acceleration). Against in-game movement (reliability 0.95): 94 to 137 for the better measures.
- Winner's curse (n 50, wave position-only reliability and POE): when the effect is significant, the observed r averages 0.33 to 0.45 whatever the truth, so a significant r of 0.27 to 0.30 at n 50 is expected from a true latent correlation anywhere from 0.1 to 0.9 (M7_sim.json).
- Forking-path simulation (4,000 draws per cell): K looks at 50 players with no true link; chance that the best |r| reaches 0.27: K=1 5% to 7%, K=5 15% to 26%, K=25 29% (rho 0.8), 52% (0.5), 76% (0), K=95 40% to 99%. The earlier thread counted about 25 looks, so r of about 0.27 to 0.30 is not surprising. The single pre-specified primary (p 0.055) is not affected by this.

## Variant count
This thread: 6 scripts, no outcome tested against any Combine variant. Drift family 419 cells; construct validity 240 + 30 pairs; alternative summaries 24; MDE tables are deterministic. Correlations are reported in full; the writeup quotes only the ones named in the prespec plus the in-game family.

## Dead ends and corrections (in order)
1. First variance script bootstrapped with `pd.concat` per resample; timed out at 2 min. Rewrote with numpy sums. No change in estimates.
2. First drift table printed NaN q-values because one cell had zero variance (NaN p) and `multipletests` returned NaN for the whole family. Dropped the NaN cell; 245 of 419 q below 0.05.
3. Alternatives script labeled the half-split reliabilities unscaled (string match "halves" vs "half"), and bootstrapped a Spearman-Brown interval for ICC rows. Corrected: halves designs use Spearman-Brown, repeat designs use ICC with their own bootstrap. All numbers above are from the corrected run.
4. Figure bugs: a helper name clashed with a loop variable, and `r.combine` returned a pandas method instead of the column (printed the whole row on the chart); both fixed and the figures re-inspected. Title of the forking figure first said "more likely than not", which only holds for the 0.5 and 0 variant correlations; changed to the 29% to 76% range.

## Not done
- No drill documentation was available (NFL Combine drill specs by year); the protocol claim rests on geometry. Logan or the instructor could check the Kaggle data page or NFL operations notes.
- 3-cone and short shuttle have only 7 and 13 repeat players; not analyzed for test-retest.
- Errors-in-variables latent-correlation estimates for the mirror and 40 measures vs POE were not rerun with the new reliabilities; the earlier thread's estimator (heteroscedastic latent bivariate normal) could take them.
- No attempt to rescue the wave by normalizing for shuffle width: with entry speed removed, push-off has ICC 0.00, so there is nothing left to normalize toward.

## Open items for Logan
- Whether the Kaggle writeup leads with measurement validity. Scoring: football 30%, data science 30%, writeup 20%, visualization 20%. The measurement angle is strong on data science and visualization and honest on the football side, but it links Combine tracking to game tracking (pass-set movement), not to a pressure result; the competition rules require an explicit Combine-to-performance link, and the in-game movement test is a null. It may read as a limitation study. State that framing choice.
- Confirm drill protocol by class (the 2025 wave) from NFL or Kaggle documentation.

# OL work log (Phase 3, OL pass-pro idea)

Autonomous session, started 2026-12-08 18:13 UTC. Logan was away and asked not to be questioned. Every step, decision, result and dead end goes here, newest at the bottom. Model: Claude Opus 5.5 at start, switched to Sonnet 5.5 at Logan's request around 18:15 UTC (all later work is Sonnet 5.5).

## Setup
- Read Phase 3 plan, idea 2 decisions log, rework plan, lit-07, data inventory, Phase II doc, 11/8 notes (project files).
- Repo cloned to a cloud sandbox (shallow). Logan's local copy (C:\Users\16149\Desktop\bdb2027-phase2) was read through the device tools; the cleaned parquet files needed for the OL work (clean/*, idea2/*, parquet/{players,combine_results,games,career,combine_tracking}) were staged to the sandbox and copied into `data/processed/` (gitignored). Raw CSVs and the three large game_tracking parquet files were not staged (not needed: `ol_passset_*` and `player_play` already hold the OL pass-pro features).
- GitHub: `add_repo` with push access attached the repo but `push_check` came back **refused** (the Claude GitHub App is not installed for this repo). A push may fail; fallback is writing files back to Logan's local folder through the device tools and leaving a patch/bundle.
- Python env in sandbox: pip installed statsmodels, scikit-learn, scipy, matplotlib, pyarrow.
- Branch `oline-phase3` created off `a3c05e3 (1103 final)`.

## Block A: validate POE (idea2/phase3/a_validate_poe.py, a2_reliability_extra.py; tables in docs/phase3_tables/A*)
Decisions (all in docs/oline-prespec.md, committed before results): drop 0-rusher snaps; expected model with a 4-df spline on dropback time capped at 6 s (3.2% of snaps are longer; patsy's bs() can't extrapolate so the cap was needed. First two runs crashed on this, logged as a dead end, fixed by capping); players with 100+ snaps (65 after the 0-rusher drop, one fewer than Phase II); 95% intervals; empirical-Bayes shrinkage as primary.
Results (46,364 snaps, 89 OL, 65 with 100+):
1. **Calibration: pass.** Grouped-CV (5 folds, whole players held out) AUC 0.767, log loss 0.2570 (intercept-only 0.2961), largest decile gap 1.0 point. The linear Phase II spec had AUC 0.762 and a 4.4 point worst-decile gap, so the spline fixes the calibration problem seen in the 11/8 checks.
2. **Shrinkage:** 62% of POE variance is between-player (the rest is sampling noise); mean shrink weight 0.68. A ridge/random-intercept logit with an offset gives effects correlated 0.995 with the empirical-Bayes ones, so the shrinkage method does not matter.
3. **Reliability: mixed, and this is the weakest point.** Split-half by game (200 random splits, Spearman-Brown): raw pressure rate 0.66 (95% range 0.49 to 0.78), POE 0.51 (0.29 to 0.69). POE is *less* reliable than raw rate under every cut tried (A3b table). It reaches 0.60 to 0.66 only for players with 300+ snaps (n 51) or with random-snap halves; odd vs even week halves for 100+ snaps give 0.35. Across seasons POE is 0.39 (2023 to 2024, n 16) and 0.30 (2024 to 2025, n 33). So POE does **not** clear the 0.60 bar at 100+ snaps when halves are cut by game. Reason is plausible rather than proven: raw pressure rate carries stable team, QB and scheme context that POE partly removes.
4. **Better than baseline: small but consistent.** Held-out snap log loss (200 game splits, cross-fitted over players): adding the player's half-A raw rate improves on the expected-model-only baseline by 0.00023 (positive in 91% of splits); adding half-A POE by 0.00056 (99.5%); shrunk POE by 0.00064 (100%). Shrunk POE beats raw rate by 0.00041 (97.5% of splits; 95% range 0.000002 to 0.00085), POE by 0.00033 (96%, range includes 0). Gains are about 0.2% of the log loss: tiny in size. The splits overlap, so the 'share of splits' is not a p-value.
5. **Convergent: pass.** POE vs POE built from the continuous peak_pressure_probability_allowed r 0.90 (Spearman 0.90). The continuous version has reliability 0.66 (by game) vs 0.51 for binary POE, so it is the more stable outcome. Not made primary (the prespec fixed binary POE) but reported as a sensitivity in the link.
6. **Face validity:** lowest POE (best) Joe Alt, Ozzy Trapilo, Grey Zabel, Tyler Steen, Anton Harrison, Darnell Wright; highest Marcus Mbow, Asim Richards, J.C. Latham, Blake Freeland. Most of the best are 2023 to 2025 first or second round picks; I did not check this against outside rankings (not available offline), so read it as a sanity read only. Intervals are wide: the 95% interval excludes zero for about 10 of the 20 plotted linemen (the better half of the best and worst 10 are the high-snap players).
7. **Team clustering:** teams explain 61% of the variance in shrunk POE across 65 OL vs 45% expected by chance with this team structure (permutation p 0.035). Some of the POE signal is team (QB, scheme, play calling, tracked rusher quality), not the lineman. This is the biggest caveat for the metric.
Overall Block A read: POE is calibrated, shrinkage is well behaved, and it predicts held-out pressure slightly better than raw rate, but reliability at 100+ snaps is about 0.5 and team context is substantial. Fails the prespecified 0.60 reliability bar under the by-game cut; passes check 4 (marginally in effect size). Per the prespec, POE is carried forward as the metric but with the reliability caveat stated plainly.
Figures: figures/phase3/fig1_calibration.png, fig2_shrinkage.png, fig3_leaderboard.png.

## Block B: wave drill subreps (idea2/phase3/b_wave_subreps.py, b2_class_shift.py; tables B*, figures fig4, fig6, fig7)
Decisions are in docs/oline-prespec.md Amendments 1 and 2. Summary of what happened, in order:
1. Looked at three wave traces. The shuffle also travels in x, so y-only reversals (`shared/reversals.py`) miss some turns. Amendment 1 switched the primary cut to speed troughs (< 1.2 yd/s, 0.8 s apart) between the start and the run-out start. This was decided looking at Combine traces and reliability only, never at POE.
2. Result: 120 reps, 295 subreps, 119 OL, median 2 subreps per player (4.4 troughs per rep, but the first (start from rest) is dropped). Push-off lands a median 0.3 s after the trough (matches the Phase II 0.2 to 0.3 s finding).
3. **Reliability (gate 0.60, both designs required): not passed.** Push-off first vs second half of reversals 0.51 (n 99). Same-type alternating pairs 0.69 (but only 50 players have two same-type reversals). ICC-based reliability of the mean 0.46. Braking 0.41 / 0.65. Entry-speed-adjusted push-off 0.02 (the stable part of push-off is mostly how fast the player enters the reversal: push-off rises 0.92 yd/s^2 per yd/s of entry speed, partial R2 0.40). y-reversal push-off (Phase II tool) 0.08. Whole-shuffle peak accel (Phase II lead) 0.57 (n 120).
4. **Dead end:** a prominence filter (0.5, 1.0, 1.5 yd/s) to remove weak troughs lowered reliability (0.41, 0.36, 0.37) because players keep fewer reversals. Kept the original rule. Sweep in B_results_prom*.json.
5. **Surprise found after the first link run (post hoc, flagged):** the wave metrics shift sharply by Combine class. Mean push-off 4.33 / 3.54 / 2.80 yd/s^2 and entry speed 2.66 / 2.28 / 1.78 for the 2023 / 2024 / 2025 classes, while 40 peak speed (9.41 / 9.40 / 9.38) and wave run-out peak speed (7.25 / 7.43 / 7.41) are the same, and 2025 wave clips are shorter (124 vs 161 and 165 frames). That points to how the drill was run (pace, number or length of shuffles, protocol), not athlete ability. After removing the class offset, push-off reliability drops from 0.51 to 0.20 (braking 0.13, entry speed 0.27). So **a good part of the reliability of every wave measure, including the Phase II 0.57 lead, is the class offset.** This is the strongest 'do not take drill data at face value' finding of the project. I did not find protocol notes in the data files; confirming the cause needs the NFL or Kaggle documentation (open item).

## Block C: the link (idea2/phase3/c_link.py; tables C_results.json; figure fig5)
Primary (frozen in Amendment 2, run once): shrunk POE vs mean wave push-off, within position, players with 2+ subreps and 100+ snaps.
- **n 50, r = -0.27. Bootstrap 95% interval -0.51 to -0.02, Fisher interval -0.51 to +0.01, permutation p 0.055, Spearman -0.29, partial r controlling weight and position -0.29.** Sign matches the Phase II lead; size is smaller than the Phase II r of -0.35 and the interval does not clearly exclude zero. By the standard I set (one pre-specified test, 95% interval), this is a weak, borderline negative association, not a confirmed finding. Slope: -0.41 percentage points of POE per 1 yd/s^2 of push-off (SD of push-off 0.91).
- Reliabilities used for the ceiling: wave 0.51, POE 0.51; ceiling 0.51; disattenuated r -0.53. Reported as an upper reference only.
- Weak replication, none independent (same players, same drill): by draft class r -0.45 (2023, n 13), -0.53 (2024, n 19), -0.35 (2025, n 18); by season POE r +0.05 (2023, n 9), -0.46 (2024, n 27), -0.37 (2025, n 44); POE from random game halves vs wave: mean -0.23, negative in 99% of 200 splits. All same sign, intervals wide.
- Secondary / sensitivity (uncorrected, labeled): raw POE -0.30; continuous-outcome POE -0.19; players with 3+ reversals -0.48 (n 28); entry-speed-adjusted push-off -0.33; braking +0.19; entry speed alone -0.12; Phase II whole-shuffle peak accel -0.23 (n 64); the Phase II feature under the new POE -0.30 (n 65); mirror peak accel +0.05, mirror brake -0.12.
- **Post hoc, exploratory (not a result of record):** removing the Combine-class offset from both sides gives r -0.41 (bootstrap -0.61 to -0.20, permutation p 0.002, n 50) for push-off and -0.32 (-0.54 to -0.07, p 0.008) for the whole-shuffle measure. These are larger than the 0.32 ceiling implied by the class-centered reliability (0.20) and POE (0.51), which means the estimate is probably inflated by chance in a 50-player sample, or the reliability estimates are too low. Treated as hypothesis-generating. Counting every variant tried this session (about 14), none of the secondary numbers should be read as a finding.

## Block D: Kaggle notebook (kaggle/build_notebook.py, kaggle/bdb2027_oline_pass_pro.ipynb)
- Built with nbformat from `build_notebook.py`, sections named as the rubric (1 Motivation to 7 References / Reproducibility). It reads only `player_play`, `players`, `games`, `combine_results`, `combine_tracking` CSVs. Game tracking is **not** needed: every game-side variable in POE comes from `player_play`.
- Executed end to end locally from the raw CSVs through nbconvert: 0 errors, about 40 s, 5 figures plus a robustness table, all numbers in Sections 2 to 4 printed by code. **Not run on Kaggle itself** (no Kaggle runtime available here), so the `/kaggle/input` path search and the Kaggle package versions are untested.
- Difference from the repo run: the repo pipeline drops 81 lineman plays with incomplete tracking windows, so the notebook has 46,434 snaps and 66 players with 100+ snaps (repo: 46,364 and 65). Notebook primary link r = -0.30, permutation p = 0.031 (n 51). Repo primary r = -0.27, p = 0.055 (n 50). **One extra lineman moves the permutation p across 0.05.** The repo run is the run of record (pre-specified); both are disclosed in the notebook (Section 7).
- Prose is a first pass for Logan to put in his own voice. No em dashes, no second person, short sentences. Not set to Public (needs Logan's Kaggle account).

## Block E
- `docs/oline-exec-summary.md`: one page, written from computed numbers.
- `docs/phase3_README.md`: run order. requirements.txt gained patsy, nbformat, nbconvert, ipykernel.
- Repo cleanup: only the Office lock file `~$BDB2027_PhaseII_TwoIdeas.pptx` removed (it was tracked). Other candidates listed in the README, left for Logan.
- Not done: contribution narrative (depends on group vs individual, an open item for Logan), Kaggle public set and submission, mirror drill subreps, rusher-to-blocker matching with the DL cohort, a team-season fixed-effect model.

## Correction to an earlier log line
- Setup said a push may be refused (`push_check`). The push of branch `oline-phase3` to origin worked.

## Robustness of the primary link (idea2/phase3/e_robustness.py, E_robustness.json). Secondary, run after the primary; **these weaken the primary**
- Leave-one-out r ranges from -0.32 to -0.22 (n 50). Dropping the one |z| > 2.5 point gives -0.29. No single lineman carries it.
- **The association shrinks as POE gets more reliable:** r = -0.27 (100+ snaps, n 50), -0.24 (200+, n 44), -0.15 (300+, n 38), -0.10 (500+, n 29). If the link were real and only attenuated by POE noise, the estimate should grow with snaps. It falls. That pattern is what a noise-driven association looks like.
- **Team demeaned (teammates only, 36 linemen on 14 teams): r = -0.06.** The association lives between teams, not between teammates. That fits a team or scheme confound as much as it fits a real player trait. n is small, so this cannot rule out a real within-team effect.
- Position: tackles r = -0.42 (n 23), guards -0.12 (n 22). Centers too few (5). Not a pre-specified split; do not read much into it.
- Minimum reversals: 3+ gives -0.48 (n 28), 4+ -0.19 (n 7).
- **Overall read on the OL question, stated plainly:** (1) POE is a valid, calibrated descriptive metric that is slightly better than raw rate at predicting held-out pressure, with modest reliability (about 0.5 at 100 snaps) and sizeable team context; (2) the Combine wave link is a weak, borderline, unreplicated lead (r -0.27, p 0.055) that gets smaller with more snaps and disappears among teammates; (3) the wave drill data change by class in a way that looks like a protocol change, which by itself undermines the Combine side. It is a weak bridge. The honest Kaggle framing is a metric paper with a tested but inconclusive bridge, plus the data-quality finding.

## Round 2 (Logan: "keep going"): stress tests, the one-lineman discrepancy, mirror drill
Scripts: idea2/phase3/f_estimators.py (F_estimators.json, F2_classFE_checks.json), g_mirror.py (G_mirror.json); b_wave_subreps.py now takes `DRILL=` and `TAG=` env vars. All of this is secondary and post hoc. The primary (r -0.27, p 0.055) is unchanged and stays the run of record.

**1. The notebook vs repo discrepancy is one player.** Torricelli Simpkins (G) has 99 snaps in the repo sample (70 snaps of the 81 dropped tracking-window plays are spread over many players) and crosses 100 in the notebook. He has 3 wave reversals, push-off -1.83 yd/s2 below position average and POE +5.6 points, so he sits exactly on the negative trend. Adding him moves r from -0.27 to -0.30 and the permutation p from 0.055 to 0.031. It is a real sensitivity of the p-value to a single player near the cutoff, not an error.

**2. Reliability-aware estimators (heteroscedastic latent bivariate normal, known measurement variances, profile likelihood over rho):**
- Latent correlation, position-centered, n 50: MLE -0.64, 95% profile interval -0.95 to -0.08, flat-prior posterior median -0.58, 98% of the posterior below zero. The interval is very wide: with reliabilities near 0.5 on both sides the latent correlation is poorly pinned down. This agrees with the disattenuated -0.53 and does not add independent evidence.
- Empirical-Bayes shrunk push-off vs shrunk POE: r = -0.29 (n 50).
- Class-centered latent version (post hoc): MLE at the grid edge (-0.95), interval -0.95 to -0.48. Not credible as an estimate (edge solution), reported for completeness.

**3. Class- and team-aware models (post hoc, specified after seeing the class shift, which is documented):**
- OLS with position, weight and draft-class fixed effects, SEs clustered by team (28 teams): slope -0.82 percentage points of POE per 1 yd/s2 of push-off (95% CI -1.37 to -0.26, p 0.004). This is about double the plain slope (-0.41). Mixed model with a team intercept: -0.82, p 0.002 (team share of variance 12%).
- Team-cluster bootstrap of the plain r: -0.27, 95% interval -0.52 to -0.06 (28 teams).
- With class fixed effects the earlier 'shrinks with more snaps' pattern goes away: slope -0.80 (100+ snaps), -0.83 (200+), -1.05 (300+), -0.76 (500+, p 0.09, n 29). So the earlier attenuation was partly class noise in the wave measure. Dropping one class at a time: -0.79 (drop 2023, p 0.007), -0.69 (drop 2024, p 0.064), -1.13 (drop 2025, p 0.007).
- **Teammates only:** team fixed effects without class gives -0.05 (p 0.89, n 36); team plus class fixed effects gives -0.54 (p 0.27, n 36, 14 teams, very few degrees of freedom). So the earlier 'teammates only r -0.06' was also partly class noise, but with this n the within-team estimate cannot support or reject the effect.

**4. Mirror drill (secondary named in the prespec). A clean, reliable measure with a null link.** Same subrep method: 121 reps, 276 subreps, 121 OL. Push-off reliability 0.70 (first vs second half, n 103) and 0.70 (same-type pairs, n 44); entry-speed-adjusted 0.39. Unlike the wave it is **stable across classes** (push-off 3.95 / 3.90 / 3.82 yd/s2; class-centered reliability 0.69). Link to shrunk POE: r = +0.11, bootstrap 95% interval -0.13 to +0.34, permutation p 0.42, n 53; with class and position fixed effects +0.21 pp per unit, p 0.46. Wave and mirror push-off barely correlate across the same linemen (r 0.13, n 64), so they are not measuring the same trait.

**Updated read.** The Combine measure that passes the reliability gate and is stable across classes (mirror push-off) shows no link to POE (interval -0.13 to +0.34). The wave measure, which does show a negative link, fails the gate, is shifted by class, and agrees little with the mirror. With about 25 variants looked at overall, the class-adjusted wave slope (p 0.002 to 0.004) is a hypothesis for a new sample, not a finding. If forced to choose a Kaggle bridge, the defensible one is the pre-specified wave test reported as borderline, with the mirror null and the class shift stated next to it.

## Deck (docs/oline-phase3-deck.pptx, spec in docs/oline-phase3-deck-spec.json)
- 12 slides built with the IU Indy Toolbox skill against the template (title, executive summary, sample stats, metric process, 4 figure slides, held vs did not, terms, recommendations, closing). Rendered and checked through LibreOffice; fonts fall back to the sandbox's substitute for Benton Sans/Georgia, so the real look needs a check on Logan's machine.
- Recommendations slide (layout 23) is deliberately left as placeholder copy: the toolbox rule is that recommendations, implications and limitations are written by Logan. Everything else is derived from computed results.
- Document properties reset (title, author Logan Johnson, company blank).

## Round 3: different angles (pre-spec: docs/oline-prespec-round3.md, written before the runs)
Variant count before this round: about 25. Round 3 adds the counts shown per item.

### R3-A. Alternative outcomes (h_outcomes_situations.py, H_outcomes_situations.json). Rule: only outcomes with reliability >= 0.60 get a link test.
- Reliability (halves by game, Spearman-Brown, 65 OL): binary pressure 0.51; **peak pressure probability 0.68 (0.52 to 0.79)**; early pressure (within 2.5 s) 0.38; sack allowed -0.11; time to pressure among pressured snaps 0.00 (4,042 snaps, 62 per player). `quick_pressure` is not populated for OL, so it was replaced by early pressure (a deviation from the prespec wording, logged here).
- Only the continuous outcome passes the rule. Link to wave push-off: r = -0.18 (95% interval -0.45 to +0.06, n 50); mirror +0.05 (-0.19 to +0.27, n 53). Weaker than the binary version (-0.27) and not distinguishable from it.
- Takeaway: the continuous pressure probability is the steadiest OL outcome in the data (0.68 vs 0.51), and it gives the weakest wave link. The sack, early-pressure and time-to-pressure outcomes are too noisy to use at 65 linemen.

### R3-B. Situation splits (variants 4, plus one difference test)
- Named hypothesis (link stronger on long dropbacks): **not supported.** Wave r = -0.27 on dropbacks of 3.0 s or more (n 48, interval -0.54 to -0.00) vs -0.19 on shorter ones (n 50, -0.37 to +0.04). The within-player long-minus-short POE difference vs push-off is r = -0.25 (-0.52 to +0.01). The direction is as hypothesized but the gap is well inside the noise. Reliability of the split POE is low (0.40 long, 0.16 short), which limits any such comparison. Mirror: +0.19 long, -0.03 short.
- 2+ rushers: only 1,237 snaps and 3 linemen with 50+ snaps, so that split cannot be analyzed. The rushers variable is almost always 1 (blocker-level 'encountered').
- Note: 1-rusher POE link is -0.27 (n 50), the same as the primary because 97% of snaps are 1-rusher.

### R3-D. Wide Combine screen (i_wide_screen.py, I_wide_screen.csv/json). 47 features (15 stopwatch/measurement fields plus peak speed/accel/decel/mean speed for 8 OL drills with 80+ OL: wave, 40, three pulls, mirror, drop, screen)
- Three features have p < 0.05 uncorrected (2.35 expected by chance): wave peak accel (-0.30), NGS final score (-0.29), NGS college production score (-0.27). **None survives Holm (smallest adjusted p 0.71).**
- Named hypothesis arm length: r = +0.18 (95% interval -0.06 to +0.41, p 0.15), the wrong direction. No evidence that longer arms mean less pressure allowed in this sample.
- Ridge regression on the full position-centered set, nested alpha, leave-one-out: R2 = -0.04, r = 0.00 (n 65, 44 features). Nothing in the Combine measurements, tracked or not, predicts POE out of sample.
- Reading: the wave remains the only drill feature that ranks at the top, and it did so already in Phase II, so this screen is not independent of it. The NGS scores are not tracking data and cannot serve as the Kaggle bridge, but their sign is plausible (better college production score, less pressure allowed) and worth a line in Discussion.

### R3-E. One-stage multilevel logistic (j_multilevel.py, k_onestage_inference.py; J_multilevel.json, K_onestage_inference.json). Variants: 3 predictors (wave, mirror, arm length)
- Model: snap-level logistic, pressure ~ spline(dropback) + rush + position + weight + player-level predictor (z-scored), players with 30+ snaps. Skips the two-stage shrinkage step.
- Dead end first: statsmodels `BinomialBayesMixedGLM` default `fit_vb` left coefficients at the starting values (coef 0, SD 1.0). `fit_map` collapsed the variance components to zero. `fit_vb(scale_fe=True)` with `vcp_p=1.0, fe_p=5.0` converges, but its posterior SDs are mean-field and too narrow, so they are not used for inference.
- Inference used instead: permutation of the player-level predictor within position x class (400 draws) and a player-cluster bootstrap (300 draws).
- Results, coefficient per SD of predictor (log-odds):
  - Wave push-off: -0.176, permutation p 0.0025, bootstrap interval -0.316 to -0.093 (58 players, 32,116 snaps). About -1.4 pp of pressure probability per SD.
  - Mirror push-off: +0.021, p 0.54, interval -0.059 to +0.115 (61 players).
  - Arm length: +0.046, p 0.22, interval -0.013 to +0.109 (74 players), wrong direction again.
- Read: the one-stage model agrees in direction with the class-adjusted two-stage slope and gives a smaller p than the pre-specified two-stage test. That model was chosen after seeing the class shift and the earlier results, about 85 variants have now been looked at, and the wave measure still fails the reliability gate, so this is exploratory support for a lead, not a confirmation. The mirror null and arm-length null are unchanged.

### R3-G. Unit and position level (l_unit_position.py, L_unit_position.json). Variants: about 6. Uses class-centered wave push-off (post hoc choice).
- Team means (18 teams with 2+ cohort OL): r = -0.39, interval -0.78 to +0.38, p 0.11. Too few teams to say anything.
- By position: tackles r = -0.41 (interval -0.71 to -0.13, p 0.026, n 29); guards -0.07 (n 27); centers -0.07 (n 8, too few). Tackle-by-push interaction -0.60 pp, p 0.26, so the tackle/guard difference itself is not established. Tackles face the most outside speed rushers, which is a plausible reason to look there, but it was looked at after the fact, so it is a lead only.

### R3-F. Spacing between adjacent linemen (m_spacing.py, M_spacing.json). Pre-spec expectation: null. Variants: 3.
- Measure: change in lateral gap between adjacent same-team cohort OL from snap to 1.0 s, assigned to both linemen of the pair. 18,720 pair-assignments, 73 linemen, 51 with 30+.
- Reliability by game halves is high, 0.87, but 68 percent of the variance sits between teams, so this mostly measures the unit and scheme. Teammates share each pair value, which inflates it.
- Link to wave push-off: r = -0.11 (p 0.48, n 47), null as expected.
- Link to POE: r = +0.39 (p 0.007, n 47), and +0.40 within team (p 0.008, n 44). Linemen whose gaps open more by 1.0 s allow more pressure. This is an in-play behavior measured during the same snap window as the outcome, so it may be partly a consequence of rushers collapsing the pocket (snaps with pressure at or before 1.5 s are already removed). It is not a Combine link and is not interpreted as causal. It is the one behavior measure that is both reliable and related to POE, so it is worth a mention as a candidate mechanism for a future writeup, flagged exploratory.
- Variant count after this block: about 95 looked at overall.

### R3-H. Combine wave push-off vs in-game set movement (n_ingame_movement.py, N_ingame_movement.json). Variants: 3 (class-centered wave push-off, post hoc choice).
- In-game features per lineman (30+ snaps): retreat depth, peak acceleration in the first 0.5 s, peak speed. Reliabilities are very high (0.94 to 0.96) because they mostly reflect team and scheme.
- Links to Combine wave push-off: retreat depth r +0.06 (p 0.65), peak acceleration +0.06 (p 0.64), peak speed +0.04 (p 0.74), n 64. Null. The Combine wave push-off does not show up in how linemen move in their pass sets in this sample.
- This matters for the Kaggle bridge: the only tracking-to-tracking link tested is null, and the only tracking-to-outcome link is borderline. Both should be stated.
- Not done: stunt reaction and rusher matchup difficulty / double teams need opponent tracking, which is not in the cohort-only game tracking staged here. Left as an open limit.
- Variant count after this block: about 98.

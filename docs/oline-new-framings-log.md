# New OL framings: work log (branch oline-new-framings, stacked on oline-phase3)

Autonomous session, 2026-12-08, Sonnet 5.5, Logan away and asked not to be questioned. Pre-spec (committed before the runs): `docs/oline-new-framings-prespec.md`. Scripts: `idea2/newframings/`. Tables: `docs/newframings_tables/`. All intervals 95%.

## Bottom line
1. **Nothing new clears for the OL pressure question.** Five new designs (matched pairs, drill-to-set movement, lateral-move plays, negative control, matchup interaction) plus a timing-aware survival model all point the same way as before: wave push-off keeps a negative sign (about -0.14 log-odds per SD within play, hazard ratio 0.84 per SD), no design gets its permutation p below 0.09, and the drill-to-in-game movement links are flat zero.
2. **The one clearly real Combine to game link is on the rusher side and is about mass and straight-line speed.** DL get-off (reliability 0.64) tracks body weight (r +0.44, Holm p 0.004) and the stopwatch forty (r +0.41, Holm p 0.014). The tracking-based primary (40 peak acceleration) is borderline only (r -0.30, p 0.096). Forty adds nothing once weight is in the model (coefficient 0.18, interval -0.22 to +0.58), and tracked 40 peak speed adds nothing beyond weight (p 0.95). So a "tracking beyond the stopwatch and body size" claim is not supported here.
3. The negative control cannot separate player from team: the wave score correlates -0.16 with own residual and -0.06 with teammates' residual on the same snaps (difference -0.11, interval -0.42 to +0.21).
4. Honest read for the Kaggle choice: the OL idea is still a metric paper with a weak, unconfirmed bridge. If Logan wants a narrow question with a visible effect, DL get-off is the only place in this data where a Combine to game relationship is clear, but it is mostly size, and other public entries are already on it.

## Setup and checks
- Branch off `origin/oline-phase3`. Data staged from Logan's machine through the device tools (clean and parquet folders, 3 game-tracking files); `data/processed/` is gitignored.
- Re-ran `a_validate_poe.py` and `c_link.py` in this sandbox: primary r -0.2709, p 0.0548, n 50, identical to the recorded one. Wave and mirror subreps regenerated (`b_wave_subreps.py`).
- Dead end: the 2025 game-tracking file did not copy on the first pass (staging is asynchronous) and NF-3 crashed with a file-not-found; copied it again and re-ran. No result affected.
- Feasibility counts (looked at before any exposure-outcome relation): 13,260 same-team same-snap OL pairs on dropbacks, 1,740 discordant on pressure, only 83 distinct player pairs; 69 DL with 100+ get-off snaps; 8,963 non-dropback lateral-move plays (3+ yd lateral by 1.5 s) for 86 linemen; 5,582 mutual OL-DL matches (gate was 1,500 snaps and 25 OL with 40+; passed with 48 OL).
- Implementation detail not in the pre-spec: exposures in NF-2, NF-5 and NF-6 are centered within position x class and divided by the overall SD of the raw score (so "per SD" is about one raw SD).

## NF-1. DL get-off (`player_get_off`)
Snaps 33,577 regular-season; residualized on alignment, blitz, pass play, down, distance bucket and defense team-season; 69 DL with 100+ snaps. Split-half reliability 0.64 (passes the 0.60 gate; raw half-half r mean 0.47, 95% range 0.31 to 0.62). Player SD of the effect 0.035 s. Combine side: the 40 peak acceleration retest across the two reps is r 0.54 (n 45), modest.
- **Primary (40 peak acceleration, group-centered):** r -0.30, bootstrap -0.61 to +0.04, permutation p 0.096, n 53. Sign is as expected (more acceleration, quicker get-off). Not significant by the pre-set test.
- Secondary, 8 tests, Holm: official forty +0.41 (p_Holm 0.014, n 54), official 10-yard split +0.41 (0.015), weight +0.44 (0.004, n 69), 40 peak speed -0.31 (0.075), NGS athleticism -0.24 (0.17), pass-rush drill peak speed -0.18, pass-rush peak accel -0.02, front start wave peak accel -0.09 (all Holm 0.45 or higher).
- Post hoc follow-ups (specified after seeing these results, about 8 more models; labeled exploratory): with class and group fixed effects, forty alone +0.54 SD get-off per SD (0.24 to 0.83), weight alone +0.78 (0.45 to 1.12); both together forty +0.18 (-0.22 to 0.58), weight +0.64 (0.19 to 1.09). Tracked 40 peak speed with weight: speed -0.01 (p 0.95), weight +0.79 (p 0.0005). Leave-one-out R2: weight 0.20, forty 0.09, both 0.18. Forty effect holds when any one class is dropped (p 0.003 to 0.03) but disappears once weight is in. Within group: interior r(forty) 0.61, edge 0.26; weight and forty correlate 0.58 (edge) and 0.78 (interior).
- Reading: get-off time is explained by size, and the forty is mostly a proxy for it. The tracking features do not add. This is the same message as the OL outcomes thread (draft capital and size beat tracking features).

## NF-2. Matched pairs within the same snap (OL)
- **2a primary (wave push-off, discordant pairs, no-intercept logistic on the difference):** -0.137 log-odds of being the pressured one per SD (766 discordant pairs, 50 players, 43 distinct player pairs); pair-cluster bootstrap -0.31 to +0.07; permutation p 0.32. Adding position-difference covariates drops it to -0.006, so a position imbalance within pairs carries it. Same-position pairs only (2b): -0.39 per SD, p 0.071, but only 286 discordant pairs. Mirror push-off: +0.14, p 0.29.
- **2c primary (drop-drill peak speed vs in-game set peak speed, within play):** slope 0.018 per SD (pair-difference SD 0.84 yd/s), permutation p 0.77, 12,774 pairs, 77 players. Flat zero.
- 2d: peak_accel_05 ~ wave -0.016 (p 0.90); retreat depth ~ drop speed +0.039 (p 0.72); peak speed ~ wave -0.040 (p 0.61); peak_accel_05 ~ drop speed +0.070 (p 0.53). All null.
- Power: the effective sample is about 43 to 77 distinct linemen pairs, so these cannot rule out a modest effect. They do show that the "Combine speed predicts in-game set speed" idea has no signal even in the cleanest within-snap comparison available here.

## NF-3. Lateral-move plays vs pull drills
In-game feature: peak speed in 0 to 2 s on non-dropback snaps with 3+ yd lateral movement (70 linemen with 10+ plays). After removing team-season and position effects the split-half reliability is **-0.29** (SD of the player effect 0.018 yd/s), versus 0.47 before adjustment. The feature is play and scheme, not player. **Gate failed, no link test run.** The pull drills therefore have no reliable in-game counterpart from this definition.

## NF-4. Negative control
Own vs teammate residual (expected model fit in sample): players with 30+ shared snaps (n 42): own -0.16, teammates -0.06, difference -0.11 (-0.42 to +0.21); 60+ shared snaps (n 35): own -0.30, teammates -0.18, difference -0.11 (-0.48 to +0.23). Own and teammate residuals correlate 0.38 to 0.44, which is the team effect. Inconclusive: about half the link shows up in teammates, which is what team confounding would predict, but the interval allows either reading.

## NF-5. Matchup interaction (gate passed)
3,538 matched snaps, 64 OL, 72 DL with a tracked 40. Wave x DL 40 peak speed interaction on pressure: -0.036 log-odds, permutation p 0.77, player bootstrap -0.25 to +0.22. Main effects wave -0.022, DL speed -0.024. Null.

## NF-6. Team-season-stratified Cox model on time to pressure
46,349 snaps, 88 OL, 4,082 pressures. **Primary (wave, strata team-season):** log HR -0.175 per SD (HR 0.84), permutation p 0.090, player bootstrap -0.46 to +0.07. Unstratified -0.15; strata game x team -0.06; mirror +0.017. Naive model SEs (0.03 to 0.07) are far too small because exposure varies by player, which is why the permutation and bootstrap were used. Same story as the one-stage binary model: negative direction, not distinguishable from noise once team structure is removed.

## Count and caveats
New tests this thread: NF-1 9 + about 8 post hoc models; NF-2 about 10; NF-4 2; NF-5 1; NF-6 4; NF-3 none (gate). About 34 in total, on top of the roughly 98 earlier looks at the OL pressure link. None of these should be called a finding; NF-1's Holm-corrected official forty and weight links are the only results that survive a correction, and they are not tracking-based. The OL results rely on 50 to 77 linemen; the within-play designs have under 80 distinct teammate pairs.

## Ideas considered and not run
Pocket and QB time-to-throw features (no QB tracking; `dropback_duration` already used), offense-wide interaction (no non-cohort players), ball-release timing (only the event labels, same issue as `dropback_duration`), run-block outcomes (not in the data), latent-skill to Combine composites (done in the outcomes thread).

## Open for Logan
Whether to keep OL as a metric paper with the weak bridge or pivot to a rusher-side question (and whether a size-dominated DL get-off result is worth submitting when the tracking features add nothing beyond weight).

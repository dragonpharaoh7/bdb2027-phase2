# What the Combine OL sensor drills can and cannot measure

Draft section for the OL pass-pro submission. First-pass prose for Logan to put in his own voice. Every number comes from `idea2/measurement/` and `docs/measurement_tables/`; the full record, including everything tried, is `docs/oline-measurement-log.md`. Pre-specification: `docs/oline-measurement-prespec.md`.

## Why a measurement section

Earlier work found a weak, unreplicated negative link between wave-drill push-off and pass-block pressure over expected (r -0.27, p 0.055, n 50), no link for the mirror drill, a wave drill that shifts by Combine class, and reliability of 0.51 (wave) and 0.70 (mirror) by split half. Those results leave open whether the null links are about linemen or about the drills. This section tests the drills directly: how repeatable they are, whether protocol changed, what they correlate with, and how large a Combine-to-game link the available sample could ever show.

## Findings

**1. Only the 40-yard dash has true repeat reps, and only its speed measures repeat well.** Of 121 Combine OL, 84 ran two 40s. Peak speed has an ICC of 0.92 (95% range 0.88 to 0.95; minimum detectable change 0.27 yd/s) and the 10 to 30 yard split 0.93. Tracked peak acceleration is 0.60 (0.36 to 0.71) and the tracked time to 10 yards 0.56. The wave and mirror drills have one rep per player, so their reliability comes from subreps inside that rep, which cannot separate a stable trait from conditions shared within the rep. The two pass-rush drop reps go to opposite sides (rep 1 mostly toward -y, rep 2 toward +y), so they are not replicates; left versus right agreement is 0.42 for peak speed and 0.03 for acceleration in the first 0.5 s (Figure 1).

**2. After removing the class offset, the wave push-off carries almost no stable player signal.** The wave class explains 22% of the variance in subrep push-off. The single-subrep ICC is 0.25 with position removed and 0.04 (0 to 0.18) with position and class removed; entry-speed-adjusted push-off is 0.00. Reaching 0.80 would take about 96 subreps per player; the median player has 2. The mirror drill is different: single-subrep ICC 0.46 (0.27 to 0.61), unchanged by class, about 5 subreps for 0.80 (Figure 2). Wave and mirror push-off barely correlate in the same players (r 0.11, n 119).

**3. The 2025 wave drill was run on a smaller scale, not by slower athletes.** Sideline-to-sideline range in the shuffle averages 5.9, 6.2 and 3.7 yards for the 2023, 2024 and 2025 classes, mean shuffle speed 2.25, 2.04 and 1.40 yd/s, and push-off 4.3, 3.5 and 2.8 yd/s^2. Standardized 2025 minus 2023 differences are -1.5, -2.0 and -1.6 standard deviations, while the 40 sensor speed (-0.0), the 10 to 30 yard split (-0.0), weight (+0.3 SD) and run-out peak speed (+0.4 SD) are about the same. DL wave-drill clips show the same direction (path length 41.8, 51.0, 31.0 yards), so it is not an OL cohort quirk. The cause is not documented in any file I could read, so this is inference (Figure 3). Pervasive class differences in clip structure also appear elsewhere: 245 of 419 drill by position group by descriptor cells differ across classes at BH q below 0.05, so class should be a centering factor for any drill score.

**4. Drills agree with the 40 on speed and with nothing on in-game movement.** The sensor 40 peak speed correlates -0.92 with the stopwatch 40 (n 95), and wave run-out peak speed 0.39 with it (n 94). Mirror push-off correlates 0.23 and wave push-off 0.19 with 40 speed (interval for wave includes 0). Wave push-off correlates 0.63 with its own entry speed, which is a pace artifact, not a skill. Against pass-set movement in games (peak speed, peak acceleration in 0.5 s, retreat depth; all reliable at 0.91 to 0.95), every drill score has |r| of 0.17 or less with intervals spanning zero (n 60 to 74). The 40 peak speed, with reliability 0.92, correlates 0.06 with in-game pass-set peak speed. That is a construct mismatch as much as a validity failure: pass-sets are short, backward and sideways movements, nothing like top-end linear speed (Figure 4).

**5. The linkable sample cannot detect a modest Combine-to-pressure link, and exploration at that sample finds spurious correlations.** With 89 linked OL, an observed correlation must exceed 0.29 for 80% power. Dividing by the reliabilities, the smallest true correlation detectable with peak pressure probability is 0.37 for 40 peak speed, 0.44 for mirror push-off and 0.53 for the uncentered wave push-off; with class-centered wave push-off or the drop acceleration, the answer exceeds 1 (not detectable). With POE and the 65-player sample the figures are 0.49, 0.59, 0.71, and above 1. Detecting a true correlation of 0.30 takes about 130 to 260 players for the best Combine measures; only 89 exist (Figure 5). Separately, simulation at n of 50: after 25 correlated looks at the data, a best |r| of at least 0.27 occurs 29% (variants correlated 0.8), 52% (0.5) or 76% (independent) of the time with no true link at all. The earlier lead (r -0.27) was found among roughly that many looks (Figure 6).

## What would be needed

- Two or more separate same-direction reps per player per drill, with cone spacing and set-up recorded, so test-retest is measurable. Today only the 40 allows it.
- Drill geometry published by class, or drill scores normalized by it. Do not pool classes without centering.
- For the mirror drill, average at least 5 subreps; for the wave drill, no aggregation of the data in hand reaches usable reliability.
- Prefer scores that repeat (peak speed in a sprint or shuffle) over single-peak acceleration, but the mirror drill shows the rule is not universal (peak acceleration reliability 0.80 by halves).
- Estimate links with measurement error modeled (known reliabilities), report the latent correlation interval, and pre-register one primary test.
- The binding limit is n: 89 linked linemen. Better measures narrow the gap only to about 0.3 to 0.4; the cohort cannot be grown.

## Limits of this section
- Subrep and half-split reliabilities for the wave and mirror drills overstate true test-retest, since the halves share the same rep.
- The pass-rush drop and all but the 40 have no valid replicate design, so reliability for those is bounded by what the data permit.
- Protocol claims are inferred from tracking geometry; no drill documentation was available.
- In-game movement comes from the first 0.5 s of pass sets and is a different construct from drill peak acceleration; a null here is not a null against pressure.
- Everything here is correlational with n of 50 to 120 and wide intervals. No result is a replication.

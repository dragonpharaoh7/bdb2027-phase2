# Pre-specification: OL outcomes, units and Combine framings (written 2026-12-08, before any outcome-vs-Combine result was run)

Branch `oline-outcomes-units`, off `oline-phase3`. This thread rethinks the outcome and the sample. It does not build new tracking-derived behavior features (another thread covers that). Amendments are dated at the bottom, with the reason, before the affected test runs.

## What was looked at before writing this (structure and marginals only, no outcome-by-Combine relation)
- 48,607 OL pass-block snaps, 89 linemen, 79 team-seasons. Mean pressure rate 8.4% (4,093 pressures, 560 sacks allowed, where 133 are shared 0.5 credits).
- **Only about 1.3 linked linemen are on the field per play** (all linked OL in `player_play` = the sample, which holds only the 2023 to 2025 Combine/draft cohort). A five-man unit cannot be measured. Unit level analysis is therefore limited to team-season aggregates (ecological, exploratory) and to a team-season random effect that absorbs the unmeasured teammates, QB and scheme.
- Not in the files: a plays table (no play-action flag), rusher identities in the staged data (double teams and individual rusher quality would need game tracking and the DL cohort). Proxies used: rusher count (existing), a defense-season random effect (rusher quality plus scheme), man/zone coverage, formation.
- `quick_pressure`, `unblocked_pressure`, `time_to_pressure`, `time_to_qb_hurry`, `blitzing` are empty or constant in this file. Not usable.
- Combine coverage among the 89: size measures 100%, 40/10-yd/vertical about 82%, broad 83%, 3-cone 48%, shuttle 53%, bench 43%, NGS athleticism score 100%.

## Sample
Same snap definition as Phase 3 (regular season, nullified plays dropped, no pressure in the first 1.5 s, 0-rusher snaps dropped; `load_snaps()`). Hierarchical models use **all** players (including those under 100 snaps), which is the efficiency idea. Sensitivity at 100+ snaps. 95% intervals.

## Outcomes (6, frozen)
- **Y1 pressure allowed** (binary). Reference outcome.
- **Y2 peak pressure probability allowed** (continuous, 0.02 to 1; the NGS model value). Gaussian, on the logit of the value clipped to [0.01, 0.99].
- **Y3 fast pressure:** pressure with `time_to_pressure_allowed` <= 2.5 s. **Y4 late pressure:** pressure with time > 2.5 s. (The two sum to Y1; the 2.5 s cut is the rounded median dropback; fixed now, not tuned.)
- **Y5 sack allowed** (`sack_allowed` > 0; shared 0.5 credits count as 1) vs **Y6 hurry only** (pressure without sack).
Time to pressure *among* pressures is not modeled (conditioning on the outcome); the Y3/Y4 split is the competing-risk version.

## Model family
Hierarchical (mixed) model: `outcome ~ context + (1 | player) + (1 | offense team-season) + (1 | defense team-season) + Combine feature(s)`.
- Context (frozen): 4-df spline of dropback time capped at 6 s, rushers (1 vs 2+), position (T/G/C), shotgun/empty/pistol vs under center, down, log yards to go, man vs zone coverage, season, years since draft (0, 1, 2).
- Binary outcomes: logit. Fitted by penalized IRLS (Laplace, variance components set by marginal likelihood on a grid) for the whole family; the **primary is also fitted by full Bayes (PyMC NUTS)**, and the two must agree on the coefficient before the fast version is used for the family.
- Combine features enter at the player level with position fixed effects (so comparisons are within position). Standardized (z) over the 89 linemen with the feature; missing values are not imputed (player drops out of that feature's model: a stated cost; n is reported each time).
- Does the expanded context model beat the Phase 3 expected model? Decided by grouped-CV log loss (5 folds, whole players held out). Not a hypothesis test.

## Primary (one test)
**P1:** z(NGS athleticism score), Y1 pressure, hierarchical logit above. Coefficient = log-odds per +1 SD. Expectation: negative (more athletic, less pressure). "Supported" only if the 95% credible interval excludes 0 and the sign is negative. Not independent of Phase 3 (same players, same outcome); no new data exist.

## Exploratory families (all labeled exploratory; counted)
- **E1 features x outcomes:** 13 individual features (weight, height, arm, wingspan, hand, 10-yd split, 40, vertical, broad, 3-cone, shuttle, bench, NGS athleticism) crossed with Y1 to Y6 = 78 coefficient tests (P1 is one of them, reported in both places). Benjamini-Hochberg q within the family, plus a player-label permutation max-|t| family-wise check. Anything with q < 0.10 is a candidate, nothing more.
- **E2 composites:** PC1 of size (height, weight, arm, wingspan, hand) and PC1 of speed/power (40, 10-yd, vertical, broad; players with all four), for Y1 and Y2 only.
- **E3 position (T/G/C):** separate fits with position-specific a priori features, written now from football reasoning, not from data: tackles = arm length, 10-yd split, 40 and wingspan; guards = weight and bench; centers = 3-cone and shuttle. Plus a pooled interaction test (feature x position) per feature. Centers (15) are too few for inference; shown for completeness.
- **E4 reliability by outcome:** split-half by game (200 splits, Spearman-Brown), players 100+ snaps, for player effects in Y1 to Y6. Gate 0.60 as in Phase 3, reported not enforced.
- **E5 stability:** variance share of player vs player-season vs team-season in the hierarchical model; Combine coefficient by season (2023, 2024, 2025) and by years since draft; Combine coefficient with the first season of each player dropped.
- **E6 Combine-informed prior:** held-out-snap log loss (200 game splits as in Phase 3 check 4) comparing player effects shrunk toward (a) the grand mean, (b) a Combine-predicted mean (ridge on size, speed and NGS athleticism fitted on other players only). Useful only if (b) beats (a) in a majority of splits with a positive mean difference. Also leave-one-player-out R-squared of Combine-only prediction of the player effect against the position-mean baseline; draft overall pick added as a *benchmark* predictor (not a Combine variable).
- **E7 team-season (unit proxy):** team-season mean player effect vs the snap-weighted mean athleticism of linked linemen on the field. Ecological, n about 79, exploratory.

## Counting rule
Every model fitted that touches a Combine feature is tallied in `docs/oline-outcomes-log.md` ("variant count"), including the dead ends. Headline statements use only P1 and BH-corrected E1.

## Amendment 1 (2026-12-08, after the context check and variance components, before any feature-outcome result other than the primary Laplace fit; the Laplace primary fit had been run when this was written, and its value is reported in the log)
Reason: the variance components (null models, no Combine features) showed that the player-level SD is clearly nonzero for **Y3 fast pressure** (0.26 log-odds) and Y1 (0.20), smaller for Y4 late (0.14) and Y6 hurry-only (0.20), and about **zero for Y2 peak pressure probability and Y5 sack** once offense and defense team-season effects are in. An outcome with no player-level variance cannot carry a Combine link.
- E3 (position), E5 (stability) and E6 (Combine-informed prior) run on **Y1 and Y3** (Y3 added because of this variance result, not because of any link).
- E4 reliability uses nearly unpenalized player effects (player SD fixed at 1.0, team effects at their estimated size), because a fully shrunk player effect is constant when the player variance is about 0. Reliability is therefore comparable across outcomes.
- E5 coefficient-by-season and by-experience runs use the primary feature (NGS athleticism) and the two composites.
- E1 re-estimates variance components in every fit (not fixed from the null model).

## Amendment 2 (2026-12-08, bug found in my own variance-component optimizer, before any rerun result)
The first optimizer (Nelder-Mead on log-SDs) stalled at the boundary for the Gaussian outcome Y2: it reported a player SD of 4e-9, but a profile of the marginal likelihood showed it rising by more than 20 log-likelihood units at a player SD near 0.1, and a multi-start L-BFGS-B fit confirms player, offense and defense SDs of about 0.10 for Y2 (log marginal likelihood -36,463 vs -36,581). Y1 was unaffected (0.2018 vs 0.2012). So Amendment 1's statement that Y2 has about zero player variance was wrong. **Y5 (sack) must be rechecked with the new optimizer.**
- Everything was rerun with the new optimizer (same scripts, same specification). The earlier Nelder-Mead results for E1, E3, E5 were seen before the rerun (the numbers are listed in the log as the first run); the rerun is what is reported.
- E3, E5 and E6 stay on Y1 and Y3 as written in Amendment 1 (changing them after seeing partial results would be a new fork). Y2 enters E1, E2 and E4 only.

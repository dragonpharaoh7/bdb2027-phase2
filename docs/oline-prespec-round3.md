# Pre-specification, Round 3 (OL, "attack from different angles"), written 2026-12-08 before any of these were run

Context: Logan asked for alternative outcomes, alternative OL behaviors from tracking, unit and position-level analyses, more Combine features and better use of the small sample. Everything here is exploratory except where a single hypothesis is named. Every test run is counted; the running variant count (about 25 before this round) is carried in the log. Intervals are 95%. POE, shrinkage, seeds and sample rules are unchanged from `oline-prespec.md`.

## R3-A. Alternative outcomes (is there a steadier outcome than binary pressure?)
Outcomes at snap level, each adjusted with the same expected-model covariates (logistic for 0/1, linear otherwise): `sack_allowed` (0, 0.5, 1), `quick_pressure`, `peak_pressure_probability_allowed` (done earlier, reliability 0.66), time to pressure among pressured snaps (mean residual per player). Per outcome: shrunk player mean, split-half reliability by game (same 200 splits). **Rule: only an outcome with reliability of at least 0.60 goes on to a link test; the rest are reported as reliability only.** Variants: 4.

## R3-B. Situation splits
POE for long dropbacks (3.0 s or more) vs shorter ones, and for 2+ rushers vs 1. **Named hypothesis: the wave push-off link is stronger (more negative) on long dropbacks**, because those are the snaps where the lineman has to redirect against a rusher. One link test per split; reliability of each split-POE reported. Variants: 4 (two splits, two halves each).

## R3-C. Position units
Link by position is already known (T -0.42, G -0.12). Not repeated.

## R3-D. Wide Combine screen, with multiplicity and prediction
All numeric `combine_results` fields (height, weight, hand size, arm length, wing span, 10-yard split, 40, vertical, broad jump, 3-cone, shuttle, bench reps, three NGS scores) and, from tracking, peak speed, peak accel, peak decel and mean speed for every OL drill with 80+ OL. Position-centered, Pearson with shrunk POE, Holm across the whole screen. Plus ridge regression (alpha by nested CV) predicting shrunk POE from the full position-centered set, leave-one-out R2. **One named hypothesis: arm length is negatively related to POE** (longer arms, less pressure allowed), tested on its own with no correction. Variants: about 70.

## R3-E. One-stage multilevel model
Snap-level logistic: spline(dropback) + rushers + position + weight + a player-level Combine predictor, with random intercepts for player and for team-season, fit with variational Bayes (statsmodels BinomialBayesMixedGLM). Predictors, each in its own model: wave push-off (position and draft-class adjusted), mirror push-off, arm length. This uses every snap with its own weight instead of a two-stage correlation of player means. Report coefficient and posterior SD in log-odds per SD of the predictor. Variants: 3.

## R3-F. Spacing and gap integrity (from the 1.8 s window file)
For snaps where two cohort OL of the same team are on the field: order by y at the snap, take adjacent pairs, compute the gap (distance in y) at the snap, at 0.9 s and at 1.5 s. Features per lineman-snap: gap change snap to 1.5 s (mean over adjacent pairs) and minimum gap in the window. **Expected, written now: null**, as the three earlier set and anchor tests were. Test: play-level logistic of pressure on expected-pressure offset plus the feature, held-out by player (5-fold grouped), 20 splits, log-loss difference vs baseline; plus split-half reliability of the player mean. Variants: 2.

## R3-G. Unit level
Team-season: mean shrunk POE of cohort OL vs mean wave push-off of the same linemen, for team-seasons with 2 or more cohort OL that have both. One Pearson r with bootstrap interval. Variants: 1.

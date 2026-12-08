# Draft only. Placeholder prose for Logan to rewrite in his own voice before any submission.

## Title
Pressure allowed over expected for offensive linemen, and whether the Combine wave drill points to it

## Question
Offensive linemen are judged on pressure allowed, but pressure depends on how long the quarterback holds the ball and how many rushers come. A fair measure needs an expected value. This entry builds one, asks how steady it is, and tests one link to Combine tracking: the push-off acceleration in the Combine wave drill.

## Data
Combine tracking and regular-season tracking for 65 linemen with at least 100 pass-protection snaps (regular season, nullified plays dropped, zero-rusher snaps dropped, snaps with pressure at or before 1.5 s dropped). Pressure comes from the precomputed player_play fields.

## Method
Pressure over expected (POE) is observed pressure minus expected pressure per snap, averaged by lineman. The expected model is a logistic regression on a spline of dropback time (capped at 6 s), rusher count, position and weight. Player means are shrunk toward the group mean. Calibration and reliability were checked before any link was run.

The Combine measure is push-off acceleration after each speed trough in the wave drill. Reps were smoothed with a Savitzky-Golay filter, cut at speed troughs, and scored as the peak acceleration in the 0.6 s after each trough.

One link was specified before it was run: wave push-off against shrunk POE. Everything after that is labeled exploratory.

## Results
POE is calibrated (AUC 0.767) and edges out the raw pressure rate on held-out snaps by a small margin. Teams explain 61 percent of POE variance against 45 percent by chance, so context is large.

POE is not steady enough to rank individuals. Split-half reliability by game is 0.51, under the 0.60 gate set in advance. The raw rate is 0.66.

The pre-specified link is r = -0.27 (95% interval -0.51 to -0.02, permutation p 0.055, n 50). Higher push-off goes with less pressure allowed, but the interval touches zero and the result does not clear the usual bar.

Three checks weaken it. Wave push-off reliability is 0.51 and falls to 0.20 once class offsets are removed. Wave metrics drop by Combine class (push-off 4.3, 3.5, 2.8 yd/s2) while 40 speed stays the same, which looks like a change in protocol that is not documented. The mirror drill, which is stable across classes and has reliability 0.70, shows no link (r +0.11, interval -0.13 to +0.34).

Class-adjusted models give a stronger wave slope (about -0.8 percentage points of POE per yd/s2, p near 0.004), and a snap-level model gives -1.4 points per SD (permutation p 0.0025). Both were chosen after the class shift was seen, and about 95 variants were looked at in total. They are leads for a new sample.

Other angles found nothing that holds: alternative outcomes (only peak pressure probability is reliable enough, link -0.18), long versus short dropbacks, 47 other Combine features (nothing survives Holm correction), ridge prediction (out-of-sample R2 -0.04), and arm length (wrong direction). Tackles show r = -0.41 and guards -0.07, but the difference is not established (p 0.26).

One in-play measure was reliable and related to POE: how much the gap to a neighbor opens by 1.0 s (r +0.39). It is mostly a team trait and happens during the outcome window, so it is a candidate mechanism, not a Combine link.

## Limits
65 linemen. POE reliability under the gate. Wave drill shifts by class. Pressure is partly a team and scheme outcome. Many variants were examined, and only the primary link was pre-specified.

## Code
Public Kaggle notebook: bdb2027_oline_pass_pro.ipynb. Full record in docs/oline-work-log.md.

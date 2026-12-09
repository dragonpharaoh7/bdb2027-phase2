<!-- Draft for Logan to rewrite in his own voice. Numbers come from docs/story_numbers*.json and docs/phase3_tables/. -->

# Push and Brake: Two Combine Wave-Drill Scores and Pass Protection

## Summary

Two simple scores from the Combine wave drill go with pass protection in the NFL. The Push score is how hard a lineman accelerates out of each direction change. The Brake score is how hard the lineman decelerates into it. Linemen with higher scores allowed less pressure than expected in their NFL pass-blocking snaps. The links are moderate and uncertain, and they are the first direct line I can draw from Combine tracking to regular-season pass protection. The two scores overlap heavily (r = 0.80), so they read as one idea measured twice more than two separate findings. The draft rewards weight and 40-yard speed, which do not link to pressure here, and it does not reward wave push-off, which does. Both are leads worth checking on more data.

## Motivation

A pass blocker spends each snap reacting to a rusher. The blocker sets, slides, reverses direction and recovers. The Combine wave drill asks a lineman to do a version of that, five yards at a time, with sensors recording each player's position ten times a second. If the drill measures something that carries into games, teams could use it as a flag for pass protection before the draft. If it does not, they should know that.

Pressure allowed is the usual game measure for a lineman, but it depends on the situation. A lineman who faces a 4.5-second dropback against a blitz is not comparable to one who faces a 2.2-second quick throw. The measure here asks how much more or less pressure a lineman allowed than the situation predicted.

A brief literature search found no work linking sensor-based Combine movement to tracking-based pass protection. The search was short, so the gap is not established.

## Data

The data come from the NFL Big Data Bowl 2027 release. Combine tracking covers the 2023, 2024 and 2025 draft classes. Game tracking and play-level pressure fields cover regular-season pass plays from the same players. I kept offensive linemen on pass-blocking snaps and dropped penalty-nullified plays, snaps with no rusher, and snaps where pressure arrived within 1.5 seconds, since the set was not finished. I kept 65 linemen with at least 100 qualifying snaps. Fifty of them had enough wave-drill reversals to score.

## Measures

**Push-off (Combine).** In the wave drill, a lineman slides and shuffles and changes direction several times. After each reversal, the sensor shows a burst of acceleration. Push-off is the peak of that burst in the following 0.6 seconds, averaged over the reversals in a rep, and compared with other linemen at the same position. Figure 1 shows one rep. **Brake (Combine).** Brake is the hardest deceleration in the 0.6 seconds before each reversal, averaged the same way, with the sign flipped so that a harder stop scores higher. Push is the go and Brake is the stop. Both are shown as scores where 50 is average for the lineman's position and Combine class and 10 is one standard deviation. Other Combine measures are weight, height, arm length, a size composite, peak speed and acceleration in the sensor-tracked 40-yard dash, and the same push-off measure in the mirror drill. Each is compared within position.

**Pressure allowed over expected (game).** A logistic regression predicts whether a snap ends in pressure from the length of the dropback, the number of rushers the lineman met, position and Combine weight. It is accurate on linemen it has not seen (AUC 0.77), and each tenth of predicted risk is calibrated within one percentage point. A lineman's score is the average of actual minus predicted pressure across all of a lineman's snaps, in percentage points. A negative score is good. Scores are pulled slightly toward the group average for linemen with fewer snaps. Linemen block as a unit under a shared scheme, so teams explain much of the spread in the score (61 percent, against 45 percent by chance). That is expected.

## Results

The 50 linemen allowed pressure on 9.1 percent of snaps on average. Quicker push-off goes with less pressure (r = -0.27, 95% interval -0.51 to -0.02, n = 50). The interval just reaches zero, and a permutation test gives p = 0.055.

Figure 2 shows what that means in football terms. I split the 50 linemen into thirds by push-off, comparing each lineman with others at the same position and from the same Combine class. The quickest third allowed 0.4 percentage points less pressure than expected. The slowest third allowed 0.8 points more. The gap of 1.3 points has a 95% interval of 0.4 to 2.1. In raw pressure rate, the quickest third allowed it on 8.0 percent of snaps and the slowest third on 10.6 percent.

The wave drill looks different from class to class. Average push-off was 4.3 yd/s² for the 2023 class, 3.5 for 2024 and 2.8 for 2025, while 40-yard dash speeds stayed the same. This pattern points to a change in how the drill was run or recorded. Because of it, I also compared linemen within their own Combine class. The link in that view is stronger (r = -0.41, interval -0.61 to -0.19). It is negative in each class on its own (2023: -0.45, 2024: -0.53, 2025: -0.35; Figure 3).

## A second measure: Brake

I wanted a second plain measure next to Push. The candidates were the hard stop in the wave drill, the hard stop and the push-off in the mirror drill, and peak speed and peak acceleration in the 40. Figure 6 shows all of them against pressure avoided over expected, where higher is better.

Brake is the only one that joins Push. It goes with less pressure (r = +0.34, interval 0.08 to 0.56, n = 50) and with a lower raw pressure rate (+0.29, 0.03 to 0.49). Push gives +0.44 (0.22 to 0.63) on the same outcome in this view. Predicting each class from the other two, Push explains 18 percent of the variance in pressure over expected and Brake explains 7 percent. By class, Brake is +0.00, +0.59 and +0.35 for 2023, 2024 and 2025, against +0.35, +0.61 and +0.35 for Push. The mirror-drill stop goes the other way (-0.26, -0.52 to 0.07), and the mirror push-off, 40 speed and 40 acceleration show nothing.

Brake adds little beyond Push. The two correlate at 0.80, and their average (r = +0.41) does no better than Push alone. A composite of wave, mirror and 40 acceleration did worse (+0.11), and weights learned on two classes and tested on the third did worse still. Brake is the second-best candidate and the natural partner to Push, so it is the second score.

## Draft, Combine and game

If the draft already prices in what the Combine shows, a Combine link to pressure adds little. Figure 4 checks the route from the draft to the Combine to the game.

On the draft side, among 89 linemen with a draft pick, being drafted earlier goes with weight (r = +0.21, interval 0.00 to 0.40) and sensor 40-yard peak speed (+0.26, 0.02 to 0.46). Peak acceleration is similar (+0.22, -0.01 to 0.43). Height, arm length and wave push-off (+0.09, -0.15 to 0.31) show nothing, and the mirror drill leans the other way (-0.18, -0.39 to 0.05). Removing weight changes none of these by more than 0.03.

On the game side, size, 40-yard speed and the mirror drill show no link to pressure over expected. Wave push-off is the one measure with a link (+0.27 for less pressure, interval -0.01 to 0.51). Linemen drafted earlier also allowed less pressure than expected (r = +0.36, 0.13 to 0.56, n = 63).

The route is partial. The draft rewards size and straight-line speed, and those do not predict pressure here. The Combine measure that does, wave push-off, is not what the draft rewards. Draft order still goes with pressure, so it carries information that these measures do not. A wave-drill read could carry information that draft order lacks, but this sample cannot show that.

## Inside the wave drill

I split the drill into eleven parts and set each against ten in-game aspects, comparing linemen at the same position and in the same Combine class (Figure 5). The parts are push, brake, how quickly the push peaks, speed into and out of each turn, shuffle peak speed, shuffle width, turns per second, whether later turns hold up against earlier ones, push left against right, and how abrupt the acceleration is.

Pressure is where the drill lines up. Push, brake, exit speed, shuffle peak speed and abruptness all go with less pressure over expected (r +0.31 to +0.42), and push goes with a lower raw pressure rate (+0.45). These parts overlap heavily. Push and exit speed correlate at 0.95, and push and brake at 0.74, so they are one signal seen several ways. Width, hold-up and left-right symmetry show nothing. Turns per second goes the other way, with more pressure (-0.38) and a faster first step and peak speed in the set (+0.30, +0.37). I cannot explain that.

The in-game set shows little. Retreat depth, hard braking in the set, time to first movement, gap held to a neighbor and sacks have no clear link to any part, apart from a few isolated cells. So the drill tells us about the pressure outcome and not much about how the set looks. Sixteen of the 110 cells clear zero, where chance alone would give about five. Fourteen are in the pressure columns, which move together, so they are not independent confirmations.

## Limitations

The sample is small. Fifty linemen carry the main result, and the class-level intervals for 2023 and 2025 include zero. These are correlations, not proof that the drill causes better blocking.

Both measures are noisy. Reliability, estimated by splitting each lineman's data in half, is 0.51 for push-off and for pressure over expected. Single linemen cannot be ranked with confidence.

The link fades in tighter comparisons. Among linemen with 300 or more snaps it falls to r = -0.15. Among teammates on the same team (35 linemen, 14 teams) it is -0.02, with an interval of -0.35 to 0.32.

I looked at many drills, outcomes and subgroups, so the larger correlations are likely a bit optimistic.

The model uses Combine weight for every season, though linemen change after the draft.

## Next steps

1. Confirm how the wave drill was run in each class, since the class shift limits every comparison.
2. Repeat the test on the next Combine class and on more seasons for the same linemen.
3. Add the rusher to the model using the defensive linemen who also have tracking, so a lineman is scored against the rushers faced.
4. Build a Combine measure for holding position beside a teammate. A separate in-game gap-control measure went with pressure (r = +0.40) and is documented in the work log, but the wave drill did not clearly predict it (-0.21).

## What a team could do with it

Use pressure over expected, with its interval, to compare linemen across offenses. Treat a quick wave-drill push-off as a reason to look at a prospect's pass sets on film, not as a draft grade. Ask how the drill was run before comparing across years.

## Code and data

Code is in the project repository, with a Kaggle notebook (`bdb2027_oline_pass_pro.ipynb`) for the main analysis. Story figures and numbers come from the scripts in `idea2/story/` and the `docs/story_numbers*.json` files. The full exploratory record is in `docs/oline-work-log.md` and `docs/oline-story-log.md`.

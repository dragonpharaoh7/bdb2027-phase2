<!-- Draft for Logan to rewrite in his own voice. Numbers come from docs/story_numbers.json and docs/phase3_tables/. -->

# Quick Feet at the Combine, Fewer Pressures on Sunday: Linking the Wave Drill to Pass Protection

## Summary

Offensive linemen who push off harder in the Combine wave drill allowed less pressure than expected in their NFL pass-blocking snaps. The link is moderate and uncertain, and it is the first direct line I can draw from a Combine tracking drill to regular-season pass protection. Size, 40-yard sensor speed and the mirror drill show no link, and size does not explain the wave result. One in-game measure, how much the gap to a neighbor opens in the first second, goes with pressure but is not predicted by the Combine drill. I treat the wave link as a lead worth testing on more data.

## Motivation

A pass blocker spends each snap reacting to a rusher. The blocker sets, slides, reverses direction and recovers. The Combine wave drill asks a lineman to do a version of that, five yards at a time, with sensors recording each player's position ten times a second. If the drill measures something that carries into games, teams could use it as a flag for pass protection before the draft. If it does not, they should know that.

Pressure allowed is the usual game measure for a lineman, but it depends on the situation. A lineman who faces a 4.5-second dropback against a blitz is not comparable to one who faces a 2.2-second quick throw. The measure here asks how much more or less pressure a lineman allowed than the situation predicted.

A brief literature search found work on stopwatch drills and college grades and none on sensor-based Combine movement against tracking-based pass protection. The search was short, so the gap is not established.

## Data

The data come from the NFL Big Data Bowl 2027 release. Combine tracking covers the 2023, 2024 and 2025 draft classes. Game tracking and play-level pressure fields cover regular-season pass plays from the same players. I kept offensive linemen on pass-blocking snaps and dropped penalty-nullified plays, snaps with no rusher, and snaps where pressure arrived within 1.5 seconds, since the set was not finished. I kept 65 linemen with at least 100 qualifying snaps. Fifty of them had enough wave-drill reversals to score.

## Measures

The outcome is pressure allowed over expected. The Combine side is a short list of named measures in three groups.

- Size: weight, height, arm length and a composite of the three (average of each measure compared with the same position).
- Speed: peak speed and peak acceleration in the sensor-tracked 40-yard dash.
- Quickness: push-off in the wave drill, and the same measure in the mirror drill.

Draft position is shown as context. It is not a Combine measure. Each measure is compared with linemen at the same position and checked again after removing Combine weight.

**Push-off (Combine).** In the wave drill, a lineman slides and shuffles and changes direction several times. After each reversal, the sensor shows a burst of acceleration. Push-off is the peak of that burst in the following 0.6 seconds, averaged over the reversals in a rep, and compared with other linemen at the same position. Figure 1 shows one rep.

**Pressure allowed over expected (game).** A logistic regression predicts whether a snap ends in pressure from the length of the dropback, the number of rushers the lineman met, position and Combine weight. It is accurate on linemen it has not seen (AUC 0.77) and each tenth of predicted risk is calibrated within one percentage point. A lineman's score is the average of actual minus predicted pressure across all of a lineman's snaps, in percentage points. A negative score is good. Scores are pulled slightly toward the group average for linemen with fewer snaps.

## Results

The 50 linemen allowed pressure on 9.1 percent of snaps on average. Push-off and pressure over expected are negatively related. Quicker push-off goes with less pressure (r = -0.27, 95% interval -0.51 to -0.02, n = 50). This was the one link specified before any results were run. The interval just reaches zero, and a permutation test gives p = 0.055. Position and weight change the estimate very little (partial r = -0.29).

Figure 2 shows what that means in football terms. I split the 50 linemen into thirds by push-off, comparing each lineman with others at the same position and from the same Combine class. The quickest third allowed 0.4 percentage points less pressure than expected. The slowest third allowed 0.8 points more. The gap of 1.3 points has a 95% interval of 0.4 to 2.1. In raw pressure rate, the quickest third allowed it on 8.0 percent of snaps and the slowest third on 10.6 percent.

The wave drill looks different from class to class. Average push-off was 4.3 yd/s² for the 2023 class, 3.5 for 2024 and 2.8 for 2025, while 40-yard dash speeds stayed the same. This pattern points to a change in how the drill was run or recorded. Because of it, I also compared linemen within their own Combine class. The link in that view is stronger (r = -0.41, interval -0.61 to -0.19). It is negative in each class on its own (2023: -0.45, 2024: -0.53, 2025: -0.35; Figure 3). I chose this view after seeing the class differences, so it reads as a lead and not a separate test.

## Other Combine measures

Figure 4 puts the named measures side by side. None of the size measures links to pressure over expected. Weight is -0.01 (95% interval -0.26 to 0.23), height -0.17 (-0.40 to 0.08), arm length +0.18 (-0.06 to 0.41) and the size composite 0.00 (-0.24 to 0.24). Heavier linemen allowed somewhat less raw pressure (r = -0.19), but the expected-pressure model already uses weight. Sensor speed in the 40 shows nothing (peak speed -0.05, peak acceleration -0.13, n 52). The mirror drill points the other way (+0.12, -0.16 to 0.38). Removing weight from any speed or quickness measure moves its correlation by 0.02 or less, so the wave result is not a size effect.

Draft position is the strongest single correlate. Linemen drafted later allowed more pressure than expected (r = +0.40, interval 0.17 to 0.59, n 63). The wave link holds up with weight and draft position both removed (r = -0.24, interval -0.49 to 0.04, n 49) and is stronger within class (-0.38, -0.60 to -0.11). I show draft position only as context.

## One added measure: gap control

The Combine measures describe a lineman before the NFL. To connect them to games more directly, I added one in-game measure, gap control. For each pair of neighboring linemen on a snap, it records how much the lateral gap between them changes from the snap to one second later. A positive value means the gap opened. I picked this extension for three reasons. It is easy to picture on film. It is the one in-game behavior I tested that is both reliable and related to pressure. It needs no rusher data.

Gap control is stable (reliability 0.87 by game halves) and linemen whose gaps open more allowed more pressure than expected (Figure 5; r = +0.40, interval 0.13 to 0.61, 48 linemen with 30 or more gap snaps). The link is the same among teammates (+0.40, 0.11 to 0.62, 44 linemen on 17 teams) and does not change when weight is removed. Teams hold 73 percent of the variance in gap control, so scheme matters a lot.

The Combine drills do not predict it clearly. Wave push-off correlates -0.21 with gap control (interval -0.50 to 0.13, n 36) and -0.06 within class. The mirror drill correlates +0.38 (0.07 to 0.62, n 39), the wrong direction for the idea that quicker linemen keep gaps closed. I looked at five Combine measures against gap control, so I give that one little weight. The gap is measured inside the same window as the outcome. A rusher who collapses the pocket also opens the gap, so this link may run backward and is not evidence that closing gaps prevents pressure.

The chain from Combine quickness to gap control to pressure breaks at the first step. That shows where the next measure should be built.

## Limitations

The sample is small. Fifty linemen carry the main result, and the class-level intervals for 2023 and 2025 include zero.

Both measures are noisy. Reliability, estimated by splitting each lineman's data in half, is 0.51 for push-off and 0.51 for pressure over expected. Noise like this tends to hide real links, and it means single linemen cannot be ranked with confidence.

The link fades in tighter comparisons. Among linemen with 300 or more snaps it falls to r = -0.15. Among teammates on the same team (35 linemen, 14 teams) it is -0.02, with an interval of -0.35 to 0.32. Team context explains more of the spread in pressure over expected than chance would (61 percent against 45 percent). The rusher is not tracked in this data, so a lineman's score partly reflects the rushers faced and the offense played in.

I looked at roughly a hundred variants of drills, outcomes and subgroups during exploration, including the nine Combine measures and the gap-control checks above. Only the first link was written down in advance, so a bigger result in any one variant should be discounted for that.

Draft position predicts pressure over expected more strongly than any Combine measure, and that effect is unexplained here. The model also uses Combine weight for every season, though linemen change after the draft.

## Next steps

1. Confirm how the wave drill was run in each class, since the class shift limits every comparison.
2. Repeat the test on the next Combine class and on more seasons for the same linemen.
3. Add the rusher to the model using the defensive linemen who also have tracking, so a lineman is scored against the rushers faced.
4. Build the next Combine measure around gap control, for example how well a drill predicts holding position beside a teammate.

## What a team could do with it

Use pressure over expected, with its interval, to compare linemen across offenses. Treat a quick wave-drill push-off as a reason to look at a prospect's pass sets on film, not as a draft grade. Ask how the drill was run before comparing across years.

## Code and data

Code is in the project repository, with a Kaggle notebook (`bdb2027_oline_pass_pro.ipynb`) for the main analysis. Story figures and numbers come from `idea2/story/story_figures.py`, `idea2/story/story_measures.py` and the two `docs/story_numbers*.json` files. The full exploratory record is in `docs/oline-work-log.md`.

<!-- Draft for Logan to rewrite in his own voice. Numbers come from docs/story_numbers.json and docs/phase3_tables/. -->

# Quick Feet at the Combine, Fewer Pressures on Sunday: Linking the Wave Drill to Pass Protection

## Summary

Offensive linemen who push off harder in the Combine wave drill allowed less pressure than expected in their NFL pass-blocking snaps. The link is moderate and uncertain, and it is the first direct line I can draw from a Combine tracking drill to regular-season pass protection. I treat it as a lead worth testing on more data.

## Motivation

A pass blocker spends each snap reacting to a rusher. The blocker sets, slides, reverses direction and recovers. The Combine wave drill asks a lineman to do a version of that, five yards at a time, with sensors recording each player's position ten times a second. If the drill measures something that carries into games, teams could read it as a flag for pass-protection ability before the draft. If it does not, they should know that too.

Pressure allowed is the usual game measure for a lineman, but it depends on the situation. A lineman who faces a 4.5-second dropback against a blitz is not comparable to one who faces a 2.2-second quick throw. The measure here removes that part. It asks how much more or less pressure a lineman allowed than the situation predicted.

A quick literature search turned up work on stopwatch drills and college grades, and none on sensor-based Combine movement against tracking-based pass protection. That search was brief, so the gap is not established. Any measured link here is a starting point.

## Data

The data come from the NFL Big Data Bowl 2027 release. Combine tracking covers the 2023, 2024 and 2025 draft classes. Game tracking and play-level pressure fields cover regular-season pass plays from the same players. I kept offensive linemen on pass-blocking snaps, dropped plays nullified by penalty, and dropped snaps with no rusher. Snaps where pressure arrived within the first 1.5 seconds were also dropped, since the set was not finished. I kept 65 linemen with at least 100 qualifying snaps. Fifty of them had enough wave-drill reversals to score.

## Two simple measures

**Push-off (Combine).** In the wave drill, a lineman slides and shuffles and changes direction several times. After each reversal, the sensor shows a burst of acceleration. Push-off is the peak of that burst in the following 0.6 seconds, averaged over the reversals in a rep, and compared with other linemen at the same position. Figure 1 shows one rep.

**Pressure allowed over expected (game).** A logistic regression predicts whether a snap ends in pressure from the length of the dropback, the number of rushers the lineman met, position and Combine weight. It is accurate on linemen it has not seen (AUC 0.77) and each tenth of predicted risk is calibrated within one percentage point. A lineman's score is the average of actual minus predicted pressure across all of a lineman's snaps, in percentage points. A negative score is good. Scores are pulled slightly toward the group average for linemen with fewer snaps.

## Results

The 50 linemen allowed pressure on 9.1 percent of snaps on average. Push-off and pressure over expected are negatively related. Quicker push-off goes with less pressure (r = -0.27, 95% interval -0.51 to -0.02, n = 50). This was the single link specified before any results were run. The interval just reaches zero, and a permutation test gives p = 0.055. Position and weight change the estimate very little (partial r = -0.29).

Figure 2 shows what that means in football terms. I split the 50 linemen into thirds by push-off, comparing each lineman with others at the same position and from the same Combine class. The quickest third allowed 0.4 percentage points less pressure than expected. The slowest third allowed 0.8 points more. The gap of 1.3 points has a 95% interval of 0.4 to 2.1. In raw pressure rate, the quickest third allowed it on 8.0 percent of snaps and the slowest third on 10.6 percent.

The wave drill looks different from class to class. Average push-off was 4.3 yd/s² for the 2023 class, 3.5 for 2024 and 2.8 for 2025, while 40-yard dash speeds stayed the same. This pattern points to a change in how the drill was run or recorded. Because of it, I also compared linemen within their own Combine class. The link in that view is stronger (r = -0.41, interval -0.61 to -0.19). It is negative in each class on its own (2023: -0.45, 2024: -0.53, 2025: -0.35). I chose this view after seeing the class differences, so it reads as a lead and not a separate test.

## From Phase II to Phase III

The Phase II version of this idea tested eleven Combine features against pressure over expected from a linear model and led with the best one (r = -0.35, n 66). Phase III changes the work in four ways.

| | Phase II | Phase III |
|---|---|---|
| Pressure model | Linear, worst decile off by 4.4 points | Spline, worst decile off by 1.0 point |
| Player score | Raw average | Shrunk toward the group average, and checked against the raw rate on held-out snaps |
| Combine measure | One peak per drill | Push-off scored at each reversal |
| Link test | Best of 11 | One planned test, a permutation check and a by-class view |

The new checks also found that the wave drill reads lower in each later class, and that both measures are less reliable than hoped. The headline link is smaller than in Phase II (r = -0.27 against -0.35). The gain is in how well the pieces are validated and how plainly the limits are stated.

## Limitations

The sample is small. Fifty linemen carry the main result, and the class-level intervals for 2023 and 2025 include zero.

Both measures are noisy. Reliability, estimated by splitting each lineman's data in half, is 0.51 for push-off and 0.51 for pressure over expected. Noise like this hides real links more often than it creates them, but it also means single linemen cannot be ranked with confidence.

The link fades in tighter comparisons. Among linemen with 300 or more snaps it falls to r = -0.15. Among teammates on the same team (35 linemen, 14 teams) it is -0.02, with an interval of -0.35 to 0.32. Team context explains more of the spread in pressure over expected than chance would (61 percent against 45 percent). The rusher is not tracked in this data, so a lineman's score partly reflects the rushers faced and the offense played in.

The mirror drill, the other Combine lateral drill, shows no link (r = 0.11, interval -0.13 to 0.34).

I looked at roughly a hundred variants of drills, outcomes and subgroups during exploration. Only the first link was written down in advance, so a bigger result in any one variant should be discounted for that.

Draft position was not controlled. Earlier picks may differ from later picks in both drill performance and playing time.

## Next steps

1. Confirm how the wave drill was run in each class, since the class shift limits every comparison.
2. Repeat the test on the next Combine class and on more seasons for the same linemen.
3. Add the rusher to the model using the defensive linemen who also have tracking, so a lineman is scored against the rushers faced.
4. Check whether push-off adds anything once draft position is included.

## What a team could do with it

Use pressure over expected, with its interval, to compare linemen across offenses. Treat a quick wave-drill push-off as a reason to look closer at a prospect's pass sets on film. Do not draft on it alone. Ask how the drill was run before comparing across years.

## Code and data

Code is in the project repository and in the public Kaggle notebook (`bdb2027_oline_pass_pro.ipynb`). Story figures and numbers come from `idea2/story/story_figures.py` and `docs/story_numbers.json`. The full exploratory record is in `docs/oline-work-log.md`.

<!-- Draft for Logan to rewrite in his own voice. Numbers come from docs/story_numbers*.json and docs/phase3_tables/. -->

# Inside the Wave Drill: What Combine Push and Brake Say About Pass Protection

## Summary

The Combine wave drill tells us something about pass protection in the NFL. The lead finding is that linemen who accelerate harder out of each direction change (Push) allowed less pressure than expected in games. The link is moderate and uncertain, and it is the first direct line I can draw from Combine tracking to regular-season pass protection. Three more findings come from taking the drill apart. Stopping hard (Brake) tells the same story as Push. The Push link is strongest among tackles. The drill says little about how a set looks. Size, 40-yard speed and draft slot do not explain any of it. One catch concerns the drill itself: how often a lineman turns is probably set by the coach's pointing, so the drill limits what the Combine can tell us. All of these are leads worth checking on more data.

## Motivation

A pass blocker sets, slides, reverses direction and recovers while reacting to a rusher. The Combine wave drill asks a lineman to do a version of that, five yards at a time, with sensors recording position ten times a second. If the drill measures something that carries into games, teams could use it as a flag for pass protection before the draft. If it does not, they should know that.

Pressure allowed depends on the situation. A lineman who faces a 4.5-second dropback against a blitz is not comparable to one who faces a 2.2-second quick throw. The measure here is how much more or less pressure a lineman allowed than the situation predicted. A short literature search found no work linking sensor-based Combine movement to tracking-based pass protection, though the search was brief.

## Data

The data come from the NFL Big Data Bowl 2027 release. Combine tracking covers the 2023, 2024 and 2025 draft classes. Game tracking and pressure fields cover regular-season pass plays from the same players. I kept offensive linemen on pass-blocking snaps and dropped penalty-nullified plays, snaps with no rusher, and snaps where pressure arrived within 1.5 seconds. I kept 65 linemen with at least 100 qualifying snaps. Fifty had enough wave-drill reversals to score.

## Measures

**Wave drill (Combine).** A lineman slides and shuffles and changes direction several times. After each reversal the sensor shows a burst of acceleration. Push is the peak of that burst in the following 0.6 seconds, averaged over the reversals in a rep. Brake is the hardest deceleration in the 0.6 seconds before each reversal, with the sign flipped so a harder stop scores higher. Tempo is reversals per second of shuffle, which I treat as a property of the drill. Figure 1 shows one rep. I also built entry and exit speed, shuffle peak speed and width, time to reach the push, hold-up (later turns against earlier ones), left-right symmetry and abruptness (jerk). Each is compared with linemen at the same position and in the same Combine class.

**Pressure allowed over expected (game).** A logistic regression predicts whether a snap ends in pressure from dropback length, the number of rushers met, position and Combine weight. It is accurate on linemen it has not seen (AUC 0.77) and calibrated within one percentage point by decile. A lineman's score is the average of actual minus predicted pressure, pulled slightly toward the group average for linemen with fewer snaps. Teams explain much of the spread (61 percent, against 45 percent by chance), which is expected for linemen who block as a unit. I also used raw pressure rate, sacks, and four in-game set measures: retreat depth, first-step acceleration, peak speed, and time to first movement.

## Lead finding: Push and pressure

Quicker push-off goes with less pressure over expected (r = +0.27 with pressure avoided, 95% interval 0.02 to 0.51, n = 50, permutation p = 0.055). Figure 2 puts that in football terms. Split into thirds by push, the quickest third allowed 0.4 points less pressure than expected and the slowest 0.8 points more, a gap of 1.3 points (0.4 to 2.1). Raw pressure rate was 8.0 percent against 10.6 percent.

The drill reads lower in each later class. Average push was 4.3 yd/s² for the 2023 class, 3.5 for 2024 and 2.8 for 2025 at equal 40-yard speed, which points to a change in how the drill was run or recorded. Comparing linemen within their own class, the link is r = +0.41 with pressure avoided (0.19 to 0.61), positive in each class (+0.45, +0.53, +0.35; Figure 3). The draft does not explain it. Among 89 linemen with a pick, earlier picks go with weight (+0.21, 0.00 to 0.40) and sensor 40-yard peak speed (+0.26, 0.02 to 0.46), and neither links to pressure here. Push is not rewarded (+0.09, -0.15 to 0.31; Figure 4). Earlier picks still allowed less pressure (+0.36, 0.13 to 0.56, n = 63), so draft order carries information the Combine measures lack. A wave-drill read could add to draft order, but this sample, which contains only linemen who played enough to be scored, cannot show that.

## Findings from inside the drill

I set eleven parts of the drill against ten in-game aspects (Figure 5). Sixteen of the 110 cells clear zero, where chance alone would give about five, and fourteen sit in the three pressure columns, which move together. Those are not independent confirmations.

**1. Stopping and going are one signal.** Brake goes with less pressure (+0.34, 0.08 to 0.56) and exit speed, shuffle peak speed and abruptness follow (+0.29 to +0.35). Push and exit speed correlate at 0.95, push and brake at 0.74. After removing Push, Brake has nothing left (+0.03). By class Brake is +0.00, +0.59 and +0.35, against +0.35, +0.61 and +0.35 for Push, and predicting each class from the other two Push explains 18 percent of the variance in pressure over expected and Brake 7 percent. I looked at other candidates for a second score: the mirror-drill stop (-0.26, -0.52 to 0.07), the mirror push-off, and 40-yard peak speed and acceleration. None linked to pressure (Figure 6), and bundles of several measures did worse than Push alone.

**2. Tackles carry the Push link.** Among tackles it is +0.57 (0.20 to 0.79, n = 23). Among guards it is +0.17 (-0.27 to 0.55, n = 22). Five centers are too few to say. Tackles face edge rushers in more space, which fits, but the split is exploratory (Figure 7). Weight does not explain it among tackles (-0.07). A look at names is a sanity check, not a validation. The top five tackles by Push (Trapilo, Conerly, Fautanu, Alt, Banks) allowed 1.5 points fewer pressures than expected and the bottom five 1.3 more. Alt earned a first Pro Bowl selection and Banks made the PFWA All-Rookie team, but Membou was All-Rookie with a below-average Push, three of the top five lost time to injury, and these are 2023 to 2025 classes, so honors are thin. Sources are in `docs/oline-names-sources.md`. Where draft slot and Push disagree, the drill is mixed. Trapilo (pick 56, top Push, 2.6 points fewer pressures than expected, 248 snaps) and Latham (pick 7, low Push, 2.2 points more) fit it. Paris Johnson fits weakly. Travis (quick Push, more pressure, 159 snaps) and Membou (low Push, less pressure) do not. Among the ten first-round tackles, the quicker half by Push allowed about one point fewer pressures than expected and the slower half about zero. Among tackles Push still holds after removing draft slot (+0.53), though draft slot predicts about as well (+0.59). Treat it as a flag for film.

**3. The drill does not describe the set.** Push and Brake show nothing with retreat depth, hard braking in the set, time to first movement, gap held to a neighbor or sacks. Shuffle width, hold-up and left-right symmetry show nothing against pressure. The drill tells us about the pressure outcome, not about how a set looks.

**The catch: the coach sets the pace.** Linemen who turn more often per second allowed more pressure (-0.38, bootstrap -0.57 to -0.16, the same sign in every class; Figure 7) and set faster in games (peak speed +0.37). I do not count that as a finding about linemen. In the wave drill a coach points and the lineman changes direction, so turn timing is probably the coach's cadence as much as the lineman's. A lineman's own lateral speed does not explain it: faster lateral movers turn less often (-0.35), and the number of turns is unrelated to lateral speed (-0.05). More turns per second means shorter legs (-0.75 with distance per turn). Turn spacing varies widely between players (1.3 to 5.7 seconds), and the 2025 drill ran shorter (8.7 seconds against 11.6 and 12.5) and shifted Tempo with it. The drill's design limits what the Combine can tell us, and the point cue is not recorded.

## Limitations

Fifty linemen carry the results, and several class-level intervals include zero. These are correlations, not proof that the drill causes better blocking.

Both sides are noisy. Split-half reliability is 0.51 for Push and for pressure over expected, so single linemen cannot be ranked with confidence.

The link fades in tighter comparisons. Among linemen with 300 or more snaps it falls to r = +0.15, and comparing teammates on the same team (35 linemen, 14 teams) the original measure shows about zero (+0.02, -0.32 to 0.35), while class-centered Push shows +0.26. The rusher is not tracked in the data used here.

I looked at many drills, outcomes and subgroups, so the larger correlations are likely a bit optimistic. The wave drill also changed between classes for a reason I could not document.

## Next steps

1. Confirm how the wave drill was run in each class.
2. Repeat the test on the next Combine class and more seasons.
3. Add the rusher to the model using defensive linemen with tracking.
4. Record the coach's point cue in the Combine tracking, so turn timing can be separated from the lineman.
5. Build a Combine measure for holding position beside a teammate. In-game gap control went with pressure (+0.40) but the drill did not predict it.

## What a team could do with it

Treat a high Push as a reason to look at a prospect's pass sets on film, not as a draft grade. Ask how the drill was run before comparing across years. Use pressure over expected, with its interval, to compare linemen across offenses.

## Code and data

Code is in the project repository with a Kaggle notebook (`bdb2027_oline_pass_pro.ipynb`). Figures and numbers come from `idea2/story/` and `docs/story_numbers*.json`. The full record is in `docs/oline-story-log.md` and `docs/oline-wave-deep-dive.md`.

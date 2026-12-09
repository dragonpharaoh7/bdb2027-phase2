# How we got to "Inside the Wave Drill": a guide for presenting

This guide covers the work from Phase II to the final output. It runs about 15 minutes. It changes no analysis. Every number comes from the logs and paper in the repo. Where a number is a lead and not a finding, the guide says so.

## 1. Where we started

Phase II ended with one metric paper on offensive line pass protection. It had three pieces.

- **POE (pressure over expected).** For each lineman, how much more or less pressure he allowed than the situation predicted. A lineman facing a long dropback against many rushers should allow more pressure than one facing a quick throw, so raw pressure rate mixes the player with the situation.
- **A Combine measure.** Peak acceleration in the wave drill, one number per player.
- **One link.** Wave peak against POE, r = -0.35, n = 66, picked from 11 tests.

The grader feedback asked for two things. The code needed to be accessible, and the constructed metrics needed more validation. The 11/8 notes added three more: refine POE, split the wave drill into its reversals, and do not take drill data at face value.

Phase III then had one job. Check whether the Phase II link was real, and build the strongest honest case from it. The Kaggle rules add a hard requirement. The writeup must explicitly link Combine tracking to regular-season performance.

## 2. The path, in order

All of it happened on 12/8. Each step was a separate piece of work with its own PR. The pattern repeats: try something, find nothing clear, learn what the data cannot do, move on.

### Step 1. Rebuild the foundation (PR 1)
**Tried.** Fix POE and rebuild the wave measure. POE got a better model (a spline on dropback time, AUC 0.77, calibrated within about 1 point) and a shrinkage step that pulls players with few snaps toward the average. The wave drill was cut at each direction change, so each reversal gets its own push-off score instead of one peak per player.
**Found.** POE is calibrated and slightly better than the raw rate on held-out snaps, though the margin is tiny. Reliability is 0.51 for both POE and the wave push-off (split by halves). That sits under the 0.60 bar the plan set. The one pre-planned link came out at r = -0.27 (95% interval -0.51 to -0.02, n = 50, permutation p = 0.055). Smaller than Phase II.
**Also found.** The wave drill reads lower in each later Combine class (push-off 4.3, 3.5, 2.8 yd/s² for 2023, 2024, 2025) while 40-yard speed stays the same. The drill was probably run differently. No document says why.
**Why move on.** The link was real enough to keep and too weak to stop asking questions. Reliability was the obvious suspect, and so was the choice of outcome.

### Step 2. Look for other in-game behaviors (PR 2)
**Tried.** Instead of pressure, measure what a lineman does in the first 1.5 seconds of a pass set: retreat depth, speed, first movement, how far he drifts sideways. Also tried the gap between two adjacent linemen.
**Found.** These measures are stable, but mostly because teams set the same way every snap. They describe the team more than the player. None linked to POE, and none linked to Combine drills.
**Limit of the data.** Game tracking only follows the 510 players in the Combine cohort. No defenders, no ball, no other linemen. Reaction to a stunt or a rusher cannot be measured at all.
**Why move on.** Set movement was a dead end as a player skill. One adjacent-pair measure looked interesting (r +0.48) but rests on 27 players on 11 teams, so it stayed a footnote.

### Step 3. Try other outcomes and a wider set of Combine measures (PR 3)
**Tried.** Six outcome definitions (pressure, fast pressure, hurry, peak pressure probability, sack and others), a model with player, offense and defense effects, 13 Combine measures and 2 composites, and all 89 linemen instead of 65.
**Found.** Nothing separated from chance. Players do differ in pressure allowed, and draft position explains part of that difference. The Combine does not. A Combine-informed prior did not predict held-out snaps any better than a flat one.
**Why move on.** The sample can only detect a fairly large effect. With 89 linemen, a correlation under about 0.3 is invisible.

### Step 4. New ways to frame the question (PR 4)
**Tried.** Matched pairs of linemen on the same snap, a timing-aware survival model, plays with lateral movement, a negative control, an offense-versus-defense matchup, and defensive linemen's get-off.
**Found.** Same direction as before (more push, less pressure) and no design clearly significant. The defensive line get-off result was the only strong Combine-to-game link. It tracks body weight (r +0.44) and the stopwatch 40 (r +0.41), and the tracking data adds nothing beyond weight.
**Why move on.** The OL result survived in sign across designs. Nothing got stronger. The DL result is real and mostly a size story.

### Step 5. Check the measurement itself (PR 5)
**Tried.** Test whether the Combine drills are reliable and whether they mean what they seem to mean.
**Found.**
- The 40-yard dash is the only drill with two real reps. It is very reliable (0.92).
- The wave drill has one rep per player. Once the class offset is removed, almost no stable player signal is left in a single reversal.
- The 2025 wave drill was run on a smaller scale (about 3.7 yards side to side against 5.9 and 6.2 in earlier years). This is inferred from tracking geometry, since no drill documentation was available.
- Drill scores show no link to in-game set movement. A sprint and a pass set are different movements.
- The linkable sample (89 linemen) needs a true correlation of roughly 0.3 to 0.5 to be detected.
**Why move on.** This explained why links come out weak. It also supplied the single most useful practical rule: compare linemen within their own Combine class.

### Step 6. Check whether the leads hold up on held-out data (PR 6)
**Tried.** Leave one class out, rolling splits, random splits, and a test of how often a search this wide finds a result this strong in pure noise.
**Found.** Nothing replicates cleanly. The class-adjusted wave link beats chance on held-out players and has the same sign in all three classes, and then fails the family-wise test (p = 0.13, about one time in eight in noise). The draft-position lead did not replicate at all.
**Why move on.** There is no independent sample. All 89 linemen were seen while the leads were found, and later seasons do not exist in the files. Splits show stability. They cannot remove selection.

### Step 7. The all-positions top-speed option, and why it was set aside (PR 7)
**Tried.** A different project: Combine 40-yard peak speed against in-game top speed, across all five position groups.
**Found.** A clear link overall (r = 0.36, n = 280). Wide receivers are strongest (0.58). Defensive line is high (0.60) and drops to about 0.05 once body weight is in the model. Offensive line (0.12) and defensive backs (0.14) show little. The sensor adds almost nothing over the stopwatch 40 (r = -0.89 between them).
**Decision.** Logan rejected it and stayed on the OL study. The reasons hold up. The link is sprint speed predicting sprint speed, so it is unsurprising. It also adds no insight about linemen, and it leaves behind the work already done. The memo recommended it as the strongest honest result. It was an option, and it was declined.

## 3. The turn to storytelling (PR 8)

After step 7 the direction changed. The earlier steps had piled up checks, corrections for many tests, and reliability gates. Logan's view was that the bar for a link here is low because the baseline is nothing. Nobody had linked Combine sensor tracking to pass protection before, and past winners tend to be simple, intuitive and well visualized.

So the project changed shape.

- Report links at face value, with limits stated plainly.
- Keep one honest sentence about trying many things. Keep the multiplicity tables in the logs.
- Use two plain scores from one drill instead of a pile of metrics.
- Move draft position out of the main text as a control. The draft appears only as a route: draft to Combine to game.
- Treat team differences as expected. Linemen block as a unit.
- Choosing a second measure after seeing results is fine. The tone is exploration and findings.

Then a second question: what is in the drill? The wave drill was split into 11 components and set against 10 in-game aspects. That produced the structure of the paper. A lead, four findings, and a title: **Inside the Wave Drill.**

## 4. The final output

### The data, in one paragraph
Combine sensor tracking for the 2023 to 2025 classes, linked to the same players' regular-season pass plays. The sample is 65 offensive linemen with at least 100 qualifying pass-blocking snaps, and 50 of them have enough wave-drill reversals to score.

### The measures in football terms
- **Push.** How hard a lineman accelerates out of each direction change in the wave drill. This is the burst after changing direction, averaged over the reversals. Football meaning: how quickly he can redirect and get back into his set.
- **Brake.** The hardest deceleration just before each change of direction. Football meaning: how well he stops himself, so he does not slide past the rusher's move.
- **Tempo.** Direction changes per second during the shuffle. A high number means short, choppy turns. A low number means longer committed slides.
- **POE (pressure over expected).** Actual pressure minus the pressure the situation predicted. Negative POE means less pressure than expected. The paper flips the sign and calls it "pressure avoided", so higher is better.

### The lead: Push against pressure avoided
Linemen who push harder out of their turns avoid more pressure. The link is r = +0.27 (95% interval 0.02 to 0.51, n = 50, permutation p = 0.055). In football terms, split the linemen into thirds by Push. The quickest third allowed 0.4 points less pressure than expected. The slowest third allowed 0.8 points more. That gap is 1.3 points (0.4 to 2.1). Raw pressure rate is 8.0 percent for the quickest third against 10.6 percent for the slowest.

Comparing linemen within their own Combine class, the link is r = +0.41 and has the same sign in all three classes. This is the fairer comparison given the class shift, though it was chosen after seeing the shift, so it counts as a lead.

### The four findings
1. **Stopping and going are one signal.** Brake links to less pressure too (+0.34). Push, Brake and exit speed overlap heavily, so Brake works as a second view of the same idea. Once Push is removed, nothing is left in Brake (+0.03). It is not a separate finding.
2. **Tempo is a separate thread.** More turns per second goes with more pressure allowed (-0.38), in every class, and removing Push leaves it unchanged. The same linemen set faster in games. One reading is choppy turns against committed slides, and that reading is not confirmed. A later check (PR 8) shows Tempo is not lateral speed: faster lateral movers turn less often (r -0.35), turn count has no link to lateral speed (-0.05), and Tempo tracks shorter legs between turns (-0.75) and less ground covered (-0.47). The coach does not run a fixed cadence (gaps between turns run 1.3 to 5.7 s). Tempo also shifts between classes (-0.39, -0.21, +0.48 SD), so it is not steadier than Push. Say that Tempo may reflect how the drill is run as much as the player.
3. **Tackles carry the Push link.** Tackles +0.57 (n = 23), guards +0.17 (n = 22). Five centers are too few to say. Tackles face edge rushers in more space, which fits, but the split is exploratory.
4. **The drill says little about how a set looks.** Push and Brake show nothing against retreat depth, braking in the set, time to first movement, gap to a neighbor or sacks. The drill links to the pressure outcome. It does not describe the movement.

Also in the paper: size, 40-yard speed and draft slot do not explain any of it. The draft leans on weight (+0.21) and 40 speed (+0.26) and does not reward wave push-off (+0.09). Earlier picks do allow less pressure (+0.36), so draft order carries something the Combine measures lack.

### The honest limits
- Fifty linemen carry the results. Several by-class intervals include zero.
- These are correlations. The drill is not shown to cause better blocking.
- Both measures are noisy (reliability 0.51 each), so no single lineman can be ranked with confidence.
- The link fades in tighter comparisons. At 300 or more snaps it falls to r = +0.15. Among teammates it is about zero (+0.02).
- The rusher is not tracked in the data used here.
- Many drills, outcomes and subgroups were looked at. The larger correlations are probably a bit optimistic. The map of 110 drill-to-game pairs has 16 that clear zero, where about 5 would by chance, and most of the 16 sit in three related pressure columns.
- The wave drill changed between classes for a reason nobody documented.
- No test is an independent replication.

### What a team could do
Treat a high Push as a reason to look at a prospect's pass sets on film, not as a draft grade. Ask how the drill was run before comparing across years. Use POE with its interval to compare linemen across offenses.

## 5. Glossary

- **Combine sensor tracking.** Position of each player ten times a second during Combine drills.
- **Wave drill.** A shuffle with several direction changes. The OL version stands in for sliding and reversing in a pass set.
- **Reversal.** One change of direction inside a drill.
- **Pressure.** A defender reaching the quarterback in time to affect the play, as coded in the data.
- **POE.** Pressure over expected. Actual minus predicted pressure.
- **Shrinkage.** Pulling a player with few snaps toward the group average, so a small sample does not look extreme.
- **Reliability.** How repeatable a measure is. 0.51 means about half of the spread between players is repeatable signal. Low reliability weakens any link.
- **r.** Correlation. Zero is no link, 1 is perfect.
- **95% interval.** The range the true value plausibly falls in. If it includes zero, the link could be nothing.
- **Permutation p.** How often shuffling the data produces a link this strong. 0.055 means about one time in eighteen.
- **Within class.** Comparing each lineman only with others from his own Combine year.
- **Held-out.** Tested on data the model did not see while being built.

## 6. Questions the audience may ask

**Is the drill causing better blocking?**
No. This is a correlation across 50 linemen. A quick, explosive lineman may also be a better athlete in other ways. The paper calls the finding a lead.

**Why only 50 linemen?**
Game tracking covers only players who also ran Combine drills in 2023 to 2025. Of those, 65 linemen played 100 or more qualifying snaps, and 50 had enough reversals to score. More seasons do not exist in the files.

**The link has p = 0.055. Why should anyone care?**
Nobody has linked sensor-tracked Combine movement to pass protection before, so the baseline is nothing. The sign is the same in all three classes and across several other designs. It is moderate and uncertain, and the paper says so.

**Did you try a lot of things until something worked?**
Yes, and the paper says so in one sentence. The Push link was the one planned test. The within-class view and Brake were chosen after seeing results. The full list of what was tried and what failed is in the logs, and most of it came out null.

**Why compare within Combine class?**
The wave drill reads lower each year at the same 40 speed. The 2025 drill appears to have been run on a smaller scale. Comparing within class removes that offset.

**Could a team use this to rank linemen?**
No. Reliability is 0.51, so single-player scores are too noisy. A team could use a high Push as a reason to watch film.

**Why not the top-speed idea, which had a stronger link?**
That link is sprint speed predicting game sprint speed, which is expected. It is also weak for linemen. The OL question is the more useful one for football, and the drill measures something closer to what linemen do.

**Why does Tempo go the opposite way? Is it lateral speed?**
More turns per second goes with more pressure allowed and also with a faster set in games. It is not lateral speed, since faster lateral movers turn less often (-0.35). It tracks shorter legs between turns, and the 2025 drill was shorter and narrower. Tempo may reflect how the drill is run as much as the player. The choppy-turns reading is unconfirmed.

**What would you do next?**
Confirm how the wave drill was run each year, test Push and Tempo on the next Combine class, add the rusher to the model, and build a Combine measure for holding position beside a teammate.

## 7. Which PR or file holds what

| PR | Topic | Main record |
|---|---|---|
| 1 | Rebuild POE and wave measure, primary link, Kaggle notebook | `docs/oline-work-log.md` |
| 2 | In-game set behaviors | `docs/oline-behavior-log.md` |
| 3 | Other outcomes, 13 Combine measures, draft capital | `docs/oline-outcomes-log.md`, `docs/oline-outcomes-summary.md` |
| 4 | New framings: matched pairs, survival, DL get-off | `docs/oline-new-framings-log.md` |
| 5 | Measurement validity, class shift, power | `docs/oline-measurement-log.md`, `docs/oline-measurement-writeup.md` |
| 6 | Held-out confirmation | `docs/oline-confirmation-log.md` |
| 7 | All-positions top-speed option (set aside) | `docs/phase3-leads-memo.md`, `docs/phase3-leads-log.md` |
| 8 | The story: paper, deck, figures | `docs/oline-story-paper.md`, `docs/oline-story-deck.pptx`, `docs/oline-story-log.md`, `docs/oline-wave-deep-dive.md` |

Phase II to Phase III comparison is in `docs/oline-phase2-to-phase3.md`. Figures are in `figures/story/`. Code for the story is in `idea2/story/`. The paper and deck are drafts for Logan's own voice.

## 8. Still open
- The Kaggle notebook has not been run on Kaggle, is not Public, and does not contain every figure.
- Kaggle identity verification is on Logan's side.
- The contribution narrative depends on the individual or group call.
- The Phase III point split is unverified. It comes from the plan file.
- The wave drill protocol change needs the NFL or Kaggle drill documentation.

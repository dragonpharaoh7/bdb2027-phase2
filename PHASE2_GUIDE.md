# Phase II guide: where we are, what we decided, what to say

Written 2026-11-03 for the 11/4 presentation and the 11/8 write-up. Plain language first, numbers second. Every number here comes from a notebook in this repo (named next to it).

## The assignment in one line
Two ideas. For each: a specific question, the variables, an analytical approach, early results, and an honest call (expand, refine or ditch). The competition rule that matters most: the work has to link **Combine tracking** to **regular-season performance**.

## The approach we follow (same as the NASCAR metric dry run)
1. Find what already exists (lit review).
2. Pick a simple baseline people already use.
3. Add one small, better measure.
4. Check the measure is stable (reliability) before trusting it.
5. Run one test that was written down before running it.

---

## Idea 1: WR route breaks

**Question.** Do receivers who turn harder in Combine route drills also turn harder at the break in NFL games?

**Decisions, in plain words**
| # | Decision | Why |
|---|---|---|
| 1 | Measure the break by direction change (turning force), not by a dip in speed | Breaks are mostly rounded, not sharp. The speed-dip version did not agree with itself across Combine drills (0.05). |
| 2 | Turning force = speed squared times how sharp the curve is (a_n) | Standard physics. Same formula on Combine and games, so it is a fair comparison. |
| 3 | Smooth tracking with a 5-frame Savitzky-Golay filter | Windows 5, 7 and 9 looked nearly identical; 5 keeps the most detail. |
| 4 | A break = the peak turning force, at least 3 yd/s², edges at 30% of the peak | Simple rule, same on both sides. |
| 5 | Adjust for turn angle, route (or drill) and entry speed | Otherwise a sharp slant gets compared to a soft corner, and fast players look like hard turners just from speed. |
| 6 | Reliability gate at 0.60 on both sides before any link | If either side is noise, a null tells you nothing. |
| 7 | Dropped separation as the outcome | "Better break = more separation" was an assumption we could not support, and separation was not reliable in any timing window (0.15 to 0.35). |
| 8 | No draft slot anywhere | Draft slot is partly decided by the Combine, so it would soak up the effect. |

**Numbers** (idea1/02 to 06)
- Game reliability 0.69 (65 WR with 20+ breaks). Combine reliability 0.64 (91 WR, angle-matched drill halves; 0.68 on random halves).
- Link: r = 0.03, 95% compatibility interval −0.22 to 0.27, n = 65. Highest r possible given reliability ≈ 0.66; corrected r = 0.04.
- Drills vs games: drill breaks peak at about 7.5 vs 5.6 yd/s² and turn 87° vs 68° (median).

**Read.** A clean null. Both sides measure something stable, and they do not line up. Combine route drills ask for a different turn than games do.

**Call (yours to confirm): refine.** Next step is game turning vs separation in man coverage (45 WR qualify).

## Idea 2: OL pass protection

**Question.** Do offensive linemen who move better in Combine drills allow less pressure than expected?

**Decisions, in plain words**
| # | Decision | Why |
|---|---|---|
| 1 | Baseline = raw pressure allowed rate | It is what people already report. |
| 2 | Better measure = pressure over expected (POE) | Raw rate mixes skill with the situation (long dropbacks and extra rushers cause pressure regardless of the blocker). |
| 3 | Expected pressure from dropback time, rushers faced (0, 1, 2+), position, weight | Things the lineman does not control in the snap, plus size. |
| 4 | Regular season only; drop penalty-nullified plays, broken tracks, and snaps where pressure came in the first 1.5 s | Clean sample; early pressure is a different event. |
| 5 | Players with 100+ snaps | Enough snaps per player for a stable average. |
| 6 | 11 Combine tracking features, each compared to the player's position average | Tackles vs tackles, guards vs guards. |
| 7 | One test written 10/27 before running: Pearson r with POE, Holm correction across the 11 | Testing 11 things makes a fluke likely; Holm accounts for that. |
| 8 | Dropped: the drop drill as a pass-set measure, set style vs pressure, and the lateral-reversal rework | Drop drill disagreed with itself left vs right (about 0). Set style and the post-set anchor added nothing to pressure. The reversal rework was the same design as idea 1 on a different position, so the two ideas would not be distinct. |

**Numbers** (idea2/01_ol_passset, 02_poe_combine_link)
- About 47.9k snaps, 66 OL (29 T, 29 G, 8 C), pressure rate 8.4%.
- Split-half reliability: raw rate 0.73, POE 0.65. Raw rate is more stable because the same player keeps getting similar situations; POE still passes the 0.60 gate. The case for POE is that it sharpens the Combine link (wave: −0.35 vs POE, −0.21 vs raw rate).
- Wave drill peak acceleration vs POE: r = −0.35, 95% compatibility interval −0.55 to −0.12, Holm p = 0.041, n = 66 (rerun 11/3, matches 10/27). No other feature survives Holm.
- Checks on the survivor: with the end sprint cut out r = −0.32; median lag from a direction change to the peak is 0.3 s (the push-off out of a redirect); 66% of peaks land within 0.6 s of one in the rerun. Reliability of the wave measure itself about 0.52 (first vs second half of the drill).

**Read.** One real lead. More explosive in the wave, less pressure than expected.

**Call (yours to confirm): expand, carefully.** It is one survivor of 11, the feature is only about 0.5 reliable, and there is no replication sample yet. Replicate before claiming it.

---

## Technical audit (what I checked, what to know)
1. **Idea 2's main result had no code in the repo.** `idea2/02_poe_combine_link.ipynb` now reproduces it end to end. Rerun 11/3: r = −0.35, Holm p = 0.041, same as 10/27.
2. **Two claims did not reproduce.** "94% of wave peaks within 0.6 s of a reversal" came out 66% in the rerun (detection differs slightly), and wave reliability came out 0.52, not 0.57. The deck uses the rerun numbers and the median lag (0.3 s), which held.
3. **Expected-pressure model warning.** Snaps with 0 rushers encountered have no pressure, so the logistic model cannot fit that group cleanly (convergence warning). Those snaps get expected ≈ 0 and add ≈ 0 to POE; they only dilute averages. Kept to match the 10/27 test. Cleaner fix for the final version: drop 0-rusher snaps.
4. **Combine features in idea 2 were not reliability-gated** before the test (unlike idea 1). Only the survivor was checked afterward (about 0.5). Say this out loud; it is the biggest weakness.
5. **pressure_allowed is a model output** (most likely NGS pressure probability), so it carries that model's blocker-credit errors. No defenders in the tracking, so rusher quality cannot be adjusted for.
6. **Idea 1 game breaks** can finish after the throw (37.6% of breaks end after pass forward). The turning-force measure is still valid; just do not describe them as all "before the throw."
7. **Sample sizes** (65 WR, 66 OL) give compatibility intervals of about ±0.25. A null rules out moderate effects, not small ones.

## Repo after cleanup (done 11/3)

```
00_preprocess.ipynb, 01_preprocess.ipynb   clean tables (run first)
data_overview.ipynb                        overlap and data context
idea1/02_timing_window      breaks.parquet (break detection on game routes)
idea1/03_game_break_reliability   Gate 1
idea1/04_combine_break_reliability   Gate 2
idea1/05_link                the test
idea1/06_paper_figures       write-up figures
idea2/01_ol_passset          sample and snap features
idea2/02_poe_combine_link    POE, the test, figures, survivor checks
shared/                      config, io, preprocess, turning, reliability, reversals, drill_viewer, download, inventory, convert, overlap
```

Removed: idea1/00_smoothing_check, 01_break_physics, 01_route_phases; idea2/02 to 09 (drill review, drop drill, set style, reversal rework, my earlier 09); shared/break_viewer.py, routes.py; old viewer HTML and check-in figures.

Next, for 11/8: fold each idea's pipeline into one `phase2.ipynb` per idea (as you asked), keeping these modular notebooks for the full repo.

## Deck
`BDB2027_PhaseII_TwoIdeas.pptx`: cover plus 3 slides per idea, talk track in the speaker notes. Idea 2 figures come from `figures/idea2_*.png`, built from the rerun.

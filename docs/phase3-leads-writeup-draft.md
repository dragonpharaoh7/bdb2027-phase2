# Does the Combine sprint show up on game day? Top-speed translation from the 40-yard dash to the NFL, by position group

Draft for Logan to rewrite in his own voice. Every number is from `docs/phase3-leads-log.md` and `docs/leads_tables/`. Figures are in `figures/leads/` (3 of the allowed 9). Word count of this draft is about 1,000; the Kaggle limit is 2,000.

## 1. Motivation
Teams read the 40-yard dash as a stopwatch time. The sensor data gives the whole speed curve of every rep. This writeup asks one narrow question: does a player's top speed in the tracked Combine 40 predict his top speed in regular-season NFL games, does that depend on position, and does the sensor tell a team anything the stopwatch forty and body weight do not? A coach or scout uses the answer to decide whose Combine speed is worth trusting for each role, and a front office uses it to decide whether the sensor adds anything to the forty.

## 2. Data and preparation
Combine tracking (463,189 frames, 40-yard dash, first two attempts per player), game tracking for the 2023 to 2025 seasons (regular season only), `combine_results`, `players` and `games`. Speed is the Savitzky-Golay smoothed speed (7 frames) on both sides, tracks with dropout glitches removed. Players: Combine position group WR 63, TE 19, DB 67, OL 62, DL 69 (n = 280) with a tracked 40 and at least 60 regular-season plays.
- **Combine measure X:** mean peak speed over the first two 40s.
- **Game measure Y:** the 90th percentile of per-play peak speed over all of a player's regular-season plays.
- **Reliability gates** (both sides, before any link): 40 peak speed test-retest ICC 0.88 (WR) to 0.98 (DL); game p90 speed split-half by game 0.74 (DB) to 0.91 (DL, WR) after Spearman-Brown.

## 3. Methods
One primary test, written down before running: the within-position-group correlation of X and Y pooled over groups, with a player bootstrap interval and a permutation p value. Pre-specified secondary tests: the same correlation within each group (Holm over five), the increment from tracked speed over weight and the official forty, a DL versus OL slope contrast, and acceleration (40 peak acceleration vs first 1.5 s game acceleration, DL and OL only, where Combine acceleration is reliable enough). After seeing the results, I added exploratory controls for position (DE, DT, OLB, and so on) and weight, and labeled them as such. Twelve pre-specified tests in total.

## 4. Results
**The link exists overall and varies by group** (Figure 1). Pooled r is 0.36 (95% 0.26 to 0.45, permutation p 0.0003). By group: WR 0.58 (0.44 to 0.71), DL 0.60 (0.46 to 0.71), TE 0.31 (n 19, -0.25 to 0.72), DB 0.14 and OL 0.12 (both intervals include 0).

**For receivers the link is robust; for DL it is body size** (Figure 2). Controlling for weight, position and log draft pick leaves the WR correlation at 0.53 to 0.54. For DL, weight correlates -0.84 with Combine speed and -0.69 with game speed; holding weight fixed the DL correlation is 0.05 (-0.14 to 0.25). Among edge players and outside linebackers the correlation is 0.46 (n 37), among interior linemen 0.07 (n 32).

**The sensor adds little to the stopwatch.** Sensor peak speed and the forty correlate -0.89. Adding the sensor to weight and the forty raises R-squared from 0.251 to 0.261 (p 0.053, Holm 0.16).

**Linemen use half or less of their Combine top speed in games** (Figure 3). Game p90 speed as a share of Combine peak speed: WR 0.79, TE 0.74, DB 0.71, DL 0.60, OL 0.49.

**Acceleration** shows the same pattern: DL 0.44 (0.25 to 0.64), mostly weight (0.19 with weight and position held); OL 0.08.

## 5. Discussion and game implications
For receivers, a faster tracked Combine sprint goes with a higher game top speed even among players of similar size and draft position. That supports using the sensor 40 as a check on whether a receiver's speed is real, though a stopwatch forty does nearly as well. For defensive linemen, the Combine sprint mostly reflects mass; a team that wants speed information beyond weight should look at edge players, where the link survives. For offensive linemen and defensive backs this sample finds no translation, so Combine top speed should not be read as game speed for them.

## 6. Limitations and future work
About 60 players per group, so true correlations up to about 0.35 cannot be excluded for OL and DB. Game top speed depends on route tree, scheme and opportunity; the tracked plays cover only the 2023 to 2025 Combine cohort who played, so survivors. The sensor and stopwatch are almost the same measure, which limits any claim about added value. The within-position range of WR and DB speed is narrow. Earlier work on a Combine-to-pressure link for OL and get-off time for DL is cited as context: it found no established link beyond body size and draft capital. Next steps: acceleration over a wider sample of play types, restricting to snaps where the player was rushing or running a vertical route, and a hierarchical model with a position-specific slope.

## 7. References and reproducibility
Competition data: NFL Big Data Bowl 2027 (Kaggle). Code: `idea2/leads/` in the repository; run order in `docs/phase3-leads-README.md`. Pre-specification: `docs/phase3-leads-prespec.md`. Full log, including every exploratory look: `docs/phase3-leads-log.md`.

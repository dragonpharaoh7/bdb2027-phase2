# What the wave drill tells us, and what it does not

Companion to the paper (Figure 5). Eleven drill components against ten in-game aspects. Everything is position-centered and then centered within Combine class, so each cell compares linemen of the same position and class. Cells are Pearson r with a Fisher 95% interval, bold if the interval excludes zero. About 50 linemen have wave scores, 33 have a gap-control score. Script: `idea2/story/story_dissect.py`; numbers: `docs/story_numbers7.json`.

## Components (all oriented so higher means more of the named quality)
- Push: peak acceleration in the 0.6 s after each reversal. Brake: hardest deceleration in the 0.6 s before it (sign flipped). Quick peak: time from the reversal to the push peak (flipped, shorter is higher).
- Entry and exit speed: peak speed in the 0.8 s before and after the reversal.
- Shuffle peak speed and width (largest extent of the track) over the shuffle phase; tempo is reversals per second of shuffle.
- Hold-up: later reversals minus earlier ones in push. Symmetry: minus the absolute push difference between the two directions. Abruptness: mean absolute jerk through the shuffle.

## In-game aspects
Pressure over expected, raw pressure rate and peak pressure probability over expected (all flipped so higher is less pressure), sack rate (flipped); retreat depth, first-step acceleration, peak speed and peak braking in the first 1.5 s of the set, time to first movement (speed over 1 yd/s, flipped), gap held to the neighboring lineman from snap to 1.0 s (flipped). Set aspects use linemen with 100+ pass sets.

## Table
| Component | Less pressure over expected | Lower raw pressure rate | Lower peak pressure probability | Fewer sacks | Deeper retreat in the set | First-step acceleration in the set | Peak speed in the set | Hard braking in the set | Quicker first movement | Gap held to neighbor |
|---|---|---|---|---|---|---|---|---|---|---|
| Push: acceleration out of each turn | **+0.42** | **+0.45** | **+0.39** | +0.11 | +0.02 | +0.18 | +0.14 | +0.11 | -0.00 | +0.06 |
| Brake: deceleration into each turn | **+0.33** | **+0.30** | **+0.33** | -0.04 | -0.07 | +0.15 | +0.10 | +0.13 | -0.05 | -0.00 |
| Quick peak: time to reach the push | +0.22 | +0.25 | +0.17 | +0.13 | -0.17 | +0.04 | -0.00 | +0.17 | -0.15 | +0.01 |
| Entry speed into the turn | +0.25 | +0.19 | +0.23 | -0.09 | +0.04 | +0.10 | +0.14 | -0.03 | -0.08 | +0.01 |
| Exit speed out of the turn | **+0.32** | **+0.36** | +0.28 | +0.05 | +0.10 | +0.15 | +0.17 | +0.01 | +0.00 | +0.06 |
| Shuffle peak speed | **+0.35** | +0.16 | **+0.30** | -0.07 | +0.11 | +0.07 | +0.11 | -0.04 | +0.07 | +0.13 |
| Shuffle width (distance covered) | +0.08 | +0.02 | +0.11 | -0.07 | -0.08 | -0.15 | -0.11 | -0.19 | -0.09 | +0.11 |
| Tempo: turns per second | **-0.38** | -0.16 | **-0.32** | -0.25 | +0.18 | **+0.30** | **+0.37** | -0.05 | +0.19 | -0.10 |
| Hold-up: later turns vs earlier | -0.03 | -0.10 | -0.03 | -0.07 | +0.11 | +0.04 | +0.00 | +0.05 | +0.05 | -0.02 |
| Symmetry: push left vs right | +0.10 | +0.02 | -0.02 | +0.02 | +0.10 | +0.22 | +0.38 | +0.11 | +0.10 | -0.02 |
| Abruptness (jerk through the shuffle) | **+0.31** | +0.23 | **+0.29** | +0.10 | -0.03 | +0.09 | +0.12 | +0.01 | +0.02 | +0.04 |

## What it says
- Pressure outcomes line up with the drill. Push (+0.42 with pressure over expected, +0.45 with raw rate), brake (+0.33, +0.30), exit speed (+0.32, +0.36), shuffle peak speed (+0.35 on POE) and abruptness (+0.31) all point the same way. They overlap: push and exit speed correlate at 0.95, push and brake at 0.74, brake and entry speed at 0.94.
- The effect is a hard push and a hard stop, not a wide shuffle, a long hold-up or left-right balance.

## What it does not say
- Little about how the set looks. Retreat depth, braking in the set, first movement, gap held and sacks show nothing with any part of the drill.
- Turns per second goes with more pressure (-0.38) and a faster first step and peak speed in the set (+0.30, +0.37). No explanation yet.
- Symmetry +0.38 with set peak speed is one cell of 110.

## Caveats
- 16 of 110 cells clear zero; about 5 are expected by chance. Fourteen are in the three pressure columns, which are correlated, so they are not independent confirmations.
- About 50 linemen, reliability about 0.5. Within-class centering was chosen after the class shift in the wave drill was seen. Components share a lot of signal; read the map as one idea seen in several ways.
- Correlations, not causes. The mean-by-class numbers in the paper show the drill reads lower in each later Combine class, cause undocumented.
- Not in the map because the data do not support it here: reaction to rushers (rusher tracking absent from these files) and left-right lateral movement in the set (orientation not available in the cleaned window).

## Following the threads (idea2/story/story_threads.py, docs/story_numbers8.json)
Ranked findings, all within position and Combine class:
- Lead: Push vs pressure avoided over expected, r +0.42 (Fisher 0.16 to 0.62, bootstrap 0.21 to 0.61, n 50). By class +0.45, +0.53, +0.35 (n 13, 19, 18). Class-centered Push within team +0.26 (n 35, 14 teams).
- 1. Stop and go are one signal: Brake +0.33; after removing Push +0.03. Exit speed after Push -0.28 (exit speed is nearly Push). Leave-one-class-out R2 for POE: Push 0.13, Brake 0.05, exit 0.10, peak speed 0.08, abruptness 0.06.
- Drill-design caution (not a lineman finding; demoted 2026-12-09): Tempo (reversals per second): vs POE -0.38 (bootstrap -0.57 to -0.16); by class -0.46, -0.32, -0.41; after Push -0.37; vs set peak speed +0.37 (+0.31, +0.43, +0.36 by class), set first-step acceleration +0.30. Tempo correlates -0.37 with shuffle duration, -0.30 with width, -0.21 with shuffle peak speed (n 99): more turns per second means shorter, narrower shuffles. Push + Tempo LOCO R2 0.19 vs Push 0.13; Tempo shifts by class too, less than Push: class means -0.39, -0.21, +0.48 SD against Push +0.91, +0.10, -0.71 SD (an earlier version of this note said Tempo was flat; it is not). Lateral-speed check (idea2/story/story_tempo_check.py, docs/story_numbers9.json, n 99 linemen with 2+ turns): Tempo vs lateral speed -0.35, vs distance covered -0.47, vs distance per turn -0.75; number of turns vs lateral speed -0.05; turn spacing varies widely between players (1.3 to 5.7 s), so no fixed cadence; the 2025 drill was shorter (8.7 s vs 11.6 and 12.5) and covered less ground (4.0 vs 6.3 yards, lateral speed 1.0 vs 1.6 yd/s). Reading: not lateral speed; Tempo tracks shorter legs and may reflect how the drill is run as much as the player. Still unexplained: more pressure but a faster set.
- 2. Position: Push vs POE tackles +0.57 (0.20 to 0.79, n 23), guards +0.17 (-0.27 to 0.55, n 22), centers n 5 (too few).
- 3. The drill does not describe the set: no clear link from Push or Brake to retreat depth, in-set braking, first movement, gap held or sacks.
- Left out: symmetry vs set peak speed (+0.38 in the map) rests on 24 linemen with both turn directions (5, 8, 11 by class); treat all symmetry cells as thin.

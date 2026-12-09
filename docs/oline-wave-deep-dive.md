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

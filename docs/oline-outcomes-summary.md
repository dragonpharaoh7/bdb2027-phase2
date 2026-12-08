# OL outcomes, units and Combine framings: one-page summary (2026-12-08)

**Question.** Does a better outcome definition, a better sample use (all 89 linemen, hierarchical models) or a wider set of Combine measures reveal a link between Combine data and OL pass-blocking that the Phase 3 wave-drill test missed?

**Answer.** No. Across 13 Combine measures, 2 composites and 6 outcome definitions, nothing separates from chance, and a Combine-informed prior does not predict held-out snaps better than a flat one. Players do differ stably in pressure allowed, and draft capital explains part of that difference (post hoc); the Combine does not.

| Item | Result |
|---|---|
| Sample | 46,364 snaps, 89 linemen, 79 team-seasons; model with player, offense team-season and defense team-season effects |
| Primary (pre-specified): NGS athleticism vs pressure | -0.030 log-odds per SD, 95% interval -0.098 to +0.039 (full Bayes -0.031, -0.107 to +0.042) |
| 78 feature x outcome tests | 2 with p < 0.05 (sacks, opposite signs); best BH q 0.998 |
| Player variance (SD, log-odds) | pressure 0.20, fast pressure 0.26, hurry-only 0.20, peak probability 0.10, sack about 0 |
| Reliability by outcome (split-half by game) | peak probability 0.67 (only one over 0.60), pressure 0.58, hurry 0.54, fast 0.49, late 0.44, sack -0.10 |
| Detectable effect (80% power) | about 0.11 log-odds per SD, a latent correlation of about 0.47 |
| Combine-informed prior vs flat | no gain (wins 47.5% and 20.5% of 200 splits) |
| Position (a priori features) | tackle 40-yd time +0.107 (p 0.032) is the one in the expected direction; centers (n 10 to 11) go the wrong way |
| Draft capital (post hoc) | +0.124 log-odds per SD of log pick (p 0.0003); NGS stays null with it in the model |

**What is not possible with these files.** A five-man unit (only about 1.3 linked linemen per play), play-action splits, double teams and rusher identities.

**How to use it.** The honest framing for the Kaggle writeup is an outcome-and-reliability study with a power statement and a null Combine bridge, not a discovery. The continuous peak-pressure outcome is the most reliable. Draft capital is the only lead and is not a Combine variable.

Full record: `docs/oline-outcomes-log.md`. Plan: `docs/oline-outcomes-prespec.md`. Code: `idea2/outcomes/`.

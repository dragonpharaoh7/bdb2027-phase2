# OL outcomes, units and Combine framings: work log

Autonomous session, 2026-12-08 (started about 18:37 UTC, Sonnet 5.5). Branch `oline-outcomes-units`, off `oline-phase3`. Companion to `docs/oline-work-log.md` (the POE/wave thread). This thread rethinks the outcome and the sample; it does not build new tracking-derived behavior features. Frozen plan: `docs/oline-outcomes-prespec.md` (two dated amendments). Code: `idea2/outcomes/`. Tables: `docs/outcomes_tables/`. Figures: `figures/outcomes/`.

## Bottom line
1. **No Combine measure shows a reliable link to pressure under any outcome definition I tried.** Primary (pre-specified): NGS athleticism score vs pressure, hierarchical logit, -0.030 log-odds per SD, 95% interval -0.098 to +0.039 (full Bayes: -0.031, -0.107 to +0.042, P(<0) = 0.80). All 78 feature-by-outcome tests: 2 below p = 0.05 (both for sacks, opposite signs), best BH q = 0.998.
2. **The design could only have detected a large effect.** Minimum detectable effect (80% power) is about 0.106 log-odds per SD for pressure, which corresponds to a correlation of roughly 0.47 between a Combine measure and the true player effect. The primary's implied latent correlation is -0.14 (95% interval -0.43 to +0.19). A weak real relationship (0.1 to 0.3) is neither confirmed nor excluded.
3. **Players do carry stable pressure variance, and it is not explained by the Combine.** Player SD 0.20 log-odds (pressure), 0.26 (fast pressure), 0.10 (continuous peak probability), about 0 for sacks. For pressure the player effect persists across seasons (player-season SD 0.02). Player effects predict held-out snaps (all 200 splits), but Combine-informed shrinkage does not improve on flat shrinkage.
4. **Draft capital does explain player effects where Combine does not (post hoc, labeled).** Log draft pick, +0.124 log-odds of pressure per SD (SE 0.034, 83 players), same sign for Y2, Y3, Y6, in all three positions and mostly across seasons, and the NGS score coefficient stays null with it in the model. Found after about 120 Combine tests, so treat as the one lead from this thread, not a result. It is not a Combine variable, so it does not by itself satisfy the competition's Combine bridge.
5. **Unit-level analysis is not feasible with these files** (about 1.3 linked linemen on the field per play), play-action and double teams are not in the data, and the position results are noise-sized except possibly tackle speed.

## Setup
- Read prespec, Phase 3 log and files from the project folder. Data staged from Logan's local `data/processed` (clean/ol_passset_features, clean/player_play, parquet/{combine_results, players, games}, idea2/poe_*). Game tracking not needed.
- Sample: `load_snaps()` from Phase 3 (46,364 snaps, 89 OL, 79 team-seasons; 8.7% pressure). Expanded with context from `player_play` (down, yards to go, formation, man/zone), `games` (opponent), `players` (draft year and pick), `combine_results`.
- Environment: pip installed statsmodels, scikit-learn, patsy, pymc 6.4. Parallelism limited to 4 cores.

## Structure facts checked before writing the prespec (marginals only)
- Linked OL per play: 1 on 74% of plays, 2 on 21%, 3 on 4%, 4 on 1% (mean 1.32). The linked set is the 2023 to 2025 cohort only, so a five-man unit cannot be built. 36 of 79 team-seasons have a single linked lineman; median 2.
- `quick_pressure`, `unblocked_pressure`, `time_to_pressure`, `time_to_qb_hurry`, `blitzing` are empty or constant in this extract. No plays table, no play-action flag (0 of 114,899 descriptions mention it), no rusher identity in the staged files.
- Combine coverage among the 89: size 100%, 40/10-yd/vertical about 82%, broad 83%, 3-cone 48%, shuttle 53%, bench 43%, NGS athleticism 100%. NGS athleticism correlates -0.81 with the 40 and 0.47 to 0.51 with vertical/broad, so it is mostly a speed-and-power composite.

## A. Context model and variance components (a_context.py)
- Richer context (spline of dropback time, rushers, position, shotgun, down, log yards to go, man/zone, season, years since draft) beats the Phase 3 expected model on grouped-CV log loss: 0.2532 vs 0.2570 (null 0.2961), AUC 0.779 vs 0.767. Small gain, real.
- Variance components (SD on the model scale; player / offense team-season / defense team-season): pressure 0.202 / 0.131 / 0.156; peak probability (logit) 0.102 / 0.103 / 0.103; fast pressure 0.256 / 0.205 / 0.236; late 0.145 / 0.123 / 0.121; sack 0.001 / 0.228 / 0.141; hurry only 0.196 / 0.103 / 0.143.
- Adding the team-season effects moves the player SD for pressure only from 0.218 to 0.202. The earlier worry that team context swallows the player signal is smaller here than the Phase 3 team clustering figure suggested (that figure was on POE across 65 players, a different quantity). Defense-season variation is as large as the player variation: rusher quality and scheme matter and are now in the model.
- Figure: `fig_o2_variance_components.png`.

## B. Primary test (b_primary.py)
z(NGS athleticism), pressure, `(1|player)+(1|offense team-season)+(1|defense team-season)`.
- Fast Laplace (penalized IRLS, variance by marginal likelihood): beta -0.0297, SE 0.0350, 95% -0.098 to +0.039, p 0.40.
- Full Bayes (PyMC NUTS, 4 chains x 1000, 20 min): -0.0310, SD 0.0375, 95% -0.107 to +0.042, P(beta < 0) 0.80, R-hat 1.003. Agrees with the fast fit, so the fast fit is used for the family. Player SD posterior mean 0.223.
- Plain logit with the same context and player-clustered SEs: -0.016 (SE 0.032).
- Priors: beta N(0, 2) (N(0, 1.5) for the Combine slope), SDs half-normal(0.5).
- Verdict by the prespec rule (interval excludes 0 and sign negative): **not supported.** Sign is as expected, size is about a tenth of the player SD.

## C. Feature x outcome family (c_family.py): 78 tests, plus 4 composite tests
- 13 Combine features x 6 outcomes. p < 0.05: 2 of 78, both sack outcome (height -0.138, p 0.030; arm length +0.136, p 0.032, which move in opposite directions although height and arm length correlate). Expected by chance at 5%: 3.9. Smallest BH q 0.998. Largest standardized effects are still inside |0.14|.
- Composites (PC1 of size, 58% of variance; PC1 of 40/10-yd/vertical/broad, 66%, 64 players): pressure -0.014 (SE 0.044) and +0.007 (SE 0.035); peak probability -0.006 and -0.002.
- Deviation from the prespec: the player-label permutation max-|t| check was not run (BH q of about 1 made it moot).
- Sack (Y5) result is not informative: player variance is about 0, and there are only 560 sack events.
- Figure: `fig_o1_family_forest.png`.

## D. Position (d_position.py): a priori features, written before the run
- Tackles (29 to 35 players), pressure: arm -0.020, 10-yd +0.050, 40 +0.107 (SE 0.050, p 0.032), wingspan +0.003. Fast pressure: 40 +0.210 (SE 0.085, p 0.014). The 40 sign is the football-expected one (slower tackle, more pressure) and it is the only position result that is both a priori and in the expected direction.
- Guards (36 to 39; bench 15): weight -0.019, bench +0.027, nulls.
- Centers (10 to 11 players): 3-cone and shuttle slopes are negative (-0.20, -0.23 for pressure, p 0.066 and 0.010), the wrong direction (slower center, less pressure). n = 10 to 11. Not interpretable.
- 16 a priori tests, 4 with p < 0.05, 2 of those in the unexpected direction; smallest BH q across the 16 is 0.16.
- Interaction tests (feature x position, 26): 9 with p < 0.05, 7 with BH q < 0.05 (3-cone, hand size, shuttle, 40, NGS). The slopes for tackles are positive for the time measures and the guard/center differences are negative; with 10 to 15 centers those interactions are leverage-driven. Hand size also interacts (q 0.006 and 0.012): no football reason chosen beforehand, treat as noise until replicated. Exploratory.
- Figure: `fig_o4_position.png`.

## E. Reliability, stability
- Reliability (E4; split-half by game, 200 splits, Spearman-Brown, 100+ snaps, nearly unshrunk player effects given team effects): pressure 0.58 (95% range 0.41 to 0.72), continuous peak probability **0.67 (0.50 to 0.81, the only one over the 0.60 bar)**, fast pressure 0.49, late 0.44, hurry-only 0.54, sack -0.10 (no stable player signal). Not directly comparable to the Phase 3 POE figure (0.51), because team effects are modeled here, but the continuous outcome is the most stable one, consistent with Phase 3.
- Stability across seasons (E5): for pressure the player SD is 0.20 and the player-season SD is 0.02, so the player effect persists across seasons. For fast pressure the player-season SD (0.23) is as large as the persistent player SD (0.22), so fast pressure is more season-specific.
- Combine coefficient by season and years in the league (`fig_o3_stability.png`, `E_stability.csv`): the NGS coefficient on pressure is +0.154 in 2023 (p 0.006, 24 players, wrong direction), -0.018 in 2024, -0.074 in 2025; the speed composite is +0.206 in 2023 (p < 0.001) and +0.046 / -0.053 later. By years since draft: -0.042 (rookie), -0.005, +0.003. Dropping each player's first season: NGS +0.008 (n 54). Signs do not hold across seasons. The 2023 season is all rookies of one draft class, so season and class are tangled. This fits the Phase 3 finding that the 2023 Combine class looks different (drill protocol), but I did not check that here.

## F. Combine-informed prior and prediction (f_prior.py)
- Held-out snaps, 200 game splits: shrinking player effects toward a Combine-predicted mean (ridge on size, NGS score, position, leave-one-player-out) does **not** beat shrinking toward zero: pressure -0.00001 log loss, wins 47.5% of splits; fast pressure -0.00001, wins 20.5%. The player effect itself is predictive (flat vs no player: +0.00046, 100% of splits; fast pressure +0.00025, 96.5%).
- Leave-one-player-out R2 of Combine-only prediction of the player effect against the position mean: -0.02 (pressure), +0.03 (fast pressure), for any of the three feature sets tried (all about 0).
- Same R2 with log draft pick (benchmark): **+0.22 (pressure), +0.12 (fast pressure)**.

## G. Team-season ecological check (g_team.py), unit proxy
Offense team-season effect from a model without player effects vs snap-weighted athleticism of the linked linemen on the field, 64 team-seasons with 200+ snaps. NGS r -0.05 (perm p 0.73); size composite -0.23 (p 0.069); weight -0.23 (p 0.066); fast pressure r -0.11 to -0.16 (p 0.22 to 0.41). Same direction (heavier line, less pressure) but not distinguishable from zero; ecological, so not a player-level claim.

## H. Power (h_power.py)
Median SE for a full-coverage feature (n 89): pressure 0.038, fast 0.054, late 0.036, hurry 0.037, peak prob 0.018, sack 0.059. Minimum detectable effect at 80% power is 2.8 SE, which maps to a latent correlation of 0.45 to 0.57 with the player effect. The sample cannot see a weak but real Combine relationship.

## J. Post hoc: draft capital (j_draft.py). Not in the prespec family
Reason: E6's benchmark. One transform fixed before running (z of log overall pick; 83 players, 6 undrafted dropped; position FE).
- Per SD of log pick (later pick): pressure +0.124 (SE 0.034, p 0.0003), peak probability +0.058 (0.018), fast pressure +0.177 (0.047), late +0.059 (0.035), hurry +0.124 (0.034). With NGS athleticism in the model: +0.123 and NGS -0.005. The outcomes are not independent.
- By position (pressure): T +0.122 (p 0.003), G +0.096 (p 0.12), C +0.204 (p 0.22; 15 players); by season: 2023 -0.044 (22 players), 2024 +0.108, 2025 +0.162. Fast pressure is positive in all six subsets.
- Counting everything I touched with a Combine feature or draft pick (about 210 estimates, many dependent), p = 0.0003 survives a Bonferroni correction over the 83 tests of E1 plus J (about 0.02). It is still post hoc and a single sample.
- Caveats: draft capital bundles college tape, medicals and scouts' read of the Combine; late-round linemen who reach 100+ snaps are survivors; I cannot separate "better player" from "players the league trusts are put in easier situations" beyond the team and defense effects in the model. Not a Combine bridge.

## Variant count
About 210 model fits or estimates touch a Combine measure or draft pick: primary 1 (3 fits of the same model), E1 78 + 4 composites, E3 16 + 26, E5 48 (2 outcomes x 8 subsets x 3 features), E6 4 R2 sets x 2 plus the prior comparison, E7 8, J 10 + 12. None of the secondary numbers should be read as a finding except as stated.

## Dead ends and corrections (in order)
1. First variance optimizer (Nelder-Mead) stalled at the boundary for the continuous outcome: reported player SD 4e-9, true optimum about 0.10 (log marginal likelihood -36,581 vs -36,463). Found because reliability for that outcome (0.63) contradicted a zero player variance. The binary outcomes were not affected (pressure SD 0.2012 vs 0.2018). Replaced with multi-start L-BFGS-B, then with warm starts from the null SDs (the multi-start version took more than 30 minutes for the family). Amendment 2 in the prespec. Everything in this log is from the corrected run. Numbers from the first run that I had seen (family, position, stability) were all essentially unchanged on rerun for the binary outcomes; the peak-probability SEs grew (0.010 to 0.017 for weight).
2. Full Bayes for every family member was not tried (20 minutes for one model); the fast fit was validated once on the primary and reused. Its SEs are conditional on the estimated variance components, so they are slightly optimistic.
3. The prespec's player-label permutation max-|t| check was skipped (see C).

## Not done
- Play-action vs dropback, double teams and individual rusher quality (data not in the staged files); a five-man unit model (1.3 linked linemen per play); matching blockers to rushers (needs game tracking and the DL cohort).
- Combine tracking-derived features (the other thread covers them).
- Draft capital as outcome of the Combine (how much the Combine contributes to the pick) and its link to snaps played.

## Open items for Logan
- Whether draft capital belongs in the paper as a benchmark (it is the only variable that explains the player effect), given it is not a Combine bridge.
- Whether to report the continuous peak-pressure outcome (the only one over the 0.60 reliability bar) as the main outcome in the Kaggle writeup.

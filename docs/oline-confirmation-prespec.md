# Pre-specification: confirmation of the OL leads (written and committed 2026-12-08, before any confirmation test was run)

Purpose: test whether the exploratory OL leads survive a procedure that does not reuse the data that produced them. Nothing below was run before this file was committed. The commit hash of this file is the freeze point; later changes go in dated amendments at the bottom, with the reason, before the affected test runs.

## 0. What "held-out" can and cannot mean here (read first)
- The Combine-linked OL sample is closed: 89 OL in the cohort, 65 with 100+ pass-block snaps, three draft/Combine classes (2023, 2024, 2025), game seasons 2023 to 2025. No later season and no outside players exist in the competition files.
- Every lead below was found while looking at all of those players. So no split of these data is virgin. A split does not remove selection, because the sign and form of each lead were chosen after seeing the full sample. What a split does give: (a) an out-of-sample prediction test with no refitting on the test players, (b) a check that the effect is not carried by one class, one season or a few players, (c) with the permutation procedures below, an honest family-wise answer to "how often does this search find something this strong in noise".
- Therefore **no result here is an independent replication, and the write-up will not call one that.** The strongest claim available is "the lead survives out-of-sample prediction and a family-wise permutation test" or "it does not".
- The only players not in the original two-stage primary sample are OL with 30 to 99 snaps. They were in the one-stage models (30+ snaps), so they are not clean either. They are used as a secondary player-disjoint check for L1 (section 5) with that caveat.

## 1. Leads frozen (exact specifications)
Common: sample from `load_snaps()` (regular-season OL pass-block snaps, nullified plays dropped, pressure within 1.5 s dropped, 0-rusher snaps dropped), expected-pressure model `EXP_FORM` from `idea2/phase3/common.py`, POE = mean(y minus expected) per player, shrunk by the empirical-Bayes rule in `a_validate_poe.py` (function `eb`). Wave scores from `b_wave_subreps.py` as run of record (Amendments 1 and 2 of `oline-prespec.md`): `push` is the mean subrep push-off, `push_c` is `push` minus its position mean, `n_sub` is the subrep count. Class is the draft/Combine year.

| Lead | Statement | Sample | Expected sign |
|---|---|---|---|
| L1 | Position-centered wave push-off vs shrunk POE, Pearson r (primary Phase 3 test, r -0.27, perm p 0.055) | 100+ snaps and `n_sub` >= 2 (n 50) | negative |
| L2 | Class-adjusted wave lead: slope of shrunk POE on `push`, controlling position, class and weight (full sample slope -0.82 pp per yd/s^2, p 0.004) | same as L1 | negative |
| L3 | One-stage snap-level logistic: pressure ~ spline(dropback) + rush + position + weight + class-centered z of wave push-off (full sample -0.176 log-odds per SD, perm p 0.0025) | 30+ snaps and `n_sub` >= 2 (58 players) | negative |
| L4 | Draft capital: z of log overall pick predicts pressure (full sample +0.124 log-odds per SD, post hoc), snap-level logistic with the same controls and position | all OL with a draft pick (83) | positive (later pick, more pressure) |

Not tested as leads: the spacing gap-opening vs POE link (+0.39, in-play, same snap window as the outcome, not a Combine measure), the tackle-only wave result (a post hoc subgroup of a lead that is itself not confirmed), POE reliability claims (already tested by splits in Phase 3). They are listed in the log as out of scope so nobody reads their absence as a pass.

## 2. Splits (fixed here, seed 20261208)
- **S-LOCO:** leave one class out (3 folds). For each fold the expected model is refit on training-class players only (all OL snaps of those players), held-out POE is computed with that model, and the EB prior (grand mean, between-player variance) is estimated on training players only. Wave and draft predictors use no outcomes, so they may be centered with all players.
- **S-ROLL:** rolling origin, two folds: train 2023, test 2024; train 2023 and 2024, test 2025.
- **S-RAND:** 500 random 50/50 player splits, stratified by class x position, same refit rules as S-LOCO. Predictor centering uses no outcomes.
- **S-SEASON:** train on POE from game seasons 2023 and 2024 only, test on POE from game season 2025 only, for players with 50+ snaps in each period (only classes 2023 and 2024 can qualify; n will be small and is reported as is). The wave score is a fixed trait, so this tests snap-level and season-level stability of the outcome, not a new Combine sample.

## 3. Held-out statistics (one primary per lead)
- L1, L2 (player-level): predictions for held-out players from the training-fold OLS. Held-out variables are class-demeaned then residualized on position dummies and weight within the held-out set (for L1: position-centered only, no class term, since L1 is the unadjusted lead). **Primary statistic: pooled held-out out-of-sample correlation between prediction and observed (Pearson), with direction fixed by the expected sign.** Also reported: out-of-sample R^2 against a zero (training-mean) predictor.
- L3, L4 (snap-level): the training fit gives the coefficient; on held-out players' snaps compute log loss with the predictor term and with it set to zero (model refit without the term on training players). **Primary statistic: mean held-out log-loss improvement per snap** (positive = predictor helps). For a held-out class one intercept shift per model is fit by maximum likelihood with all other coefficients fixed at training values (the class intercept is a nuisance parameter that cannot be learned from other classes).
- Inference for the primary statistic: **permutation null.** Permute the predictor across players within position x class strata (wave leads) or within position (draft lead), recompute the full held-out statistic, 5,000 permutations for L1, L2 and 1,000 for L3, L4 (cached fold fits make this cheap for the player-level leads; snap-level uses the cached training design). One-sided p in the pre-stated direction.

## 4. Decision rules, frozen
For each lead the **primary test is S-LOCO**. Holm correction at 0.05 across the four leads (family of four).
A lead is called:
- **Replicates (out-of-sample)** only if all of: (C1) S-LOCO primary statistic in the expected direction with Holm-adjusted one-sided permutation p < 0.05; (C2) the held-out statistic has the expected sign in at least 2 of the 3 held-out classes; (C3) S-RAND: mean held-out statistic in the expected direction and permutation p < 0.05 (permutation over the same 500 splits); (C4) family-wise: the lead's full-sample statistic exceeds the 95th percentile of the max-statistic permutation null for its family (section 6).
- **Partial** if C1 or C3 holds but not all four.
- **Does not replicate** otherwise. A clean null is an acceptable and reportable outcome.
S-ROLL and S-SEASON are reported as supporting, with no rule attached. No threshold changes after seeing results; any such change is a dated amendment with the reason.

## 5. Player-disjoint secondary check for L1
OL with 30 to 99 snaps and `n_sub` >= 2, wave and POE built the same way (shrunk with the same prior, so small-sample players are pulled hard to the mean). Report r, n and interval. One test, no rule attached. Expected to be underpowered (n probably under 15); if n < 10 it is only listed.

## 6. Family-wise permutation (selection replay), section C4
- Family F (everything that was effectively looked at against POE on the Combine side): the 47 features of the wide screen (`i_wide_screen.py`, position-centered), the wave and mirror subrep scores (`push_c`, `push_adj_c`, `brake_c`, mean `entry` position-centered) for both drills, the y-reversal push-off, the whole-shuffle peak acceleration, each in two versions (position-centered, and class- plus position-centered). Family G = F plus log overall pick and draft round (for L4).
- Statistic: max absolute Pearson r with shrunk POE over the family (n varies by feature, features with fewer than 25 players dropped as in the screen).
- Null: permute shrunk POE across players within position x class strata, recompute the full family, 5,000 permutations. Report the family-wise p of the lead's observed |r| (L1, L2 use r from the full sample; L3 is judged on the |r| of the same class-centered wave feature; L4 on log pick in family G) and the observed best |r| in the family.

## 7. Dependence on single players (reported for L1, L2, L3, L4; no pass/fail rule)
1. Leave-one-player-out estimates: range, and the number of removals that move the full-sample permutation or cluster p across 0.05.
2. Influence: Cook's distance and DFBETA for L1, L2, L4; for L3 the player-cluster jackknife. Names and snap counts of the five most influential players, with the sign of their influence.
3. Greedy removal: remove the most influential player repeatedly until the two-sided p exceeds 0.05 (or the sign flips); report k, capped at 10.
4. Leave-two-out for L1 and L2 (all pairs, about 1,200 fits): share of pairs with p < 0.05, range of the estimate.
5. Snap-threshold sweep for the player sample: 80, 100, 120, 150 snaps (L1, L2), to show how much the cutoff matters (one player crossed the 100-snap line in the Kaggle notebook and moved p from 0.055 to 0.031).
6. Contribution of single players to the S-LOCO and S-RAND statistics (leave-one-player-out of the held-out statistic).

## 8. Disclosures carried into the write-up
- The count of variants looked at before this file is about 210 estimates touching a Combine or draft variable (outcomes log) and about 100 in the Phase 3 log, many dependent. This file adds four leads, nothing else.
- POE reliability at 100+ snaps is about 0.5 and the wave push-off fails its 0.60 gate. A below-gate measure caps what a link can show.
- The wave measure shifts by class in a way that looks like a drill-protocol change (Phase 3 Block B). Class-adjusted leads (L2, L3) absorb the class mean, which also removes any real class difference in athleticism. Class and cohort are confounded in S-LOCO for the same reason, and the 2025 class carries most of the snaps.
- Seeds, code and outputs: `idea2/confirmation/`, tables in `docs/confirmation_tables/`, log in `docs/oline-confirmation-log.md`.

## Amendments

### Amendment 1 (2026-12-08 21:50 UTC, before any confirmation test was run; only the full-sample inputs were rebuilt, and L1 reproduced at r -0.271, n 50)
- **Primary statistic for L1 and L2 is pooled out-of-sample R^2**, not the Pearson correlation of the fitted prediction. Reason: a correlation between a training-fitted prediction and the outcome ignores whether the training slope had the pre-stated sign, so it cannot enforce the expected direction. R^2 against the training-mean (L1) or zero residualized (L2) predictor does (it is negative when the lead's fitted slope does not carry over). Held-out Pearson r, and the within-class mean r, are reported as secondary. R^2 is pooled as 1 minus summed squared error over summed squared deviation, across all held-out players of all folds. For S-RAND it is the mean of per-split R^2. Permutation null and one-sided p as written in section 3.
- **Compute only:** S-RAND for the snap-level leads (L3, L4) uses 300 permutations instead of 1,000 (500 splits kept). A fast numpy IRLS logistic replaces statsmodels GLM in the loops; it is checked against statsmodels on the full sample before use.
- C2 is evaluated on the held-out within-class Pearson r of predictor vs outcome (L1, L2) and on the held-out log-loss improvement (L3, L4) per class.


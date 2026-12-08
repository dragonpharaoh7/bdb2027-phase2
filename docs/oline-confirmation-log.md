# OL confirmation log (2026-12-08)

Question: do the exploratory OL leads survive a test that does not reuse the data that produced them? Prespec: `docs/oline-confirmation-prespec.md` (frozen in commit 627f383 before any confirmation test, one compute-only and statistic amendment in ee5f84c, also before any test). Code: `idea2/confirmation/`. Tables: `docs/confirmation_tables/`. Figures: `figures/confirmation/`. Sonnet 5.5.

## Bottom line
**Nothing replicates cleanly.** One lead partly holds up and is still not a finding.
- L1 (the pre-specified wave push-off vs POE r): does not replicate out of sample.
- L2 (class-adjusted wave slope) and L3 (snap-level wave model): beat chance on players held out by class and on random player splits, same sign in all three classes. They fail the family-wise test (p 0.13, the search that produced them finds this strength in noise about one time in eight) and they fail the early-seasons-to-2025 split. Verdict: partial.
- L4 (draft capital predicts pressure): does not replicate.
- No test here is an independent replication. All 89 OL were seen when the leads were found, and no later season or outside players exist in the files. A split can show stability and out-of-sample prediction; it cannot remove selection. The family-wise test is the one check that addresses selection directly.

## What was run (all as frozen)
Players: 89 OL in the cohort, 65 with 100+ snaps, 50 of them with 2+ wave subreps (L1, L2); 58 with 30+ snaps and 2+ subreps (L3); 83 with a draft pick (L4). L1 reproduced from scratch before anything else: r -0.271, n 50.
Splits: leave one class out (primary), rolling origin (2023 to 2024, 2023+2024 to 2025), game seasons 2023-24 to 2025 (same players), 500 random 50/50 player splits stratified by class x position. In every fold the expected-pressure model is refit on training players' snaps only and the empirical-Bayes prior comes from training players only, so no held-out outcome leaks into the held-out POE.
Statistics: pooled out-of-sample R^2 for L1, L2 (Amendment 1); log-loss improvement per held-out snap for L3, L4. Permutation nulls shuffle the predictor within class x position (draft lead: within position): 5,000 permutations for L1, L2 (all designs), 1,000 for L3, L4 (LOCO, rolling, season), 300 for L3, L4 on random splits (compute amendment). One-sided p in the pre-stated direction.

## Results by lead
| Lead | LOCO (primary) | Holm (4 leads) | Classes with expected sign | Random splits | Rolling | Early to 2025 | Family-wise p |
|---|---|---|---|---|---|---|---|
| L1 | R^2 -0.120, p 0.90 | 1.00 | within-class r -0.42, -0.55, -0.34 (3 of 3) | mean R^2 -0.014, p 0.096 | R^2 -0.51, p 0.73 | R^2 0.006, p 0.29 | 0.82 |
| L2 | R^2 +0.158, p 0.0064 | 0.026 | held-out r -0.42, -0.61, -0.34 (3 of 3) | mean R^2 +0.034, p 0.024 | R^2 +0.116, p 0.012 | R^2 -0.055, p 0.61 | 0.13 |
| L3 | +1.90e-4 log loss per snap, p 0.023 | 0.069 | gain in 3 of 3 (+1.2, +2.9, +1.0 e-4) | +3.6e-4, p 0.017 (80% of splits positive) | -4.1e-4, p 0.52 | -1.9e-4, p 0.65 | 0.13 |
| L4 | -2.5e-4, p 0.86 | 1.00 | gain in 2 of 3 (2023 class -8.3e-4) | -0.3e-4, p 0.12 | +2.5e-4, p 0.016 | -1.0e-4, p 0.75 | 0.18 |

Decision rule (frozen): replicates needs C1 (Holm-adjusted LOCO p < 0.05), C2 (expected sign in 2 of 3 classes), C3 (random-split permutation p < 0.05) and C4 (family-wise p < 0.05).
- L1: C2 only. **Does not replicate.** The sign is stable inside each class, but the unadjusted lead mixes in class offsets of both measures, and its predictions do worse than the training mean out of sample.
- L2: C1, C2, C3 hold, C4 fails. **Partial.**
- L3: C2, C3 hold, C1 fails after Holm (0.023 raw, 0.069 adjusted), C4 fails. **Partial.** The gain is tiny: 1.9e-4 log loss per snap on a baseline near 0.257, about 0.07%.
- L4: C2 only (and by a small margin, one class strongly negative). **Does not replicate.** It does well on one rolling origin (p 0.016) and nowhere else; the full-sample coefficient under the frozen spec is +0.082 per SD (the earlier +0.124 used a richer model), jackknife t 1.7.

## Why L2 and L3 are only partial
1. **Family-wise (selection replay).** Family: 47 Combine features plus the wave and mirror subrep scores, the y-reversal push-off and the whole-shuffle measure, each in a position-centered and a class-plus-position version (114 variants), tested against shrunk POE. The strongest variant is the class-adjusted wave push-off, |r| 0.413 (n 50). In 5,000 shuffles of POE within position x class the largest |r| over the same family has a median of 0.34 and a 95th percentile of 0.46, so observing 0.41 happens by chance with family-wise p 0.133. The unadjusted L1 value (|r| 0.29 by position-centering within this sample; -0.27 in the run of record) has p 0.82. Adding the draft variables, log pick has r +0.40 and family-wise p 0.18. The wave is the top of the family in both versions, which says it is the best of the candidates, not that it clears the search.
2. **Time split.** Fitting on POE from 2023-24 games and testing on 2025 games (22 players, classes 2023-24 only) gives R^2 -0.055 for L2 and no gain for L3. The held-out r there is -0.27 (right sign, too small to beat the null). With 22 players this has little power, so it does not refute either lead, but it gives no support.
3. **Few players matter.** See next section.
4. **The class adjustment itself.** L2 and L3 absorb the class-level mean of the wave measure, because the wave metrics shift by Combine class in a way that looks like a drill protocol change (Phase 3 Block B). The adjustment also removes any real class difference. The within-class association appears in all three classes (held-out r -0.42, -0.61, -0.34), and that consistency is the best thing in this log, but each class has only 13 to 19 players.

## Dependence on single players (L1 to L4)
- **L1:** no single removal changes the sign. r ranges -0.32 to -0.22 across 50 leave-one-out fits and p crosses 0.05 in both directions: 10 removals give p < 0.05 (removing Tyler Booker gives r -0.32, p 0.024) and 40 leave p >= 0.05. Leave-two-out (1,225 pairs): r -0.36 to -0.18, p < 0.05 in 27% of pairs. The full-sample p (0.057) is a coin flip on who is in the sample, which is the same fragility the Kaggle notebook showed with one lineman at the 100-snap line. Held-out R^2 stays negative whoever is dropped (-0.19 to -0.05).
- **L2:** no single removal brings the class-adjusted, team-clustered p above 0.05 (largest p 0.025; slope -1.10 to -0.70, full -0.82 pp per yd/s^2). All 1,225 leave-two-out fits keep a negative slope (-1.27 to -0.58) with p < 0.05. Greedy removal in order of influence: slope -0.70 (Trapilo), -0.58 (Alt), -0.51 (Richards), -0.43 (Mbow), -0.37 (Latham, p 0.048), then -0.31 with p 0.11 after the sixth removal (Nathan Thomas), and -0.10 by the ninth. **About six of 50 players (12%) carry the significance; nine carry the effect to roughly zero.** The influential players sit at the POE extremes (Alt and Trapilo among the lowest POE, Mbow and Latham among the highest, per the Phase 3 face-validity table); Anthony Belton is the one strong point against (dfbeta +1.07, Cook's D 0.22). The held-out R^2 stays positive whoever is dropped (0.06 to 0.24), lowest without Mbow (0.061) or Trapilo (0.063).
- **L3:** jackknife SE 0.052 on a full coefficient of -0.148 per SD (t -2.8); leave-one-out -0.18 to -0.13; greedy removal takes it to -0.074 after five players (Alt, Harrison, Trapilo, Latham, Conerly), i.e. half of it sits in five players.
- **L4:** jackknife t 1.7 (not significant on its own); leave-one-out +0.065 to +0.111; greedy removal reaches +0.017 after five players (Alt, Wright, Mbow, Richards, Freeland). Joe Alt, Ozzy Trapilo and Marcus Mbow recur across leads: they are the same few linemen at the extremes of POE.
- **Sample cutoff:** L1 r -0.285, -0.303, -0.271, -0.265, -0.265, -0.233 at 60, 80, 100, 120, 150, 200 snaps (p 0.038, 0.029, 0.057, 0.066, 0.066, 0.128); L2 slope -0.78 to -0.86 pp throughout, p 0.001 to 0.006. L2 does not depend on the cutoff, L1's p does.

## Player-disjoint check for L1 (section 5)
OL with 30 to 99 snaps and 2+ subreps: n 8 (median 53 snaps), r -0.43 with shrunk POE (-0.59 with raw POE), Fisher interval -0.87 to +0.40, p 0.29. Below the n 10 floor in the prespec, so listed only. Same sign, no evidence.

## What this does and does not say
- It does not show the wave push-off is a real athletic trait that reduces pressure. The measure fails its reliability gate (0.51), the drill shifts by class, team context is large in POE, and the lead was selected from many looks.
- It does say the within-class wave/POE association is not obviously a quirk of one class or a few snaps: it predicts held-out players in all three classes, survives random player splits and any single removal. The leftover doubt is selection (family-wise p 0.13), no time-split support, and about six influential players.
- The draft-capital lead and the unadjusted wave r should not be reported as supported.
- For the Kaggle write-up: describe the class-adjusted wave link as an exploratory lead that survives out-of-sample prediction but not a family-wise correction. Do not call it confirmed. A clean statement is available for the null parts: unadjusted link, draft capital, Combine screen, time split.

## Not done / limits
- No new data exist. Everything is a within-sample stability test.
- S-SEASON uses the same players in both periods, so it tests outcome stability, not generalization to new players, and has 22 to 44 players.
- L3, L4 random-split permutations used 300 draws (resolution 0.003). Permutation null for the snap-level leads shuffles the predictor across players, so it respects player clustering, but class-intercept shifts for a held-out class use the held-out outcomes as a nuisance parameter (symmetrically for both models).
- The in-play spacing link (+0.39), tackle-only subgroup and reliability claims were out of scope and are not confirmed or refuted here.
- The Combine-class protocol question (why the wave drill differs by class) is still open and bears on every class-adjusted result.

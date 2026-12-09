# Phase II to Phase III: what changed and what is still open

Sources: `knowledge/claude/bdb2027-phase3-plan.md` (Logan's plan, with Phase II grader feedback and the 11/8 notes), `idea2/decisions.md` (Phase II record), `docs/oline-work-log.md` (Phase III record). Other-branch results (PRs 3 to 6) come from their logs and are not in this branch.

## 1. What the plan asked for
Grader feedback on Phase II: accessible code, and further validation of the constructed metrics. Logan's 11/8 notes: refine POE, split the wave drill at its splits, do not take drill data at face value, decide finding versus insight. The plan's blocks:
- A: validate POE. Calibration plot, shrinkage, reliability (halves and seasons), better than the raw rate, convergent check, face validity. Keep going only if reliability is 0.60 or higher and POE beats raw rate in most splits.
- B: cut the wave drill at each reversal, label subreps by type, score push-off 0.2 to 0.5 s after each reversal, adjust for entry speed, gate at 0.60.
- C: one pre-specified link, shrunk POE against wave push-off, with forking-path honesty, a permutation test and a by-class view.
- D: public Kaggle notebook with the rubric sections, run end to end on Kaggle, seeds fixed, decisions logged, repo linked.
- E: executive summary, contribution narrative if a group, repo cleanup with a README run order.

## 2. Side by side
| Item | Phase II (submitted 11/8) | Phase III now | Plan status |
|---|---|---|---|
| Pressure model | Linear in dropback time, AUC about 0.77, worst decile off by 4.4 points | 4-df spline, AUC 0.767 on held-out players, worst decile off by 1.0 point, calibration figure | Done (A1) |
| Player score | Raw mean of observed minus expected | Shrunk toward the group mean (empirical Bayes; matches a mixed model at r 0.995) | Done (A2) |
| Reliability of the score | Pressure rate only, 0.66 | POE 0.51 by game halves (0.39 and 0.30 across seasons), raw rate 0.66, continuous outcome 0.66 | Done, below the 0.60 gate (A3) |
| Better than the raw number | Not tested | Shrunk POE beats raw rate on held-out snaps in 97.5% of 200 splits, by 0.0004 log loss. Real but tiny. | Done (A4) |
| Convergent and face checks | None | POE against continuous-outcome POE r 0.90. Top and bottom 10 listed with snap counts. | Done (A5, A6) |
| Team context | Noted | Teams explain 61% of POE variance against 45% by chance (p 0.035) | Added |
| Combine measure | Whole-drill peak acceleration, one value per player | Push-off after each reversal, scored per subrep, reliability 0.51 (0.57 for the old whole-drill value) | Done, below the gate (B) |
| Drill checks | Mirror passed the gate at 0.59 | Wave shifts by Combine class with equal 40 speed (push-off 4.3, 3.5, 2.8). Reliability falls to 0.20 once the class offset is removed. Mirror reliability 0.70, no link. | Added, beyond the plan |
| Link test | 1 of 11 tests, r -0.35, n 66, 89% intervals | 1 planned test, r -0.27 (95% -0.51 to -0.02), n 50, permutation p 0.055, same sign in all three classes | Done (C) |
| Size of the headline number | r -0.35 | r -0.27 | Smaller. The gain is in validation, not in a larger result. |
| Combine side | Wave peak among 11 drill features, plus a wide screen | Named set: size (weight, height, arm, composite), 40 sensor speed and acceleration, mirror and wave push-off. Size, 40 and mirror show no link to POE; wave link is not a size effect. | Added (Logan's follow-up) |
| Draft route | None | Draft leans on weight (+0.21) and 40 speed (+0.26), not wave push-off (+0.09); earlier picks allow less pressure (+0.36). Partial chain. | Added (Logan's follow-up) |
| Wave against other metrics | POE only | Raw pressure rate -0.33, set peak speed +0.29, mirror +0.25, nothing with size, 40 speed or draft slot | Added (Logan's follow-up) |
| In-game measure | Set features (retreat, lateral shift, anchor), null | Gap control: reliability 0.87, r +0.40 with POE. Demoted to the log and next steps. | Log only |
| Held-out stability | None | Class-adjusted lead beats chance leave-one-class-out and on 500 random splits, but not a family-wise correction. Nothing replicates cleanly (PR 6). | Added |
| Outcomes and context | Pressure only | Six outcomes with player, offense and defense effects (PR 3, null). Matched snap pairs and survival models (PR 4, null). 40-yard test-retest 0.92 and no drill-to-set-movement link (PR 5). Draft capital explains player differences, post hoc. DL get-off context (PR 4). | Added |
| Code | Notebooks | Scripts in run order (`docs/phase3_README.md`), pre-specification with dated amendments, work log, self-contained Kaggle notebook | Mostly done |
| Kaggle notebook | Not applicable | Built and run locally from raw CSVs, 0 errors | Gap (D): not run on Kaggle, not Public, prose is placeholder |
| Executive summary | Not applicable | `docs/oline-exec-summary.md` | Done (E) |
| Contribution narrative | Not applicable | Depends on individual versus group | Open (E) |
| Repo cleanup | Not applicable | README now points to the Phase III run order. Old notebooks left for Logan's call. | Partly done (E) |

## 3. Honest read
Phase III is a better-validated version of the same idea. The metric is calibrated, shrunk and tested against the raw rate. The wave measure is scored per reversal. The link is one planned test with a permutation check and a by-class view. The class shift is a new finding that changes how every wave number should be read.

It does not produce a stronger result. The link is smaller than in Phase II, both measures are below the 0.60 reliability gate, and the class-adjusted view that looks best was chosen after seeing the data.

## 4. Gaps against the plan
1. Kaggle notebook (now includes a Brake cell, untested): run once top to bottom on Kaggle, set Public, replace placeholder prose. Needs Logan's account and voice. The story figures and thirds view are not in the notebook yet.
2. Contribution narrative: needs the individual or group call.
3. Run-out versus shuffle split of the link (a plan secondary) is not reported separately in the story. The earlier log has the shuffle-only version.
4. Class shift cause: needs the NFL or Kaggle drill documentation.
5. Old notebooks and scripts left in the repo for Logan's decision.

Closed here: the Phase II to Phase III table in the paper and deck, the README run order including the story figures.

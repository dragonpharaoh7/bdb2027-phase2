# OL story log (2026-12-08)

Branch `oline-story`, off `oline-phase3`. Goal from Logan: drop the multiplicity machinery, keep the OL study, tell one simple story, report links at face value with plain limitations and next steps.

## 1. Check of the existing OL plan (docs `phase3-plan`, idea 2 decisions and rework plan)
The core design is sound. Two simple measures, a situation-adjusted pressure outcome, and one Combine link written down before it was run. Real flaws:
1. The 0.60 reliability gate was treated as pass or fail for reporting the link. For foundational work, reliability should be a stated caveat (it attenuates r), not a stop sign. Both measures sit at 0.51.
2. The wave measure was picked from 11 Phase II tests with no replication sample. One sentence of disclosure is enough.
3. The wave drill reads lower in each later Combine class with equal 40 speed. The plan predates this. Comparing within class is the natural fix but was chosen after seeing the data, so it is labeled a lead.
4. Sample is 50 to 65 linemen. Class-level intervals are wide.
5. The rusher is not tracked, and teams explain more POE variance than chance. Stated, not fixable here.
6. Draft position is not controlled in the story link (the earlier outcomes thread found it predicts pressure).
7. The Phase III point split (notebook 60 of 75, exec summary 5, narrative 10) is unverified. Kaggle word and figure caps (2,000 words, under 10 figures or tables) are verified from the saved rules page.

Could not read the three original chats (97a948b9, ea739e3a, 30c9efdd) in full. Only the tail of the first came back, so the plan review rests on the project files.

## 2. Past winners
Web search was thin. Verified from the NFL Football Operations page: the 2024 winner was "Uncovering Missed Tackle Opportunities", with finalists including "Momentum-based fractional tackles" and "Set a framework to evaluate edge setters". Honorable mentions included PEP and Predator. A fan blog calls the momentum metric "relatively simple and easy to compute" and praises strong visuals and animations. I could not verify SLIME or what judges praised, so the claim that winners favor simple metrics rests on Logan's account plus these titles. The Kaggle page says 20 percent of the score is visualization and 20 percent writeup, with a football score for whether a team would use it.

## 3. What changed
- One narrative: quick push-off at the Combine, less pressure allowed in games.
- Two measures: wave-drill push-off and pressure allowed over expected.
- Results at face value. Pre-specified link r = -0.27 (95% -0.51 to -0.02, n = 50, permutation p 0.055). Thirds comparison: quickest third 1.3 points lower than slowest (0.4 to 2.1). Within class r = -0.41, labeled post hoc.
- One honest sentence on multiplicity. Holm tables, variant counts and the family-wise nulls stay in the work log.
- Reproduced by rerunning `a_validate_poe.py`, `b_wave_subreps.py`, `c_link.py` on staged data. Primary result matched the earlier record exactly.

## 4. Deliverables
- `docs/oline-story-paper.md`: about 1,170 words, under the 2,000 cap. Prose is a draft for Logan to rewrite.
- `docs/oline-story-deck.pptx`, outline in `docs/oline-story-outline.md`.
- `figures/story/`: three figures (push-off trace, thirds, link strength). Crimson #990000, gray #75838F, takeaway titles, direct labels.
- `idea2/story/story_figures.py`, `docs/story_numbers.json`.

## 5. Numbers computed fresh here
- Teammates-only (within-team centering): n 35, 14 teams, r -0.02 (-0.35 to 0.32). The earlier record says 36 linemen and -0.06 with a different method. Neither is significant.
- Mirror drill: r 0.11 (-0.13 to 0.34), n 53, from `G_mirror.json`.

## 6. Open items for Logan
- Rewrite prose in his voice, including slides 7 and 8.
- The deck renders with substitute fonts here. Benton Sans and Georgia need to be installed on his machine.
- Decide whether the Kaggle notebook should lead with this story. The notebook still has the earlier structure.

## 7. Phase II to Phase III progression
Logan said the paper does not need a Phase II to Phase III section, so it lives only in `docs/oline-phase2-to-phase3.md` and the PR description. The paper section and the deck progress slide were removed. Table, plan criteria and gaps are in the doc.
- Done against the plan: calibration, shrinkage, reliability, better-than-raw test, convergent and face checks, wave subreps, one planned link with permutation and by-class view, exec summary.
- Said plainly: the headline link is smaller than Phase II (r -0.27 against -0.35) and both measures sit below the 0.60 gate. The improvement is validation, not a bigger result.
- Gaps left: Kaggle notebook not run on Kaggle or Public, contribution narrative, drill-protocol documentation, old notebooks for Logan's call.
- Phase II figures come from `idea2/decisions.md` and the plan doc. The Phase II paper itself was not readable.

## 8. Expansion: broader Combine view and one added measure (`idea2/story/story_measures.py`)
Logan asked to go beyond the wave drill, include non-movement metrics, and add one further scope step.
- Combine side, fresh numbers, 65 linemen with 100+ snaps, same position, 95% Fisher intervals, outcome shrunk POE: weight -0.01 (-0.26, 0.23); height -0.17 (-0.40, 0.08); arm length +0.18 (-0.06, 0.41); size composite 0.00 (-0.24, 0.24); 40 sensor peak speed -0.05 and peak accel -0.13 (n 52); mirror push-off +0.12 (n 53); wave push-off -0.27 (n 50, planned) and -0.41 (within class, post hoc). Removing weight moves every speed and quickness r by 0.02 or less. Against the raw pressure rate, weight is -0.19 and the size composite -0.19, which the expected model already absorbs (it uses weight).
- Draft pick (log, context only): +0.40 with POE (n 63). Wave after weight and pick: -0.24 (-0.49, 0.04, n 49); within class -0.38 (-0.60, -0.11).
- Reused from other logs but not re-run: the 47-feature Holm screen found nothing after correction (docs/phase3_tables/I_wide_screen.csv); ridge out-of-sample R2 -0.04.
- Added scope step chosen: gap control (change in lateral gap between neighboring same-team cohort linemen, snap to 1.0 s). Rationale: it is the one in-game behavior measure that is reliable (0.87) and related to POE (+0.40, +0.40 among teammates), it is easy to picture, and it needs no rusher data. Candidates not chosen: DL get-off (a different position group and it tracks weight, PR 4), a second outcome (time to pressure reliability 0.00, sacks -0.11, early pressure 0.38, peak pressure probability is the only reliable one and is a close cousin of POE), a team layer (already in limitations).
- Gap results: 48 linemen with 30+ gap snaps; wave push-off -0.21 (-0.50, 0.13, n 36), within class -0.06; mirror +0.38 (0.07, 0.62, n 39), wrong direction, 1 of 5 looks; 40 speed +0.28; size -0.07. Teams hold 73% of the variance. Measured in the outcome window, so it may run backward. Earlier log had 47 linemen and 68% team share. The small differences come from the team-abbreviation join and are not material.
- Multiplicity: this step adds 9 Combine measures and 5 gap links, uncorrected. The paper says so in one sentence.
- Paper is about 1,880 words including title, under the 2,000 cap. Five figures, no tables.

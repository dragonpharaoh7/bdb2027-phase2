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

## 8. Expansion: broader Combine view, draft route, wave map
Sources: `idea2/story/story_measures.py` (named measures against POE, gap control), `story_draft.py` (draft route), `story_map.py` (wave against everything), numbers in `docs/story_numbers2.json` to `story_numbers4.json`. Figures 4 (route) and 5 (map) are in the paper; the measures-only and gap figures are in `figures/story/extra/` for the log.
- Combine measures against POE (65 linemen, same position, 95% Fisher intervals): weight -0.01 (-0.26, 0.23), height -0.17, arm length +0.18, size composite 0.00; 40 sensor peak speed -0.05, peak accel -0.13 (n 52); mirror +0.12 (n 53); wave -0.27 (n 50, planned) and -0.41 (within class, post hoc). Removing weight moves every speed and quickness r by 0.02 or less. Against raw pressure rate weight is -0.19, which the expected model absorbs.
- Draft route (Logan: draft pick weakens the story as a control, so the link runs draft to Combine). Draft capital is minus log overall pick; 89 linemen with a pick, same position. Earlier pick goes with weight +0.21 (0.00, 0.40), 40 speed +0.26 (0.02, 0.46), 40 accel +0.22 (-0.01, 0.43), size composite +0.13, height -0.04, arm +0.09, wave +0.09 (-0.15, 0.31), mirror -0.18 (-0.39, 0.05). Joint model with position and class effects (n 47): R2 0.27 baseline, 0.30 with weight, 0.36 adding 40 speed, 0.45 adding wave and mirror (adjusted 0.21, 0.21, 0.27, 0.34); wave +0.34 SD (-0.01, 0.69), mirror -0.32 (-0.63, -0.01). Earlier picks allowed less pressure (+0.36, 0.13 to 0.56, n 63). The data support a partial chain only: the draft rewards size and speed, those do not link to pressure, and wave push-off (the link) is not rewarded. The POE sample contains only linemen who played 100+ snaps, so it is selected against late picks who did not play. This is stated in the paper.
- Robustness kept out of the paper: the wave link with weight and draft pick both removed is -0.24 (-0.49, 0.04, n 49), within class -0.38 (-0.60, -0.11). Draft pick correlates +0.40 with POE (later pick, more pressure; n 63).
- Wave against other metrics (50 with a wave score): raw pressure rate -0.33 (-0.56, -0.06), POE -0.27, peak pressure probability over expected -0.19, sack rate -0.17; set retreat depth +0.14, first-step accel +0.23 (-0.06, 0.48), set peak speed +0.29 (0.01, 0.53); gap control -0.21 (n 36); mirror +0.25 (n 82); 40 speed +0.09; 40 accel +0.15; weight -0.07; size composite +0.03; drafted earlier +0.09. Hurry and quick-pressure fields are filled on about 1% of snaps and were left out. The earlier null for wave against set movement (docs/phase3_tables/N_ingame_movement.json) used uncentered set features across positions; centering within position gives the numbers above. This is flagged in case it is read as a contradiction.
- Gap control (demoted per Logan): reliability 0.87, r +0.40 with POE (48 linemen), +0.40 among teammates (44, 17 teams), wave -0.21, mirror +0.38 (wrong direction, 1 of 5 looks). One sentence in next steps.
- Team variance: Logan says it is expected for a unit; the paper states it in one matter-of-fact line (61% against 45% by chance) and does not list it as a weakness. The teammates-only result (-0.02) stays in limitations as a result.
- Multiplicity: nine Combine measures, eight draft links, sixteen wave-map rows, five gap links, uncorrected. The paper keeps one sentence.
- Paper is about 1,760 words including title and comment, under the 2,000 cap. Five figures, no tables.


## 9. Second metric (Brake), final package (2026-12-08)

Logan asked for a second adjacent metric next to the wave push-off, not a catchy composite. Earlier in this round a named composite (wave + mirror + 40 acceleration, and a five-measure version, plus ridge weights learned on two classes) was tested and did not beat wave push-off alone (pressure avoided over expected, pooled r: wave +0.44, three-measure +0.11, five-measure +0.17, ridge +0.14; leave-one-class-out R2 wave +0.18, three-measure -0.14). That test stays in `idea2/story/story_quickset.py` and `docs/story_numbers5.json`, and is one sentence in the paper.

`idea2/story/story_pair.py` (docs/story_numbers6.json). Candidates listed in the file header before outcomes: wave hard stop (Brake), mirror hard stop, mirror push-off, 40 peak speed, 40 peak acceleration. Position-centered, z within Combine class, bootstrap 95% intervals, leave-one-class-out linear R2.

Pressure avoided over expected (n): Push +0.44 (0.22 to 0.63, 50; LOCO R2 +0.18; by class +0.35/+0.61/+0.35), Brake +0.34 (0.08 to 0.56, 50; R2 +0.07; by class 0.00/+0.59/+0.35), mirror stop -0.26 (53), mirror push-off -0.12, 40 speed +0.06, 40 acceleration -0.01. Raw rate: Push +0.33, Brake +0.29. Set peak speed within class: nothing for any candidate (Push +0.08, Brake +0.10).

Caveats. Brake was chosen as the second score after seeing results (second-best candidate, natural partner of Push). Brake and Push correlate at 0.80 (Push with the mirror stop 0.24, Push with 40 acceleration 0.17), so the pair is mostly one idea. The mean of the pair (+0.41) does not beat Push alone. Brake is zero in the 2023 class. Within-class z-scoring was chosen after the class shift was seen.

Correction: the earlier claim that wave push-off goes with a faster set in games holds only when classes are mixed (+0.29); within class it is +0.13 with an interval including zero. Removed from the paper summary and the deck.

Not done: the Kaggle notebook was rebuilt with a Brake cell but could not be executed here (no competition CSVs in the container), so it is untested. Notebook still does not contain the draft-route and map figures.


## 10. Wave-drill deep dive (2026-12-09)
Logan asked to dissect the wave drill into components and look for matching in-game aspects. `idea2/story/story_dissect.py` builds 11 components (push, brake, quick peak, entry/exit speed, shuffle peak speed, width, tempo, hold-up, symmetry, abruptness) and 10 aspects (3 pressure outcomes plus sacks, retreat depth, first-step accel, set peak speed, set braking, first movement, gap held), all position- then class-centered. Results in `docs/oline-wave-deep-dive.md`, Figure 5, `docs/story_numbers7.json`. 16 of 110 cells clear zero (about 5 by chance), 14 in correlated pressure columns; tempo is -0.38 with POE and +0.30/+0.37 with set accel/speed, unexplained. The earlier wave-vs-everything map (old Figure 5) moved to `figures/story/extra/story_map_wave_vs_all.png`; the faster-set claim stays dropped. Not built: reaction to rushers and lateral movement in the set (not derivable from these files).


## 11. Pulling the threads (2026-12-09)
`idea2/story/story_threads.py` (docs/story_numbers8.json, Figure 7). Paper restructured around a lead (Push vs pressure) and four findings: stop and go are one signal, Tempo as a separate thread (-0.38 with POE, +0.37 with set peak speed, holds by class and after Push, Push+Tempo LOCO R2 0.19 vs 0.13), tackles carry the Push link (+0.57 vs +0.17 guards), the drill does not describe the set. Symmetry cell rests on 24 linemen and is dropped as a finding. Paper cut to about 1,540 words (draft route and Brake detail shortened, Phase II to III stays out). Exploratory; 110 map cells, 16 clear zero.


## 12. Is Tempo lateral speed? (2026-12-09)
Logan's idea: the coach points, the lineman changes direction, so a faster lateral athlete might pack in more turns. `idea2/story/story_tempo_check.py` (docs/story_numbers9.json). Result: no. Position-centered, n 99: Tempo vs lateral speed -0.35 (-0.52 to -0.17), vs total distance -0.47, vs distance per turn -0.75; number of turns vs lateral speed -0.05. Turn spacing varies widely (1.3 to 5.7 s), so no fixed cadence. The 2025 drill was shorter (8.7 s vs 11.6 and 12.5) and covered less ground. Correction: Tempo does shift by class (-0.39, -0.21, +0.48 SD), so the earlier "steadier than Push" claim was wrong and is removed. Wording kept: Tempo may reflect how the drill is run as much as the player.

## 13. Tempo demoted, names slide (2026-12-09)
- Tempo is no longer a finding. Three findings (Push and Brake are one burst measure, tackles carry it, the set stays quiet) plus a catch: the coach points and the lineman turns, so turn timing partly reflects the drill. Numbers stay in the deep-dive doc and the Tempo backup slide. Next step: record the coach's point cue.
- Names slide (main slide 5): top five tackles by Push with a pressure score (Trapilo, Conerly, Fautanu, Alt, Banks) allowed 1.5 pts fewer pressures than expected, bottom five 1.3 more (docs/story_numbers10.json, docs/story_deck/names_figure.py). Honors from public pages, listed in docs/oline-names-sources.md. Pro Football Reference did not load, so lists rest on Wikipedia, Ourlads, team sites. Counterexample: Membou (below-average Push, PFWA All-Rookie). Three of the top five lost time to injury. Sanity check, not validation.

## 14. Five-slide outcome deck (2026-12-09)
- Logan wanted only the outcome: (1) Push and Brake are one burst measure (r 0.74 across 99), (2) it matters for tackles (+0.57, guards +0.17), (3) it beats size and speed (draft slot also helps, +0.36; Push +0.53 after draft slot among tackles, Push and pick r -0.27), (4) it flags tackles where slot and Push disagree, (5) a flag for film, not a grade.
- Disagreement check (docs/story_numbers11.json): Trapilo (pick 56) and Latham (pick 7) fit the drill, P. Johnson weakly; Travis and Membou do not. Three of five. First-round tackles (10): quicker half +1.0 pts vs about 0.0 for the slower half. Draft slot predicts about as well as Push among tackles (+0.59), so the claim is that Push adds, not that it beats the draft.
- Old 20-slide deck kept as docs/oline-story-deck-long.pptx. The names cards (docs/story_deck/names_figure.py) are retired from the main deck.

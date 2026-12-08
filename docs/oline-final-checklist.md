# Final Kaggle package: what it must contain and where it stands (2026-12-08)

Sources: the competition rules and scoring pages and the Phase II and III documents in `/mnt/project-files/knowledge/`. Deadline: Jan 6, 2027, 6:59 PM EST. The class Phase III point split could not be verified from project files.

| Requirement | Status | Note |
|---|---|---|
| Writeup, at most 2,000 words | Done, thin margin | `docs/oline-story-paper.md`, about 1,930 words including headings; Kaggle's counter may differ, so trim 100 more before posting |
| Fewer than 10 figures or tables | Done | 6 figures (`figures/story/story_fig1` to `fig6`) |
| Uses tracking data | Done | Combine sensor tracking and game tracking |
| Explicit Combine-to-regular-season link | Done, moderate | Push and Brake wave-drill scores vs pressure allowed over expected (r +0.44 and +0.34 within class; planned test r -0.27, interval -0.51 to -0.02) |
| Readable writeup with embedded visuals | Partial | Markdown draft exists; must be pasted into the Kaggle Writeup editor with the six images uploaded |
| Attached Public Kaggle Notebook | Missing | `kaggle/bdb2027_oline_pass_pro.ipynb` is rebuilt with Brake but was never run on Kaggle here (competition CSVs are not in this container); needs a Kaggle run, then Public setting, then attach |
| Most code in an appendix or the notebook | Partial | Story figures come from `idea2/story/*.py`; the notebook covers the main link and Brake, not Figures 4 and 5 |
| Identity verification | Logan action | Kaggle account shows unverified |
| Open Track (University Track is undergraduate only) | Decided | |
| Football (30%) | Partial | Quickness in the set and stop-and-go framing; film-based support is absent |
| Data science (30%) | Partial | Held-out checks and honest limits; reliability 0.51, n 50, many variants explored |
| Writeup (20%) | Partial | Needs Logan's voice and a final read |
| Visualization (20%) | Partial | Six figures in one style; fonts on Logan's machine differ in the deck |
| Class presentation | Done in draft | `docs/oline-story-deck.pptx`, 12 slides |
| Winning Model Documentation | Not applicable until a win | |

## What the submission is

One narrow question: does the Combine wave drill predict pass protection in games? Two plain scores, Push and Brake, from one drill, against pressure allowed over expected. Honest strength: moderate and uncertain, a lead and not a finding. The second score overlaps the first at r = 0.80.

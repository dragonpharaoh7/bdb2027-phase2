# Phase 3 OL analysis: how to run

Run from the repo root, with the cleaned parquet files in `data/processed/` (same ones the Phase II notebooks write: `clean/player_play.parquet`, `clean/ol_passset_features.parquet`, `clean/combine_tracking.parquet`, `parquet/*`, `idea2/poe_combine_link.parquet`).

| Order | Script | What it does | Outputs |
|---|---|---|---|
| 1 | `python idea2/phase3/a_validate_poe.py` | Block A: calibration, shrinkage, reliability, better-than-raw test, convergent check, leaderboard, team clustering | `docs/phase3_tables/A*`, `figures/phase3/fig1 to fig3`, `data/processed/phase3/poe_player_final.parquet` |
| 2 | `python idea2/phase3/a2_reliability_extra.py` | POE reliability by how the halves are cut | `A3b_reliability_by_split.csv` |
| 3 | `python idea2/phase3/b_wave_subreps.py` | Block B: wave subreps at speed troughs, reliability, fallback measures (`PROM=0.5 TAG=_prom0.5` re-runs the prominence sweep) | `B_results.json`, `fig4` |
| 4 | `python idea2/phase3/b2_class_shift.py` | Wave measures by Combine class | `B2_*` |
| 5 | `python idea2/phase3/c_link.py` | Block C: the one primary link test and labeled secondary checks | `C_results.json`, `fig5` |
| 6 | `python idea2/phase3/d_figures.py` | Reliability summary and class-shift figures | `fig6`, `fig7` |
| 6b | `python idea2/phase3/e_robustness.py`, `f_estimators.py`, `DRILL=PASS_PRO_MIRROR_DRILL TAG=_mirror python idea2/phase3/b_wave_subreps.py` then `g_mirror.py` | Robustness, errors-in-variables and class/team models, mirror drill | `E_*`, `F*`, `G_mirror.json` |
| 7 | `python kaggle/build_notebook.py` | Rebuilds the self-contained Kaggle notebook (unexecuted). The committed copy was executed once locally from the raw CSVs, 0 errors. | `kaggle/bdb2027_oline_pass_pro.ipynb` |

Other files: `docs/oline-prespec.md` (written before results, with dated amendments), `docs/oline-work-log.md` (every step, result and dead end), `docs/oline-exec-summary.md`.

Not removed, for Logan's call: `00_preprocess.ipynb` and `01_preprocess.ipynb` (still needed for the parquet files), `PHASE2_REVIEW.ipynb`, `PHASE2_GUIDE.md`, `cleanup_phase2.ps1`, `data_overview.ipynb`. Only the Office lock file `~$BDB2027_PhaseII_TwoIdeas.pptx` was deleted from the repo.

## Behavior features (branch oline-behavior-features)
`python idea2/behavior/a_reliability.py`, then `a2_variance_components.py`, `b_outcomes.py`, `c_pair_check.py`, `d_figures.py`; `python idea2/behavior/test_ol_behavior.py` for sanity tests. Prespec `docs/oline-behavior-prespec.md`, log `docs/oline-behavior-log.md`.

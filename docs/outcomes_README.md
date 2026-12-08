# Run order for the outcomes thread
From the repo root (needs `data/processed/clean`, `parquet/{combine_results,players,games}`; run with OMP_NUM_THREADS=1):
`a_context.py`, `b_primary.py [--bayes]`, `c_family.py`, `g_team.py`, `d_position.py`, `e_stability.py`, `e_reliab.py`, `f_prior.py`, `h_power.py`, `j_draft.py`, `i_figures.py` (all in `idea2/outcomes/`). Shared engine: `oc_common.py` (hierarchical Laplace GLMM, context design). The whole run is about 1.5 hours on 4 cores; the Bayes check is 20 minutes.

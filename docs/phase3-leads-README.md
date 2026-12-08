# Run order for the leads study (from the repo root, after staging data into data/processed/clean and data/processed/parquet)
1. `python idea2/leads/l1_build.py` builds 40 rep and game per-play tables (data/processed/leads).
2. `python idea2/leads/l2_link.py` pre-specified tests (about 6 min). Output: docs/leads_tables/leads_results.json, F2 and utilization CSVs.
3. `python idea2/leads/l3_robust.py` and `python idea2/leads/l4_accel_robust.py`: exploratory controls (about 4 min).
4. `python idea2/leads/l5_figures.py` figures to figures/leads/.
Note: the scripts import `lcommon` and are meant to be run from inside `idea2/leads` or with that folder on the path (they were run with `cd idea2/leads`). Not yet ported to a Kaggle notebook: this study reads the cleaned parquet files, which only exist locally.

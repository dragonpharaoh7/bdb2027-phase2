# Running the OL pass-protection notebook on Kaggle

File: `kaggle/bdb2027_oline_pass_pro.ipynb` (built by `kaggle/build_notebook.py`; rebuild with `python kaggle/build_notebook.py` after any edit).

## Steps
1. On Kaggle, open the competition page for nfl-big-data-bowl-2027 and choose New Notebook. Or File > Import Notebook and upload the .ipynb.
2. Confirm the competition data is attached (Input panel). The notebook looks under `/kaggle/input` for `combine_tracking.csv`, then falls back to `data/raw`.
3. Settings: Python, no GPU needed, Internet off is fine. Run All. It ran locally in a few minutes with 0 errors; Kaggle runtime and memory are not yet tested, so watch the first run for memory limits (player_play and tracking are the large reads).
4. Check that the top-level numbers match the local run: 51 linemen with a link, wave-POE r about -0.30, p about 0.03 (the notebook includes one more lineman than the repo sample, which is why it differs from -0.27 and p 0.055).
5. Save Version (Save and Run All). Set the notebook to Public only after Logan has rewritten the prose in his own voice.

## What to check before submitting
- Word count of the writeup: at most 2,000. Figures and tables: under 10.
- Seed is 2027 throughout; permutation and bootstrap counts are set in the notebook.
- No outside data is used. Raw data is not shared outside Kaggle (competition rule on private sharing).
- The notebook reports the single pre-specified link. Exploratory results from the repo scripts (`idea2/phase3/`) are not in the notebook and should be labeled exploratory if added.

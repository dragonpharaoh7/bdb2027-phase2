"""Post hoc (labeled; not in the prespec's feature family): draft capital as a player-level covariate.
Reason: E6 showed draft overall pick, used only as a benchmark, explains player effects (LOO R2 0.22 for Y1) where the Combine does not.
One transform fixed before running: z(log overall pick). Players without a pick (undrafted, 6) drop out. Position FE as usual."""
import json
from oc_common import *
from joblib import Parallel, delayed
f = zscore_features(build())
pt = f.drop_duplicates("nfl_id"); lp = np.log(f.draft_overall_pick); m = np.log(pt.draft_overall_pick); f["z_logpick"] = (lp - m.mean()) / m.std()
f["z_logpick"] = f.z_logpick
def run(o, extra):
    r, _, _ = fit_one(f, o, ["z_logpick"] + extra)
    return dict(outcome=o, controls="+".join(extra) or "none", n_players=r["n_players"], n_snaps=r["n_snaps"], **{k: v for k, v in r["z_logpick"].items()},
                **({"ngs_beta": r["z_ngs_athleticism_score"]["beta"], "ngs_se": r["z_ngs_athleticism_score"]["se"]} if extra else {}))
jobs = [(o, e) for o in ["Y1_pressure", "Y2_peakprob", "Y3_fast", "Y4_late", "Y6_hurry"] for e in ([], ["z_ngs_athleticism_score"])]
T = pd.DataFrame(Parallel(n_jobs=4)(delayed(run)(*j) for j in jobs)); T.round(4).to_csv(OT / "J_draft.csv", index=False)
print(T.round(3).to_string())
# by position and by season for Y1 (is it one group?)
def sub(lab, d, o):
    r, _, _ = fit_one(d, o, ["z_logpick"], context=CONTEXT if lab in ("all",) else CONTEXT.replace("C(nfl_position) + ", "") if lab in "TGC" else CONTEXT)
    return dict(outcome=o, subset=lab, n_players=r["n_players"], **r["z_logpick"])
S = [("T", f[f.nfl_position == "T"]), ("G", f[f.nfl_position == "G"]), ("C", f[f.nfl_position == "C"]), ("season_2023", f[f.season == 2023]), ("season_2024", f[f.season == 2024]), ("season_2025", f[f.season == 2025])]
def sub2(lab, d, o):
    ctx = CONTEXT
    if lab in "TGC": ctx = ctx.replace("C(nfl_position) + ", "")
    if lab.startswith("season"): ctx = ctx.replace(" + C(season)", "")
    r, _, _ = fit_one(d, o, ["z_logpick"], context=ctx)
    return dict(outcome=o, subset=lab, n_players=r["n_players"], **r["z_logpick"])
U = pd.DataFrame(Parallel(n_jobs=4)(delayed(sub2)(l, d, o) for l, d in S for o in ["Y1_pressure", "Y3_fast"]))
U.round(4).to_csv(OT / "J_draft_subsets.csv", index=False); print(U.round(3).to_string())

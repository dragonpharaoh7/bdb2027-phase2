"""E3: position (T/G/C) fits with position-specific a priori features (prespec) + pooled feature x position interaction."""
import json
from oc_common import *
from joblib import Parallel, delayed
f = zscore_features(build())
PF = {"T": ["arm_length", "ten_yd_split", "forty", "wing_span"], "G": ["combine_weight", "bench_reps"], "C": ["three_cone", "short_shuttle"]}
def run(o, pos, c):
    d = f[f.nfl_position == pos]
    # z recomputed within position so the slope is per SD among that position
    d = d.copy(); pt = d.drop_duplicates("nfl_id"); d["zz"] = (d[c] - pt[c].mean()) / pt[c].std()
    r, _, _ = fit_one(d, o, ["zz"], context=CONTEXT.replace("C(nfl_position) + ", ""))
    return dict(outcome=o, position=pos, feature=c, n_players=r["n_players"], n_snaps=r["n_snaps"], **r["zz"])
jobs = [(o, p, c) for o in ["Y1_pressure", "Y3_fast"] for p, cs in PF.items() for c in cs]
T = pd.DataFrame(Parallel(n_jobs=4)(delayed(run)(*j) for j in jobs))
T.round(4).to_csv(OT / "D_position.csv", index=False); print(T.round(3).to_string())
# pooled interaction: for each feature, z x position dummies (G, C vs T) beyond the main effect; Wald test of the interaction block
from scipy import stats
rows = []
def inter(o, c):
    d = f.dropna(subset=["z_" + c]).copy()
    d["zG"] = d["z_" + c] * (d.nfl_position == "G"); d["zC"] = d["z_" + c] * (d.nfl_position == "C")
    r, m, dd = fit_one(d, o, ["z_" + c, "zG", "zC"])
    cov = np.linalg.inv(m.A); idx = [m.fixed_names.index(k) for k in ("zG", "zC")]
    b = m.theta[idx]; V = cov[np.ix_(idx, idx)]; w = float(b @ np.linalg.solve(V, b))
    return dict(outcome=o, feature=c, wald=w, p_interaction=float(stats.chi2.sf(w, 2)), T=r["z_" + c]["beta"], G_extra=float(b[0]), C_extra=float(b[1]), n_players=r["n_players"])
I = pd.DataFrame(Parallel(n_jobs=4)(delayed(inter)(o, c) for o in ["Y1_pressure", "Y3_fast"] for c in FEATURES))
I["q_bh"] = bh(I.p_interaction.values)
I.round(4).to_csv(OT / "D_interaction.csv", index=False); print(I.round(3).sort_values("p_interaction").head(8).to_string())

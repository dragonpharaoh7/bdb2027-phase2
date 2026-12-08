"""E6: Combine-informed prior. (1) held-out snap log loss, flat vs Combine-predicted prior (200 game splits); (2) LOO R2 of Combine-only prediction of the player effect."""
import json
from oc_common import *
from joblib import Parallel, delayed
from sklearn.linear_model import RidgeCV
f, comp = add_composites(zscore_features(build())); X, names = design(f)
VC = {r["o"]: r for r in json.load(open(OT / "A_context.json"))["variance_components"] if len(r["groups"]) == 3}
pt = f.drop_duplicates("nfl_id").set_index("nfl_id")
CF = pd.concat([pt[["z_combine_height", "z_combine_weight", "z_arm_length", "z_wing_span", "z_hand_size", "z_ngs_athleticism_score"]],
                pd.get_dummies(pt.nfl_position).astype(float)[["G", "T"]]], axis=1).fillna(0.0)
def loo_pred(u, wts, F, cvals=np.logspace(-1, 3, 9)):
    ids = list(u.index); out = pd.Series(0.0, index=CF.index)
    Fm = F.loc[ids].values
    for j, i in enumerate(ids):
        tr = np.arange(len(ids)) != j
        r = RidgeCV(alphas=cvals).fit(Fm[tr], u.values[tr], sample_weight=wts.values[tr]); out[i] = r.predict(Fm[j:j + 1])[0]
    return out
def predict_B(m, d, X_, off_player=None):
    eta = X_ @ m.theta[:m.p]
    for g in ("nfl_id", "off_ts", "def_ts"):
        u = m.re(g).u; eta = eta + d[g].map(u).fillna(0.0).values
    if off_player is not None: eta = eta + d.nfl_id.map(off_player).fillna(0.0).values
    return 1 / (1 + np.exp(-eta))
def split(seed, o):
    rng = np.random.default_rng(seed)
    ug = f[["nfl_id", "game_id"]].drop_duplicates(); ug["h"] = rng.integers(0, 2, len(ug))
    h = f[["nfl_id", "game_id"]].merge(ug, on=["nfl_id", "game_id"], how="left").h.values
    ia, ib = np.where(h == 0)[0], np.where(h == 1)[0]
    A, B = f.iloc[ia].reset_index(drop=True), f.iloc[ib].reset_index(drop=True)
    tau = np.array(VC[o]["tau"])
    flat = GLMM(X[ia], A[o], A, G3, "binary", names).fit(tau)
    unsh = GLMM(X[ia], A[o], A, G3, "binary", names).fit(np.array([1.0, tau[1], tau[2]]))
    r = unsh.re("nfl_id"); u = r.u; wts = 1 / (r.se ** 2 + tau[0] ** 2)
    mpred = loo_pred(u, wts, CF)
    comb = GLMM(X[ia], A[o], A, G3, "binary", names); comb.off = A.nfl_id.map(mpred).fillna(0.0).values; comb.fit(tau)
    y = B[o].values; XB = X[ib]
    p_none = predict_B(flat, B, XB); ps_none = None
    # baseline: no player effect at all
    eta0 = XB @ flat.theta[:flat.p] + sum(B[g].map(flat.re(g).u).fillna(0.0).values for g in ("off_ts", "def_ts"))
    p0 = 1 / (1 + np.exp(-eta0)); pf = p_none; pc = predict_B(comb, B, XB, off_player=mpred)
    return dict(seed=seed, o=o, ll_noplayer=logloss(y, p0), ll_flat=logloss(y, pf), ll_combine=logloss(y, pc))
rows = Parallel(n_jobs=4)(delayed(split)(s, o) for o in ["Y1_pressure", "Y3_fast"] for s in range(200))
S = pd.DataFrame(rows); S.to_csv(OT / "F_prior_splits.csv", index=False)
R = {}
for o, g in S.groupby("o"):
    d = g.ll_flat - g.ll_combine; d0 = g.ll_noplayer - g.ll_flat
    R[o] = dict(mean_gain_combine_vs_flat=float(d.mean()), share_combine_wins=float((d > 0).mean()), lo=float(d.quantile(.025)), hi=float(d.quantile(.975)),
                mean_gain_flat_vs_noplayer=float(d0.mean()), share_flat_wins=float((d0 > 0).mean()), ll_noplayer=float(g.ll_noplayer.mean()))
    print(o, R[o], flush=True)
# (2) LOO R2 of Combine-only prediction of full-sample unshrunk player effect; draft pick as a benchmark
for o in ["Y1_pressure", "Y3_fast"]:
    tau = np.array(VC[o]["tau"]); m = GLMM(X, f[o], f, G3, "binary", names).fit(np.array([1.0, tau[1], tau[2]]))
    r = m.re("nfl_id"); cnt = f.groupby("nfl_id").size(); r = r[cnt.reindex(r.index) >= 100]
    w = 1 / (r.se ** 2 + tau[0] ** 2); pos = pt.nfl_position.reindex(r.index)
    base = pd.Series({i: np.average(r.u[(pos == pos[i]) & (r.index != i)], weights=w[(pos == pos[i]) & (r.index != i)]) for i in r.index})
    sets = {"combine_size_ngs_pos": CF, "ngs_only": CF[["z_ngs_athleticism_score"]], "size_only": CF[["z_combine_height", "z_combine_weight", "z_arm_length", "z_wing_span", "z_hand_size"]]}
    dp = pt.draft_overall_pick.reindex(r.index); dp = ((dp - dp.mean()) / dp.std()).fillna(0)
    sets["draft_pick_benchmark"] = pd.DataFrame({"dp": dp.reindex(CF.index).fillna(0)}).join(CF[["G", "T"]])
    out = {}
    for k, F in sets.items():
        pr = loo_pred(r.u, w, F).reindex(r.index); sse = (w * (r.u - pr) ** 2).sum(); sb = (w * (r.u - base) ** 2).sum()
        out[k] = float(1 - sse / sb)
    R[o + "_loo_r2_vs_position_mean"] = out; print(o, out, flush=True)
json.dump(R, open(OT / "F_prior.json", "w"), indent=1)

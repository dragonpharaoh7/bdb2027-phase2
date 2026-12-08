"""C4: family-wise (max-|r|) permutation, the 'selection replay'. Family F and G as in prespec section 6."""
import json
from cf_common import *
from shared.reversals import lateral_kinematics, find_reversals

NPERM = 5000
P = pd.read_parquet(OUT / "poe_player_final.parquet")
P["cls"] = P.draft_year.astype(int); y = P.poe_shrunk.to_numpy(); ids = P.index
cr = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__combine_results.parquet").set_index("nfl_id")
pos = PL.nfl_position
stop = ["combine_height", "combine_weight", "hand_size", "arm_length", "wing_span", "ten_yd_split", "forty", "vertical", "broad_jump", "three_cone",
        "short_shuttle", "bench_reps", "ngs_athleticism_score", "ngs_college_production_score", "ngs_final_score"]
X = cr[stop].copy()
c = pd.read_parquet(CLEAN / "combine_tracking.parquet")
c = c[c.entity_type.eq("PLAYER") & ~c.glitch_track & c.nfl_id.map(pos).isin(["T", "G", "C"])].copy()
c["time"] = pd.to_datetime(c.time); c = c.sort_values(["event_id", "time"])
c["t"] = (c.time - c.groupby("event_id").time.transform("first")).dt.total_seconds().round(1)
nd = c.groupby("drill_name").nfl_id.nunique(); drills = nd[nd >= 80].index.tolist()
for d in drills:
    r = c[c.drill_name.eq(d)].groupby(["event_id", "nfl_id"]).agg(peak_speed=("s_sg", "max"), peak_accel=("a_sg", "max"), peak_decel=("a_sg", "min")).reset_index()
    r["mean_speed_6s"] = r.event_id.map(c[(c.drill_name.eq(d)) & (c.t <= 6)].groupby("event_id").s_sg.mean())
    pl = r.groupby("nfl_id")[["peak_speed", "peak_accel", "peak_decel", "mean_speed_6s"]].mean(); pl.columns = [f"{d.lower()}|{m}" for m in pl.columns]
    X = X.join(pl, how="left")
n_screen = X.shape[1]
# wave / mirror subrep scores
Wv = pd.read_parquet(OUT / "wave_player_scores.parquet"); Mi = pd.read_parquet(OUT / "wave_player_scores_mirror.parquet")
sub = {}
for tag, T in [("wave", Wv), ("mirror", Mi)]:
    T2 = T[T.n_sub >= 2]
    for col in ["push", "push_adj", "brake", "entry"]: sub[f"{tag}_sub|{col}"] = T2[col]
sub["wave_sub|whole_shuffle_peak_accel"] = Wv.whole_shuffle_peak_accel_c
# y-reversal push-off (Phase II tool) on the wave drill, as in b_wave_subreps.py
DR = "FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE"
w = c[c.drill_name.eq(DR)]; yr = []
for e, r in w.groupby("event_id"):
    t = r.t.to_numpy(); s = r.s_sg.to_numpy(); a = r.a_sg.to_numpy()
    if np.isnan(s).any(): continue
    imax = int(np.argmax(s)); pre = np.flatnonzero(s[:imax] < 2.0); te = t[pre[-1]] if len(pre) else t[imax]
    vy, ay = lateral_kinematics(r.y.to_numpy()); m = t <= te
    for v in find_reversals(t[m], vy[m], ay[m]):
        win = (t > v["t_cross"] + 0.2) & (t <= v["t_cross"] + 0.5)
        if win.sum() >= 2: yr.append(dict(nfl_id=int(r.nfl_id.iloc[0]), push=a[win].max()))
YR = pd.DataFrame(yr); sub["wave_yrev|push"] = YR.groupby("nfl_id").push.agg(lambda s: s.mean() if len(s) >= 2 else np.nan)
F = X.join(pd.DataFrame(sub), how="outer").reindex(ids)
# family G extras
F_G = F.copy()
pk = PL.draft_overall_pick.reindex(ids); F_G["log_pick"] = np.log(pk); F_G["draft_round"] = PL.draft_round.reindex(ids)
print("features F", F.shape[1], "G", F_G.shape[1])


def resid(col, df, kind):
    m = col.notna(); out = pd.Series(np.nan, index=col.index)
    if m.sum() < 25 or col[m].std() == 0: return out
    Z = [np.ones(m.sum())]
    d = df[m]
    if kind == "cls" and d.cls.nunique() > 1: Z += [(d.cls == k).astype(float).to_numpy() for k in sorted(d.cls.unique())[1:]]
    if d.position.nunique() > 1: Z += [(d.position == k).astype(float).to_numpy() for k in sorted(d.position.unique())[1:]]
    Z = np.column_stack(Z); b = np.linalg.lstsq(Z, col[m].to_numpy(float), rcond=None)[0]
    out[m] = col[m].to_numpy(float) - Z @ b; return out


def versions(Fm):
    cols = {}
    for name in Fm.columns:
        for kind, tag in [("pos", "pos"), ("cls", "cls+pos")]:
            r = resid(Fm[name], P, kind)
            if r.notna().sum() >= 25: cols[(name, tag)] = r
    return pd.DataFrame(cols)


def family_test(V, label, rng):
    M = V.notna().to_numpy(float); X0 = V.to_numpy(float); n = M.sum(0)
    xm = np.nansum(X0, 0) / n; X0 = np.where(M > 0, X0 - xm, 0.0); sxx = (X0 ** 2).sum(0)
    def rr(Y):
        sy = Y @ M; syy = (Y ** 2) @ M
        vy = syy - sy ** 2 / n
        return (Y @ X0) / np.sqrt(np.maximum(sxx * vy, 1e-18))
    obs = rr(y[None, :])[0]
    strata = (P.cls.astype(str) + P.position).to_numpy(); groups = [np.flatnonzero(strata == s) for s in np.unique(strata)]
    Y = np.tile(y, (NPERM, 1))
    for k in range(NPERM):
        for g in groups: Y[k, g] = rng.permutation(y[g])
    mx = np.abs(np.vstack([rr(Y[i:i + 500]) for i in range(0, NPERM, 500)])).max(1)
    tab = pd.DataFrame({"feature": [a for a, b in V.columns], "version": [b for a, b in V.columns], "n": n.astype(int), "r": obs})
    tab["abs_r"] = tab.r.abs(); tab["p_familywise"] = [(1 + (mx >= v).sum()) / (NPERM + 1) for v in tab.abs_r]
    return tab.sort_values("abs_r", ascending=False), mx


rng = np.random.default_rng(SEED + 3)
VF = versions(F); tabF, mxF = family_test(VF, "F", rng)
VG = versions(F_G); tabG, mxG = family_test(VG, "G", rng)
tabF.round(4).to_csv(TAB / "family_F.csv", index=False); tabG.round(4).to_csv(TAB / "family_G.csv", index=False)
print("F size", len(tabF), "max|r| observed", tabF.abs_r.max().round(3), "null 95th pct of max", np.percentile(mxF, 95).round(3), "null median", np.median(mxF).round(3))
print(tabF.head(10).round(3).to_string())


def pick_row(tab, feat, ver): return tab[(tab.feature == feat) & (tab.version == ver)].iloc[0]


R = dict(F_size=len(tabF), F_max_obs=float(tabF.abs_r.max()), F_null_p95_of_max=float(np.percentile(mxF, 95)), F_null_median_of_max=float(np.median(mxF)),
         G_size=len(tabG), G_max_obs=float(tabG.abs_r.max()), G_null_p95_of_max=float(np.percentile(mxG, 95)))
for lead, tab, feat, ver in [("L1", tabF, "wave_sub|push", "pos"), ("L2", tabF, "wave_sub|push", "cls+pos"), ("L3", tabF, "wave_sub|push", "cls+pos"),
                             ("L4", tabG, "log_pick", "pos")]:
    r = pick_row(tab, feat, ver); R[lead] = dict(feature=feat, version=ver, n=int(r.n), r=float(r.r), p_familywise=float(r.p_familywise))
    print(lead, R[lead])
R["top_F"] = tabF.head(8).round(4).to_dict("records"); R["top_G"] = tabG.head(5).round(4).to_dict("records")
pd.DataFrame({"max_abs_r_F": mxF, "max_abs_r_G": mxG}).round(4).to_csv(TAB / "family_null_max.csv", index=False)
json.dump(R, open(TAB / "family.json", "w"), indent=1, default=float)

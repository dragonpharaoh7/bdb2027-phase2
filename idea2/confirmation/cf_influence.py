"""Section 7: how much do the leads depend on single players? Full-sample estimates, leave-one-out, influence, greedy removal,
leave-two-out, snap-threshold sweep, and single-player contribution to the S-LOCO statistic."""
import json, itertools
import statsmodels.api as sm
import cf_player_leads as PLd
from cf_common import *
from scipy import stats

R = {}
D = player_table(); q = D[D.n_sub >= 2].copy(); q["poe100"] = q.poe_shrunk * 100
nm = PL.display_name


def l2_fit(d):
    m = smf.ols("poe100 ~ push + C(position) + C(draft_year) + weight", d).fit(cov_type="cluster", cov_kwds={"groups": d.team})
    return float(m.params["push"]), float(m.pvalues["push"])


# ---------------- L1 ----------------
def r_p(d):
    r, p = stats.pearsonr(d.push_c, d.poe_shrunk); return float(r), float(p)


r0, p0 = r_p(q)
loo = pd.DataFrame([(i, *r_p(q.drop(i))) for i in q.index], columns=["id", "r", "p"]).set_index("id")
loo["name"] = nm.reindex(loo.index).to_numpy()
R["L1"] = dict(r_full=r0, p_t_full=p0, loo_r_min=float(loo.r.min()), loo_r_max=float(loo.r.max()), loo_p_min=float(loo.p.min()), loo_p_max=float(loo.p.max()),
               n_removals_p_below_05=int((loo.p < .05).sum()), n_removals_p_above_05=int((loo.p >= .05).sum()),
               most_influential=loo.assign(d=(loo.r - r0).abs()).sort_values("d", ascending=False).head(5)[["name", "r", "p"]].round(3).reset_index().to_dict("records"))
# greedy removal toward zero effect
d = q.copy(); steps = []
for k in range(1, 11):
    cand = [(i, abs(r_p(d.drop(i))[0])) for i in d.index]; i, _ = min(cand, key=lambda t: t[1]); d = d.drop(i)
    r, p = r_p(d); steps.append(dict(k=k, removed=nm.get(i), r=r, p=p))
R["L1"]["greedy_toward_null"] = steps
# leave-two-out
pairs = list(itertools.combinations(q.index, 2)); rr = np.array([r_p(q.drop(list(pr))) for pr in pairs])
R["L1"]["leave_two_out"] = dict(pairs=len(pairs), r_min=float(rr[:, 0].min()), r_max=float(rr[:, 0].max()), share_p_below_05=float((rr[:, 1] < .05).mean()))
print("L1", json.dumps({k: v for k, v in R["L1"].items() if k != "greedy_toward_null"}, default=float)[:900])

# ---------------- L2 ----------------
b0, p0 = l2_fit(q)
loo2 = pd.DataFrame([(i, *l2_fit(q.drop(i))) for i in q.index], columns=["id", "b", "p"]).set_index("id"); loo2["name"] = nm.reindex(loo2.index).to_numpy()
ols = smf.ols("poe100 ~ push + C(position) + C(draft_year) + weight", q).fit(); infl = ols.get_influence()
dfb = pd.Series(infl.dfbetas[:, list(ols.params.index).index("push")], index=q.index); cook = pd.Series(infl.cooks_distance[0], index=q.index)
R["L2"] = dict(slope_pp_full=b0, p_cluster_full=p0, loo_b_min=float(loo2.b.min()), loo_b_max=float(loo2.b.max()), loo_p_max=float(loo2.p.max()),
               n_removals_p_above_05=int((loo2.p >= .05).sum()),
               top_dfbeta=pd.DataFrame({"name": nm.reindex(q.index).to_numpy(), "dfbeta_push": dfb.to_numpy(), "cooks": cook.to_numpy(), "snaps": q.snaps.to_numpy()}, index=q.index)
               .assign(a=lambda x: x.dfbeta_push.abs()).sort_values("a", ascending=False).head(5).drop(columns="a").round(3).to_dict("records"))
d = q.copy(); steps = []
for k in range(1, 11):
    cand = [(i, abs(l2_fit(d.drop(i))[0])) for i in d.index]; i, _ = min(cand, key=lambda t: t[1]); d = d.drop(i)
    b, p = l2_fit(d); steps.append(dict(k=k, removed=nm.get(i), slope=b, p=p))
R["L2"]["greedy_toward_null"] = steps
pairs = list(itertools.combinations(q.index, 2)); out = np.array([l2_fit(q.drop(list(pr))) for pr in pairs])
R["L2"]["leave_two_out"] = dict(pairs=len(pairs), b_min=float(out[:, 0].min()), b_max=float(out[:, 0].max()), share_p_below_05=float((out[:, 1] < .05).mean()),
                                share_negative=float((out[:, 0] < 0).mean()))
print("L2", json.dumps({k: v for k, v in R["L2"].items()}, default=float)[:1500])

# ---------------- snap-threshold sweep (L1, L2) ----------------
f = snaps(); cnt = f.groupby("nfl_id").size(); m_all = fit_expected(f); f["oe"] = f.y - m_all.predict(f)
W = pd.read_parquet(OUT / "wave_player_scores.parquet"); sweep = []
for thr in [60, 80, 100, 120, 150, 200]:
    ids = cnt[cnt >= thr].index; fk = f[f.nfl_id.isin(ids)]
    par, v, se2 = eb_params(fk.oe, fk.nfl_id); sh = shrink(v, se2, par)
    t = pd.DataFrame({"poe": sh}).join(W[W.n_sub >= 2]).dropna(subset=["push_c"]); t["position"] = t.pos; t["cls"] = t.index.map(PL.draft_year); t["draft_year"] = t.cls
    t["weight"] = t.index.map(f.groupby("nfl_id").combine_weight.first()); t["team"] = t.index.map(f.groupby("nfl_id").team_abbr.agg(lambda s: s.mode().iloc[0])); t["poe100"] = t.poe * 100
    r, p = stats.pearsonr(t.push_c, t.poe)
    m = smf.ols("poe100 ~ push + C(position) + C(draft_year) + weight", t).fit(cov_type="cluster", cov_kwds={"groups": t.team})
    sweep.append(dict(min_snaps=thr, n=len(t), L1_r=float(r), L1_p_t=float(p), L2_slope=float(m.params["push"]), L2_p=float(m.pvalues["push"])))
R["threshold_sweep"] = sweep; print(pd.DataFrame(sweep).round(3).to_string())

# ---------------- snap-level (L3, L4): player-cluster jackknife and greedy removal ----------------
import cf_snap_leads as SL
for lead in ["L3", "L4"]:
    z = SL.LEADS[lead]["z"]; ids = list(z.index); rows = {i: np.flatnonzero(SL.pid_all == i) for i in ids}
    allrows = np.concatenate([rows[i] for i in ids])

    def coef(drop=()):
        keep = np.concatenate([rows[i] for i in ids if i not in drop]); tc = sorted(set(SL.cls_all[keep])); cols = [CLASSES.index(c) for c in tc[1:]]
        X = np.column_stack([SL.Xb[keep], SL.C3[keep][:, cols], SL.zarr_from(lead, z)[SL.pj_all[keep]]])
        return logit_irls(X, SL.yv[keep])[-1]
    c0 = coef(); jk = pd.Series({i: coef((i,)) for i in ids}); n = len(ids)
    se = float(np.sqrt((n - 1) / n * ((jk - jk.mean()) ** 2).sum()))
    nmj = nm.reindex(jk.index)
    R[lead] = dict(coef_full=float(c0), jackknife_se=se, t_jack=float(c0 / se), loo_min=float(jk.min()), loo_max=float(jk.max()),
                   most_influential=pd.DataFrame({"name": nmj.to_numpy(), "coef_without": jk.to_numpy()}, index=jk.index).assign(d=lambda x: (x.coef_without - c0).abs())
                   .sort_values("d", ascending=False).head(5).drop(columns="d").round(3).to_dict("records"))
    drop = []; steps = []
    for k in range(1, 11):
        cur = {i: coef(tuple(drop) + (i,)) for i in ids if i not in drop}
        i = min(cur, key=lambda t: abs(cur[t])); drop.append(i); steps.append(dict(k=k, removed=nm.get(i), coef=float(cur[i])))
    R[lead]["greedy_toward_null"] = steps
    print(lead, json.dumps({k: v for k, v in R[lead].items() if k != "greedy_toward_null"}, default=float)[:900]); print(steps[:5])

# ---------------- single-player contribution to S-LOCO statistic (L1, L2) ----------------
contrib = {}
for lead, xcol in [("L1", "push_c"), ("L2", "push")]:
    keys = [("LOCO", c) for c in CLASSES]; x = PLd.S[xcol].to_numpy()[None, :]
    full = float(PLd.evaluate(x, [PLd.prep(PLd.folds[k], lead) for k in keys], lead)[0])
    vals = {i: float(PLd.evaluate(x, [p for p in (PLd.prep(PLd.folds[k], lead, excl=(i,)) for k in keys) if p is not None], lead)[0]) for i in PLd.S_ids}
    s = pd.Series(vals)
    contrib[lead] = dict(full=full, loo_min=float(s.min()), loo_max=float(s.max()),
                         most_influential=[dict(name=nm.get(i), r2_without=float(v)) for i, v in s.sort_values().head(3).items()] +
                                          [dict(name=nm.get(i), r2_without=float(v)) for i, v in s.sort_values().tail(3).items()])
    print(lead, "S-LOCO R2 full", round(full, 3), "LOO range", round(s.min(), 3), round(s.max(), 3))
R["sloco_contribution"] = contrib
json.dump(R, open(TAB / "influence.json", "w"), indent=1, default=float)

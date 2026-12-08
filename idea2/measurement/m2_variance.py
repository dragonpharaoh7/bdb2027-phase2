"""Q3: variance decomposition of wave and mirror subrep metrics; reliability vs number of subreps; reps needed."""
import json
import statsmodels.formula.api as smf
from mcommon import *

def resid(df, col, rhs):
    m = smf.ols(f"{col} ~ {rhs}", df).fit(); return m.resid

out = {}; curves = []
for name, drill in (("wave", WAVE), ("mirror", MIRROR)):
    S = subreps(drill); S["cls"] = S.draft_year.astype(str); S["pos"] = S.nfl_position
    S["order"] = S.groupby("nfl_id").cumcount()
    S["push_adj"] = resid(S.dropna(subset=["entry"]), "push", "entry + C(pos)").reindex(S.index)
    S.to_parquet(OUT / f"subreps_{name}.parquet")
    for col in ["push", "brake", "entry", "push_adj"]:
        d = S.dropna(subset=[col]).copy()
        specs = {"position": "C(pos)", "position+class": "C(pos) + C(cls)", "position+class+type+order": "C(pos) + C(cls) + C(type) + order"}
        for sn, rhs in specs.items():
            d["r"] = resid(d, col, rhs)
            for scope, dd in (("all players", d), ("2+ subreps", d[d.groupby("nfl_id").r.transform("size") >= 2])):
                icc1, rk, s2b, s2w, kbar = icc_oneway(dd, "r")
                gg = [g.r.to_numpy() for _, g in dd.groupby("nfl_id")]
                def f(idx):
                    arr = [gg[j] for j in idx]; n_i = np.array([len(a) for a in arr]); mu = np.array([a.mean() for a in arr])
                    k = len(arr); N = n_i.sum(); gm = np.concatenate(arr).mean()
                    ssb = (n_i * (mu - gm) ** 2).sum(); ssw = sum(((a - a.mean()) ** 2).sum() for a in arr)
                    msb, msw = ssb / (k - 1), ssw / (N - k); n0 = (N - (n_i ** 2).sum() / N) / (k - 1)
                    s2b = max((msb - msw) / n0, 0.0); return s2b / (s2b + msw)
                ids = np.arange(len(gg)); lo, hi = boot_ci(lambda idx: f(idx), len(gg), B=1000)
                out[f"{name}|{col}|{sn}|{scope}"] = dict(players=len(gg), subreps=len(dd), kbar=kbar, icc1=icc1, icc1_lo=lo, icc1_hi=hi,
                                                         rel_mean_kbar=rk, s2_player=s2b, s2_within=s2w)
        # variance shares of the raw metric: class, position, player, subrep
        full = smf.ols(f"{col} ~ 1", d).fit(); tot = d[col].var()
        pos_r2 = smf.ols(f"{col} ~ C(pos)", d).fit().rsquared; pc_r2 = smf.ols(f"{col} ~ C(pos) + C(cls)", d).fit().rsquared
        cls_only = smf.ols(f"{col} ~ C(cls)", d).fit().rsquared
        d["r"] = resid(d, col, "C(pos) + C(cls)"); i2 = icc_oneway(d, "r")
        res_share = 1 - pc_r2
        out[f"{name}|{col}|shares"] = dict(total_var=float(tot), class_only_r2=float(cls_only), position_r2=float(pos_r2), pos_class_r2=float(pc_r2),
                                           player_share_of_total=float(res_share * i2[0]), subrep_share_of_total=float(res_share * (1 - i2[0])))
    # k curve for push (position+class adjusted and position only)
    for sn, key in (("position only", "position|all players"), ("position + class", "position+class|all players")):
        icc1 = out[f"{name}|push|{key}"]["icc1"]; lo = out[f"{name}|push|{key}"]["icc1_lo"]; hi = out[f"{name}|push|{key}"]["icc1_hi"]
        for k in range(1, 13):
            curves.append(dict(drill=name, adj=sn, k=k, rel=k * icc1 / (1 + (k - 1) * icc1), lo=k * max(lo, 0) / (1 + (k - 1) * max(lo, 0)),
                               hi=k * hi / (1 + (k - 1) * hi), icc1=icc1))
        for target in (0.6, 0.8, 0.9):
            out[f"{name}|push|{sn}|k_for_{target}"] = (target * (1 - icc1) / ((1 - target) * icc1)) if icc1 > 0 else np.inf
    out[f"{name}|order_effect_push"] = S.groupby("order").push.agg(["mean", "size"]).round(3).reset_index().to_dict("records")
    out[f"{name}|type_mix"] = S.type.value_counts().to_dict()
    out[f"{name}|subreps_per_player"] = S.groupby("nfl_id").size().describe().round(2).to_dict()
C = pd.DataFrame(curves); C.to_csv(MT / "M3_k_curve.csv", index=False)
json.dump(out, open(MT / "M3_variance.json", "w"), indent=1, default=float)
rows = []
for k, v in out.items():
    if isinstance(v, dict) and "icc1" in v:
        n, col, sn, sc = k.split("|"); rows.append(dict(drill=n, metric=col, adjusted_for=sn, scope=sc, **{x: v[x] for x in ["players", "subreps", "icc1", "icc1_lo", "icc1_hi", "rel_mean_kbar"]}))
T = pd.DataFrame(rows).round(3); T.to_csv(MT / "M3_variance.csv", index=False)
print(T[T.scope == "all players"].to_string(index=False))
print({k: v for k, v in out.items() if "k_for" in k or "shares" in k})

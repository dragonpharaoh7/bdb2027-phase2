"""Section 5: player-disjoint secondary check for L1 (OL with 30 to 99 snaps and 2+ wave subreps, not in the 100+ primary sample)."""
import json
from scipy import stats
from cf_common import *
from common import fisher_ci
f = snaps(); cnt = f.groupby("nfl_id").size(); m = fit_expected(f); f["oe"] = f.y - m.predict(f)
big = f[f.nfl_id.isin(cnt[cnt >= 100].index)]; par, _, _ = eb_params(big.oe, big.nfl_id)
sm_ids = cnt[(cnt >= 30) & (cnt < 100)].index; fk = f[f.nfl_id.isin(sm_ids)]
v = fk.oe.groupby(fk.nfl_id).agg(["mean", "var", "size"]); se2 = pd.Series(np.where(v["size"] >= 10, v["var"].fillna(par["pooled"]), par["pooled"]) / v["size"], index=v.index)
sh = shrink(v, se2, par)
W = pd.read_parquet(OUT / "wave_player_scores.parquet"); t = pd.DataFrame({"poe": sh, "raw": v["mean"]}).join(W[W.n_sub >= 2], how="inner")
r, p = stats.pearsonr(t.push_c, t.poe); lo, hi = fisher_ci(r, len(t)) if len(t) > 3 else (np.nan, np.nan)
rr, _ = stats.pearsonr(t.push_c, t.raw)
out = dict(n=len(t), r_shrunk=float(r), p=float(p), fisher_lo=float(lo), fisher_hi=float(hi), r_raw_poe=float(rr), snaps_median=float(cnt.loc[t.index].median()))
print(out); json.dump(out, open(TAB / "player_disjoint_L1.json", "w"), indent=1)

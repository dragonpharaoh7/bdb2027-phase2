"""Blocks 2 and 3: behavior features vs POE (O1), within-player snaps (O2), information value (O3), Combine link.
Frozen in docs/oline-behavior-prespec.md (+ Amendment 1). Run a_reliability.py first."""
import json, sys, warnings
from common_b import *
from scipy import stats
import statsmodels.api as sm
warnings.filterwarnings("ignore")
rng = np.random.default_rng(SEED)
RUN_O3 = "--no-o3" not in sys.argv
d = pd.read_parquet(BOUT / "snap_features.parquet")
d["peak_accel_05_r"] = smf.ols(f"peak_accel_05 ~ {CTX}", d).fit().resid
n = d.groupby("nfl_id").size(); d = d[d.nfl_id.isin(n[n >= MIN_PLAYS].index)].copy()
P = pd.read_parquet(OUT / "poe_player_final.parquet")
Wv = pd.read_parquet(OUT / "wave_player_scores.parquet"); Mr = pd.read_parquet(OUT / "wave_player_scores_mirror.parquet")
old = pd.read_parquet(CLEAN.parent / "idea2" / "poe_combine_link.parquet")
FEATS = SINGLE + ["depth_1p5", "peak_accel_05"]
score = d.groupby("nfl_id")[[f + "_r" for f in FEATS]].mean().rename(columns=lambda c: c[:-2])
pscore = d.dropna(subset=["gap_change_r"]).groupby("nfl_id")[[c + "_r" for c in PAIR]].agg("mean").rename(columns=lambda c: c[:-2])
pscore["n_pair"] = d.dropna(subset=["gap_change_r"]).groupby("nfl_id").size()
D = P[["poe_shrunk", "position", "poe"]].join(score).join(pscore)
D = D.join(Wv.loc[Wv.n_sub >= 2, ["push_c"]].rename(columns={"push_c": "wave_push"})).join(Mr.loc[Mr.n_sub >= 2, ["push_c"]].rename(columns={"push_c": "mirror_push"}))
D = D.join(old[["drop_peak_speed_z", "forty_peak_speed_z", "wave_peak_accel_z"]])
posc = lambda s: s - s.groupby(D.position).transform("mean")

def boot_ci(x, y, n=5000):
    idx = np.arange(len(x)); o = []
    for _ in range(n):
        b = rng.choice(idx, len(idx))
        if x[b].std() and y[b].std(): o.append(np.corrcoef(x[b], y[b])[0, 1])
    return np.percentile(o, [2.5, 97.5])
def corr_test(x, y, full=True):
    m = x.notna() & y.notna(); x, y = x[m].to_numpy(), y[m].to_numpy()
    r = float(np.corrcoef(x, y)[0, 1]); o = dict(n=int(m.sum()), r=r)
    if full:
        lo, hi = boot_ci(x, y); c = sum(abs(np.corrcoef(x, rng.permutation(y))[0, 1]) >= abs(r) for _ in range(5000))
        o.update(boot_lo=float(lo), boot_hi=float(hi), p_perm=(c + 1) / 5001)
    return o
def holm(ps):
    ps = np.asarray(ps); o = np.argsort(ps); adj = np.empty(len(ps)); run = 0
    for i, k in enumerate(o): run = max(run, (len(ps) - i) * ps[k]); adj[k] = min(1, run)
    return adj

R = {}
# ---- O1 primary: player feature vs shrunk POE (single-lineman features) ----
y = posc(D.poe_shrunk); rows = []
for f in FEATS:
    t = corr_test(posc(D[f]), y); t.update(feature=f, family="primary" if f in SINGLE else "reference"); rows.append(t)
O1 = pd.DataFrame(rows)
O1["p_holm_primary"] = np.nan; m = O1.family == "primary"; O1.loc[m, "p_holm_primary"] = holm(O1.loc[m, "p_perm"])
O1.to_csv(BTAB / "B2_O1_player_poe.csv", index=False); print(O1.round(3).to_string())
# pair features (secondary, labeled)
rows = []
for f in PAIR:
    dd = D[D.n_pair >= 30]; t = corr_test(dd[f] - dd[f].groupby(dd.position).transform("mean"), dd.poe_shrunk - dd.poe_shrunk.groupby(dd.position).transform("mean")); t["feature"] = f; rows.append(t)
O1p = pd.DataFrame(rows); O1p.to_csv(BTAB / "B2_O1_pair_poe.csv", index=False); print(O1p.round(3).to_string())

# ---- O2 snap level within player ----
snaps = d.copy(); rows = []
for f in FEATS + PAIR:
    c = f + "_r"; x = snaps.dropna(subset=[c]).copy()
    x["dev"] = x[c] - x.groupby("nfl_id")[c].transform("mean"); x["dev"] /= x["dev"].std()
    x["pm"] = x.groupby("nfl_id")[c].transform("mean"); x["pm"] /= x["pm"].std()
    fit = smf.logit(EXP_FORM + " + dev", x).fit(disp=0, cov_type="cluster", cov_kwds={"groups": x.nfl_id})
    fit2 = smf.logit(EXP_FORM + " + dev + pm", x).fit(disp=0, cov_type="cluster", cov_kwds={"groups": x.nfl_id})
    rows.append(dict(feature=f, n=len(x), beta_dev=fit.params["dev"], lo=fit.conf_int().loc["dev", 0], hi=fit.conf_int().loc["dev", 1],
                     p=fit.pvalues["dev"], beta_dev_with_pm=fit2.params["dev"], beta_pm=fit2.params["pm"], p_pm=fit2.pvalues["pm"]))
O2 = pd.DataFrame(rows); O2.to_csv(BTAB / "B2_O2_snap_level.csv", index=False); print(O2.round(4).to_string())

# ---- Block 3: Combine link ----
meas = ["wave_push", "mirror_push", "drop_peak_speed_z", "forty_peak_speed_z", "wave_peak_accel_z"]
rows = []
for f in SINGLE + ["depth_1p5", "peak_accel_05"]:
    for mname in meas:
        t = corr_test(posc(D[f]), posc(D[mname])); t.update(feature=f, measure=mname, family="primary" if f in SINGLE else "reference"); rows.append(t)
L = pd.DataFrame(rows); L["p_holm"] = np.nan; m = L.family == "primary"; L.loc[m, "p_holm"] = holm(L.loc[m, "p_perm"])
L.to_csv(BTAB / "B3_combine_link.csv", index=False); print(L.round(3).to_string())

# ---- O3 information value (cross-fitted, game halves) ----
if RUN_O3:
    form_oof = EXP_FORM
    from sklearn.model_selection import GroupKFold
    snaps = d.copy(); snaps["eta"] = np.nan
    for tr, te in GroupKFold(5).split(snaps, groups=snaps.nfl_id):
        fit = fit_expected(snaps.iloc[tr]); p = np.clip(fit.predict(snaps.iloc[te]), 1e-6, 1 - 1e-6)
        snaps.iloc[te, snaps.columns.get_loc("eta")] = np.log(p / (1 - p))
    snaps["ep"] = 1 / (1 + np.exp(-snaps.eta)); snaps["oe"] = snaps.y - snaps.ep
    games = snaps.groupby("nfl_id").game_id.unique()
    fl = [f for f in SINGLE + ["depth_1p5"]]
    res = {f: [] for f in fl}; base_ll = []
    ids = np.array(sorted(snaps.nfl_id.unique())); folds = np.array_split(rng.permutation(ids), 5)
    def cross_fit(B, cols):
        pred = np.zeros(len(B)); 
        for k in range(5):
            te = B.nfl_id.isin(folds[k]).values
            X = sm.add_constant(B.loc[~te, cols].to_numpy()); fit = sm.GLM(B.y[~te], X, family=sm.families.Binomial(), offset=B.eta[~te]).fit()
            pred[te] = fit.predict(sm.add_constant(B.loc[te, cols].to_numpy(), has_constant="add"), offset=B.eta[te])
        return logloss(B.y.to_numpy(), pred)
    for s in range(200):
        half = {p: set(rng.permutation(g)[: len(g) // 2]) for p, g in games.items()}
        isa = np.array([g in half[p] for g, p in zip(snaps.game_id, snaps.nfl_id)])
        A, B = snaps[isa], snaps[~isa].copy()
        poeA = A.groupby("nfl_id").oe.mean(); B["poeA"] = B.nfl_id.map(poeA)
        B = B.dropna(subset=["poeA"]).copy()
        ll0 = cross_fit(B, ["poeA"]); base_ll.append(ll0)
        for f in fl:
            fm = A.groupby("nfl_id")[f + "_r"].mean(); B["fA"] = B.nfl_id.map(fm); B["fA"] = (B.fA - B.fA.mean()) / B.fA.std()
            B2 = B.dropna(subset=["fA"])
            res[f].append(ll0 - cross_fit(B2, ["poeA", "fA"]) if len(B2) == len(B) else np.nan)
    O3 = pd.DataFrame({f: dict(mean_gain=float(np.nanmean(v)), share_positive=float(np.nanmean(np.array(v) > 0)), lo=float(np.nanpercentile(v, 2.5)), hi=float(np.nanpercentile(v, 97.5))) for f, v in res.items()}).T
    O3.to_csv(BTAB / "B2_O3_info_value.csv"); print(O3.round(6)); print("base ll", np.mean(base_ll))

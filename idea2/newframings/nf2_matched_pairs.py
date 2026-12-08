"""NF-2: matched-pair within-play design (same team, same snap). Pre-spec: docs/oline-new-framings-prespec.md"""
from nf_common import *
import json
from common import load_snaps
import statsmodels.api as sm

S = load_snaps()
pp = pd.read_parquet(CLEAN / "player_play.parquet", columns=KEYS + ["team_abbr"])
pl = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__players.parquet").set_index("nfl_id")
W = pd.read_parquet(ROOT / "data/processed/phase3/wave_player_scores.parquet")
D = pd.read_parquet(OUT / "combine_feats_long.parquet")
drop = D[D.drill_name == "PASS_RUSH_DROP"].set_index("nfl_id")
mir = pd.read_parquet(ROOT / "data/processed/phase3/wave_player_scores_mirror.parquet")
P = pd.DataFrame(index=pl.index); P["pos"] = pl.nfl_position; P["cls"] = pl.draft_year
P["wave"] = W[W.n_sub >= 2].push; P["mirror"] = mir[mir.n_sub >= 2].push; P["dropspeed"] = drop.peak_speed
P = P[P.pos.isin(["T", "G", "C"])]
grp = P.pos.astype(str) + P.cls.astype(str)
for c in ["wave", "mirror", "dropspeed"]:
    x = P[c]; P[c + "_z"] = (x - x.groupby(grp).transform("mean")) / x.groupby(grp).transform("std")   # position x class z
    P[c + "_z"] = (x - x.groupby(grp).transform("mean")) / x.std()      # centered within pos x class, scaled by overall SD
print(P[["wave_z", "mirror_z", "dropspeed_z"]].count())
S = S.merge(P[["pos", "cls", "wave_z", "mirror_z", "dropspeed_z"]], left_on="nfl_id", right_index=True, how="left")
S = S.merge(pp[KEYS + ["team_abbr"]].drop_duplicates(), on=KEYS, how="left", suffixes=("", "_pp"))
S["unit"] = S.game_id.astype(str) + "_" + S.play_id.astype(str) + "_" + S.team_abbr_pp.fillna(S.team_abbr).astype(str)
S = S[S.groupby("unit").nfl_id.transform("count") >= 2]
cols = ["unit", "nfl_id", "pressure_allowed", "peak_speed", "peak_accel_05", "retreat_depth", "wave_z", "mirror_z", "dropspeed_z", "pos", "combine_weight"]
A = S[cols]
pr = A.merge(A, on="unit", suffixes=("_a", "_b")); pr = pr[pr.nfl_id_a < pr.nfl_id_b].reset_index(drop=True)
print("pairs", len(pr), "players", len(set(pr.nfl_id_a) | set(pr.nfl_id_b)), "distinct player pairs", pr.groupby(["nfl_id_a", "nfl_id_b"]).ngroups)

def perm_fit(fn, exp_col, n=2000, seed=SEED):
    """Permute the player-level exposure within position x class; refit; two-sided p on |stat|."""
    rng = np.random.default_rng(seed); obs = fn(exp_col)
    base = P[exp_col].copy(); idx = P.groupby(P.pos.astype(str) + P.cls.astype(str)).indices
    stats = []
    for _ in range(n):
        perm = base.values.copy()
        for k, ix in idx.items():
            v = base.values[ix]; ok = ~np.isnan(v); vv = v[ok]; perm_v = rng.permutation(vv); tmp = v.copy(); tmp[ok] = perm_v; perm[ix] = tmp
        mp = dict(zip(P.index, perm)); stats.append(fn(None, mp))
    stats = np.array(stats)
    return obs, float((np.sum(np.abs(stats) >= abs(obs)) + 1) / (n + 1)), stats

def make_logit(pairs, same_pos=False, extra=False):
    d0 = pairs[pairs.pressure_allowed_a != pairs.pressure_allowed_b].copy()
    if same_pos: d0 = d0[d0.pos_a == d0.pos_b]
    y = (d0.pressure_allowed_a > d0.pressure_allowed_b).astype(int).values
    ia, ib = d0.nfl_id_a.values, d0.nfl_id_b.values
    pa = np.stack([(d0.pos_a == "T"), (d0.pos_a == "C")], 1).astype(float); pb = np.stack([(d0.pos_b == "T"), (d0.pos_b == "C")], 1).astype(float)
    def f(col, mp=None):
        if mp is None: mp = P[col].to_dict()
        dx = np.array([mp.get(a, np.nan) - mp.get(b, np.nan) for a, b in zip(ia, ib)])
        ok = ~np.isnan(dx)
        X = dx[ok, None] if not extra else np.c_[dx[ok], (pa - pb)[ok]]
        r = sm.Logit(y[ok], X).fit(disp=0); f.n = int(ok.sum()); f.ok = ok; f.res = r
        return float(r.params[0])
    return f, d0

res = {"pairs": int(len(pr)), "discordant": int((pr.pressure_allowed_a != pr.pressure_allowed_b).sum())}
# 2a primary
f, d0 = make_logit(pr); obs, p, _ = perm_fit(f, "wave_z", n=2000)
res["2a_primary_wave"] = {"coef_logodds_per_SD": obs, "n_discordant_pairs": f.n, "n_players": int(len(set(d0.nfl_id_a[f.ok]) | set(d0.nfl_id_b[f.ok]))), "distinct_pairs": int(d0[f.ok].groupby(["nfl_id_a", "nfl_id_b"]).ngroups), "p_perm": p}
# cluster bootstrap CI by player-pair
def boot(fn_builder, exp, B=300, **kw):
    rng = np.random.default_rng(SEED); f, d0 = fn_builder(**kw); f(exp); dd = d0[f.ok]
    keys = dd.groupby(["nfl_id_a", "nfl_id_b"]).indices; ks = list(keys); out = []
    mp = P[exp].to_dict()
    for _ in range(B):
        pick = rng.integers(0, len(ks), len(ks)); ix = np.concatenate([keys[ks[i]] for i in pick]); s = dd.iloc[ix]
        y = (s.pressure_allowed_a > s.pressure_allowed_b).astype(int).values
        dx = np.array([mp[a] - mp[b] for a, b in zip(s.nfl_id_a, s.nfl_id_b)])
        try: out.append(sm.Logit(y, dx[:, None]).fit(disp=0).params[0])
        except Exception: pass
    return [float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))]
res["2a_primary_wave"]["boot_pair_ci"] = boot(make_logit, "wave_z", pairs=pr)
print(res["2a_primary_wave"])
# 2a sensitivity: position-difference covariates
f2, _ = make_logit(pr, extra=True); res["2a_with_position_diff"] = {"coef": f2("wave_z")}
# 2b same-position
f3, d3 = make_logit(pr, same_pos=True); o3, p3, _ = perm_fit(f3, "wave_z", n=1000); res["2b_same_position"] = {"coef": o3, "n": f3.n, "p_perm": p3}
# mirror (secondary, extra variant)
f4, _ = make_logit(pr); o4, p4, _ = perm_fit(f4, "mirror_z", n=1000); res["2x_mirror"] = {"coef": o4, "n": f4.n, "p_perm": p4}
print({k: v for k, v in res.items() if k != "2a_primary_wave"})

# 2c / 2d movement, within-play differences
def make_ols(pairs, ycol):
    d0 = pairs.dropna(subset=[ycol + "_a", ycol + "_b"]).copy()
    dy = (d0[ycol + "_a"] - d0[ycol + "_b"]).values; ia, ib = d0.nfl_id_a.values, d0.nfl_id_b.values
    def f(col, mp=None):
        if mp is None: mp = P[col].to_dict()
        dx = np.array([mp.get(a, np.nan) - mp.get(b, np.nan) for a, b in zip(ia, ib)]); ok = ~np.isnan(dx)
        f.n = int(ok.sum()); f.npl = int(len(set(ia[ok]) | set(ib[ok]))); f.dpairs = int(len(set(zip(ia[ok], ib[ok]))))
        return float((dx[ok] @ dy[ok]) / (dx[ok] @ dx[ok]))
    return f
mv = {}
for yc, xc, tag, nperm in [("peak_speed", "dropspeed_z", "2c_PRIMARY_peak_speed~drop_peak_speed", 2000),
                           ("peak_accel_05", "wave_z", "2d_peak_accel_05~wave", 500), ("retreat_depth", "dropspeed_z", "2d_retreat_depth~drop_peak_speed", 500),
                           ("peak_speed", "wave_z", "2d_peak_speed~wave", 500), ("peak_accel_05", "dropspeed_z", "2d_peak_accel_05~drop_peak_speed", 500)]:
    f = make_ols(pr, yc); obs, p, _ = perm_fit(f, xc, n=nperm)
    # SD of the outcome difference for scale
    sd = float((pr[yc + "_a"] - pr[yc + "_b"]).std())
    mv[tag] = {"slope_per_SD_of_x": obs, "sd_of_pair_diff_y": sd, "n_pairs": f.n, "n_players": f.npl, "distinct_pairs": f.dpairs, "p_perm": p}
    print(tag, mv[tag])
res["movement"] = mv
json.dump(res, open(TABLES / "NF2_matched_pairs.json", "w"), indent=1)

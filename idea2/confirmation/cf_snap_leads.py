"""L3 (wave push-off, snap-level one-stage logistic) and L4 (draft capital): out-of-sample log-loss improvement.
Designs: S-LOCO, S-ROLL, S-SEASON (snap-level analog), S-RAND. Primary: S-LOCO."""
import pickle, json, sys, multiprocessing as mp
from cf_common import *

NP_LOCO, NP_RAND = 1000, 300
f = snaps().reset_index(drop=True)
Xb = np.asarray(dmatrix(EXP_FORM.split("~")[1], f))                  # spline(4) + rush + position + weight (+ intercept)
yv = f.y.to_numpy(float); pid_all = f.nfl_id.to_numpy(); cls_all = f.cls.to_numpy(); season_all = f.season.to_numpy()
C3 = np.column_stack([(cls_all == c).astype(float) for c in CLASSES])
player_info = f.groupby("nfl_id").agg(cls=("cls", "first"), pos=("nfl_position", "first"), n=("y", "size"))
W = pd.read_parquet(OUT / "wave_player_scores.parquet"); W = W[W.n_sub >= 2].copy(); W["cls"] = W.index.map(player_info.cls)
fo = pickle.load(open(CF / "folds.pkl", "rb")); folds = fo["folds"]; elig_s = fo["elig_s"]

# ---- predictors (no outcomes used)
cnt = player_info.n
sampL3 = W.index[W.index.map(cnt).to_numpy() >= 30]
W = W.loc[sampL3]; zL3 = W.push_c - W.groupby("cls").push_c.transform("mean")      # class-centered
zL3 = (zL3 - zL3.mean()) / zL3.std()
pick = PL.draft_overall_pick.dropna()
sampL4 = [i for i in player_info.index if i in pick.index]
zL4 = np.log(pick.loc[sampL4]); zL4 = (zL4 - zL4.mean()) / zL4.std()
LEADS = {"L3": dict(z=zL3, strata=lambda ids: (player_info.loc[ids, "cls"].astype(str) + player_info.loc[ids, "pos"]).to_numpy(), sign=-1),
         "L4": dict(z=zL4, strata=lambda ids: player_info.loc[ids, "pos"].to_numpy(), sign=+1)}
for k, v in LEADS.items(): print(k, "players", len(v["z"]))
uid = {i: j for j, i in enumerate(player_info.index)}
pj_all = np.array([uid[i] for i in pid_all])


def build_fold(lead, train_ids, test_ids, train_mask=None, test_mask=None):
    ids = set(LEADS[lead]["z"].index)
    tr = np.isin(pid_all, [i for i in train_ids if i in ids]); te = np.isin(pid_all, [i for i in test_ids if i in ids])
    if train_mask is not None: tr &= train_mask
    if test_mask is not None: te &= test_mask
    return np.flatnonzero(tr).astype(np.int32), np.flatnonzero(te).astype(np.int32)


def fold_improve(zarr_by_player, tr, te):
    """Log-loss improvement per held-out snap and total held-out snaps. zarr_by_player: array over player_info order."""
    tcls = sorted(set(cls_all[tr])); cols = [CLASSES.index(c) for c in tcls[1:]]
    Xtr = np.column_stack([Xb[tr], C3[tr][:, cols]]); Xte = np.column_stack([Xb[te], C3[te][:, cols]])
    ytr, yte = yv[tr], yv[te]
    b0 = logit_irls(Xtr, ytr)
    z_tr = zarr_by_player[pj_all[tr]]; z_te = zarr_by_player[pj_all[te]]
    b1 = logit_irls(np.column_stack([Xtr, z_tr]), ytr, beta0=np.append(b0, 0.0))
    e0 = Xte @ b0; e1 = Xte @ b1[:-1] + z_te * b1[-1]
    new = ~np.isin(cls_all[te], tcls)
    for c in set(cls_all[te][new]):                       # class intercept not learnable from training classes
        m = cls_all[te] == c
        e0[m] += intercept_shift(e0[m], yte[m]); e1[m] += intercept_shift(e1[m], yte[m])
    l0, l1 = ll_vec(yte, e0), ll_vec(yte, e1)
    by_cls = {int(c): float((l0[cls_all[te] == c].mean() - l1[cls_all[te] == c].mean())) for c in set(cls_all[te])}
    return float(l0.sum() - l1.sum()), len(te), float(b1[-1]), by_cls


def zarr_from(lead, zseries):
    a = np.zeros(len(player_info)); a[[uid[i] for i in zseries.index]] = zseries.to_numpy(); return a


def perm_z(lead, rng):
    z = LEADS[lead]["z"]; strata = LEADS[lead]["strata"](list(z.index)); out = np.array(z.to_numpy())
    for s in np.unique(strata):
        g = np.flatnonzero(strata == s); out[g] = rng.permutation(z.to_numpy()[g])
    return pd.Series(out, index=z.index)


# fold definitions (indices into f)
FD = {}
for lead in LEADS:
    FD[lead] = {"LOCO": [], "ROLL": [], "SEASON": [], "RAND": []}
    allp = list(player_info.index)
    for c in CLASSES:
        tr_ids = player_info.index[player_info.cls != c]; te_ids = player_info.index[player_info.cls == c]
        FD[lead]["LOCO"].append(build_fold(lead, tr_ids, te_ids))
    for trc, tec in [([2023], 2024), ([2023, 2024], 2025)]:
        FD[lead]["ROLL"].append(build_fold(lead, player_info.index[player_info.cls.isin(trc)], player_info.index[player_info.cls == tec]))
    sm = [i for i in allp if i in elig_s]
    FD[lead]["SEASON"].append(build_fold(lead, sm, sm, season_all <= 2024, season_all == 2025))
    for k in folds:
        if k[0] == "RAND": FD[lead]["RAND"].append(build_fold(lead, folds[k][3], folds[k][4]))


def stat(lead, design, zarr):
    res = [fold_improve(zarr, tr, te) for tr, te in FD[lead][design] if len(tr) > 500 and len(te) > 200]
    if design == "RAND": return float(np.mean([r[0] / r[1] for r in res])), res
    return float(sum(r[0] for r in res) / sum(r[1] for r in res)), res


def _perm_task(args):
    lead, design, seed = args
    z = perm_z(lead, np.random.default_rng(seed)); return stat(lead, design, zarr_from(lead, z))[0]


if __name__ == "__main__":
    # sanity: IRLS vs statsmodels on the full sample for L3 (class FE, uncentered z as in the original run)
    import statsmodels.api as sm
    z = LEADS["L3"]["z"]; idx = np.flatnonzero(np.isin(pid_all, list(z.index)))
    Xs = np.column_stack([Xb[idx], C3[idx][:, 1:], zarr_from("L3", z)[pj_all[idx]]])
    m = sm.GLM(yv[idx], Xs, family=sm.families.Binomial()).fit(); b = logit_irls(Xs, yv[idx])
    print("full-sample L3 coef per SD (statsmodels, irls):", round(m.params[-1], 4), round(b[-1], 4), "snaps", len(idx))
    zz = LEADS["L4"]["z"]; idx4 = np.flatnonzero(np.isin(pid_all, list(zz.index)))
    X4 = np.column_stack([Xb[idx4], C3[idx4][:, 1:], zarr_from("L4", zz)[pj_all[idx4]]])
    m4 = sm.GLM(yv[idx4], X4, family=sm.families.Binomial()).fit(); print("full-sample L4 coef per SD:", round(m4.params[-1], 4), "snaps", len(idx4))
    R = {"_full_sample": {"L3_coef_per_sd": float(m.params[-1]), "L3_snaps": int(len(idx)), "L3_players": int(len(z)), "L4_coef_per_sd": float(m4.params[-1]),
                          "L4_snaps": int(len(idx4)), "L4_players": int(len(zz))}}
    ctx = mp.get_context("fork")
    with ctx.Pool(4) as pool:
        for lead in LEADS:
            R[lead] = {}
            za = zarr_from(lead, LEADS[lead]["z"])
            for design in ["LOCO", "ROLL", "SEASON", "RAND"]:
                npm = NP_RAND if design == "RAND" else NP_LOCO
                obs, res = stat(lead, design, za)
                rng = np.random.default_rng(SEED + 7 + hash((lead, design)) % 1000)
                null = np.array(pool.map(_perm_task, [(lead, design, int(s)) for s in rng.integers(0, 2**31 - 1, npm)], chunksize=4))
                one_sided = (1 + (null >= obs).sum()) / (npm + 1)
                out = dict(design=design, lead=lead, improvement_per_snap=obs, improvement_e4=obs * 1e4, null_mean_e4=float(null.mean() * 1e4),
                           null_p95_e4=float(np.percentile(null, 95) * 1e4), p_one_sided=float(one_sided), n_perm=npm, n_folds=len(res))
                if design != "RAND":
                    out["folds"] = [dict(improve_e4=r[0] / r[1] * 1e4, n_test=r[1], coef_train=r[2], by_class_e4={c: v * 1e4 for c, v in r[3].items()}) for r in res]
                else:
                    imps = np.array([r[0] / r[1] for r in res]); out["share_splits_positive"] = float((imps > 0).mean())
                    out["median_split_e4"] = float(np.median(imps) * 1e4)
                    out["coef_train_mean"] = float(np.mean([r[2] for r in res]))
                R[lead][design] = out
                print(lead, design, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in out.items() if k != "folds"})
                for fo_ in out.get("folds", []): print("    ", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in fo_.items()})
    json.dump(R, open(TAB / "snap_leads.json", "w"), indent=1, default=float)

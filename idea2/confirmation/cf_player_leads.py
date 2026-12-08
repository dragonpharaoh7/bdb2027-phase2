"""L1 and L2 (player-level leads): out-of-sample tests under S-LOCO, S-ROLL, S-SEASON, S-RAND.
Primary statistic: pooled out-of-sample R^2 (Amendment 1). Permutation of the wave predictor within class x position."""
import pickle, json, sys
from cf_common import *

NP_LOCO, NP_RAND = 5000, 5000
D = player_table()
S = D[(D.n_sub >= 2)].copy()                      # 50 players, fixed attribute (no outcome used)
S_ids = S.index.tolist(); N = len(S_ids); jpos = {i: j for j, i in enumerate(S_ids)}
fo = pickle.load(open(CF / "folds.pkl", "rb")); folds = fo["folds"]
print("sample", N)


def design(rows, cls_dummies=True):
    d = S.iloc[rows]
    Z = [np.ones(len(d))]
    if cls_dummies and d.cls.nunique() > 1:
        Z += [(d.cls == c).astype(float).to_numpy() for c in sorted(d.cls.unique())[1:]]
    if d.position.nunique() > 1:
        Z += [(d.position == p).astype(float).to_numpy() for p in sorted(d.position.unique())[1:]]
    Z.append(d.weight.to_numpy(float) - d.weight.mean())
    Z = np.column_stack(Z)
    return np.eye(len(d)) - Z @ np.linalg.pinv(Z)


def prep(fold, lead, excl=()):
    otr, ote, par, tr_ids, te_ids = fold
    jtr = np.array([jpos[i] for i in S_ids if i in otr.index and i in set(tr_ids) and i not in excl])
    jte = np.array([jpos[i] for i in S_ids if i in ote.index and i in set(te_ids) and i not in excl])
    if len(jtr) < 8 or len(jte) < 5: return None
    ytr = otr.reindex([S_ids[j] for j in jtr]).to_numpy(); yte = ote.reindex([S_ids[j] for j in jte]).to_numpy()
    o = dict(jtr=jtr, jte=jte, ytr=ytr, yte=yte)
    if lead == "L2":
        o["Mtr"] = design(jtr); o["Mte"] = design(jte)
        o["ytr"] = o["Mtr"] @ ytr; o["yte"] = o["Mte"] @ yte
    return o


def evaluate(X, preps, lead, keep=False):
    """X: (P, N) predictor matrix in S order. Returns pooled R2 (P,), plus details if keep."""
    sse = np.zeros(X.shape[0]); sst = np.zeros(X.shape[0]); det = []
    for p in preps:
        xtr, xte = X[:, p["jtr"]], X[:, p["jte"]]
        if lead == "L2":
            xtr, xte = xtr @ p["Mtr"].T, xte @ p["Mte"].T
            b = (xtr * p["ytr"]).sum(1) / (xtr * xtr).sum(1); pred = b[:, None] * xte; base = 0.0
        else:
            xm = xtr.mean(1, keepdims=True); yb = p["ytr"].mean()
            b = ((xtr - xm) * (p["ytr"] - yb)).sum(1) / ((xtr - xm) ** 2).sum(1)
            pred = yb + b[:, None] * (xte - xm); base = yb
        sse += ((p["yte"] - pred) ** 2).sum(1); sst += np.broadcast_to(((p["yte"] - base) ** 2).sum(), sst.shape)
        if keep:
            r = np.corrcoef(xte[0], p["yte"])[0, 1]
            det.append(dict(n_train=len(p["jtr"]), n_test=len(p["jte"]), slope_train=float(b[0]), r_heldout_x_y=float(r),
                            r2_fold=float(1 - ((p["yte"] - pred[0]) ** 2).sum() / ((p["yte"] - base) ** 2).sum()),
                            pred=pred[0], y=p["yte"]))
    r2 = 1 - sse / sst
    return (r2, det) if keep else r2


def perm_matrix(n_perm, rng, x):
    strata = (S.cls.astype(str) + S.position.astype(str)).to_numpy()
    groups = [np.flatnonzero(strata == s) for s in np.unique(strata)]
    out = np.empty((n_perm, N)); xv = x.to_numpy()
    for k in range(n_perm):
        for g in groups: out[k, g] = rng.permutation(xv[g])
    return out


def run_design(name, keys, lead, xcol, rng, n_perm, rand=False):
    preps_list = [prep(folds[k], lead) for k in keys]
    preps_list = [p for p in preps_list if p is not None]
    x = S[xcol]
    Xp = perm_matrix(n_perm, rng, x)
    if rand:
        # mean of per-split R2, over splits
        obs = np.mean([evaluate(x.to_numpy()[None, :], [p], lead)[0] for p in preps_list])
        null = np.zeros(n_perm)
        for p in preps_list: null += evaluate(Xp, [p], lead)
        null /= len(preps_list)
        det = None
    else:
        r2, det = evaluate(x.to_numpy()[None, :], preps_list, lead, keep=True)
        obs = float(r2[0]); null = evaluate(Xp, preps_list, lead)
    pval = float((1 + (null >= obs).sum()) / (n_perm + 1))
    out = dict(design=name, lead=lead, stat_r2=float(obs), null_mean=float(null.mean()), null_p95=float(np.percentile(null, 95)), p_one_sided=pval, n_perm=n_perm,
               n_folds=len(preps_list))
    if det:
        out["folds"] = [{k: v for k, v in d.items() if k not in ("pred", "y")} for d in det]
        pr = np.concatenate([d["pred"] for d in det]); yy = np.concatenate([d["y"] for d in det])
        out["pooled_r_pred_y"] = float(np.corrcoef(pr, yy)[0, 1])
        out["n_sign_expected_negative_r"] = int(sum(d["r_heldout_x_y"] < 0 for d in det))
    return out


def main():
    R = {}
    rng = np.random.default_rng(SEED + 1)
    for lead, xcol in [("L1", "push_c"), ("L2", "push")]:
        R[lead] = {}
        R[lead]["LOCO"] = run_design("LOCO", [("LOCO", c) for c in CLASSES], lead, xcol, rng, NP_LOCO)
        R[lead]["ROLL"] = run_design("ROLL", [k for k in folds if k[0] == "ROLL"], lead, xcol, rng, NP_LOCO)
        R[lead]["SEASON"] = run_design("SEASON", [("SEASON", "early_to_2025")], lead, xcol, rng, NP_LOCO)
        R[lead]["RAND"] = run_design("RAND", [k for k in folds if k[0] == "RAND"], lead, xcol, rng, NP_RAND, rand=True)
        for d, v in R[lead].items():
            print(lead, d, {k: (round(x, 4) if isinstance(x, float) else x) for k, x in v.items() if k != "folds"})
            for fo_ in v.get("folds", []): print("    ", {k: round(x, 3) if isinstance(x, float) else x for k, x in fo_.items()})
    json.dump(R, open(TAB / "player_leads.json", "w"), indent=1, default=float)


if __name__ == "__main__":
    main()

"""Shared helpers for the OL outcomes / units / Combine-framings thread.
Pre-spec: docs/oline-outcomes-prespec.md. Run scripts from the repo root, e.g.
    python idea2/outcomes/a_context.py
"""
import sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
import scipy.sparse as sp
from scipy.optimize import minimize
import patsy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "phase3"))
from common import (ROOT, CLEAN, PQ, TABLES, FIG, SEED, IU_RED, INK, MUTED, RULE,  # noqa: E402
                    load_snaps, logloss, spearman_brown, fisher_ci)
warnings.filterwarnings("ignore")
OT = ROOT / "docs" / "outcomes_tables"; OT.mkdir(parents=True, exist_ok=True)
OF = ROOT / "figures" / "outcomes"; OF.mkdir(parents=True, exist_ok=True)

CONTEXT = ("bs(dbc, df=4, lower_bound=0, upper_bound=6) + rush + C(nfl_position) + shotgun"
           " + C(down) + log_ytg + C(man_zone) + C(season) + C(exp)")
FEATURES = ["combine_weight", "combine_height", "arm_length", "wing_span", "hand_size",
            "ten_yd_split", "forty", "vertical", "broad_jump", "three_cone", "short_shuttle",
            "bench_reps", "ngs_athleticism_score"]
OUTCOMES = {"Y1_pressure": "binary", "Y2_peakprob": "gauss", "Y3_fast": "binary",
            "Y4_late": "binary", "Y5_sack": "binary", "Y6_hurry": "binary"}


def build() -> pd.DataFrame:
    f = load_snaps()
    pp = pd.read_parquet(CLEAN / "player_play.parquet", columns=[
        "game_id", "play_id", "nfl_id", "sack_allowed", "yards_to_go", "down", "offense_formation",
        "team_coverage_man_zone", "possession_team"])
    f = f.merge(pp, on=["game_id", "play_id", "nfl_id"], how="left")
    g = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__games.parquet",
                        columns=["game_id", "home_team_abbr", "visitor_team_abbr"])
    f = f.merge(g, on="game_id", how="left")
    f["opp"] = np.where(f.team_abbr == f.home_team_abbr, f.visitor_team_abbr, f.home_team_abbr)
    pl = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__players.parquet",
                         columns=["nfl_id", "display_name", "draft_year", "draft_overall_pick", "draft_round"])
    f = f.merge(pl, on="nfl_id", how="left")
    cr = pd.read_parquet(PQ / "nfl-big-data-bowl-2027__combine_results.parquet").drop(columns=["draft_year", "combine_weight"])
    f = f.merge(cr, on="nfl_id", how="left")
    f["exp"] = (f.season - f.draft_year).clip(0, 2).astype(int).astype(str)
    f["shotgun"] = f.offense_formation.isin(["SHOTGUN", "EMPTY", "PISTOL"]).astype(int)
    f["log_ytg"] = np.log(f.yards_to_go.clip(1, 30))
    f["man_zone"] = f.team_coverage_man_zone.fillna("ZONE_COVERAGE")
    f["down"] = f.down.astype(int).clip(1, 4)
    f["season"] = f.season.astype(int)
    f["off_ts"] = f.team_abbr + f.season.astype(str)
    f["def_ts"] = f.opp + f.season.astype(str)
    p = f.pressure_allowed.astype(int)
    ttp = f.time_to_pressure_allowed
    f["Y1_pressure"] = p
    f["Y3_fast"] = ((p == 1) & (ttp <= 2.5)).astype(int)
    f["Y4_late"] = ((p == 1) & (ttp > 2.5)).astype(int)
    f["Y5_sack"] = (f.sack_allowed.fillna(0) > 0).astype(int)
    f["Y6_hurry"] = ((p == 1) & (f.Y5_sack == 0)).astype(int)
    pk = f.peak_pressure_probability_allowed.clip(0.01, 0.99)
    f["Y2_peakprob"] = np.log(pk / (1 - pk))
    return f.reset_index(drop=True)


def zscore_features(f: pd.DataFrame, cols=FEATURES) -> pd.DataFrame:
    pt = f.drop_duplicates("nfl_id")
    for c in cols:
        mu, sd = pt[c].mean(), pt[c].std()
        f["z_" + c] = (f[c] - mu) / sd
    return f


def _blocks(f, groups):
    mats, sizes, names = [], [], []
    for g in groups:
        codes, uniq = pd.factorize(f[g])
        mats.append(sp.csr_matrix((np.ones(len(f)), (np.arange(len(f)), codes)), shape=(len(f), len(uniq))))
        sizes.append(len(uniq)); names.append(list(uniq))
    return mats, sizes, names


class GLMM:
    """Penalized IRLS (Laplace) for y ~ X b + sum_k Z_k u_k, u_k ~ N(0, tau_k^2). binomial or gaussian."""
    def __init__(self, X, y, f, groups, family="binary", fixed_names=None):
        self.X = np.asarray(X, float); self.y = np.asarray(y, float); self.fam = family
        self.mats, self.sizes, self.gnames = _blocks(f, groups)
        self.Z = sp.hstack(self.mats).tocsr(); self.p = self.X.shape[1]
        self.C = sp.hstack([sp.csr_matrix(self.X), self.Z]).tocsr()
        self.fixed_names = fixed_names; self.groups = groups; self.n = len(y); self.off = np.zeros(len(y))

    def _D(self, tau):
        d = np.concatenate([np.full(s, 1 / t ** 2) for s, t in zip(self.sizes, tau)])
        return np.concatenate([np.zeros(self.p) + 1e-8, d])

    def fit(self, tau, sigma=1.0, theta0=None, maxit=40):
        D = self._D(tau); th = np.zeros(self.C.shape[1]) if theta0 is None else theta0.copy()
        for _ in range(maxit):
            eta = self.C @ th + self.off
            if self.fam == "binary":
                mu = 1 / (1 + np.exp(-eta)); w = np.clip(mu * (1 - mu), 1e-6, None); z = (eta - self.off) + (self.y - mu) / w
            else:
                w = np.full(self.n, 1 / sigma ** 2); z = self.y - self.off
            A = (self.C.T @ sp.diags(w) @ self.C).toarray() + np.diag(D)
            b = self.C.T @ (w * z)
            new = np.linalg.solve(A, b)
            if np.max(np.abs(new - th)) < 1e-7: th = new; break
            th = new
        eta = self.C @ th + self.off
        if self.fam == "binary":
            mu = 1 / (1 + np.exp(-eta)); w = np.clip(mu * (1 - mu), 1e-6, None)
            ll = np.sum(self.y * eta - np.log1p(np.exp(eta)))
        else:
            w = np.full(self.n, 1 / sigma ** 2); r = self.y - eta
            ll = -0.5 * np.sum(r ** 2) / sigma ** 2 - self.n * np.log(sigma)
        A = (self.C.T @ sp.diags(w) @ self.C).toarray() + np.diag(D)
        self.theta, self.A, self.ll, self.tau, self.sigma = th, A, ll, np.asarray(tau), sigma
        u = th[self.p:]; q = len(u)
        Au = A[self.p:, self.p:]
        _, logdet = np.linalg.slogdet(Au)
        logtau = sum(s * 2 * np.log(t) for s, t in zip(self.sizes, tau))
        self.lml = ll - 0.5 * np.sum(D[self.p:] * u ** 2) - 0.5 * logtau - 0.5 * logdet
        return self

    def optimize(self, tau0=None, sigma0=1.0, maxiter=60):
        """Maximize the Laplace marginal likelihood over log-SDs (and log sigma if Gaussian). Multi-start L-BFGS-B
        (a first Nelder-Mead version stalled at the boundary for Y2, see docs/oline-outcomes-log.md)."""
        k = len(self.groups); gauss = self.fam == "gauss"
        state = {"th": None}
        def nll(x):
            t = np.exp(x[:k]); s = np.exp(x[k]) if gauss else 1.0
            self.fit(t, s, state["th"]); state["th"] = self.theta
            return -self.lml
        best = None
        starts = [np.full(k, 0.3), np.full(k, 0.08)] if tau0 is None else [np.asarray(tau0)]
        for st in starts:
            x0 = np.log(np.r_[st, [sigma0] if gauss else []]); state["th"] = None
            bnds = [(-7, 1.5)] * k + ([(-3, 3)] if gauss else [])
            r = minimize(nll, x0, method="L-BFGS-B", bounds=bnds, options=dict(maxiter=maxiter, ftol=1e-9, eps=1e-3))
            if best is None or r.fun < best.fun: best = r
        t = np.exp(best.x[:k]); s = np.exp(best.x[k]) if gauss else 1.0
        self.fit(t, s, None); return self

    def coef(self, name):
        i = self.fixed_names.index(name); cov = np.linalg.inv(self.A)
        return self.theta[i], np.sqrt(cov[i, i])

    def re(self, group):
        o = self.p + sum(self.sizes[: self.groups.index(group)])
        k = self.groups.index(group)
        cov = np.linalg.inv(self.A)[o:o + self.sizes[k], o:o + self.sizes[k]]
        return pd.DataFrame({"u": self.theta[o:o + self.sizes[k]], "se": np.sqrt(np.diag(cov))},
                            index=self.gnames[k])


def design(f, extra=(), context=CONTEXT):
    """Fixed-effect matrix: context + extra columns. Returns (X, names)."""
    dm = patsy.dmatrix(context + (" + " + " + ".join(extra) if extra else ""), f, return_type="dataframe")
    return dm.values, list(dm.columns)


G3 = ["nfl_id", "off_ts", "def_ts"]


def fit_one(f, outcome, feats, groups=G3, context=CONTEXT, tau=None, extra_cols=()):
    """Fit hierarchical model with player-level feature columns `feats` (z_ names). Drops players with NA.
    Returns a dict with per-feature beta/se/z/p and n. tau=None re-estimates variance components."""
    from scipy import stats
    d = f.dropna(subset=list(feats) + [outcome]).reset_index(drop=True)
    X, names = design(d, list(feats) + list(extra_cols), context)
    fam = OUTCOMES.get(outcome, "binary")
    m = GLMM(X, d[outcome], d, groups, fam, names)
    if tau is None:
        w = warm_start(outcome) if list(groups) == G3 else None
        if w is not None: m.optimize(tau0=w[0], sigma0=w[1], maxiter=12)   # warm start from the null-model SDs (A_context.json)
        else: m.optimize()
    else: m.fit(np.asarray(tau), 1.0)
    out = dict(outcome=outcome, n_players=int(d.nfl_id.nunique()), n_snaps=len(d), tau=list(map(float, m.tau)))
    for c in list(feats) + list(extra_cols):
        b, se = m.coef(c); z = b / se
        out[c] = dict(beta=float(b), se=float(se), z=float(z), p=float(2 * stats.norm.sf(abs(z))))
    return out, m, d


def bh(p):
    p = np.asarray(p); o = np.argsort(p); n = len(p); q = np.empty(n)
    r = p[o] * n / (np.arange(n) + 1); r = np.minimum.accumulate(r[::-1])[::-1]; q[o] = np.minimum(r, 1)
    return q


def add_composites(f):
    """Player-level composites: PC1 of size (5 measures), PC1 of speed/power (40, 10-yd, vertical, broad; complete cases)."""
    from sklearn.decomposition import PCA
    pt = f.drop_duplicates("nfl_id").set_index("nfl_id")
    size = pt[["combine_height", "combine_weight", "arm_length", "wing_span", "hand_size"]]
    zs = ((size - size.mean()) / size.std()).values
    pc = PCA(1).fit(zs); sz = pd.Series(pc.transform(zs)[:, 0], index=pt.index)
    if sz.corr(pt.combine_weight) < 0: sz = -sz
    spd = pt[["forty", "ten_yd_split", "vertical", "broad_jump"]].dropna()
    S = pd.DataFrame({"a": -spd.forty, "b": -spd.ten_yd_split, "c": spd.vertical, "d": spd.broad_jump}); S = (S - S.mean()) / S.std()
    pc2 = PCA(1).fit(S.values); sp_ = pd.Series(pc2.transform(S.values)[:, 0], index=S.index)
    if sp_.corr(S.a) < 0: sp_ = -sp_
    f["z_pc_size"] = f.nfl_id.map((sz - sz.mean()) / sz.std()); f["z_pc_speed"] = f.nfl_id.map((sp_ - sp_.mean()) / sp_.std())
    return f, dict(size_var_share=float(pc.explained_variance_ratio_[0]), speed_var_share=float(pc2.explained_variance_ratio_[0]), speed_n_players=int(len(sp_)))


def warm_start(outcome):
    import json
    p = OT / "A_context.json"
    if not p.exists(): return None
    for r in json.load(open(p))["variance_components"]:
        if r["o"] == outcome and len(r["groups"]) == 3: return np.maximum(r["tau"], 0.02), r["sigma"]
    return None

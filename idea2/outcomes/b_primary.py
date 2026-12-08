"""P1 (the one primary test): z(NGS athleticism score) -> Y1 pressure, hierarchical logit.
Fast Laplace fit, then full Bayes (PyMC NUTS) to check they agree. Prespec: Primary."""
import json, sys
from oc_common import *
f = zscore_features(build()); R = {}
EX = ["z_ngs_athleticism_score"]
X, names = design(f, EX)
m = GLMM(X, f.Y1_pressure, f, ["nfl_id", "off_ts", "def_ts"], "binary", names).optimize()
b, se = m.coef(EX[0]); R["laplace"] = dict(beta=b, se=se, lo=b - 1.96 * se, hi=b + 1.96 * se, tau=list(m.tau), n_players=int(f.nfl_id.nunique()), n_snaps=len(f))
print("Laplace", R["laplace"])
# without any hierarchy beyond player (naive logit with the same context)
import statsmodels.api as sm
nm = sm.GLM(f.Y1_pressure, X, family=sm.families.Binomial()).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(f.nfl_id)[0]})
i = names.index(EX[0]); R["flat_logit_cluster_player"] = dict(beta=nm.params.iloc[i], se=nm.bse.iloc[i])
print("flat", R["flat_logit_cluster_player"])
if "--bayes" in sys.argv:
    import pymc as pm, arviz as az
    pi, pu = pd.factorize(f.nfl_id); oi, ou = pd.factorize(f.off_ts); di, du = pd.factorize(f.def_ts)
    with pm.Model():
        beta = pm.Normal("beta", 0, [2.0] * (X.shape[1] - 1) + [1.5], shape=X.shape[1])
        tp, to, td = [pm.HalfNormal(n, 0.5) for n in ("tau_p", "tau_o", "tau_d")]
        zp, zo, zd = pm.Normal("zp", 0, 1, shape=len(pu)), pm.Normal("zo", 0, 1, shape=len(ou)), pm.Normal("zd", 0, 1, shape=len(du))
        eta = pm.math.dot(X, beta) + (tp * zp)[pi] + (to * zo)[oi] + (td * zd)[di]
        pm.Bernoulli("y", logit_p=eta, observed=f.Y1_pressure.values)
        idata = pm.sample(1000, tune=1000, chains=4, cores=4, random_seed=SEED, target_accept=0.9, progressbar=False)
    s = az.summary(idata, var_names=["tau_p", "tau_o", "tau_d"])
    bb = idata.posterior["beta"].values[..., i].ravel()
    R["bayes"] = dict(mean=float(bb.mean()), sd=float(bb.std()), lo=float(np.quantile(bb, .025)), hi=float(np.quantile(bb, .975)),
                      p_neg=float((bb < 0).mean()), tau_mean=s["mean"].to_dict(), rhat_max=float(s["r_hat"].max()),
                      rhat_beta=float(az.rhat(idata, var_names=["beta"])["beta"].max()))
    print("Bayes", R["bayes"])
json.dump(R, open(OT / "B_primary.json", "w"), indent=1, default=float)

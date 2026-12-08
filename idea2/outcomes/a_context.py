"""A: does a richer context model beat the Phase 3 expected model? Variance components per outcome. Prespec: Model family."""
import json
from oc_common import *
import statsmodels.formula.api as smf
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupKFold
f = build(); R = {"n": len(f), "players": int(f.nfl_id.nunique())}
forms = {"M0_phase3": "Y1_pressure ~ bs(dbc, df=4, lower_bound=0, upper_bound=6) + rush + nfl_position + combine_weight",
         "M1_context": "Y1_pressure ~ " + CONTEXT}
cv = {k: np.zeros(len(f)) for k in forms}
for tr, te in GroupKFold(5).split(f, groups=f.nfl_id):
    for k, fm in forms.items():
        cv[k][te] = smf.logit(fm, f.iloc[tr]).fit(disp=0).predict(f.iloc[te])
R["cv"] = {k: dict(logloss=logloss(f.Y1_pressure, p), auc=roc_auc_score(f.Y1_pressure, p)) for k, p in cv.items()}
R["cv"]["null"] = dict(logloss=logloss(f.Y1_pressure, np.full(len(f), f.Y1_pressure.mean())))
print(R["cv"])
# variance components, all outcomes (parallel)
from joblib import Parallel, delayed
X, names = design(f)
def vcfit(o, fam, g):
    m = GLMM(X, f[o], f, g, fam, names).optimize()
    return dict(o=o, groups=g, tau=list(map(float, m.tau)), sigma=float(m.sigma), lml=float(m.lml), rate=float(f[o].mean()))
G3 = ["nfl_id", "off_ts", "def_ts"]
jobs = [(o, fam, G3) for o, fam in OUTCOMES.items()] + [("Y1_pressure", "binary", g) for g in (["nfl_id"], ["nfl_id", "off_ts"], ["nfl_id", "def_ts"])]
res = Parallel(n_jobs=4)(delayed(vcfit)(*j) for j in jobs)
R["variance_components"] = res
for r in res: print(r)
json.dump(R, open(OT / "A_context.json", "w"), indent=1, default=float)

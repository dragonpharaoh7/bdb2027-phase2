"""E1: 13 Combine features x 6 outcomes (78 tests), BH within the family. E2: two composites on Y1, Y2. Prespec: Exploratory families."""
import json
from oc_common import *
from joblib import Parallel, delayed
f = zscore_features(build())
f, comp = add_composites(f)
print(comp)
jobs = [(o, ["z_" + c]) for o in OUTCOMES for c in FEATURES] + [(o, [c]) for o in ["Y1_pressure", "Y2_peakprob"] for c in ["z_pc_size", "z_pc_speed"]]
def run(o, feats):
    r, _, _ = fit_one(f, o, feats); return r
res = Parallel(n_jobs=4)(delayed(run)(o, fe) for o, fe in jobs)
rows = []
for (o, fe), r in zip(jobs, res):
    c = fe[0]; rows.append(dict(outcome=o, feature=c.replace("z_", ""), n_players=r["n_players"], n_snaps=r["n_snaps"], **r[c]))
T = pd.DataFrame(rows)
fam = T.feature.isin(FEATURES)
T["q_bh"] = np.nan; T.loc[fam, "q_bh"] = bh(T.loc[fam, "p"].values)
T.round(4).to_csv(OT / "C_family.csv", index=False)
json.dump(comp, open(OT / "C_composites.json", "w"))
print(T.sort_values("p").head(15).round(4).to_string())
print("min q", T.q_bh.min(), "n p<.05", (T[fam].p < .05).sum(), "of", fam.sum())

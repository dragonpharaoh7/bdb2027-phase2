"""What could this design have detected? Minimum detectable effect (80% power, alpha .05) per outcome and the implied latent correlation between a Combine z-score and the player effect.
Derived from the E1 family standard errors and the null-model player SDs (A). Also the primary's latent correlation interval."""
import json
from oc_common import *
T = pd.read_csv(OT / "C_family.csv"); T = T[T.feature.isin(FEATURES)]
A = {r["o"]: r["tau"][0] for r in json.load(open(OT / "A_context.json"))["variance_components"] if len(r["groups"]) == 3}
rows = []
for o, g in T.groupby("outcome"):
    se = g[g.n_players >= 85].se.median(); mde = 2.8 * se; tau = A[o]
    rows.append(dict(outcome=o, median_se_full_coverage=se, mde_80=mde, tau_player_null=tau,
                     implied_latent_r=(mde / np.sqrt(mde ** 2 + tau ** 2)) if tau > 1e-3 else np.nan))
P = pd.DataFrame(rows); print(P.round(3).to_string()); P.round(4).to_csv(OT / "H_power.csv", index=False)
B = json.load(open(OT / "B_primary.json")); tau = B["bayes"]["tau_mean"]["tau_p"]
def r_(b): return b / np.sqrt(b ** 2 + tau ** 2)
print("primary latent r (Bayes mean, 95% interval):", r_(B["bayes"]["mean"]), r_(B["bayes"]["lo"]), r_(B["bayes"]["hi"]))
json.dump(dict(primary_latent_r=[r_(B["bayes"]["mean"]), r_(B["bayes"]["lo"]), r_(B["bayes"]["hi"])]), open(OT / "H_primary_latent_r.json", "w"))

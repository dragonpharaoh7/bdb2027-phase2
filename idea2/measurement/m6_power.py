"""Q6: minimum detectable effects for a Combine-to-game link given the measured reliabilities, n needed, and a forking-path calibration."""
import json
from scipy import stats
from mcommon import *

Z = stats.norm.ppf(0.975) + stats.norm.ppf(0.80)          # 2.80 for alpha 0.05 two-sided, power 0.80
def mde_obs(n): return float(np.tanh(Z / np.sqrt(n - 3)))
def n_for_obs(r): return int(np.ceil((Z / np.arctanh(r)) ** 2 + 3))
# reliabilities (provenance in the log): Combine side
X = {"Wave push-off (position+class centered)": 0.09, "Wave push-off (position only, class offset inside)": 0.46,
     "Mirror push-off": 0.66, "Mirror whole-shuffle peak accel (halves, SB)": 0.80, "40 sensor peak speed (2 reps, SB)": 0.96,
     "40 sensor peak accel (1 rep ICC)": 0.60, "Pass-rush drop peak accel (cross-side)": 0.03}
Y = {"POE (split by game)": 0.51, "Peak pressure probability (model)": 0.67, "In-game pass-set movement (split by game)": 0.95}
N = {"Linked OL with 100+ snaps (POE sample)": 65, "Linked OL, all": 89, "Linked OL with movement features, 30+ snaps": 74, "All Combine OL (no game link, drill-only studies)": 121}
rows = []
for xn, rx in X.items():
    for yn, ry in Y.items():
        for nn, n in N.items():
            o = mde_obs(n); rows.append(dict(combine=xn, rel_x=rx, game=yn, rel_y=ry, sample=nn, n=n, mde_observed_r=o,
                                              mde_latent_r=min(o / np.sqrt(rx * ry), 9.99), perfect_measures_latent=o))
M = pd.DataFrame(rows); M.to_csv(MT / "M7_mde.csv", index=False)
# n needed for latent r = 0.2, 0.3 at 80% power
rows = []
for xn, rx in X.items():
    for yn, ry in Y.items():
        for lat in (0.2, 0.3, 0.4):
            obs = lat * np.sqrt(rx * ry); rows.append(dict(combine=xn, game=yn, latent_r=lat, observed_r=obs, n_needed=n_for_obs(obs)))
Nn = pd.DataFrame(rows); Nn.to_csv(MT / "M7_n_needed.csv", index=False)
# the cap on n: even with perfect measures at n=89, what latent r is detectable?
cap = {n: mde_obs(n) for n in (50, 65, 74, 89, 121, 200, 400)}
# forking-path calibration: K looks at n players, null latent correlation, equicorrelated variants
rng = np.random.default_rng(SEED); sim = {}
def sim_max(K, n, rho_v, B=10000, thr=0.27):
    L = np.linalg.cholesky(np.full((K, K), rho_v) + (1 - rho_v) * np.eye(K)); out = []
    for _ in range(B):
        x = rng.standard_normal((n, K)) @ L.T; y = rng.standard_normal(n)       # K variants of the Combine feature vs one outcome
        r = (x - x.mean(0)).T @ (y - y.mean()) / (np.sqrt(((x - x.mean(0)) ** 2).sum(0)) * np.sqrt(((y - y.mean()) ** 2).sum()))
        out.append(np.abs(r).max())
    out = np.array(out); return dict(p_best_abs_r_ge_thr=float((out >= thr).mean()), median_best_abs_r=float(np.median(out)), p95_best_abs_r=float(np.percentile(out, 95)))
for K in (1, 5, 25, 95):
    for rho_v in (0.0, 0.5, 0.8):
        sim[f"K{K}|rho{rho_v}|n50"] = sim_max(K, 50, rho_v, B=4000)
# true latent 0.15 with reliability 0.51 x 0.51: how often does n=50 see |r|>=0.27, and what is the mean observed r when significant (winner's curse)?
def power_curve(rx, ry, n, lats, B=20000):
    out = {}
    for lat in lats:
        obs = lat * np.sqrt(rx * ry); r = np.tanh(np.arctanh(obs) + rng.standard_normal(B) / np.sqrt(n - 3)); sig = np.abs(r) > np.tanh(1.96 / np.sqrt(n - 3))
        out[lat] = dict(power=float(sig.mean()), mean_obs_r_if_sig=float(np.abs(r[sig]).mean()) if sig.any() else np.nan, true_obs_r=float(obs))
    return out
curves = {"wave_class_adj|POE": power_curve(0.09, 0.51, 50, [0.1, 0.3, 0.5, 0.7, 0.9]), "wave_position_only|POE": power_curve(0.46, 0.51, 50, [0.1, 0.3, 0.5, 0.7, 0.9]),
          "mirror|POE": power_curve(0.66, 0.51, 53, [0.1, 0.3, 0.5, 0.7, 0.9]), "40speed|peakprob": power_curve(0.96, 0.67, 65, [0.1, 0.3, 0.5, 0.7, 0.9])}
json.dump(dict(cap=cap, sim=sim, power_curves=curves, Z=Z), open(MT / "M7_sim.json", "w"), indent=1, default=float)
print("observed-r MDE by n:", {k: round(v, 3) for k, v in cap.items()})
print(M[M["sample"].isin(["Linked OL with 100+ snaps (POE sample)", "Linked OL with movement features, 30+ snaps"])].round(3).to_string(index=False))
print(Nn[Nn.latent_r.isin([0.3])].round(2).to_string(index=False))
print(json.dumps({k: v for k, v in sim.items() if "rho0.5" in k or "K1|" in k}, indent=1))
print(json.dumps(curves, indent=1)[:1800])

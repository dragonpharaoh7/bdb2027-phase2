import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from common_b import *
R = pd.read_csv(BTAB / "B1_reliability.csv"); V = pd.read_csv(BTAB / "B1b_variance_components.csv").set_index("feature")
O1 = pd.read_csv(BTAB / "B2_O1_player_poe.csv").set_index("feature"); O2 = pd.read_csv(BTAB / "B2_O2_snap_level.csv").set_index("feature")
fs = SINGLE
fig, ax = plt.subplots(1, 3, figsize=(15, 4.6))
y = np.arange(len(fs))[::-1]
r = R.set_index("feature").loc[fs]
ax[0].barh(y + .2, r.splithalf, .38, color="#990000", label="split-half by game (frozen gate)")
ax[0].barh(y - .2, V.loc[fs, "player_share_of_between"], .38, color="#75838F", label="player share of player+team-season variance")
ax[0].axvline(.6, color="k", lw=.8, ls="--"); ax[0].set_yticks(y); ax[0].set_yticklabels(fs); ax[0].legend(fontsize=7, loc="lower left"); ax[0].set_title("Stable, but whose signal?")
ax[1].errorbar(O1.loc[fs, "r"], y, xerr=[O1.loc[fs, "r"] - O1.loc[fs, "boot_lo"], O1.loc[fs, "boot_hi"] - O1.loc[fs, "r"]], fmt="o", color="#990000")
ax[1].axvline(0, color="k", lw=.8); ax[1].set_yticks(y); ax[1].set_yticklabels([]); ax[1].set_title("Player feature vs shrunk POE (r, 95% boot CI, n 65)")
ax[2].errorbar(O2.loc[fs, "beta_dev"], y, xerr=[O2.loc[fs, "beta_dev"] - O2.loc[fs, "lo"], O2.loc[fs, "hi"] - O2.loc[fs, "beta_dev"]], fmt="s", color="#0E1825")
ax[2].axvline(0, color="k", lw=.8); ax[2].set_yticks(y); ax[2].set_yticklabels([]); ax[2].set_title("Same snap vs player's own norm (logit per SD)\nassociation only, likely reverse causation")
plt.tight_layout(); plt.savefig(BFIG / "fig_b1_behavior_summary.png", dpi=150)

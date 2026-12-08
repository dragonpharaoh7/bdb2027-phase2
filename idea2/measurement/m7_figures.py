"""Figures for the measurement-validity section. Knaflic style: takeaway title, direct labels, crimson for the point, gray elsewhere."""
import json
from mcommon import *
plt = style()
GRAY, LIGHT = MUTED, "#B8C0C5"
SRC = "Source: NFL Combine and regular-season tracking, 2023 to 2025 classes, OL (T, G, C)."

def head(fig, title, sub=None):
    fig.text(0.01, 0.955, title, fontsize=14, fontweight="bold", color=INK, va="top")
    if sub: fig.text(0.01, 0.905, sub, fontsize=9.5, color=GRAY, va="top")

def ylab(ax, y, text, **kw):
    ax.text(-0.02, y, text, transform=ax.get_yaxis_transform(), ha="right", va="center", **kw)

def foot(fig, extra=""):
    fig.text(0.01, 0.005, (SRC + " " + extra).strip(), fontsize=7.5, color=GRAY)

# ---------- F1: reliability by drill and summary ----------
R = pd.read_csv(MT / "M6_alternatives.csv"); T2 = pd.read_csv(MT / "M2_retest.csv")
pick = [("40-yard dash", "peak_speed", "Peak speed"), ("40-yard dash", "peak_accel", "Peak acceleration"), ("40-yard dash", "speed_1s", "Speed 1 s after start"),
        ("mirror drill", "peak_accel", "Peak acceleration"), ("mirror drill", "peak_speed", "Peak speed"),
        ("wave drill", "peak_accel", "Peak acceleration"), ("wave drill", "peak_speed", "Peak speed"),
        ("pass-rush drop", "peak_speed", "Peak speed"), ("pass-rush drop", "peak_accel_05", "Acceleration, first 0.5 s")]
rows = []
for d, m, lab in pick:
    z = R[(R.drill == d) & (R.metric == m)].iloc[0]; rows.append((d, lab, z.reliability, z.lo, z.hi, z.design))
V = pd.DataFrame(rows, columns=["drill", "label", "rel", "lo", "hi", "design"])
fig, ax = plt.subplots(figsize=(10, 6.2)); y = np.arange(len(V))[::-1]
design_kind = {"40-yard dash": "Two separate reps", "pass-rush drop": "Left side vs right side", "mirror drill": "Halves of one rep", "wave drill": "Halves of one rep"}
for yi, (_, r) in zip(y, V.iterrows()):
    hot = r.drill == "wave drill" and "accel" in r.label
    col = IU_RED if hot else (INK if r.drill == "40-yard dash" else GRAY)
    ax.plot([max(r.lo, -0.1), r.hi], [yi, yi], color=col, lw=2, alpha=.6); ax.plot(r.rel, yi, "o", color=col, ms=8)
    ylab(ax, yi, f"{r.drill}: {r.label}", fontsize=10, color=col)
    ax.text(1.02, yi, f"{r.rel:.2f}", va="center", fontsize=10, color=col, fontweight="bold" if hot else None)
ax.axvline(0.60, color=GRAY, ls=":", lw=1); ax.text(0.585, len(V) - 0.45, "0.60 research bar", ha="right", fontsize=8.5, color=GRAY)
ax.axvline(0.75, color=GRAY, ls=":", lw=1); ax.text(0.765, len(V) - 0.45, "0.75 individual use", ha="left", fontsize=8.5, color=GRAY)
ax.set_xlim(-0.1, 1.08); ax.set_yticks([]); ax.set_xlabel("Reliability (ICC or Spearman-Brown, 95% bootstrap range)"); ax.spines["left"].set_visible(False)
head(fig, "Sprint speed repeats; the agility drills mostly do not", "Dark: two real reps. Gray: halves of one rep, or left vs right side. Wave drill centered on position and class.")
fig.subplots_adjust(left=0.40, right=0.94, top=0.84, bottom=0.12); foot(fig); fig.savefig(MF / "fig_m1_reliability.png", dpi=200); plt.close(fig)

# ---------- F2: reps needed ----------
C = pd.read_csv(MT / "M3_k_curve.csv")
fig, ax = plt.subplots(figsize=(9.5, 5.6))
for (dr, adj), g in C.groupby(["drill", "adj"]):
    if dr == "mirror" and adj == "position only": continue
    col = IU_RED if dr == "mirror" else (INK if adj == "position only" else GRAY); ls = "-" if adj != "position only" or dr == "mirror" else "--"
    ax.plot(g.k, g.rel, color=col, lw=2.4, ls=ls)
    ax.text(12.15, g.rel.iloc[-1], {"mirror": "Mirror push-off", "wave": {"position only": "Wave, class offset left in", "position + class": "Wave, class removed"}.get(adj)}[dr] if dr == "wave" else "Mirror push-off", color=col, va="center", fontsize=10)
ax.axhline(0.8, color=GRAY, ls=":", lw=1); ax.text(0.55, 0.81, "0.80 target", color=GRAY, fontsize=9)
ax.axvline(2, color=GRAY, lw=1); ax.text(2.1, 0.03, "median player has 2 subreps", color=GRAY, fontsize=9, rotation=90, va="bottom")
ax.set_xlim(0.5, 12); ax.set_ylim(0, 1); ax.set_xlabel("Subreps averaged per player"); ax.set_ylabel("Reliability of the player mean")
head(fig, "The mirror drill needs about 5 subreps for 0.80; the wave drill needs more than exist")
fig.subplots_adjust(left=0.09, right=0.78, bottom=0.14, top=0.86); foot(fig, "Spearman-Brown projection from one-way ICC."); fig.savefig(MF / "fig_m2_reps_needed.png", dpi=200); plt.close(fig)

# ---------- F3: protocol drift ----------
G = pd.read_csv(MT / "M4b_wave_mirror_geometry.csv"); CT = pd.read_csv(MT / "M4c_controls_by_class.csv")
sw = pd.read_parquet(OUT / "subreps_wave.parquet"); sp = sw.groupby(["nfl_id", "draft_year"]).push.mean().reset_index()
push_d = (sp[sp.draft_year == 2025].push.mean() - sp[sp.draft_year == 2023].push.mean()) / sp.push.std()
w = G[G.drill == "wave"].set_index("desc").d_25_23
items = [("Wave: sideline-to-sideline range (y)", w["y_range"], True), ("Wave: mean speed in shuffle", w["shuffle_mean_speed"], True),
         ("Wave: peak speed in shuffle", w["shuffle_peak_speed"], True), ("Wave: push-off acceleration", push_d, True),
         ("Wave: run-out peak speed", w["runout_peak"], False)]
ctl = CT.set_index("measure").d_25_23
items += [("40 sensor peak speed", ctl["sensor_40_peak_speed"], False), ("40 sensor 10-30 yd split", ctl["sensor_40_fly_10_30"], False),
          ("Weight", ctl["combine_weight"], False), ("Height", ctl["combine_height"], False), ("Stopwatch 40", ctl["forty"], False)]
fig, ax = plt.subplots(figsize=(9.5, 5.8)); n = len(items); yy = np.arange(n)[::-1]
ax.axvline(0, color=GRAY, lw=1)
for yi, (label, d, hot) in zip(yy, items):
    ax.plot([0, d], [yi, yi], color=IU_RED if hot else LIGHT, lw=3); ax.plot(d, yi, "o", color=IU_RED if hot else GRAY, ms=9)
    ylab(ax, yi, label, fontsize=10, color=IU_RED if hot else INK)
    ax.text(d + (-0.08 if d < 0 else 0.08), yi + 0.28, f"{d:+.1f}", ha="right" if d < 0 else "left", fontsize=9, color=IU_RED if hot else GRAY)
ax.set_xlim(-2.4, 0.9); ax.set_ylim(-0.7, n - 0.2); ax.set_yticks([]); ax.spines["left"].set_visible(False)
ax.set_xlabel("Class of 2025 minus class of 2023 (standard deviations)")
head(fig, "The 2025 wave drill was run differently; the athletes were not slower")
ax.set_xticks([-2, -1, 0]); fig.subplots_adjust(left=0.30, right=0.97, bottom=0.14, top=0.88); foot(fig, "Wave rows cover 120 OL; control rows use each player's own measurements."); fig.savefig(MF / "fig_m3_protocol_drift.png", dpi=200); plt.close(fig)

# ---------- F4: construct validity forest ----------
E_ = pd.read_csv(MT / "M5_extra_pairs.csv"); K = pd.read_csv(MT / "M5_construct_corr.csv")
def get(df, x, y, adj="position+class", xc="x", yc="y"):
    z = df[(df[xc] == x) & (df[yc] == y) & (df.adj == adj)].iloc[0]; return z
rows = [("Sensor 40 peak speed vs stopwatch 40", get(E_, "forty", "s40_peak_speed"), "good"),
        ("Wave run-out peak speed vs stopwatch 40", get(K, "wave_runout_peak", "forty", xc="score", yc="comparator"), "good"),
        ("Mirror push-off vs stopwatch 40", get(K, "mirror_push", "forty", xc="score", yc="comparator"), "mid"),
        ("Wave push-off vs stopwatch 40", get(K, "wave_push", "forty", xc="score", yc="comparator"), "mid"),
        ("Wave push-off vs wave entry speed", get(E_, "wave_push", "wave_entry"), "bad"),
        ("Wave push-off vs mirror push-off", get(E_, "wave_push", "mirror_push"), "bad"),
        ("Sensor 40 peak speed vs in-game peak speed", get(E_, "s40_peak_speed", "g_peak_speed"), "game"),
        ("Mirror push-off vs in-game peak accel", get(K, "mirror_push", "g_peak_accel05", xc="score", yc="comparator"), "game"),
        ("Wave push-off vs in-game peak accel", get(K, "wave_push", "g_peak_accel05", xc="score", yc="comparator"), "game"),
        ("Drop accel (0.5 s) vs in-game peak accel", get(E_, "drop_peak_accel_05", "g_peak_accel05"), "game")]
fig, ax = plt.subplots(figsize=(10, 6.2)); yy = np.arange(len(rows))[::-1]; ax.axvline(0, color=GRAY, lw=1)
for yi, (lab, z, kind) in zip(yy, rows):
    r = z.r if lab != "Sensor 40 peak speed vs stopwatch 40" else -z.r   # sign flipped so faster = better reads positive
    lo, hi = (z.lo, z.hi) if lab != "Sensor 40 peak speed vs stopwatch 40" else (-z.hi, -z.lo)
    if "stopwatch 40" in lab and "Sensor" not in lab: r, lo, hi = -z.r, -z.hi, -z.lo
    col = IU_RED if kind == "game" else (INK if kind == "good" else GRAY)
    ax.plot([lo, hi], [yi, yi], color=col, lw=2, alpha=.6); ax.plot(r, yi, "o", color=col, ms=8)
    ylab(ax, yi, lab, fontsize=10, color=col); ax.text(1.03, yi, f"{r:+.2f}  (n {int(z.n)})", va="center", fontsize=9, color=col)
ax.set_xlim(-1, 1); ax.set_yticks([]); ax.spines["left"].set_visible(False); ax.set_xlabel("Correlation after centering on position and class, 95% interval")
head(fig, "Drills agree with the 40 on speed and with nothing on in-game movement", "Speed-type scores are signed so that faster reads positive.")
fig.subplots_adjust(left=0.38, right=0.84, bottom=0.14, top=0.84); foot(fig); fig.savefig(MF / "fig_m4_construct_validity.png", dpi=200); plt.close(fig)

# ---------- F5: minimum detectable latent correlation ----------
M = pd.read_csv(MT / "M7_mde.csv")
sel = M[(M.game == "Peak pressure probability (model)") & (M["sample"] == "Linked OL, all")].copy()
sel = sel.sort_values("mde_latent_r")
fig, ax = plt.subplots(figsize=(9.5, 5.6)); yy = np.arange(len(sel))[::-1]
for yi, (_, r) in zip(yy, sel.iterrows()):
    v = min(r.mde_latent_r, 1.0); col = IU_RED if r.mde_latent_r > 1 else INK
    ax.barh(yi, v, color=col if r.mde_latent_r <= 1 else LIGHT, height=0.55)
    ylab(ax, yi, r["combine"], fontsize=9.5, color=INK)
    ax.text(v + 0.01, yi, ("cannot be detected" if r.mde_latent_r > 1 else f"{r.mde_latent_r:.2f}"), va="center", fontsize=9.5, color=IU_RED if r.mde_latent_r > 1 else INK)
ax.axvline(0.29, color=GRAY, ls=":", lw=1); ax.text(0.295, len(sel) - 0.45, "even perfect measures: 0.29", fontsize=8.5, color=GRAY)
ax.set_xlim(0, 1.25); ax.set_yticks([]); ax.spines["left"].set_visible(False); ax.set_xlabel("Smallest detectable true correlation, 80% power")
head(fig, "With 89 linemen, only a large true link to pressure could be seen")
fig.subplots_adjust(left=0.43, right=0.96, bottom=0.14, top=0.86); foot(fig, "Game side: peak pressure probability, reliability 0.67."); fig.savefig(MF / "fig_m5_mde.png", dpi=200); plt.close(fig)

# ---------- F6: forking paths ----------
S = json.load(open(MT / "M7_sim.json"))["sim"]
fig, ax = plt.subplots(figsize=(9, 5.4)); Ks = [1, 5, 25, 95]
for rho, col, lab in ((0.0, GRAY, "variants independent"), (0.5, IU_RED, "variants correlated 0.5"), (0.8, INK, "variants correlated 0.8")):
    ys = [S[f"K{k}|rho{rho}|n50"]["p_best_abs_r_ge_thr"] for k in Ks]; ax.plot(Ks, ys, "-o", color=col, lw=2.4, ms=6)
    ax.text(105, ys[-1], lab, color=col, va="center", fontsize=10)
ax.set_xscale("log"); ax.set_xticks(Ks); ax.set_xticklabels(Ks); ax.set_xlim(0.9, 600); ax.set_ylim(0, 1.0); ax.set_ylabel("Chance the best variant reaches |r| of 0.27")
ax.set_xlabel("Number of Combine variants tried (50 players, no true link at all)")
ax.axhline(0.05, color=GRAY, ls=":", lw=1); ax.text(1.5, 0.015, "one pre-specified test: 5%", color=GRAY, fontsize=9)
ax.axvline(25, color=LIGHT, lw=1); ax.text(25.5, 0.93, "25 looks: 29% to 76%", color=INK, fontsize=9.5)
head(fig, "After 25 looks, an r of 0.27 shows up 29% to 76% of the time with no true link")
fig.subplots_adjust(left=0.10, right=0.80, bottom=0.14, top=0.86); foot(fig, "Simulation, 4,000 draws per cell."); fig.savefig(MF / "fig_m6_forking.png", dpi=200); plt.close(fig)
print("figures written")

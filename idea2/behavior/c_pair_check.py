"""Exploratory robustness of the pair-feature vs POE signal (labeled secondary; not in the frozen primary family)."""
import warnings; warnings.filterwarnings("ignore")
from common_b import *
rng = np.random.default_rng(SEED)
d = pd.read_parquet(BOUT / "snap_features.parquet"); P = pd.read_parquet(OUT / "poe_player_final.parquet")
n = d.groupby("nfl_id").size(); d = d[d.nfl_id.isin(n[n >= MIN_PLAYS].index)]
q = d.dropna(subset=["depth_stagger_r"]); npair = q.groupby("nfl_id").size(); keep = npair[npair >= 30].index
S = q[q.nfl_id.isin(keep)].groupby("nfl_id")[["depth_stagger_r", "pair_sync_r"]].mean().join(P[["poe_shrunk", "position", "team"]])
S["pos_c"] = S.poe_shrunk - S.groupby("position").poe_shrunk.transform("mean")
for c in ["depth_stagger_r", "pair_sync_r"]:
    S[c + "_c"] = S[c] - S.groupby("position")[c].transform("mean")
    r = np.corrcoef(S[c + "_c"], S.pos_c)[0, 1]
    # team-cluster bootstrap
    teams = S.team.unique(); bs = []
    for _ in range(3000):
        t = rng.choice(teams, len(teams)); x = pd.concat([S[S.team == k] for k in t])
        if x[c + "_c"].std() and x.pos_c.std(): bs.append(np.corrcoef(x[c + "_c"], x.pos_c)[0, 1])
    print(c, "n", len(S), "teams", len(teams), "r", round(r, 3), "team-cluster boot", np.percentile(bs, [2.5, 97.5]).round(3))
    # leave-one-team-out
    lo = [np.corrcoef(S[S.team != k][c + "_c"], S[S.team != k].pos_c)[0, 1] for k in teams]
    print("  leave-one-team-out r range", round(min(lo), 3), round(max(lo), 3))
# play-level pair-snap association: does the snap-level pair stagger track pressure for both linemen (already O2). Count of distinct pair-plays:
print("pair-plays", q.groupby(["game_id", "play_id"]).ngroups, "player-snaps", len(q))
S.to_csv(BTAB / "B2_pair_check_players.csv")

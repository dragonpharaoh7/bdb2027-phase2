"""Stage 1: fixed splits (seed 20261208) and fold-safe POE for every split. No predictor is touched here,
so nothing in this file can depend on the wave or draft leads. Output: data/processed/confirmation/folds.pkl"""
import pickle, json
from joblib import Parallel, delayed
from cf_common import *

f = snaps()
cnt = f.groupby("nfl_id").size()
elig = set(cnt[cnt >= MIN_PLAYS].index)
players = f.groupby("nfl_id").agg(cls=("cls", "first"), pos=("nfl_position", "first"))
all_ids = players.index.tolist()
print("players", len(all_ids), "eligible 100+", len(elig), players.cls.value_counts().to_dict())

folds = {}
# S-LOCO
for c in CLASSES:
    tr = players.index[players.cls != c].tolist(); te = players.index[players.cls == c].tolist()
    folds[("LOCO", c)] = fold_poe(f, tr, te, elig) + (tr, te)
# S-ROLL
for name, trc, tec in [("ROLL_2023_to_2024", [2023], 2024), ("ROLL_2023_24_to_2025", [2023, 2024], 2025)]:
    tr = players.index[players.cls.isin(trc)].tolist(); te = players.index[players.cls == tec].tolist()
    folds[("ROLL", name)] = fold_poe(f, tr, te, elig) + (tr, te)
# S-SEASON: train on game seasons 2023-24, test on 2025, players with 50+ snaps in each period
early = f.season.isin([2023, 2024]); late = f.season.eq(2025)
ce = f[early].groupby("nfl_id").size(); cl = f[late].groupby("nfl_id").size()
elig_s = set(ce[ce >= 50].index) & set(cl[cl >= 50].index)
print("season-eligible", len(elig_s))
ids_s = players.index.tolist()
folds[("SEASON", "early_to_2025")] = fold_poe(f, ids_s, ids_s, elig_s, train_mask=early, test_mask=late) + (ids_s, ids_s)

# S-RAND: 500 stratified player splits
rng = np.random.default_rng(SEED)
splits = []
strata = (players.cls.astype(str) + "_" + players.pos.astype(str)).to_numpy()
for s in range(500):
    splits.append(stratified_split(all_ids, strata, rng))


def one(s):
    tr, te = splits[s]
    return fold_poe(f, tr, te, elig) + (tr, te)


res = Parallel(n_jobs=4)(delayed(one)(s) for s in range(500))
for s, r in enumerate(res): folds[("RAND", s)] = r
pickle.dump(dict(folds=folds, elig=elig, elig_s=elig_s), open(CF / "folds.pkl", "wb"))
print("saved", len(folds), "folds")

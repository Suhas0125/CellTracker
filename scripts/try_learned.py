import numpy as np
from sklearn.linear_model import LogisticRegression
from src.metrics.tracking_metrics import evaluate
from src.track.kalman import KalmanHungarianTracker
from src.track.tracklet import TrackletTracker
from src.data_ctc import load_truth, detect_all_feat
from src.detect.classic import ClassicDetector

SPLIT = 46
seq = "data/Fluo-N2DL-HeLa/01"
truth, feats = load_truth(seq), detect_all_feat(seq, ClassicDetector())

# attach detection features to GT cells (train frames only)
obs, by_f = {}, {}
for gid, t in truth.items():
    for f, (x, y) in t.items():
        if f >= SPLIT or f >= len(feats) or not len(feats[f]): continue
        d = np.hypot(feats[f][:, 0] - x, feats[f][:, 1] - y); k = d.argmin()
        if d[k] <= 8:
            obs[(gid, f)] = feats[f][k]; by_f.setdefault(f, []).append((gid, feats[f][k]))
X, y = [], []
for (gid, f), v in obs.items():
    for g in range(1, 7):
        for gid2, v2 in by_f.get(f + g, []):
            dist = np.hypot(v2[0] - v[0], v2[1] - v[1])
            if dist > 30 * np.sqrt(g): continue
            X.append([dist / np.sqrt(g), g, abs(np.log(v2[2] / v[2])), abs(v2[3] - v[3])]); y.append(gid2 == gid)
model = LogisticRegression(max_iter=1000).fit(np.array(X), np.array(y))
print("train pairs", len(y), "positives", int(sum(y)), "coef", np.round(model.coef_[0], 2))

# fair test: frames >= SPLIT, re-indexed
t2 = {i: {f - SPLIT: xy for f, xy in t.items() if f >= SPLIT} for i, t in truth.items()}
t2 = {i: t for i, t in t2.items() if t}
f2 = feats[SPLIT:]
def show(name, tracks):
    m = evaluate(tracks, t2, radius=10)
    print(f"{name:22s} switches {m['id_switches']:4d} ids/cell {m['ids_per_cell']:.3f} wrong {m['wrong_joins']:4d} compl {m['completeness']}")
show("B kalman", KalmanHungarianTracker(25, 6).track([d[:, :2] for d in f2]))
show("C hand-weights", TrackletTracker(amb=0, max_cost=3, w_gap=0.1, ratio=0.5, w_size=2.0, w_int=1.0, w_mot=0.5).track(f2))
for mc in [1.5, 2.3, 3.0, 4.0]:
    show(f"C learned max_cost {mc}", TrackletTracker(model=model, max_cost=mc, ratio=0.5).track(f2))
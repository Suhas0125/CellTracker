import numpy as np
from src.metrics.tracking_metrics import evaluate
from src.track.kalman import KalmanHungarianTracker
from src.data_ctc import load_truth, load_parents, detect_all_feat
from src.detect.classic import ClassicDetector

seq = "data/Fluo-N2DL-HeLa/01"
truth, par, feats = load_truth(seq), load_parents(seq), detect_all_feat(seq, ClassicDetector())
m = evaluate(KalmanHungarianTracker(25, 6).track([d[:, :2] for d in feats]), truth, radius=10, parents=par)
cnt = {"big move (>20px)": 0, "weak/off detection (>6px)": 0, "split detection (2+ near)": 0, "unexplained": 0}
for gid, f in m["switch_events"]:
    x, y = truth[gid][f]
    px, py = truth[gid].get(f - 1, (x, y))
    d = np.hypot(feats[f][:, 0] - x, feats[f][:, 1] - y) if len(feats[f]) else np.array([1e9])
    if np.hypot(x - px, y - py) > 20: cnt["big move (>20px)"] += 1
    elif d.min() > 6: cnt["weak/off detection (>6px)"] += 1
    elif (d < 12).sum() >= 2: cnt["split detection (2+ near)"] += 1
    else: cnt["unexplained"] += 1
print(m["id_switches"], cnt)
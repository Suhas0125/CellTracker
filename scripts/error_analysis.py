import numpy as np
from src.metrics.tracking_metrics import evaluate
from src.track.kalman import KalmanHungarianTracker
from src.data_ctc import load_truth, load_parents, detect_all_feat
from src.detect.classic import ClassicDetector

seq = "data/Fluo-N2DL-HeLa/01"
truth, par, feats = load_truth(seq), load_parents(seq), detect_all_feat(seq, ClassicDetector())
m = evaluate(KalmanHungarianTracker(25, 6).track([d[:, :2] for d in feats]), truth, radius=10, parents=par)
starts = [(min(truth[d]), truth[d][min(truth[d])]) for d in par if d in truth]
cnt = {"near division": 0, "crowded (<20px)": 0, "other": 0}
for gid, f in m["switch_events"]:
    x, y = truth[gid][f]
    nn = min((np.hypot(x - t[f][0], y - t[f][1]) for i, t in truth.items() if i != gid and f in t), default=1e9)
    div = any(abs(f - sf) <= 2 and np.hypot(x - sx, y - sy) < 40 for sf, (sx, sy) in starts)
    cnt["near division" if div else "crowded (<20px)" if nn < 20 else "other"] += 1
print(m["id_switches"], cnt)
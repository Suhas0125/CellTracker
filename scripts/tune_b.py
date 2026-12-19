# scripts/tune_b.py
import itertools
from src.metrics.tracking_metrics import evaluate
from src.track.kalman import KalmanHungarianTracker
from src.data_ctc import load_truth, load_parents, detect_all_feat
from src.detect.classic import ClassicDetector

seq = "data/Fluo-N2DL-HeLa/01"
truth, par, feats = load_truth(seq), load_parents(seq), detect_all_feat(seq, ClassicDetector())
xy = [d[:, :2] for d in feats]
rows = []
for g, age, q, r in itertools.product([20, 25, 30], [3, 6, 10], [0.1, 1.0, 5.0], [1.0, 4.0]):
    m = evaluate(KalmanHungarianTracker(g, age, q, r).track(xy), truth, radius=10, parents=par)
    rows.append((m["id_switches"], m["ids_per_cell"], m["wrong_joins"], g, age, q, r))
for x in sorted(rows)[:5]:
    print(f"switches {x[0]} ids/cell {x[1]} wrong {x[2]} | gate {x[3]} max_age {x[4]} q {x[5]} r {x[6]}")
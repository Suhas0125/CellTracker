import itertools
from src.metrics.tracking_metrics import evaluate
from src.track.tracklet import TrackletTracker
from src.data_ctc import load_truth, detect_all_feat
from src.detect.classic import ClassicDetector

seq = "data/Fluo-N2DL-HeLa/01"
truth, feats = load_truth(seq), detect_all_feat(seq, ClassicDetector())
rows = []
for amb, mc, wg, ratio in itertools.product([0], [1.5, 2, 2.5, 3], [0.1, 0.3], [0.5, 0.6, 0.7]):
    t = TrackletTracker(w_gap=wg, w_size=2.0, w_int=1.0, w_mot=0.5, amb=amb, max_cost=mc, ratio=ratio)
    m = evaluate(t.track(feats), truth, radius=10)
    rows.append((m["id_switches"] + m["wrong_joins"], m["id_switches"], m["wrong_joins"], m["ids_per_cell"], amb, mc, wg, ratio))
for r in sorted(rows)[:8]:
    print(f"sum {r[0]} switches {r[1]} wrong {r[2]} ids/cell {r[3]} | amb {r[4]} max_cost {r[5]} w_gap {r[6]} ratio {r[7]}")
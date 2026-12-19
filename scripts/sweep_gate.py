from src.metrics.tracking_metrics import evaluate
from src.track.nearest import NearestNeighbourTracker
from src.track.kalman import KalmanHungarianTracker
from src.data_ctc import load_truth, detect_all
from src.detect.classic import ClassicDetector

seq = "data/Fluo-N2DL-HeLa/01"
truth, dets = load_truth(seq), detect_all(seq, ClassicDetector())
for g in [15, 25, 40, 60]:
    for n, t in [("A", NearestNeighbourTracker(g)), ("B", KalmanHungarianTracker(g, 6))]:
        m = evaluate(t.track(dets), truth, radius=10)
        print(f"gate {g} {n} | switches {m['id_switches']} ids/cell {m['ids_per_cell']} wrong {m['wrong_joins']} frag {m['fragments']}")
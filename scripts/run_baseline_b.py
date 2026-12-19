from src.toy import make_scenario
from src.metrics.tracking_metrics import evaluate
from src.track.nearest import NearestNeighbourTracker
from src.track.kalman import KalmanHungarianTracker
from src.data_ctc import load_truth, detect_all
from src.detect.classic import ClassicDetector

A, B = NearestNeighbourTracker(25), KalmanHungarianTracker(25, 6)
for s in ["far", "crossing", "gap", "crowd"]:
    truth, dets = make_scenario(s)
    for n, t in [("A", A), ("B", B)]:
        print("toy", s, n, evaluate(t.track(dets), truth, radius=5))

seq = "data/Fluo-N2DL-HeLa/01"
truth, dets = load_truth(seq), detect_all(seq, ClassicDetector())
for n, t in [("A", A), ("B", B)]:
    print("HeLa 01", n, evaluate(t.track(dets), truth, radius=10))
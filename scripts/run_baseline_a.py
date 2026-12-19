from src.toy import make_scenario
from src.metrics.tracking_metrics import evaluate
from src.track.nearest import NearestNeighbourTracker
from src.data_ctc import load_truth, detect_all
from src.detect.classic import ClassicDetector

tr = NearestNeighbourTracker(max_dist=25)
for s in ["far", "crossing", "gap", "crowd"]:
    truth, dets = make_scenario(s)
    print("toy", s, evaluate(tr.track(dets), truth, radius=5))

seq = "data/Fluo-N2DL-HeLa/01"
truth = load_truth(seq)
pred = tr.track(detect_all(seq, ClassicDetector()))
print("HeLa 01", evaluate(pred, truth, radius=10))
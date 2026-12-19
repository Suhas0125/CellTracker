from src.toy import make_scenario
from src.metrics.tracking_metrics import evaluate
from src.track.nearest import NearestNeighbourTracker
from src.track.kalman import KalmanHungarianTracker
from src.track.tracklet import TrackletTracker
from src.data_ctc import load_truth, detect_all_feat
from src.detect.classic import ClassicDetector

W = dict(w_gap=0.3, w_size=2.0, w_int=1.0, w_mot=0.5)
TRK = {"A nearest": lambda: NearestNeighbourTracker(25),
       "B kalman": lambda: KalmanHungarianTracker(25, 6),
       "C pos only": lambda: TrackletTracker(),
       "C +gap": lambda: TrackletTracker(w_gap=0.3),  # type: ignore[arg-type]
       "C +size": lambda: TrackletTracker(w_size=2.0),  # type: ignore[arg-type]
       "C +intensity": lambda: TrackletTracker(w_int=1.0),  # type: ignore[arg-type]
       "C +motion": lambda: TrackletTracker(w_mot=0.5),  # type: ignore[arg-type]
       "C all": lambda: TrackletTracker(**W),  # type: ignore[arg-type]
       "C all+amb": lambda: TrackletTracker(**W, amb=0.3)}  # type: ignore[arg-type]

def run(title, truth, feats, radius):
    print(f"\n== {title}")
    for name, mk in TRK.items():
        inp = feats if name.startswith("C") else [d[:, :2] for d in feats]
        m = evaluate(mk().track(inp), truth, radius=radius)
        print(f"{name:13s} switches {m['id_switches']:4d} ids/cell {m['ids_per_cell']:.3f} wrong {m['wrong_joins']:4d} compl {m['completeness']}")

for s in ["crossing", "gap", "crowd"]:
    truth, dets = make_scenario(s, features=True)
    run("toy " + s, truth, dets, 5)

seq = "data/Fluo-N2DL-HeLa/01"
run("HeLa 01", load_truth(seq), detect_all_feat(seq, ClassicDetector()), 10)
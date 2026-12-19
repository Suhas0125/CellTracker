from src.metrics.tracking_metrics import evaluate
from src.track.nearest import NearestNeighbourTracker
from src.track.kalman import KalmanHungarianTracker
from src.track.tracklet import TrackletTracker
from src.track.flow import FlowTracker
from src.data_ctc import load_truth, load_parents, detect_all_feat
from src.detect.classic import ClassicDetector

seq = "data/Fluo-N2DL-HeLa/01"
truth, par, feats = load_truth(seq), load_parents(seq), detect_all_feat(seq, ClassicDetector())
xy = [d[:, :2] for d in feats]
runs = {"A nearest": lambda: NearestNeighbourTracker(25).track(xy),
        "B kalman": lambda: KalmanHungarianTracker(25, 6).track(xy),
        "C tracklet": lambda: TrackletTracker(link_gate=25, max_gap=3, join_gate=25,
                                            amb=0, max_cost=3, w_gap=0.1, ratio=0.5,
                                            w_size=2.0, w_int=1.0, w_mot=0.5).track(feats),
        "F flow pos": lambda: FlowTracker().track(feats),
        "F flow +size+int": lambda: FlowTracker(w_size=1.0, w_int=0.5).track(feats)}
for name, fn in runs.items():
    m = evaluate(fn(), truth, radius=10, parents=par)
    print(f"{name:17s} switches {m['id_switches']:4d} ids/cell {m['ids_per_cell']:.3f} wrong {m['wrong_joins']:4d} div_links {m['division_links']:4d} compl {m['completeness']}")
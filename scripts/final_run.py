import json
from src.metrics.tracking_metrics import evaluate
from src.track.nearest import NearestNeighbourTracker
from src.track.kalman import KalmanHungarianTracker
from src.track.tracklet import TrackletTracker
from src.track.flow import FlowTracker
from src.data_ctc import load_truth, load_parents, detect_all_feat
from src.detect.classic import ClassicDetector

C_CFG = dict(link_gate=25, max_gap=3, join_gate=25, amb=0, max_cost=3, w_gap=0.1, ratio=0.5, w_size=2.0, w_int=1.0, w_mot=0.5)
F_CFG = dict(gate=30, max_gap=10, birth=2.5, death=2.5, w_gap=0.3)

out = {}
for sid in ["01", "02"]:
    seq = f"data/Fluo-N2DL-HeLa/{sid}"
    truth, par, feats = load_truth(seq), load_parents(seq), detect_all_feat(seq, ClassicDetector())
    xy = [d[:, :2] for d in feats]
    runs = {"A nearest": NearestNeighbourTracker(25).track(xy),
            "B kalman": KalmanHungarianTracker(25, 10, 1.0, 1.0).track(xy),
            "C tracklet": TrackletTracker(link_gate=25, max_gap=3, join_gate=25, amb=0,
                                           max_cost=3, w_gap=0.1, ratio=0.5,
                                           w_size=2.0, w_int=1.0, w_mot=0.5).track(feats),
            "F flow": FlowTracker(gate=30, max_gap=10, birth=2.5, death=2.5, w_gap=0.3).track(feats)}
    out[sid] = {k: {a: b for a, b in evaluate(v, truth, radius=10, parents=par).items() if a != "switch_events"}
                for k, v in runs.items()}
    print(f"\n== HeLa {sid}" + (" (UNSEEN)" if sid == "02" else " (dev)"))
    for k, m in out[sid].items():
        print(f"{k:11s} switches {m['id_switches']:4d} ids/cell {m['ids_per_cell']:.3f} wrong {m['wrong_joins']:4d} div_links {m['division_links']:4d} compl {m['completeness']}")
json.dump(out, open("results_final.json", "w"), indent=2)
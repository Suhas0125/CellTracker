from typing import Any, cast

from src.metrics.tracking_metrics import evaluate
from src.track.tracklet import TrackletTracker
from src.data_ctc import load_truth, load_parents, detect_all_feat
from src.detect.classic import ClassicDetector

seq = "data/Fluo-N2DL-HeLa/01"
truth, par, feats = load_truth(seq), load_parents(seq), detect_all_feat(seq, ClassicDetector())
cfg: dict[str, Any] = dict(amb=0, max_cost=3, w_gap=0.1, ratio=0.5, w_size=2.0, w_int=1.0, w_mot=0.5)
for tag, p in [("no parents", None), ("with parents", par), ("no parents, rerun", None)]:
    m = evaluate(TrackletTracker(**cfg).track(feats), truth, radius=10, parents=p)
    print(f"{tag:18s} switches {m['id_switches']} ids/cell {m['ids_per_cell']} wrong {m['wrong_joins']}")
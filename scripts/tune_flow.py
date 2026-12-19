import itertools
from src.metrics.tracking_metrics import evaluate
from src.track.flow import FlowTracker
from src.data_ctc import load_truth, load_parents, detect_all_feat
from src.detect.classic import ClassicDetector

seq = "data/Fluo-N2DL-HeLa/01"
truth, par, feats = load_truth(seq), load_parents(seq), detect_all_feat(seq, ClassicDetector())
rows = []
for bd, g, wg, mg in itertools.product([1.0, 1.5, 2.5], [25, 30], [0.1, 0.3], [6, 10]):
    m = evaluate(FlowTracker(gate=g, max_gap=mg, birth=bd, death=bd, w_gap=wg).track(feats), truth, radius=10, parents=par)
    rows.append((m["id_switches"], m["ids_per_cell"], m["wrong_joins"], bd, g, wg, mg))
for x in sorted(rows)[:5]:
    print(f"switches {x[0]} ids/cell {x[1]} wrong {x[2]} | birth=death {x[3]} gate {x[4]} w_gap {x[5]} max_gap {x[6]}")
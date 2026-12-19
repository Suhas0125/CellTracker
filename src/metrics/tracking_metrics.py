import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist

def evaluate(pred, truth, radius=5.0, parents=None):
    """pred, truth: {id: {frame: (x, y)}}"""
    frames = sorted({f for t in truth.values() for f in t})
    gt2p, p2gt = {}, {}
    for f in frames:
        g = [(i, t[f]) for i, t in truth.items() if f in t]
        p = [(i, t[f]) for i, t in pred.items() if f in t]
        if not g or not p: continue
        c = cdist([x[1] for x in g], [x[1] for x in p])
        for r, k in zip(*linear_sum_assignment(c)):
            if c[r, k] <= radius:
                gt2p[(g[r][0], f)] = p[k][0]
                p2gt[(p[k][0], f)] = g[r][0]
    switches = runs = matched_tracks = 0
    events = []
    id_counts = []
    for gid, t in truth.items():
        seq = [(f, gt2p[(gid, f)]) for f in sorted(t) if (gid, f) in gt2p]
        if not seq: continue
        matched_tracks += 1; runs += 1
        id_counts.append(len({p for _, p in seq}))
        for (f0, p0), (f1, p1) in zip(seq, seq[1:]):
            if p1 != p0: switches += 1; runs += 1; events.append((gid, f1))
            elif f1 != f0 + 1: runs += 1
    wrong = div = 0
    for pid, t in pred.items():
        seq = [p2gt[(pid, f)] for f in sorted(t) if (pid, f) in p2gt]
        for a, b in zip(seq, seq[1:]):
            if a == b: continue
            if parents and parents.get(b) == a: div += 1
            else: wrong += 1
    total = sum(len(t) for t in truth.values())
    return {"id_switches": switches,
            "ids_per_cell": round(float(np.mean(id_counts)), 3),
            "fragments": runs - matched_tracks,
            "wrong_joins": wrong,
            "completeness": round(len(gt2p) / total, 3),
            "division_links": div,
            "switch_events": events}
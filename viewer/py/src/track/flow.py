import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import min_weight_full_bipartite_matching
from scipy.spatial import KDTree
from src.interfaces import Tracker

class FlowTracker(Tracker):
    """One global assignment: each detection picks a successor (within max_gap frames) or dies;
    each detection has a predecessor or is born. A link is used only if cheaper than death+birth."""
    def __init__(self, gate=25, max_gap=6, birth=1.5, death=1.5, w_gap=0.3, w_size=0.0, w_int=0.0):
        self.gate, self.max_gap, self.birth, self.death = gate, max_gap, birth, death
        self.w_gap, self.w_size, self.w_int = w_gap, w_size, w_int

    def track(self, label_frames):
        lens = [len(d) for d in label_frames]
        offs = np.cumsum([0] + lens)
        D = np.vstack([d for d in label_frames if len(d)])
        F = np.repeat(np.arange(len(label_frames)), lens)
        n = len(D)
        rows, cols, cost = [], [], []
        for f in range(len(label_frames)):
            if not lens[f]: continue
            for g in range(1, self.max_gap + 1):
                if f + g >= len(label_frames) or not lens[f + g]: continue
                tree = KDTree(label_frames[f + g][:, :2])
                for i, nb in enumerate(tree.query_ball_point(label_frames[f][:, :2], self.gate * np.sqrt(g))):
                    a = D[offs[f] + i]
                    for j in nb:
                        b = D[offs[f + g] + j]
                        c = (np.hypot(a[0] - b[0], a[1] - b[1]) / 10 + self.w_gap * (g - 1)
                             + self.w_size * abs(np.log(b[2] / a[2])) + self.w_int * abs(b[3] - a[3]) / 0.2)
                        if c < self.birth + self.death:
                            rows.append(offs[f] + i); cols.append(offs[f + g] + j); cost.append(c)
        r, c, w = np.array(rows), np.array(cols), np.array(cost) + 1e-3
        ar, eps = np.arange(n), 1e-3
        R = np.concatenate([r, ar, n + ar, n + c])
        C = np.concatenate([c, n + ar, ar, n + r])
        W = np.concatenate([w, np.full(n, self.death + eps), np.full(n, self.birth + eps), np.full(len(r), eps)])
        M = coo_matrix((W, (R, C)), shape=(2 * n, 2 * n)).tocsr()
        ri, ci = min_weight_full_bipartite_matching(M)
        succ = {int(i): int(j) for i, j in zip(ri, ci) if i < n and j < n}
        has_pred, tracks, tid = set(succ.values()), {}, 0
        for s in range(n):
            if s in has_pred: continue
            t, cur = {}, s
            while True:
                t[int(F[cur])] = (float(D[cur, 0]), float(D[cur, 1]))
                if cur not in succ: break
                cur = succ[cur]
            tracks[tid] = t; tid += 1
        return tracks
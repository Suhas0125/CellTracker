import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist
from src.interfaces import Tracker

BIG = 1e6

class TrackletTracker(Tracker):
    """Stage 1: only unambiguous links -> tracklets. Stage 2: global gap-closing join."""
    def __init__(self, link_gate=20, ratio=0.6, max_gap=6, join_gate=30, max_cost=4.0,
                 w_pos=1.0, w_gap=0.0, w_size=0.0, w_int=0.0, w_mot=0.0, amb=0.0, model=None):
        self.link_gate = link_gate
        self.ratio = ratio
        self.max_gap = max_gap
        self.join_gate = join_gate
        self.max_cost = max_cost
        self.w_pos = w_pos
        self.w_gap = w_gap
        self.w_size = w_size
        self.w_int = w_int
        self.w_mot = w_mot
        self.amb = amb
        self.model = model

    def _tracklets(self, frames):
        done, active = [], []                    # tracklet = [(f, x, y, area, inten), ...]
        for f, d in enumerate(frames):
            linked = {}
            if active and len(d):
                dm = cdist(np.array([t[-1][1:3] for t in active]), d[:, :2])
                for a in range(len(active)):
                    b = dm[a].argmin()
                    if dm[a, b] > self.link_gate or dm[:, b].argmin() != a: continue
                    r2 = np.partition(dm[a], 1)[1] if dm.shape[1] > 1 else np.inf
                    c2 = np.partition(dm[:, b], 1)[1] if dm.shape[0] > 1 else np.inf
                    if dm[a, b] <= self.ratio * min(r2, c2): linked[a] = b
            new = []
            for a, t in enumerate(active):
                if a in linked: t.append((f, *d[linked[a]])); new.append(t)
                else: done.append(t)
            used = set(linked.values())
            new += [[(f, *d[b])] for b in range(len(d)) if b not in used]
            active = new
        return done + active

    def _join(self, T):
        n = len(T)
        s = np.array([t[0][0] for t in T]); e = np.array([t[-1][0] for t in T])
        S = np.array([t[0][1:3] for t in T]); E = np.array([t[-1][1:3] for t in T])
        def mean(t, k, sl): return np.mean([x[k] for x in t[sl]])
        As = np.array([mean(t, 3, slice(0, 3)) for t in T]); Ae = np.array([mean(t, 3, slice(-3, None)) for t in T])
        Is = np.array([mean(t, 4, slice(0, 3)) for t in T]); Ie = np.array([mean(t, 4, slice(-3, None)) for t in T])
        def vel(seg):
            if len(seg) < 2: return np.zeros(2)
            return (np.array(seg[-1][1:3]) - np.array(seg[0][1:3])) / (seg[-1][0] - seg[0][0])
        Vs = np.array([vel(t[:3]) for t in T]); Ve = np.array([vel(t[-3:]) for t in T])
        C = np.full((n, n), BIG)
        for i in range(n):
            cand = np.where((s - e[i] >= 1) & (s - e[i] <= self.max_gap))[0]
            if not len(cand): continue
            g = (s[cand] - e[i]).astype(float)
            dist = np.linalg.norm(S[cand] - E[i], axis=1)
            ok = dist <= self.join_gate * np.sqrt(g)
            cand, g, dist = cand[ok], g[ok], dist[ok]
            if not len(cand): continue
            if self.model is not None:
                Xf = np.column_stack([dist / np.sqrt(g), g,
                                      np.abs(np.log(As[cand] / Ae[i])),
                                      np.abs(Is[cand] - Ie[i])])
                C[i, cand] = -np.log(self.model.predict_proba(Xf)[:, 1] + 1e-6)
            else:
                C[i, cand] = (self.w_pos * dist / 10 + self.w_gap * g
                              + self.w_size * np.abs(np.log(As[cand] / Ae[i]))
                              + self.w_int * np.abs(Is[cand] - Ie[i]) / 0.2
                              + self.w_mot * np.linalg.norm(Vs[cand] - Ve[i], axis=1) / 5)
        succ = {}
        for i, j in zip(*linear_sum_assignment(C)):
            if C[i, j] > self.max_cost: continue
            if self.amb > 0 and min(np.sort(C[i])[1], np.sort(C[:, j])[1]) - C[i, j] < self.amb: continue
            succ[i] = j
        has_pred, tracks, tid = set(succ.values()), {}, 0
        for i in range(n):
            if i in has_pred: continue
            tracks[tid] = {}; cur = i
            while True:
                for (f, x, y, *_) in T[cur]: tracks[tid][f] = (x, y)
                if cur not in succ: break
                cur = succ[cur]
            tid += 1
        return tracks

    def track(self, label_frames):                     # label_frames: list of (N,4): x, y, area, intensity
        return self._join(self._tracklets(label_frames))
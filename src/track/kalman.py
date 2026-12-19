import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist
from src.interfaces import Tracker

F = np.array([[1,0,1,0],[0,1,0,1],[0,0,1,0],[0,0,0,1]], float)
H = np.array([[1,0,0,0],[0,1,0,0]], float)

class _KT:
    def __init__(self, p, r):
        self.x = np.array([p[0], p[1], 0., 0.]); self.P = np.diag([r, r, 25., 25.]); self.missed = 0
    def predict(self, q):
        self.x = F @ self.x; self.P = F @ self.P @ F.T + q * np.eye(4)
    def update(self, z, r):
        S = H @ self.P @ H.T + r * np.eye(2); K = self.P @ H.T @ np.linalg.inv(S)
        self.x = self.x + K @ (z - H @ self.x); self.P = (np.eye(4) - K @ H) @ self.P; self.missed = 0

class KalmanHungarianTracker(Tracker):
    def __init__(self, max_dist=25, max_age=3, q=1.0, r=1.0):
        self.max_dist, self.max_age, self.q, self.r = max_dist, max_age, q, r

    def track(self, label_frames):
        tracks, live, nid = {}, {}, 0
        for f, pts in enumerate(label_frames):
            for t in live.values(): t.predict(self.q)
            ids, mt, md = list(live), set(), set()
            if ids and len(pts):
                d = cdist([live[i].x[:2] for i in ids], pts)
                cost = np.where(d <= self.max_dist, d, 1e6)
                for a, b in zip(*linear_sum_assignment(cost)):
                    if cost[a, b] < 1e6:
                        live[ids[a]].update(np.asarray(pts[b]), self.r)
                        tracks[ids[a]][f] = tuple(pts[b]); mt.add(ids[a]); md.add(b)
            for i in ids:
                if i not in mt:
                    live[i].missed += 1
                    if live[i].missed > self.max_age: del live[i]
            for b in range(len(pts)):
                if b not in md:
                    live[nid] = _KT(pts[b], self.r); tracks[nid] = {f: tuple(pts[b])}; nid += 1
        return tracks
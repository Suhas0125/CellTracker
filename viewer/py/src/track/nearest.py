import numpy as np
from scipy.spatial.distance import cdist
from src.interfaces import Tracker

class NearestNeighbourTracker(Tracker):
    def __init__(self, max_dist=25): self.max_dist = max_dist

    def track(self, label_frames):             # label_frames: list of (N,2) arrays
        tracks, active, nid = {}, {}, 0         # active: id -> last (x, y)
        for f, pts in enumerate(label_frames):
            new_active, used = {}, set()
            if active and len(pts):
                ids = list(active)
                d = cdist([active[i] for i in ids], pts)
                for a, b in sorted(np.ndindex(*d.shape), key=lambda ij: d[ij]):
                    if d[a, b] > self.max_dist: break
                    if ids[a] in new_active or b in used: continue
                    new_active[ids[a]] = tuple(pts[b]); used.add(b)
                    tracks[ids[a]][f] = tuple(pts[b])
            for b in range(len(pts)):
                if b not in used:
                    tracks[nid] = {f: tuple(pts[b])}; new_active[nid] = tuple(pts[b]); nid += 1
            active = new_active                 # unmatched tracks die at once (no gap handling)
        return tracks
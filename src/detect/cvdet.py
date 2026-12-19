import numpy as np, cv2
from src.interfaces import Detector

def hmax(dist, h):
    """h-maxima by morphological reconstruction: peaks that rise at least h above their surroundings."""
    k, marker = np.ones((3, 3), np.uint8), dist - h
    while True:
        nxt = np.minimum(cv2.dilate(marker, k), dist)
        if np.array_equal(nxt, marker): break
        marker = nxt
    return (dist - marker) >= (h - 1e-4)

class CVDetector(Detector):
    def __init__(self, sigma=2, bg_sigma=25, min_area=30, h=1.0, thr_scale=0.3, frag_area=60):
        self.sigma, self.bg_sigma, self.min_area = sigma, bg_sigma, min_area
        self.h, self.thr_scale, self.frag_area = h, thr_scale, frag_area

    def detect(self, frame):
        x = frame.astype(np.float32)
        lo_, hi_ = np.percentile(x, 1), np.percentile(x, 99.8)
        x = (x - lo_) / (hi_ - lo_ + 1e-9)
        sm = cv2.GaussianBlur(x, (0, 0), self.sigma) - cv2.GaussianBlur(x, (0, 0), self.bg_sigma)
        lo, hi = float(sm.min()), float(sm.max())
        u8 = ((sm - lo) / (hi - lo + 1e-9) * 255).astype(np.uint8)
        t, _ = cv2.threshold(u8, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        mask = (sm > (lo + t / 255 * (hi - lo)) * self.thr_scale).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
        keep = np.zeros(n, bool); keep[1:] = st[1:, cv2.CC_STAT_AREA] >= self.min_area
        lab = np.asarray(lab, dtype=np.int32)
        mask = keep[lab].astype(np.uint8)
        cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        mask = np.zeros_like(mask); cv2.drawContours(mask, cnts, -1, 1, -1)       # fill holes
        if not mask.any(): return np.zeros(mask.shape, np.int32)
        dist = cv2.GaussianBlur(cv2.distanceTransform(mask, cv2.DIST_L2, 5), (0, 0), 1)
        _, pk = cv2.connectedComponents((hmax(dist, self.h) & (mask > 0)).astype(np.uint8))
        markers = (pk + 1).astype(np.int32)                  # background = 1, cells = 2..
        markers[(mask > 0) & (pk == 0)] = 0                  # unknown region to flood
        img3 = cv2.cvtColor(255 - cv2.normalize(dist, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8),
                            cv2.COLOR_GRAY2BGR)
        cv2.watershed(img3, markers)
        out = np.where(markers >= 2, markers - 1, 0).astype(np.int32)
        return self._merge(out)

    def _merge(self, out):
        k = np.ones((3, 3), np.uint8)
        ids, cnt = np.unique(out, return_counts=True)
        for l, c in zip(ids, cnt):
            if l == 0 or c >= self.frag_area: continue
            m = (out == l).astype(np.uint8)
            ring = cv2.dilate(m, k, iterations=2) - m
            nb = out[ring > 0]; nb = nb[(nb != 0) & (nb != l)]
            if len(nb): out[out == l] = np.bincount(nb).argmax()   # tiny fragment joins its main neighbour
        return out
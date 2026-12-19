import glob, numpy as np, cv2, tifffile
from src.metrics.tracking_metrics import evaluate
from src.track.kalman import KalmanHungarianTracker
from src.data_ctc import load_truth, load_parents, detect_all_feat
from src.detect.classic import ClassicDetector

seq = "data/Fluo-N2DL-HeLa/01"
truth, par, feats = load_truth(seq), load_parents(seq), detect_all_feat(seq, ClassicDetector())
tracks = KalmanHungarianTracker(25, 6).track([d[:, :2] for d in feats])
m = evaluate(tracks, truth, radius=10, parents=par)
files = sorted(glob.glob(seq + "/t*.tif"))
pf = {}
for tid, t in tracks.items():
    for f, (x, y) in t.items(): pf.setdefault(f, []).append((tid, x, y))

unexp = []
for gid, f in m["switch_events"]:
    x, y = truth[gid][f]; px, py = truth[gid].get(f - 1, (x, y))
    d = np.hypot(feats[f][:, 0] - x, feats[f][:, 1] - y) if len(feats[f]) else np.array([1e9])
    if np.hypot(x - px, y - py) <= 20 and d.min() <= 6 and (d < 12).sum() < 2:
        unexp.append((gid, f))

def panel(f, gid, cx_, cy_):
    im = tifffile.imread(files[f]).astype(np.float32)
    lo, hi = np.percentile(im, 1), np.percentile(im, 99.8)
    im = (np.clip((im - lo) / (hi - lo + 1e-9), 0, 1) ** 0.5 * 255).astype(np.uint8)
    im = cv2.copyMakeBorder(cv2.cvtColor(im, cv2.COLOR_GRAY2BGR), 40, 40, 40, 40, cv2.BORDER_CONSTANT)
    X, Y = int(cx_) + 40, int(cy_) + 40
    c = cv2.resize(im[Y - 40:Y + 40, X - 40:X + 40], (320, 320), interpolation=cv2.INTER_NEAREST)
    for tid, px, py in pf.get(f, []):
        u, v = int((px - cx_ + 40) * 4), int((py - cy_ + 40) * 4)
        if 0 <= u < 320 and 0 <= v < 320:
            col = tuple(int(k) for k in np.random.default_rng(tid).integers(90, 255, 3))
            cv2.circle(c, (u, v), 14, col, 1)
            cv2.putText(c, str(tid), (u + 8, v - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.45, col, 1)
    g = truth[gid].get(f)
    if g: cv2.drawMarker(c, (int((g[0] - cx_ + 40) * 4), int((g[1] - cy_ + 40) * 4)), (0, 255, 0), cv2.MARKER_CROSS, 14, 1)
    cv2.putText(c, f"t{f}", (5, 15), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    return c

print("unexplained", len(unexp))
rows = []
for gid, f in unexp[::max(1, len(unexp) // 6)][:6]:
    x, y = truth[gid][f]
    rows.append(np.hstack([panel(f - 1, gid, x, y), panel(f, gid, x, y)]))
cv2.imwrite("unexplained.png", np.vstack(rows))
import glob, os, re, time, numpy as np, tifffile
from src.detect.classic import ClassicDetector
from src.detect.cvdet import CVDetector

SEQ = "data/Fluo-N2DL-HeLa/01"
files = sorted(glob.glob(SEQ + "_GT/TRA/man_track*.tif"))[::5]
data = [(tifffile.imread(f), tifffile.imread(f"{SEQ}/t{re.findall(r'(\d+)\.tif', os.path.basename(f))[0]}.tif")) for f in files]

def score(det):
    tp = fp = missed = split = merged = 0
    t0 = time.perf_counter()
    for gt, img in data:
        pr = det.detect(img)
        ids = {p: set(np.unique(gt[pr == p])) - {0} for p in np.unique(pr) if p}
        fp += sum(1 for s in ids.values() if not s)
        for g in np.unique(gt)[1:]:
            hit = [p for p, s in ids.items() if g in s]
            if not hit: missed += 1
            elif len(hit) > 1: split += 1
            elif len(ids[hit[0]]) > 1: merged += 1
            else: tp += 1
    dt = (time.perf_counter() - t0) / len(data)
    p = tp / max(tp + fp, 1); r = tp / max(tp + missed + split + merged, 1)
    return f"P {p:.3f} R {r:.3f} F1 {2*p*r/max(p+r,1e-9):.3f} | missed {missed} split {split} merged {merged} FP {fp} | {dt*1000:.0f} ms/frame"

print("skimage ", score(ClassicDetector()))
for h in [0.5, 1.0, 1.5, 2.0]:
    for fa in [0, 60]:
        print(f"cv h={h} frag={fa}", score(CVDetector(h=h, frag_area=fa)))
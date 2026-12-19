import glob, os, re, itertools, numpy as np, tifffile
from src.detect.classic import ClassicDetector

SEQ = "data/Fluo-N2DL-HeLa/01"
files = sorted(glob.glob(SEQ + "_GT/TRA/man_track*.tif"))[::5]
data = [(tifffile.imread(f), tifffile.imread(f"{SEQ}/t{re.findall(r'(\d+)\.tif', os.path.basename(f))[0]}.tif")) for f in files]

def score(det):
    tp = fp = missed = split = 0
    for gt, img in data:
        pr = det.detect(img)
        p_ids = {p: set(np.unique(gt[pr == p])) - {0} for p in np.unique(pr) if p}
        fp += sum(1 for s in p_ids.values() if not s)
        for g in np.unique(gt)[1:]:
            hit = [p for p, s in p_ids.items() if g in s]
            if len(hit) == 1 and len(p_ids[hit[0]]) == 1: tp += 1
            elif len(hit) == 0: missed += 1
            else: split += 1
    p = tp / max(tp + fp, 1); r = tp / max(tp + missed + split, 1)
    return tp, fp, missed, split, p, r, 2 * p * r / max(p + r, 1e-9)

for thr, pd, sg in itertools.product([0.3, 0.5, 0.7, 1.0], [5, 7, 9], [1, 2]):
    t = score(ClassicDetector(sigma=sg, peak_dist=pd, thr_scale=thr, min_area=30))
    print(f"thr {thr} peak {pd} sigma {sg} | missed {t[2]} split/merged {t[3]} FP {t[1]} | P {t[4]:.3f} R {t[5]:.3f} F1 {t[6]:.3f}")
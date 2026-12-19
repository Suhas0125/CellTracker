import glob, os, re, numpy as np, tifffile
from src.detect.classic import ClassicDetector

SEQ = "data/Fluo-N2DL-HeLa/01"
det = ClassicDetector()
tp = fp = merged = missed = 0
for gp in sorted(glob.glob(SEQ + "_GT/TRA/man_track*.tif")):
    idx = re.findall(r"(\d+)\.tif", os.path.basename(gp))[0]
    gt = tifffile.imread(gp)
    pr = det.detect(tifffile.imread(f"{SEQ}/t{idx}.tif"))
    p_ids = {p: set(np.unique(gt[pr == p])) - {0} for p in np.unique(pr) if p}
    fp += sum(1 for s in p_ids.values() if not s)
    merged += sum(1 for s in p_ids.values() if len(s) > 1)
    for g in np.unique(gt)[1:]:
        hit = [p for p, s in p_ids.items() if g in s]
        if len(hit) == 1 and len(p_ids[hit[0]]) == 1: tp += 1
        else: missed += 1
p = tp / max(tp + fp, 1); r = tp / max(tp + missed, 1)
print(f"TP {tp} FP {fp} merged_preds {merged} missed/split {missed} | P {p:.3f} R {r:.3f} F1 {2*p*r/max(p+r,1e-9):.3f}")
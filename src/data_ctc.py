import glob, os, re, numpy as np, tifffile
from skimage import measure

def load_truth(seq):
    truth = {}
    for f in sorted(glob.glob(f"{seq}_GT/TRA/man_track*.tif")):
        t = int(re.findall(r"(\d+)\.tif", os.path.basename(f))[0])
        for r in measure.regionprops(tifffile.imread(f)):
            truth.setdefault(r.label, {})[t] = tuple(r.centroid[::-1])
    return truth

def detect_all(seq, detector):
    from src.detect.classic import centroids
    files = sorted(glob.glob(f"{seq}/t*.tif"))
    return [centroids(detector.detect(tifffile.imread(f))) for f in files]
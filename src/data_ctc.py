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

def detect_all_feat(seq, detector, workers=4):
    from concurrent.futures import ThreadPoolExecutor
    from src.detect.classic import features
    def one(f):
        im = tifffile.imread(f)
        return features(detector.detect(im), im)
    with ThreadPoolExecutor(max_workers=workers) as ex:
        return list(ex.map(one, sorted(glob.glob(f"{seq}/t*.tif"))))

def load_parents(seq):
    a = np.loadtxt(f"{seq}_GT/TRA/man_track.txt", dtype=int)
    return {int(l): int(p) for l, b, e, p in a if p > 0}
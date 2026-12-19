import glob, json, os, numpy as np, cv2, tifffile
from typing import TypedDict
from src.track.nearest import NearestNeighbourTracker
from src.track.kalman import KalmanHungarianTracker
from src.track.tracklet import TrackletTracker
from src.track.flow import FlowTracker
from src.data_ctc import load_truth, detect_all_feat
from src.detect.classic import ClassicDetector

class TrackletConfig(TypedDict):
    link_gate: int
    max_gap: int
    join_gate: int
    amb: int
    max_cost: int
    w_gap: float
    ratio: float
    w_size: float
    w_int: float
    w_mot: float

class FlowConfig(TypedDict):
    gate: int
    max_gap: int
    birth: float
    death: float
    w_gap: float

C_CFG: TrackletConfig = {
    "link_gate": 25,
    "max_gap": 10,
    "join_gate": 25,
    "amb": 0,
    "max_cost": 3,
    "w_gap": 0.1,
    "ratio": 0.5,
    "w_size": 2.0,
    "w_int": 1.0,
    "w_mot": 0.5,
}
F_CFG: FlowConfig = {
    "gate": 30,
    "max_gap": 10,
    "birth": 2.5,
    "death": 2.5,
    "w_gap": 0.3,
}
for sid in ["01", "02"]:
    seq = f"data/Fluo-N2DL-HeLa/{sid}"; out = f"viewer/data/{sid}"
    os.makedirs(out + "/frames", exist_ok=True)
    files = sorted(glob.glob(seq + "/t*.tif"))
    im = None
    for i, f in enumerate(files):
        im = tifffile.imread(f).astype(np.float32)
        lo, hi = np.percentile(im, 1), np.percentile(im, 99.8)
        im8 = (np.clip((im - lo) / (hi - lo + 1e-9), 0, 1) ** 0.5 * 255).astype(np.uint8)
        cv2.imwrite(f"{out}/frames/{i:03d}.jpg", im8, [cv2.IMWRITE_JPEG_QUALITY, 85])
    feats = detect_all_feat(seq, ClassicDetector()); xy = [d[:, :2] for d in feats]
    trk = {"A": NearestNeighbourTracker(25).track(xy), "B": KalmanHungarianTracker(25, 10, 1.0, 1.0).track(xy),
           "C": TrackletTracker(**C_CFG).track(feats), "F": FlowTracker(**F_CFG).track(feats),
           "GT": load_truth(seq)}
    assert im is not None, f"No TIFF frames found in {seq}"
    data = {"frames": len(files), "w": int(im.shape[1]), "h": int(im.shape[0]), "um_per_px": 0.645, "min_per_frame": 30,
            "tracks": {k: {str(i): [[f, round(x, 1), round(y, 1)] for f, (x, y) in sorted(t.items())] for i, t in v.items()}
                       for k, v in trk.items()}}
    json.dump(data, open(out + "/tracks.json", "w"))
    print(sid, len(files), "frames exported")
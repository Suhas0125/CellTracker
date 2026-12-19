import numpy as np
from src.toy import make_scenario
from src.metrics.tracking_metrics import evaluate
from src.track.nearest import NearestNeighbourTracker
from src.track.kalman import KalmanHungarianTracker
from src.track.tracklet import TrackletTracker
from src.track.flow import FlowTracker
from src.detect.classic import ClassicDetector, centroids

def _xy(d): return [x[:, :2] for x in d]

def test_all_perfect_when_far():
    truth, dets = make_scenario("far", features=True)
    for tr, inp in [(NearestNeighbourTracker(25), _xy(dets)),
                    (KalmanHungarianTracker(25, 10, 1.0, 1.0), _xy(dets)),
                    (TrackletTracker(), dets), (FlowTracker(), dets)]:
        m = evaluate(tr.track(inp), truth, radius=5)
        assert m["id_switches"] == 0 and m["completeness"] == 1.0

def test_kalman_resolves_crossing():
    truth, dets = make_scenario("crossing", features=True)
    assert evaluate(KalmanHungarianTracker(25, 10).track(_xy(dets)), truth, radius=5)["id_switches"] == 0

def test_kalman_bridges_gap():
    truth, dets = make_scenario("gap", features=True)
    assert evaluate(KalmanHungarianTracker(25, 10).track(_xy(dets)), truth, radius=5)["id_switches"] == 0

def test_detector_counts_blobs():
    yy, xx = np.mgrid[:200, :200]
    img = np.full((200, 200), 33000.0)
    for cx, cy in [(40, 40), (150, 50), (100, 150)]:
        img += 1500 * np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * 8 ** 2))
    assert len(centroids(ClassicDetector().detect(img.astype(np.uint16)))) == 3
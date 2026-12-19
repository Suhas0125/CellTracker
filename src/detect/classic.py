import numpy as np
from scipy import ndimage as ndi
from skimage import filters, morphology, segmentation, feature, measure
from src.interfaces import Detector

class ClassicDetector(Detector):
    def __init__(self, sigma=2, bg_sigma=25, min_area=30, peak_dist=7, thr_scale=0.3):
        self.sigma, self.bg_sigma = sigma, bg_sigma
        self.min_area, self.peak_dist, self.thr_scale = min_area, peak_dist, thr_scale

    def detect(self, frame):
        x = frame.astype(np.float32)
        x = (x - np.percentile(x, 1)) / (np.percentile(x, 99.8) - np.percentile(x, 1) + 1e-9)
        sm = filters.gaussian(x, self.sigma)
        sm = sm - filters.gaussian(x, self.bg_sigma)          # remove background
        mask = sm > filters.threshold_otsu(sm) * self.thr_scale
        mask = morphology.remove_small_objects(mask, self.min_area)
        mask = ndi.binary_fill_holes(mask)
        if mask is None:
            mask = np.zeros(x.shape, dtype=bool)
        dist = np.asarray(ndi.distance_transform_edt(mask), dtype=np.float32)
        pk = feature.peak_local_max(filters.gaussian(dist, 1), min_distance=self.peak_dist,
                                    labels=measure.label(mask), exclude_border=False)
        markers = np.zeros(mask.shape, int)
        markers[tuple(pk.T)] = np.arange(1, len(pk) + 1)
        return segmentation.watershed(-dist, markers, mask=mask)

def centroids(labels):
    return np.array([r.centroid[::-1] for r in measure.regionprops(labels)]).reshape(-1, 2)  # (x, y)

def features(labels, frame):
    x = frame.astype(np.float32)
    x = (x - np.percentile(x, 1)) / (np.percentile(x, 99.8) - np.percentile(x, 1) + 1e-9)
    return np.array([[r.centroid[1], r.centroid[0], r.area, r.mean_intensity]
                     for r in measure.regionprops(labels, intensity_image=x)]).reshape(-1, 4)
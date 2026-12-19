# Phase 2: Detection
**Goal:** find nuclei in HeLa frames. **Date:** 19-12-2026

## Step 1: Classic detector
- **Did:** normalise (1st to 99.8th percentile), Gaussian blur, subtract a wide Gaussian (background), Otsu threshold, remove small objects, fill holes, distance transform, peak markers, watershed.
- **Files:** `src/detect/classic.py` (`ClassicDetector`, `centroids`, `features`).
- **Data:** HeLa 01.

## Step 2: Evaluation, and a scoring mistake
- **Did:** first scored against `SEG` ground truth: precision 0.14 (looked terrible). Cause: SEG annotates only some cells, so correct detections counted as false positives. Switched to `TRA` (every cell, every frame).
- **Files:** `scripts/eval_detect.py`.
- **Result with defaults:** TP 6107, FP 451, merged 80, missed/split 2532. P 0.931, R 0.707, F1 0.804.

## Step 3: Tuning (seq 01 only, every 5th frame)
- **Did:** 24-combination sweep of threshold scale, peak distance and sigma. Lower thresholds recovered dim nuclei.
- **Files:** `scripts/tune_detect.py`.
- **Frozen:** thr 0.3, peak 7, sigma 2, min_area 30: F1 0.890 (P 0.911, R 0.869). Stopped there: the tracker needs good centroids, not a perfect mask.
- **Bugs:** `ModuleNotFoundError: tifffile` because the venv was not active. `min_size` FutureWarning (left alone, renaming changes behaviour). `mean_intensity` deprecation (safe to rename to `intensity_mean`).

## Step 4 (P2b): OpenCV detector, tested and not adopted
- **Did:** rewrote the detector with `cv2.GaussianBlur`, `cv2.threshold`, `connectedComponentsWithStats`, `distanceTransform`, h-maxima markers, `cv2.watershed`, and a tiny-fragment merge.
- **Files:** `src/detect/cvdet.py`, `scripts/eval_cv.py`.
- **Result:** precision 0.968 (FP 46 vs 151), but recall 0.79 vs 0.87, F1 0.87 vs 0.89. Split plus merged errors about 200 vs 58. Slower (670 to 980 ms/frame vs 515).
- **Decision:** keep the skimage detector for all final results. The OpenCV one is exploratory. Likely cause: my h-maxima markers differ from `peak_local_max`; not debugged further.

## Findings
- Detection completeness is 0.81 to 0.84 on HeLa, a ceiling for every tracker.
- Visual check of unexplained tracker errors later (P5) showed many come from split, merged or fragmented detections.

## Phase summary
Done: ✔ detector F1 0.89 ✔ OpenCV alternative benchmarked. Next: P3.
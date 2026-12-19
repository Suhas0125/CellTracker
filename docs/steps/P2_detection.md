# Phase 2: Detection
**Goal:** find nuclei in HeLa frames. **Date:** 18-12-2026

## Step 1: Classic detector
- **Did:** normalise, subtract background (Gaussian), Otsu threshold, fill holes, distance-transform watershed.
- **Folders/files:** `src/detect/classic.py`
- **Data:** HeLa 01 images
- **Bugs/mishaps:** `min_size` FutureWarning (harmless).
- **Result:** works

## Step 2: Evaluation
- **Did:** first scored against SEG GT: precision 0.14, because SEG annotates only some cells, so correct detections counted as false positives. Switched to TRA GT (every cell, every frame).
- **Folders/files:** `scripts/eval_detect.py`
- **Result:** default settings: F1 0.804 (P 0.931, R 0.707)

## Step 3: Tuning (seq 01 only, every 5th frame)
- **Did:** sweep of thr, peak_dist, sigma.
- **Folders/files:** `scripts/tune_detect.py`
- **Result:** frozen thr 0.3, peak 7, sigma 2: F1 0.890 (P 0.911, R 0.869). Lower thresholds recover dim nuclei. Seq 02 untouched.

## Phase summary
Done: ✔ detector F1 0.89. Next: P3, baseline A.
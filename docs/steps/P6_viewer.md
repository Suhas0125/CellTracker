# Phase 6: Viewer
**Goal:** inspect tracks interactively. **Date:** 19-12-2026

## Step 1: Export
- **Did:** OpenCV converts the 16-bit TIFFs to 8-bit JPEGs (percentile stretch, gamma 0.5, quality 85). All tracker outputs (GT, A, B, C, F) go into one JSON per sequence, with `um_per_px` 0.645 and `min_per_frame` 30.
- **Files:** `scripts/export_viewer.py`; output `viewer/data/{01,02}/{frames/000.jpg..091.jpg, tracks.json}` (git-ignored, 92 frames each).

## Step 2: Three.js page
- **Did:** orthographic camera, image plane with the frame texture, trails as lines and dots coloured by ID, slider and play, sequence and tracker dropdowns, adjustable trail length, click a cell to see its track: detections, frame range, path length (µm) and mean speed (µm/h).
- **Files:** `viewer/index.html` (Three.js r128 from cdnjs), served with `python -m http.server`.
- **Bugs:** the file was first saved inside `viewer/data/`, so the page requested `/data/data/...` (404). Moved to `viewer/`. Browsers block `fetch` from `file://`, so a local server is required. Ctrl+F5 for cache.
- **Result:** both sequences, five track sets, all working; also hosted on S3 (P7).

## Phase summary
Done: ✔ viewer. Next: P7.
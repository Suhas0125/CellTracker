# Phase 6: Viewer
**Goal:** inspect tracks interactively. **Date:** 19-12-2026

## Step 1: Export
- **Did:** OpenCV converts 16-bit TIFFs to 8-bit JPEGs (gamma 0.5), and all tracker outputs (GT, A, B, C, F) go to JSON.
- **Files:** `scripts/export_viewer.py`, `viewer/data/{01,02}/{frames,tracks.json}` (git-ignored)

## Step 2: Three.js page
- **Did:** orthographic camera, image plane, track trails and dots, slider and play, tracker dropdown, click-for-stats (µm and µm/h from 0.645 µm/px, 30 min/frame).
- **Files:** `viewer/index.html` (served with `python -m http.server`)
- **Bugs:** the file was saved inside `viewer/data/`, so the page requested `/data/data/...`. Moved to `viewer/`.
- **Result:** both sequences, five track sets, all working.

## Phase summary
Done: ✔ viewer. Next: P7, AWS, tests, README.
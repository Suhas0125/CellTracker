# Phase 3: Baseline A (nearest neighbour)
**Goal:** the simplest tracker, as the reference point. **Date:** 19-12-2026

## Step 1: Data loaders
- **Did:** `load_truth` reads `TRA` label images into `{id: {frame: (x, y)}}`. `detect_all` runs the detector over a sequence and returns centroid arrays.
- **Files:** `src/data_ctc.py`.

## Step 2: Tracker
- **Did:** greedy nearest-neighbour linking, gate 25 px. Unmatched tracks die at once (no gap handling).
- **Files:** `src/track/nearest.py`, `scripts/run_baseline_a.py`.
- **Bugs:** output was empty because `2>$null` hid a crash. Run without it when output is missing. (Parameter renamed to `label_frames` to match the interface.)

## Results
| Data | ID switches | Fragments | Wrong joins | Completeness |
|---|---|---|---|---|
| toy far | 0 | 0 | 0 | 1.0 |
| toy crossing | 2 | 2 | 2 | 1.0 |
| toy gap | 1 | 1 | 0 | 0.938 |
| toy crowd | 114 | 115 | 67 | 0.953 |
| HeLa 01 | 87 | 350 | 132 | 0.837 |
(Wrong joins here include parent-to-daughter links; recomputed in P5: 42.)

## Findings
- Perfect when cells are far apart, fails at crossings, gaps and crowds, as expected for a naive tracker.

## Phase summary
Done: ✔ baseline A. Next: P4.
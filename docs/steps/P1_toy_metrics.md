# Phase 1: Toy world and metrics
**Goal:** debug tracking logic where the truth is known. **Date:** 18-12-2026

## Step 1: Toy generator
- **Did:** `make_scenario` with far, crossing, gap and crowd cases. It returns truth and shuffled point detections.
- **Folders/files:** `src/toy.py`
- **Data:** synthetic only (debugging, never used for final claims)
- **Bugs/mishaps:** none
- **Result:** four scenarios with known IDs

## Step 2: Metrics
- **Did:** `evaluate()` matches predicted and true points per frame (Hungarian, radius 5), then counts ID switches, fragments, wrong joins and completeness.
- **Folders/files:** `src/metrics/tracking_metrics.py`, `src/metrics/__init__.py`
- **Bugs/mishaps:** none
- **Result:** metrics ready for trackers A, B and C

## Step 3: Tests
- **Did:** perfect-tracking and forced-swap tests.
- **Folders/files:** `tests/test_metrics.py`
- **Result:** 2 passed

## Phase summary
Done: ✔ toy world ✔ metrics ✔ tests. Next: P2, detection.
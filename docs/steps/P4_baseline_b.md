# Phase 4: Baseline B (Kalman + Hungarian)
**Goal:** add motion prediction and global assignment. **Date:** 19-12-2026

## Step 1: Tracker
- **Did:** constant-velocity Kalman filter per track, Hungarian assignment with distance gate, tracks survive up to `max_age` missed frames.
- **Files:** `src/track/kalman.py`, `scripts/run_baseline_b.py`.

## Step 2: First results (gate 25, max_age 3)
| Data | A (switches / fragments / wrong) | B |
|---|---|---|
| toy crossing | 2 / 2 / 2 | 4 / 4 / 4 |
| toy gap | 1 / 1 / 0 | 1 / 1 / 0 |
| toy crowd | 114 / 115 / 67 | 43 / 93 / 43 |
| HeLa 01 | 87 / 350 / 132 | 63 / 346 / 128 |

## Step 3: max_age 3 to 6
- Toy gap: switches 1 to 0 (the 5-frame gap is bridged). HeLa B: 59 switches, fragments unchanged (348).
- **Finding:** HeLa fragments are not caused by short gaps. About 16% of true cell-frames are never detected (completeness 0.837), plus large motion and divisions.

## Step 4: Fixes before P5
- Added `ids_per_cell`. Toy crossing offset by 4 px: A 4 switches, B 0, so the earlier "B worse than A" was an overlap artifact.
- Gate sweep on HeLa 01 (B): gate 15: 116 switches; 25: 59; 40: 59 (more wrong joins); 60: 157. Kept 25.
- **Files:** `scripts/sweep_gate.py`.

## Step 5: Fair tuning
- **Did:** swept gate, max_age, q, r on seq 01 (so B got comparable tuning to C and F).
- **Files:** `scripts/tune_b.py`.
- **Frozen:** gate 25, max_age 10, q 1, r 1: 57 switches, ids/cell 1.155, 40 wrong joins.

## Findings
- Prediction plus global matching helps in crowds (114 to 43 switches). On HeLa, B only modestly beats A (87 to 57 switches), because nuclei move erratically between frames 30 min apart.

## Phase summary
Done: ✔ baseline B tuned and frozen. Next: P5.
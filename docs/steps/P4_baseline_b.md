# Phase 4: Baseline B (Kalman + Hungarian)
**Goal:** add motion prediction and global assignment. **Date:** 18-12-2026

## Step 1: Tracker
- **Did:** constant-velocity Kalman filter per track, Hungarian assignment with distance gating (25 px), tracks survive up to 3 missed frames.
- **Folders/files:** `src/track/kalman.py`, `scripts/run_baseline_b.py`
- **Data:** toy scenarios, HeLa 01 (frozen detector)
- **Bugs/mishaps:** none

## Results (ID switches / fragments / wrong joins)
| Data | A | B |
|---|---|---|
| toy crossing | 2 / 2 / 2 | 4 / 4 / 4 |
| toy gap | 1 / 1 / 0 | 1 / 1 / 0 |
| toy crowd | 114 / 115 / 67 | 43 / 93 / 43 |
| HeLa 01 | 87 / 350 / 132 | 63 / 346 / 128 |

## Findings
- Global matching and prediction cut ID switches in crowds.
- Fragments barely change on HeLa: gaps and missed detections dominate.
- Crossing: exact overlap is ambiguous for position and motion alone, so an appearance cue is needed.
- Toy gap (5 frames) exceeds max_age (3).

## Phase summary
Done: ✔ baseline B. Next: AWS hello-world (about 1 h), then P5.

## Extra: max_age 3 → 6
- Toy gap: switches 1 → 0 (gap bridged). HeLa 01 B: 63 → 59 switches, fragments 346 → 348, wrong joins 128 → 131.
- Conclusion: HeLa fragments come from detection misses (completeness 0.837) and large motion, not short gaps. Fragments count any interruption, even when the ID is kept.
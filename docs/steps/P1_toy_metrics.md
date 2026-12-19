# Phase 1: Toy world and metrics
**Goal:** debug tracking logic where the truth is known. **Date:** 19-12-2026

## Step 1: Toy generator
- **Did:** `make_scenario(name, n, seed, features)` with four scenarios: far apart, crossing, gap (a cell vanishes 5 frames), crowd (30 random walkers, 5% missed detections). Detections are shuffled points with noise. Later versions add per-cell size and brightness (`features=True`).
- **Files:** `src/toy.py`. **Data:** synthetic only.
- **Choice:** the size and brightness noise uses a second random stream, so the baseline numbers stayed identical.

## Step 2: Metrics
- **Did:** `evaluate(pred, truth, radius, parents)` matches predicted and true points per frame (Hungarian, within radius), then counts:
  - `id_switches`: a true cell's matched predicted ID changes.
  - `ids_per_cell`: average distinct predicted IDs per true cell (1.0 = perfect; added in P4).
  - `fragments`: interruptions, including missing frames (weak metric, kept only as a detection-ceiling indicator).
  - `wrong_joins`: a predicted track jumps between two true cells (parent-to-daughter links excluded since P5).
  - `division_links`: parent-to-daughter links (added in P5).
  - `completeness`: share of true cell-frames matched.
- **Files:** `src/metrics/tracking_metrics.py`, `src/metrics/__init__.py`.

## Step 3: Tests
- **Did:** perfect tracking gives zero errors; a forced swap gives 2 switches. Later: `ids_per_cell == 1.0` when perfect.
- **Files:** `tests/test_metrics.py`. **Result:** 2 passed.

## Bugs and fixes (found later)
- Toy crossing placed both cells at exactly the same point, so the scorer itself guessed. Fixed with a 4 px offset (P4).

## Phase summary
Done: ✔ toy world ✔ metrics ✔ tests. Next: P2.
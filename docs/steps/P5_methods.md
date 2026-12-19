# Phase 5: Own method and final comparison

## Frozen before seq 02 (tuned on HeLa 01 only)
- Detector: skimage classic, thr 0.3, peak 7, sigma 2 (OpenCV detector tested, F1 0.871 vs 0.890, kept as exploratory)
- A: nearest neighbour, gate 25
- B: Kalman + Hungarian, gate 25, max_age 10, q 1, r 1 (tuned: 57 switches)
- C: tracklets, amb 0, max_cost 3, w_gap 0.1, ratio 0.5, w_size 2, w_int 1, w_mot 0.5 (hand-weighted, ~100 runs on 01)
- F: global flow, gate 30, max_gap 10, birth=death 2.5, w_gap 0.3
- Exploratory, not in final table: learned association cost
- Metrics: id_switches, ids_per_cell, wrong_joins, division_links (parent to daughter links scored separately)
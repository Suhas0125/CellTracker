# Phase 5: Own method and final comparison

## Frozen before seq 02 (tuned on HeLa 01 only)
- Detector: skimage classic, thr 0.3, peak 7, sigma 2 (OpenCV detector tested, F1 0.871 vs 0.890, kept as exploratory)
- A: nearest neighbour, gate 25
- B: Kalman + Hungarian, gate 25, max_age 10, q 1, r 1 (tuned: 57 switches)
- C: tracklets, amb 0, max_cost 3, w_gap 0.1, ratio 0.5, w_size 2, w_int 1, w_mot 0.5 (hand-weighted, ~100 runs on 01)
- F: global flow, gate 30, max_gap 10, birth=death 2.5, w_gap 0.3
- Exploratory, not in final table: learned association cost
- Metrics: id_switches, ids_per_cell, wrong_joins, division_links (parent to daughter links scored separately)

## Results (frozen configs, one run)
| Seq | Tracker | Switches | IDs/cell | Wrong | Div links |
|---|---|---|---|---|---|
| 01 dev | A / B / C / F | 87 / 57 / 89 / 67 | 1.310 / 1.155 / 1.298 / 1.155 | 42 / 40 / 38 / 48 | 90 / 92 / 34 / 97 |
| 02 unseen | A / B / C / F | 268 / 211 / 288 / 203 | 1.377 / 1.250 / 1.392 / 1.205 | 149 / 186 / 131 / 175 | 200 / 207 / 96 / 221 |

## Findings
- Flow (F) is best on unseen identity metrics by a small margin (about 4% fewer switches than B). Single sequence, no confidence intervals: roughly tied.
- Ranking flipped between 01 and 02 (B best, then F).
- C did not beat the baselines. Its low wrong joins come from linking half as many division edges.
- Appearance cues (size, intensity) gave no gain on HeLa, in the ablation, in the learned cost and in flow.
- Detection errors (merged or split nuclei, completeness 0.81 to 0.84) set the ceiling for every tracker.
- Limits: one dataset, custom centroid-based metrics (not official CTC TRA), no division handling, hand-tuned weights.
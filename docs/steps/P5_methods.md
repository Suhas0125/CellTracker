# Phase 5: Own method and final comparison
**Goal:** build tracker C, compare against A and B, test on unseen data. **Date:** 19-12-2026

## Step 1: Features for detections
- **Did:** toy generator gets per-cell size and brightness; detector outputs (x, y, area, mean intensity).
- **Files:** `src/toy.py`, `src/detect/classic.py` (`features`), `src/data_ctc.py` (`detect_all_feat`).
- **Bugs:** `features()` was missing from `classic.py`: the HeLa part of the ablation crashed with AttributeError. Added.

## Step 2: Tracker C (tracklets)
- **Did:** stage 1 links only unambiguous detections into tracklets (mutual nearest plus a ratio test). Stage 2 joins tracklets across gaps with a global assignment. Cost terms: position, gap, size, brightness, motion. Optional ambiguity rule.
- **Files:** `src/track/tracklet.py`, `scripts/ablation.py`, `scripts/tune_tracker.py`.
- **Toy ablation:** size or brightness alone fixed crossings (by design). Gap penalty 0.3 rejected a correct join (calibration, fixed with w_gap 0.1). `amb=0.3` cut wrong joins (35 to 15) but fragmented tracks (ids/cell 4.07).
- **HeLa ablation:** cues added almost nothing. Sweep (about 100 runs, seq 01) best: max_cost 3, w_gap 0.1, ratio 0.5, amb 0.

## Step 3: Metric correction (important)
- **Found:** HeLa has 94 divisions among 265 tracks (`scripts/check_div.py`). Parent-to-daughter links were counted as wrong joins.
- **Did:** `load_parents` reads `man_track.txt`; `evaluate` scores division links separately.
- **Retraction:** the earlier claim "C cuts wrong joins by 43%" was an artifact. C simply linked about half as many division edges (34 vs about 90).
- **Files:** `src/data_ctc.py`, `src/metrics/tracking_metrics.py`.

## Step 4: Exploratory methods (not in the final table)
- **Learned association cost:** logistic regression trained on frames before 46, tested on later frames. Landed between B and hand-weighted C. Features were not standardised, so coefficients are not comparable. (`scripts/try_learned.py`)
- **Global flow tracker F:** one assignment for links, gaps, births and deaths. (`src/track/flow.py`, `scripts/compare_all.py`)
- **OpenCV detector:** see P2.
- **Dropped idea:** division handling, because B's switches are rarely near divisions (7 of 59).

## Step 5: Error analysis (B on HeLa 01, 59 switches)
- **Did:** categorised the errors. Near division 7, crowded 12, other 40. Splitting "other": weak or off detection 15, big move 8, split detection 6, unexplained 30. A picture of 6 unexplained cases showed mostly split, merged or fragmented nuclei.
- **Files:** `scripts/error_analysis.py`, `scripts/error_analysis2.py`, `scripts/show_errors.py` (OpenCV drawing).
- **Conclusion:** detection quality is the main ceiling, not linking.

## Step 6: Fair tuning and freeze
- **Did:** swept F on seq 01. Configs frozen and committed before running seq 02.
- **Frozen:** detector thr 0.3, peak 7, sigma 2. A gate 25. B gate 25, max_age 10, q 1, r 1. C: amb 0, max_cost 3, w_gap 0.1, ratio 0.5, w_size 2, w_int 1, w_mot 0.5. F: gate 30, max_gap 10, birth=death 2.5, w_gap 0.3.
- **Files:** `scripts/tune_flow.py`, `scripts/final_run.py`, `results_final.json`.

## Results (one run, frozen)
| Seq | Tracker | Switches | IDs/cell | Wrong | Div links |
|---|---|---|---|---|---|
| 01 dev | A / B / C / F | 87 / 57 / 87 / 67 | 1.310 / 1.155 / 1.258 / 1.155 | 42 / 40 / 37 / 48 | 90 / 92 / 34 / 97 |
| 02 unseen | A / B / C / F | 268 / 211 / 276 / 203 | 1.377 / 1.250 / 1.367 / 1.205 | 149 / 186 / 128 / 175 | 200 / 207 / 98 / 221 |

## Findings
- F is best on unseen identity metrics by a small margin over B (about 4% fewer switches). One sequence, no confidence intervals: roughly tied. The ranking flipped between 01 and 02.
- C did not beat the baselines.
- Size and brightness gave no gain on HeLa.
- Detection errors cap every tracker (completeness 0.81 to 0.84).

## Limits and open items
- One dataset, custom centroid metrics (not official TRA), no division handling, hand-set C weights.
- F's best birth/death value was at the edge of the swept range (2.5).
- **Open item:** C on seq 01 gives 89 switches and 1.298 ids/cell in the final run, but 87 and 1.258 in the sweep with the same settings. Not traced (possible cause: the `model=None` branch edit in `tracklet.py`). Small, but unexplained.

## Phase summary
Done: ✔ four trackers ✔ fair tuning ✔ unseen run ✔ error analysis. Next: P6.

- **Checked:** `check_c.py` shows C is deterministic (87 switches, 1.258 ids/cell on seq 01). `final_run` reported 89 and 1.298. Cause: <config differed / not found>. Seq 02 numbers are as run and unchanged.

- **Resolved:** the first `final_run` built C with three extra inline arguments (`link_gate=25, max_gap=3, join_gate=25) instead of the frozen `C_CFG`. Fixed and rerun: seq 01 matches the sweep (87 switches, 1.258 ids/cell). Seq 02 C improved from 288 to 276 switches; A, B and F unchanged. The first results are kept in `results_final_v1.json`. Conclusion unchanged.

- **Resolved:** the first `final_run` built C with three extra inline arguments (`link_gate=25, max_gap=3, join_gate=25) instead of the frozen `C_CFG`. Fixed and rerun: seq 01 matches the sweep (87 switches, 1.258 ids/cell). Seq 02 C improved from 288 to 276 switches; A, B and F unchanged. The first results are kept in `results_final_v1.json`. Conclusion unchanged.
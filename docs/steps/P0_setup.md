# Phase 0: Setup
**Goal:** repo, environment, data, first frame loaded. **Date:** 18-12-2026

## Why this project (decision history)
- Started as WinterAtlas (3D plant tissue under cold stress). Dropped: no public paired control vs cold-stress image stacks. Simulating the stress would test algorithms, not biology.
- Considered SpatialOmics Fusion (Visium H&E + gene expression) and medical CT/MRI registration. Dropped: the aligned data left no hard problem, and CT/MRI was generic.
- Chose CellTrack: real public data with ground truth, a concrete problem (keeping cell identity through touching, crossing and disappearing), and a measurable answer.
- Rule set early: synthetic data for debugging only, claims on real data, no tuning on the test sequence, no claiming "better" unless the numbers show it.

## Step 1: Git and GitHub repo
- **Did:** `git init -b main`, first commit, installed GitHub CLI (`winget install GitHub.cli`), `gh auth login` (browser, gh as credential helper), `gh repo create CellTracker --public --source=. --remote=origin --push`.
- **Files:** `.git/`, `.gitignore` (ignores `.venv/`, `data/`, `__pycache__/`, `.vscode/`), `README.md`.
- **Bugs:** `gh` not recognised right after install: restart VSCode so PATH refreshes.
- **Result:** github.com/Suhas0125/CellTracker.

## Step 2: Folder scaffold
- **Did:** `mkdir` for the folders and `ni` (PowerShell alias of New-Item) for empty files.
- **Folders/files:** `src/{detect,track,metrics,viewer}`, `tests/`, `docs/steps/`, `docker/`, `data/`, `scripts/`; `src/__init__.py`, `src/interfaces.py`, `docs/SPEC.md`.

## Step 3: Python environment
- **Did:** `.venv`, installed numpy, opencv-python, scipy, scikit-image, tifffile, matplotlib, pytest, imagecodecs; `pip freeze > requirements.txt`.
- **Bugs:** typo `Acvtivate.ps1` (correct: `Activate.ps1`). Reading TIFFs failed with "LZW requires imagecodecs": `pip install imagecodecs` and re-freeze.

## Step 4: Dataset
- **Did:** used the Cell Tracking Challenge Fluo-N2DL-HeLa training set (already downloaded), placed in `data/`.
- **Contents:** `01`, `02` (images, 92 frames each), `01_GT`, `02_GT` (ground truth: `TRA` tracks for every cell, `SEG` sparse segmentation), `01_ST`, `02_ST` (silver-truth segmentation), `01_ERR_SEG`, `02_ERR_SEG` (deliberately imperfect segmentations).
- **Data facts:** HeLa H2B-GFP nuclei, Olympus IX81 10x, 0.645 µm/px, 30 min/frame, 182 MB (Mitocheck Consortium, Nature 2010).
- **Why this dataset:** bright nuclei (easy detection), dense touching cells (the problem under study), long frame gaps (matching is hard).
- **Considered and rejected:** BF-C2DL-MuSC (brightfield, would need a new detector and risked P5).

## Step 5: Interfaces
- **Did:** abstract classes `Detector`, `Tracker`, `Metric` (Strategy pattern).
- **Files:** `src/interfaces.py`. **Result:** trackers can be swapped without touching the pipeline.

## Step 6: First frame
- **Did:** loaded `01/t000.tif`, showed it with gamma 0.5 (`scripts/view_frame.py`).
- **Result:** shape (700, 1100), uint16, range 32995 to 34996. High background, about 2000 grey levels: normalise always, and dim nuclei need an adaptive threshold.

## Phase summary
Done: ✔ repo ✔ env ✔ data ✔ interfaces ✔ first frame. Next: P1.
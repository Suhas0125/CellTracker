# Phase 0: Setup
**Goal:** repo, environment, data and first frame loaded. **Date:** 18-12-2026

## Step 1: Git and GitHub repo
- **Did:** `git init -b main`, first commit, installed GitHub CLI, logged in with `gh auth login` (browser, gh as credential helper), then `gh repo create CellTracker --public --source=. --remote=origin --push`.
- **Folders/files:** `.git/`, `.gitignore` (ignores `.venv/`, `data/`, `__pycache__/`, `.vscode/`), `README.md`.
- **Data:** none.
- **Bugs/mishaps:** `gh` not recognised → installed with `winget install GitHub.cli`, then restarted VSCode so PATH refreshed.
- **Result:** remote repo at github.com/Suhas0125/CellTracker.

## Step 2: Folder scaffold
- **Did:** created the project layout with `mkdir` and empty files with `ni` (alias of `New-Item`).
- **Folders/files:** `src/{detect,track,metrics,viewer}`, `tests/`, `docs/steps/`, `docker/`, `data/`, `scripts/`; `src/__init__.py`, `src/interfaces.py`, `docs/SPEC.md`, `docs/steps/00_index.md`, `docs/steps/P0_setup.md`.
- **Data:** none.
- **Bugs/mishaps:** none.
- **Result:** project layout ready.

## Step 3: Python environment
- **Did:** created `.venv`, activated it, installed numpy, opencv-python, scipy, scikit-image, tifffile, matplotlib, pytest, then imagecodecs. Froze versions with `pip freeze > requirements.txt`.
- **Folders/files:** `.venv/` (ignored), `requirements.txt`.
- **Data:** none.
- **Bugs/mishaps:** typo `Acvtivate.ps1` → correct name is `Activate.ps1`. Later, reading the TIFFs failed with "LZW requires imagecodecs" → `pip install imagecodecs`, then re-freeze.
- **Result:** reproducible environment (`pip install -r requirements.txt`).

## Step 4: Dataset
- **Did:** used the already-downloaded Cell Tracking Challenge training set and placed it in `data/`.
- **Folders/files:** `data/Fluo-N2DL-HeLa/` with `01`, `02` (images), `01_GT`, `02_GT` (ground truth), `01_ST`, `02_ST` (silver-truth segmentation), `01_ERR_SEG`, `02_ERR_SEG` (deliberately imperfect segmentations). All ignored by git.
- **Data:** Fluo-N2DL-HeLa, HeLa cells with H2B-GFP nuclei, Olympus IX81 10x, 0.645 µm/px, 30 min/frame, 182 MB (Mitocheck Consortium, Nature 2010). Chosen for easy detection, dense touching cells and long frame gaps.
- **Bugs/mishaps:** none.
- **Result:** raw data and ground truth on disk.

## Step 5: Interfaces
- **Did:** wrote abstract classes `Detector`, `Tracker`, `Metric` (Strategy pattern).
- **Folders/files:** `src/interfaces.py`.
- **Data:** none.
- **Bugs/mishaps:** none.
- **Result:** trackers A, B and C can be swapped without changing the pipeline.

## Step 6: First frame
- **Did:** loaded `01/t000.tif` and displayed it with gamma 0.5.
- **Folders/files:** `scripts/view_frame.py`.
- **Data:** `data/Fluo-N2DL-HeLa/01/t000.tif`.
- **Bugs/mishaps:** LZW compression error (see Step 3).
- **Result:** shape (700, 1100), dtype uint16, range 32995 to 34996. Nuclei are clearly visible. Intensities sit on a high background and span only about 2000 grey levels, so images must be normalised, and dim nuclei need an adaptive threshold in P2.

## Step 7: Commit
- **Did:** `git add .`, `git commit -m "P0: scaffold, env, data, interfaces, first frame"`, `git push`.
- **Folders/files:** whole repo except ignored folders.
- **Bugs/mishaps:** none.
- **Result:** P0 pushed to GitHub.

## Phase summary
Done: ✔ repo ✔ env ✔ data ✔ interfaces ✔ first frame.
Not yet: toy data, metrics, detection, trackers.
Next: P1, toy world and metrics.
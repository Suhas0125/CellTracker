# Phase 7: AWS, tests, threads, README
**Goal:** run the pipeline in the cloud, host the viewer, add engineering quality. **Date:** 19-12-2026

## Step 1: AWS account
- **Did:** AWS Builder ID is a profile, not an account. Created a real AWS account (free plan, $100 credits, 183 days). CLI login with `aws login`. Region: ap-south-1 (not us-east-1; buckets recreated there).
- **Account facts:** account 289531347405, role AccountFullAccessRole.

## Step 2: S3
- **Did:** bucket `celltrack-289531347405`: input data under `input/Fluo-N2DL-HeLa/{01,01_GT,02,02_GT}` (402 objects, 193 MB), results under `output/`.
- **Note:** `--only-show-errors` hides progress; counted objects from a second terminal.

## Step 3: Docker
- **Did:** installed Docker Desktop, wrote `docker/Dockerfile` (python:3.13-slim, libgl1 and libglib2.0-0 for OpenCV, pinned requirements, copy `src` and `scripts`), `.dockerignore`, and `scripts/batch_job.py` (download from S3, run `final_run`, upload `results_final.json`). Added boto3.
- **Bugs:**
  - Docker engine not running: `docker run hello-world` failed until Docker Desktop was started.
  - Python 3.11 image failed: `contourpy 1.4.0` needs 3.12+. Switched to 3.13.
  - Windows `docker login` to ECR failed ("The stub received bad data", the wincred helper rejects the long token). Tried editing `credsStore` and a clean `DOCKER_CONFIG`; neither helped. Built and pushed from AWS CloudShell instead (build 187 s).

## Step 4: ECR and Batch
- **Did:** ECR repo `celltrack` (ap-south-1), roles `celltrack-exec` (ECS task execution policy) and `celltrack-job` (S3 access), Fargate compute environment `celltrack-ce` (max 4 vCPU, default VPC), queue `celltrack-q`, job definition `celltrack-job` (2 vCPU, 8 GB, env `BUCKET`).
- **Bugs:** a placeholder `<jobId>` typed with angle brackets was treated by bash as a redirect. Repeated create commands gave "Object already exists" (harmless).
- **Result:** job SUCCEEDED. `output/results_final.json` matches the local run on all 8 rows (for example HeLa 02: A 268, B 211, C 288, F 203 switches). Reproducibility confirmed.
- **Limit:** the job role uses AmazonS3FullAccess (hackathon shortcut); production should restrict it to this bucket.

## Step 5: Viewer hosting
- **Did:** second bucket `celltrack-viewer-289531347405`, public-access block off, public-read bucket policy, static website hosting, `aws s3 sync viewer`.
- **URL:** http://celltrack-viewer-289531347405.s3-website.ap-south-1.amazonaws.com (HTTP only).
- **Note:** this bucket is world-readable by design and holds only viewer files; input data bucket stays private.

## Step 6: Tests
- **Did:** `tests/test_trackers.py`: all four trackers perfect on well-separated cells, Kalman resolves the crossing and bridges the gap, detector counts three synthetic blobs.
- **Result:** 6 passed (with the 2 metric tests). `min_size` FutureWarning is harmless.
    - Second Batch run (after the C config fix) matches local results on all 8 rows.

## Step 7: Thread pool
- **Did:** `ThreadPoolExecutor` for per-frame detection (frames independent; NumPy and OpenCV release the GIL).
- **Files:** `src/data_ctc.py` (`detect_all_feat`), `scripts/bench_threads.py`.
- **Benchmark (HeLa 01, 92 frames):** 1 worker 41.9 s, 2: 21.4 s, 4: 14.4 s, 8: 15.4 s (about 2.9x, flat beyond 4).

## Step 8: README
- **Did:** project question, data, pipeline diagram, trackers, results table, findings, limitations, run steps, next steps.

## Phase summary
Done: ✔ cloud run reproduces local results ✔ viewer hosted ✔ 6 tests ✔ threaded detection ✔ README. Next: P8, demo video and submission.
# Phase 7: AWS
**Goal:** run the pipeline in the cloud and host the viewer. **Date:** 19-12-2026

## Steps
- **S3:** bucket `celltrack-289531347405` (ap-south-1). Inputs under `input/`, results under `output/`.
- **Docker:** `docker/Dockerfile` (python:3.13-slim, libgl1, pinned requirements), entry `scripts/batch_job.py` (downloads from S3, runs `final_run`, uploads `results_final.json`).
- **ECR:** repo `celltrack`.
- **Batch:** Fargate compute environment, queue `celltrack-q`, job definition `celltrack-job` (2 vCPU, 8 GB), roles `celltrack-exec` and `celltrack-job`.
- **Result:** job SUCCEEDED. `output/results_final.json` matches the local results exactly (e.g. HeLa 02: A 268, B 211, C 288, F 203 switches).

## Bugs and mishaps
- Region is ap-south-1, not us-east-1. Everything re-created there.
- Dockerfile Python 3.11 failed (`contourpy` needs 3.12+). Switched to 3.13.
- Windows `docker login` failed ("stub received bad data", wincred). Built and pushed from AWS CloudShell instead.
- Placeholder `<jobId>` typed with angle brackets: bash treated it as a redirect.

## Limits
- Job role uses AmazonS3FullAccess (hackathon shortcut). Production: restrict to this bucket.
# Deployment Guide

## Current deployment maturity

Acadiar is deployable as a local Python package or container image. Live production deployment requires external infrastructure and security review.

## Local package

```bash
python -m pip install -e .
python -m acadiar.runtime.control_plane --fixture toy_repo_claim
```

## Docker

```bash
docker build -t acadiar:local .
docker run --rm acadiar:local
```

## CI

GitHub Actions workflow is defined at:

```text
.github/workflows/ci.yml
```

It runs:

```bash
python scripts/run_tests.py
python -m acadiar.runtime.maturity_cli
```

## Production requirements before real use

- Hosted CI pass.
- Signed release artifact.
- Independent security review.
- Durable, tamper-resistant evidence store.
- Identity-backed operator gate.
- Explicitly authorized external adapters only.

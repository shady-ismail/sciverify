<!-- SPDX-FileCopyrightText: 2026 Shady Ismail -->
<!-- SPDX-License-Identifier: MIT -->

# Google OSS-Fuzz Readiness Pack (`sciverify`)

This directory contains the upstream-ready Google OSS-Fuzz integration files (`project.yaml`, `Dockerfile`, `build.sh`) synchronized with `.clusterfuzzlite/`.

## Honest Status & Objective Criticality Gate

**Current status:** **NOT YET SUBMITTED** to `google/oss-fuzz` (by design).

Per Google OSS-Fuzz acceptance criteria, upstream inclusion requires significant downstream adoption or security criticality. `sciverify` runs continuous Atheris fuzzing via **ClusterFuzzLite** today and will open an upstream `google/oss-fuzz` PR only after ALL objective gates below are met:

- [x] Deterministic Atheris harness (`fuzz_sciverify.py`) with tight exception whitelisting and seed corpus
- [x] Hash-pinned fuzz build dependencies (`requirements-fuzz.txt --require-hashes`)
- [x] Green ClusterFuzzLite CI (`cflite_batch.yml`)
- [ ] Sustained 30-day green weekly ClusterFuzzLite streak
- [ ] Upstream distribution availability (PyPI + Nixpkgs / Debian / Fedora) with >= 5 independent downstream dependents or institutional deployments

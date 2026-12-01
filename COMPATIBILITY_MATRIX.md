<!-- SPDX-FileCopyrightText: 2026 Shady Ismail -->
<!-- SPDX-License-Identifier: MIT -->

# Packaging & Platform Compatibility Matrix (`sciverify` v0.3.1)

| Target / Distribution | Artifact Path | Build & Verification Method | CI Verified | Status |
| :--- | :--- | :--- | :---: | :--- |
| **Python 3.10 – 3.13** | `pyproject.toml` | `pytest -q` (Linux GitHub Actions) | Yes | Supported |
| **Nix / Nixpkgs (RFC 166)** | `flake.nix`, `flake.lock`, `packaging/nixpkgs/package.nix` | `nix build` + `nix flake check --no-update-lock-file` (`nixos-25.05`, `pythonRelaxDepsHook` + live `z3` import check) | Yes | Verified in CI |
| **Debian 13 (Trixie)** | `packaging/debian/` | `dpkg-buildpackage -us -uc -b` + `lintian --fail-on error` + `apt-get install` + CLI & import check | Yes | Verified in CI |
| **Fedora 42 (RPM)** | `packaging/fedora/python-sciverify.spec` | `rpmbuild -ba` + `rpmlint` (0 errors) + `dnf install` + `%check` pytest + CLI check | Yes | Verified in CI |
| **Homebrew (Formula)** | `packaging/homebrew/sciverify.rb` | Pinned GitHub `v0.3.1` tarball SHA-256 + `ruby -c` syntax gate | Syntax & SHA | Tap-Ready |
| **GNU Guix** | `packaging/guix/guix.scm` | Balanced S-expression & required field lint (`pyproject-build-system`) | Syntax Only | Experimental |
| **ClusterFuzzLite (Atheris)** | `.clusterfuzzlite/` | `google/clusterfuzzlite` batch fuzzing with hash-pinned `numpy`/`z3-solver` + seed corpus | Yes | Active |
| **Google OSS-Fuzz** | `packaging/oss-fuzz/` | Upstream-ready pack gated behind objective downstream criticality threshold | Readiness Pack | Gated (Not Submitted) |

## Reproducibility & Supply-Chain Controls

- **Pinned Base Images:** Debian and Fedora CI builds pin exact OCI multi-arch digests (`@sha256:...`).
- **Deterministic Timestamps:** Debian and RPM packaging jobs enforce `SOURCE_DATE_EPOCH`.
- **FSFE REUSE 3.3:** 100% SPDX metadata verified via `reuse lint`.
- **OpenSSF Scorecard:** All GitHub Actions are full-commit SHA-pinned with least-privilege `contents: read` permissions.

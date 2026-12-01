# Changelog

All notable changes to `SciVerify` are documented in this file following [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Deterministic distro packaging recipes (`flake.nix`, `flake.lock`, `packaging/nixpkgs/package.nix`, `packaging/debian/`, `packaging/fedora/python-sciverify.spec`, `packaging/homebrew/sciverify.rb`, experimental `packaging/guix/guix.scm`) and `COMPATIBILITY_MATRIX.md`.
- CI packaging verification workflow (`.github/workflows/packaging-matrix.yml`) verifying real Nix builds, Debian `.deb` (`lintian`), Fedora `.noarch.rpm` (`rpmlint`), Homebrew Ruby syntax, and Guix S-expressions.
- Hardened ClusterFuzzLite Atheris harness (hash-pinned `numpy==2.2.6` and `z3-solver==4.14.1.0`, tighter exception whitelist, seed corpus) and gated `packaging/oss-fuzz/` readiness pack.

## [Unreleased]

### Added
- Draft Journal of Open Source Software (JOSS) manuscript (`paper/paper.md`, `paper/paper.bib`, `paper/architecture.png`) and automated digest-pinned `openjournals/inara` PDF compilation workflow (`.github/workflows/joss-paper.yml`).
- Comprehensive automated unit and integration test suite (`tests/test_comprehensive_suite.py`) covering all 10 package modules, all 6 defect families, all 7 AST tautology codes, all 11 scientific mutation operators, and all CLI subcommands.
- Documentation set under `docs/` (`docs/index.md`, `docs/api.md`, `docs/examples.md`), runnable standalone examples (`examples/quickstart_audit.py`), `CODE_OF_CONDUCT.md`, and `CHANGELOG.md`.
- `.zenodo.json` and enriched `CITATION.cff` v1.2.0 metadata with Zenodo Concept DOI, Codeberg mirror, and OpenPGP/Keyoxide researcher identity.

### Fixed
- Synchronized `sciverify.__version__` (`0.3.1`) with `pyproject.toml` and exported `compile_decimal_shadow` and `audit_componentwise_cancellation` in `sciverify.__all__`.
- Removed unused `pytest11` entry point from `pyproject.toml`.
- Made `tests/test_sciverify_self.py::test_bitblasted_fp64_absorption_theorem` check any valid Z3 `QF_FP` exponent `>= 53` rather than hardcoding `2**53`.

## [0.3.1] - 2026-11-27

### Added
- AST-lifted 80-digit `decimal.Decimal` differential shadow with central-difference component-wise condition-number filtering (`sciverify/decimal_shadow.py`).
- Reproducible Python 3.12 real-world evaluation (`benchmark/real_world_historical_eval.py`, `benchmark/wild_scientific_audit.py`) across 18 historical scientific Python regressions and 160 unmodified wild callables.
- Supply-chain and security hardening: SHA-pinned GitHub Actions workflows, OpenSSF Scorecard (`8.0/10`), OpenSSF Best Practices Passing (`#17191`), CodeQL, ClusterFuzzLite, Cosign/SLSA release attestation, and FSFE REUSE 3.3 SPDX compliance.
- `SECURITY.md` and `CONTRIBUTING.md`.

## [0.2.0] - 2026-11-15

### Added
- Initial public release of the four-layer adversarial verification engine (`ast_tautology.py`, `z3_synthesizer.py`, `scientific_mutator.py`, `metamorphic_runner.py`, `engine.py`, `contracts.py`, `cli.py`).
- 6,000-case synthetic adversarial benchmark (`benchmark/run_torture_benchmark.py`).

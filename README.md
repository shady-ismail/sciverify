# SciVerify (`v0.3.1`)

[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/17191/badge)](https://www.bestpractices.dev/projects/17191)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/shady-ismail/sciverify/badge)](https://scorecard.dev/viewer/?uri=github.com/shady-ismail/sciverify)
[![REUSE status](https://api.reuse.software/badge/github.com/shady-ismail/sciverify)](https://api.reuse.software/info/github.com/shady-ismail/sciverify)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24563654.svg)](https://doi.org/10.5281/zenodo.24563654)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

**Contract-based, SMT-assisted, and mutation testing for scientific Python.**

## Statement of Need

In scientific Python workflows, numerical routines and their unit tests are often developed together, whether manually or with code-generation assistants. Defective implementations frequently return finite, plausible numbers without raising exceptions—for example catastrophic IEEE-754 cancellation in one-pass variance, wrong-axis division when `keepdims=True` is omitted on square test matrices, `(N, 1) - (N,)` outer-product broadcasting, `nan_to_num` denominator dilution, cross-validation fold leakage, or correlated parallel Monte Carlo seeds. When unit tests mirror implementation formulas or exercise only small, well-conditioned inputs, continuous integration stays green while mathematical invariants fail.

`SciVerify` audits pairs of scientific implementations and test suites locally without network access by combining four layers:
1. **Static AST tautology auditing** (`sciverify/ast_tautology.py`)
2. **Z3 SMT adversarial witness synthesis** (`sciverify/z3_synthesizer.py`)
3. **Domain-specific scientific AST mutation testing** (`sciverify/scientific_mutator.py`, 11 operators)
4. **Metamorphic execution & 80-digit `Decimal` condition-number shadow** (`sciverify/metamorphic_runner.py`, `sciverify/decimal_shadow.py`)

## Installation

Requires Python `>= 3.10`, `numpy>=1.24`, and `z3-solver>=4.12`:

```bash
git clone https://github.com/shady-ismail/sciverify.git
cd sciverify
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

Optional benchmark dependencies (`scipy`, `pandas`, `astropy`, `lifelines`, `emcee`, `pyod`):

```bash
pip install -e ".[dev,benchmark]"
```

## Quickstart

Run the standalone worked examples:

```bash
python3 examples/quickstart_audit.py
```

Or use the command-line interface directly:

```bash
# Z3 QF_FP binary64 absorption witness (d + 1.0 == d under RNE)
sciverify prove-fp64 --min-power 53

# Audit an implementation + test pair against a scientific contract
sciverify audit impl.py test_impl.py --fn sample_variance --family ieee754_cancellation
```

## Automated Tests

```bash
pytest -v
```

## Reproducible Empirical Evaluation (`Python 3.12`)

Reproduce the Track A historical regression evaluation locally:

```bash
python3 -m benchmark.real_world_historical_eval
```

| Evaluation Suite | Scope | Baseline / Naive | SciVerify (`v0.3.1`) | Artifact SHA-256 Prefix |
| --- | --- | --- | --- | --- |
| Synthetic Torture Benchmark | 5,400 buggy + 600 sound controls (6 families) | 16.8% caught (83.2% false green) | **100.0% caught**, 0 FP (`503.9` cases/s) | `316bb5be...` |
| Track A: Historical Regressions | 18 real bugs (`SciPy`, `Astropy`, `lifelines`, `xarray`, `PyOD`, `statsmodels`, `emcee`) | `1/18` (`5.6%`) | **`14/18` (`77.8%`)**; `4/18` missed | `c3ca7195...` |
| Track B: Unmodified Wild Libraries | 160 callables across 7 libraries (`55` single-array supported, `105` skipped) | Uncalibrated heuristic: `7/55` FP (`12.73%`) | Declared contract: **`1/55` FP (`1.82%`)**, `0.41 ms` median | `c3ca7195...` |

**Explicit Scope & Limitations:**
- The 4 missed Track A cases (`v0.3.1`) are special-function asymptotic branching (`betainc`), survival tie-breaking conventions, locale-sensitive FITS header parsing, and 32-bit sparse CSR integer overflow—documented in `benchmark/results/real_world_py312_evaluation.json` as targets for future contract families.
- `decimal_shadow.py` AST-lifts pure-Python algebraic routines only; compiled C/Fortran BLAS/LAPACK extensions and opaque ufuncs are skipped rather than lifted.
- Companion regression corpus: [`shady-ismail/sciverify-benchmarks`](https://github.com/shady-ismail/sciverify-benchmarks) (Zenodo DOI [`10.5281/zenodo.24563658`](https://doi.org/10.5281/zenodo.24563658)).

## Documentation

- [Overview, Installation & Architecture](docs/index.md)
- [Python API & CLI Reference](docs/api.md)
- [Worked Examples](docs/examples.md)
- [Draft JOSS Software Paper (`paper/paper.md`)](paper/paper.md)
- [Changelog](CHANGELOG.md)

## Community Guidelines & Support

- **Contributing:** See [CONTRIBUTING.md](CONTRIBUTING.md) for local setup, testing requirements, and pull-request standards.
- **Reporting Issues & Seeking Support:** Open an issue at [github.com/shady-ismail/sciverify/issues](https://github.com/shady-ismail/sciverify/issues) with Python version, OS, and a minimal reproducer.
- **Code of Conduct:** Participation is governed by [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
- **Security Reports:** Follow private disclosure instructions in [SECURITY.md](SECURITY.md).
- **EU Nonprofit Mirror:** [codeberg.org/shady-ismail/sciverify](https://codeberg.org/shady-ismail/sciverify).

## Citation

If you use `SciVerify` in research or CI workflows, please cite it using [`CITATION.cff`](CITATION.cff) or Zenodo Concept DOI `10.5281/zenodo.24563654`.

## Distro Packaging & Continuous Fuzzing

Deterministic packaging definitions and verification matrices are maintained in-tree and validated continuously in GitHub Actions (`packaging-matrix.yml` and `cflite_batch.yml`):

- **Nix Flake / Nixpkgs (RFC 166):** `flake.nix`, `flake.lock`, and `packaging/nixpkgs/package.nix` (`nix build` + `nix flake check --no-update-lock-file`)
- **Debian 13 (Trixie) & Fedora 42 (RPM):** `packaging/debian/` and `packaging/fedora/python-sciverify.spec` (built, linted, installed, and smoke-tested inside digest-pinned Linux containers)
- **Homebrew & Experimental GNU Guix:** `packaging/homebrew/sciverify.rb` and `packaging/guix/guix.scm`
- **Continuous Fuzzing & OSS-Fuzz Readiness:** `.clusterfuzzlite/` (Atheris with hash-pinned dependencies + seed corpus) and `packaging/oss-fuzz/` (see `COMPATIBILITY_MATRIX.md`)

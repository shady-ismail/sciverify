#!/bin/bash -eu
# SPDX-FileCopyrightText: 2026 Shady Ismail
#
# SPDX-License-Identifier: MIT

export PYTHONPATH="$SRC/sciverify"
compile_python_fuzzer "$SRC/sciverify/.clusterfuzzlite/fuzz_sciverify.py" --hidden-import=sciverify.ast_tautology --hidden-import=sciverify.scientific_mutator --hidden-import=sciverify.decimal_shadow

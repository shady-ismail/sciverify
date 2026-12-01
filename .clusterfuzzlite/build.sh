#!/bin/bash -eu
# SPDX-FileCopyrightText: 2026 Shady Ismail
#
# SPDX-License-Identifier: MIT

export PYTHONPATH="$SRC/sciverify"
compile_python_fuzzer "$SRC/sciverify/.clusterfuzzlite/fuzz_sciverify.py" \
  --hidden-import=sciverify.ast_tautology \
  --hidden-import=sciverify.scientific_mutator \
  --hidden-import=sciverify.decimal_shadow \
  --hidden-import=numpy \
  --collect-all=z3 \
  --collect-binaries=z3

if [ -d "$SRC/sciverify/.clusterfuzzlite/corpus" ]; then
  zip -j "$OUT/fuzz_sciverify_seed_corpus.zip" "$SRC/sciverify/.clusterfuzzlite/corpus"/*
fi

# SPDX-FileCopyrightText: 2026 Shady Ismail
#
# SPDX-License-Identifier: MIT

import builtins
import os
import sys
import atheris

if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
    builtins.Z3_LIB_DIRS = [
        os.path.join(sys._MEIPASS, "z3", "lib"),
        sys._MEIPASS,
    ]

with atheris.instrument_imports():
    from sciverify.ast_tautology import analyze_test_tautology
    from sciverify.scientific_mutator import generate_scientific_mutants
    from sciverify.decimal_shadow import compile_decimal_shadow

_EXPECTED_PARSE_ERRORS = (
    SyntaxError,
    ValueError,
    TypeError,
    RecursionError,
    MemoryError,
    OverflowError,
    KeyError,
    IndexError,
    ZeroDivisionError,
)


def TestOneInput(data: bytes) -> None:
    fdp = atheris.FuzzedDataProvider(data)
    impl_src = fdp.ConsumeUnicodeNoSurrogates(512)
    test_src = fdp.ConsumeUnicodeNoSurrogates(512)
    try:
        findings = analyze_test_tautology(impl_src, test_src)
        assert isinstance(findings, list)
    except _EXPECTED_PARSE_ERRORS:
        pass
    try:
        mutants = generate_scientific_mutants(impl_src, max_mutants=4)
        assert isinstance(mutants, list)
    except _EXPECTED_PARSE_ERRORS:
        pass
    try:
        compile_decimal_shadow(impl_src, "f")
    except _EXPECTED_PARSE_ERRORS:
        pass


def main() -> None:
    atheris.Setup(sys.argv, TestOneInput)
    atheris.Fuzz()


if __name__ == "__main__":
    main()

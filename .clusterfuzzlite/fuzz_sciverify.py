# SPDX-FileCopyrightText: 2026 Shady Ismail
#
# SPDX-License-Identifier: MIT

import sys
import atheris

with atheris.instrument_imports():
    from sciverify.ast_tautology import analyze_test_tautology
    from sciverify.scientific_mutator import generate_scientific_mutants
    from sciverify.decimal_shadow import compile_decimal_shadow


def TestOneInput(data: bytes) -> None:
    fdp = atheris.FuzzedDataProvider(data)
    impl_src = fdp.ConsumeUnicodeNoSurrogates(512)
    test_src = fdp.ConsumeUnicodeNoSurrogates(512)
    try:
        analyze_test_tautology(impl_src, test_src)
    except Exception:
        pass
    try:
        generate_scientific_mutants(impl_src, max_mutants=4)
    except Exception:
        pass
    try:
        compile_decimal_shadow(impl_src, "f")
    except Exception:
        pass


def main() -> None:
    atheris.Setup(sys.argv, TestOneInput)
    atheris.Fuzz()


if __name__ == "__main__":
    main()

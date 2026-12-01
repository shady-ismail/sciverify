"""Unit tests for general AST-lifted 80-digit Decimal shadow and condition-number filter."""

import math

import numpy as np
from sciverify.decimal_shadow import (
    audit_componentwise_cancellation,
    compile_decimal_shadow,
)


def test_unstable_algebraic_cancellation_detected() -> None:
    src = (
        "def solve_quad_unstable(a, b, c):\n"
        "    d = np.sqrt(b * b - 4.0 * a * c)\n"
        "    return (-b - d) / (2.0 * a), (-b + d) / (2.0 * a)\n"
    )
    ns = {"np": np}
    exec(src, ns)
    res = audit_componentwise_cancellation(
        fp64_fn=ns["solve_quad_unstable"],
        impl_source=src,
        entry_name="solve_quad_unstable",
        candidate_tuples=[(1.0, float(2 ** 29), 1.0)],
    )
    assert res["supported"] is True
    assert res["passed"] is False
    assert res["component_index"] == 1
    assert res["condition_number_kappa"] < 10.0
    assert res["relative_error"] > 0.99


def test_stable_citardauq_formulation_passes() -> None:
    src = (
        "def solve_quad_stable(a, b, c):\n"
        "    d = np.sqrt(b * b - 4.0 * a * c)\n"
        "    q = -0.5 * (b + d) if b >= 0 else -0.5 * (b - d)\n"
        "    return q / a, c / q\n"
    )
    ns = {"np": np}
    exec(src, ns)
    res = audit_componentwise_cancellation(
        fp64_fn=ns["solve_quad_stable"],
        impl_source=src,
        entry_name="solve_quad_stable",
        candidate_tuples=[(1.0, float(2 ** 29), 1.0)],
    )
    assert res["supported"] is True
    assert res["passed"] is True


def test_inherently_ill_conditioned_problem_not_false_positive() -> None:
    src = (
        "def near_equal_diff(x, y):\n"
        "    return x - y\n"
    )
    ns = {}
    exec(src, ns)
    # Near x == y with 1 ULP perturbation, kappa_true ~ 1e15 >> 1e4 -> problem is ill-conditioned, not an algorithmic rewrite bug
    x0 = 1e9
    y0 = 1e9 + 1.1920928955078125e-07
    res = audit_componentwise_cancellation(
        fp64_fn=ns["near_equal_diff"],
        impl_source=src,
        entry_name="near_equal_diff",
        candidate_tuples=[(x0, y0)],
    )
    assert res["supported"] is True
    assert res["passed"] is True


def test_diff_of_squares_near_1e_minus_15_cancellation_detected() -> None:
    src = (
        "def diff_of_squares(x, delta):\n"
        "    return (x + delta) * (x + delta) - x * x\n"
    )
    ns = {}
    exec(src, ns)
    res = audit_componentwise_cancellation(
        fp64_fn=ns["diff_of_squares"],
        impl_source=src,
        entry_name="diff_of_squares",
        candidate_tuples=[(1.0, 1e-15)],
    )
    assert res["supported"] is True
    assert res["passed"] is False
    assert res["component_index"] == 0
    assert res["condition_number_kappa"] < 10.0
    assert res["relative_error"] > 1e-3


def test_one_pass_variance_swamped_by_large_mean_detected() -> None:
    src = (
        "def var_one_pass(x, delta):\n"
        "    mean = (x + (x + delta)) / 2.0\n"
        "    return ((x * x + (x + delta) * (x + delta)) / 2.0) - mean * mean\n"
    )
    ns = {}
    exec(src, ns)
    res = audit_componentwise_cancellation(
        fp64_fn=ns["var_one_pass"],
        impl_source=src,
        entry_name="var_one_pass",
        candidate_tuples=[(1e8, 1.0)],
    )
    assert res["supported"] is True
    assert res["passed"] is False
    assert res["condition_number_kappa"] < 10.0
    assert res["relative_error"] > 0.99


def test_non_finite_fp64_outputs_handled_safely() -> None:
    src = (
        "def overflow_ratio(x):\n"
        "    return (x * x) / (x * x + 1.0)\n"
    )
    ns = {}
    exec(src, ns)
    res = audit_componentwise_cancellation(
        fp64_fn=ns["overflow_ratio"],
        impl_source=src,
        entry_name="overflow_ratio",
        candidate_tuples=[(1e200,)],
    )
    assert res["supported"] is True
    assert res["passed"] is False
    assert res["relative_error"] == float("inf")
    assert res["observed_fp64"] == "NaN"


def test_domain_error_tuple_skipped_without_invalid_operation() -> None:
    src = (
        "def safe_sqrt_diff(x, y):\n"
        "    return math.sqrt(x) - math.sqrt(y)\n"
    )
    ns = {"math": math}
    exec(src, ns)
    res = audit_componentwise_cancellation(
        fp64_fn=ns["safe_sqrt_diff"],
        impl_source=src,
        entry_name="safe_sqrt_diff",
        candidate_tuples=[(-1.0, 1.0), (4.0, 1.0)],
    )
    assert res["supported"] is True
    assert res["passed"] is True


def test_compile_decimal_shadow_handles_valid_and_invalid_sources() -> None:
    shadow = compile_decimal_shadow("def f(x):\n    return math.sqrt(abs(x))\n", "f")
    assert shadow is not None
    assert shadow(-9) == 3
    assert compile_decimal_shadow("def f(:", "f") is None
    assert compile_decimal_shadow("def f(x):\n    return x\n", "missing") is None


def test_repeated_runs_produce_identical_results() -> None:
    src = (
        "def diff_of_squares(x, delta):\n"
        "    return (x + delta) * (x + delta) - x * x\n"
    )
    ns = {}
    exec(src, ns)
    results = [
        audit_componentwise_cancellation(
            fp64_fn=ns["diff_of_squares"],
            impl_source=src,
            entry_name="diff_of_squares",
            candidate_tuples=[(1.0, 1e-15)],
        )
        for _ in range(5)
    ]
    assert all(r == results[0] for r in results)

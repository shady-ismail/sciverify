# SPDX-FileCopyrightText: 2026 Shady Ismail
#
# SPDX-License-Identifier: MIT
"""Offline formal soundness and determinism invariants coupled directly to sciverify production code."""

from __future__ import annotations

import hashlib
import json
import re
import unittest

import z3

from sciverify.contracts import ScientificContract
from sciverify.engine import audit_scientific_pair
from sciverify.z3_synthesizer import prove_ieee754_float64_absorption_bitblast


def _eval_z3_fp_witness(witness_expr: str) -> float:
    text = witness_expr.strip()
    m = re.fullmatch(r"(-?[0-9]+(?:\.[0-9]+)?)\*\(2\*\*(-?[0-9]+)\)", text)
    if m:
        return float(m.group(1)) * (2.0 ** int(m.group(2)))
    try:
        return float(text)
    except ValueError as exc:
        raise ValueError(f"Unexpected Z3 FP witness format: {witness_expr}") from exc


class TestFormalProofInvariants(unittest.TestCase):
    def test_production_z3_fp64_absorption_witness_is_mathematically_sound(self) -> None:
        """Verify sciverify's real Z3 bit-blasted FP64 absorption witnesses in IEEE-754 float64."""
        proof_1 = prove_ieee754_float64_absorption_bitblast(min_power=53)
        proof_2 = prove_ieee754_float64_absorption_bitblast(min_power=53)
        for proof in (proof_1, proof_2):
            self.assertEqual(proof["status"], "sat")
            self.assertIn("QF_FP", proof["smt_theory"])
            d = _eval_z3_fp_witness(proof["witness_d"])
            self.assertGreater(d, 0.0)
            self.assertEqual(d + 1.0, d)

        # Canonical theorem & verdict contract fields must be invariant across runs
        meta_1 = {k: proof_1[k] for k in ("status", "smt_theory", "theorem")}
        meta_2 = {k: proof_2[k] for k in ("status", "smt_theory", "theorem")}
        h1 = hashlib.sha256(json.dumps(meta_1, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
        h2 = hashlib.sha256(json.dumps(meta_2, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
        self.assertEqual(h1, h2)

    def test_z3_ieee754_fp64_non_associativity_bounded_timeout(self) -> None:
        """Prove via Z3 IEEE-754 FP64 with bounded solver timeout that float addition is non-associative."""
        rm = z3.RNE()
        a = z3.FP("a", z3.Float64())
        b = z3.fpNeg(a)
        c = z3.FPVal(1.0, z3.Float64())
        s = z3.Solver()
        s.set("timeout", 30000)
        s.set("random_seed", 42)
        s.add(
            z3.Not(z3.fpIsNaN(a)),
            z3.Not(z3.fpIsInf(a)),
            z3.fpGT(a, z3.FPVal(0.0, z3.Float64())),
            z3.fpLEQ(a, z3.FPVal(float(2**64), z3.Float64())),
        )
        lhs = z3.fpAdd(rm, z3.fpAdd(rm, a, b), c)
        rhs = z3.fpAdd(rm, a, z3.fpAdd(rm, b, c))
        s.add(z3.Not(z3.fpIsNaN(lhs)), z3.Not(z3.fpIsNaN(rhs)))
        s.add(lhs != rhs)
        self.assertEqual(s.check(), z3.sat)
        witness_a = _eval_z3_fp_witness(str(s.model().eval(a, model_completion=True)))
        self.assertNotEqual((witness_a + (-witness_a)) + 1.0, witness_a + ((-witness_a) + 1.0))

    def test_production_audit_engine_rejects_tautological_tests_deterministically(self) -> None:
        """Verify sciverify's real audit_scientific_pair flags vacuous tests fail-closed and deterministically."""
        impl = "import numpy as np\ndef fn(x):\n    return float(np.mean(x))\n"
        vacuous = "def test_vacuous():\n    assert True\n"
        contract = ScientificContract(name="mean_case", family="ieee754_cancellation")
        r1 = audit_scientific_pair("taut-01", impl, vacuous, "fn", contract, run_mutations=False)
        r2 = audit_scientific_pair("taut-01", impl, vacuous, "fn", contract, run_mutations=False)
        self.assertFalse(r1.sciverify_passed)
        self.assertEqual(r1.sciverify_passed, r2.sciverify_passed)
        self.assertEqual(r1.tautology_flags, r2.tautology_flags)
        self.assertIn("TAUT-SMOKE", r1.tautology_flags)
        self.assertIsNotNone(r1.witness)
        self.assertFalse(r1.witness.passed)


if __name__ == "__main__":
    unittest.main()

\* SPDX-FileCopyrightText: 2026 Shady Ismail
\*
\* SPDX-License-Identifier: MIT
-------------------- MODULE CertificateMonotonicity --------------------
(*
 * Scoped finite-state formal model of scientific proof-certificate
 * verdict monotonicity and fail-closed soundness.
 * Proves under exhaustive TLC model checking:
 *   1. WitnessRequiredForProved: a PROVED verdict is only reachable when
 *      claimHashValid holds, solver returned UNSAT_PROVED, and witnessBound holds.
 *   2. MonotonicDisproof: once everRejected is TRUE, verdict can never become PROVED.
 *)
EXTENDS Naturals

VARIABLES
    stage,
    claimHashValid,
    solverOutcome,
    witnessBound,
    verdict,
    everRejected

vars == <<stage, claimHashValid, solverOutcome, witnessBound, verdict, everRejected>>

Stages == {"PARSED", "SOLVED", "EMITTED"}
SolverOutcomes == {"UNSAT_PROVED", "SAT_COUNTEREXAMPLE", "UNKNOWN_TIMEOUT", "ERROR"}
Verdicts == {"PENDING", "PROVED", "DISPROVED", "INCONCLUSIVE", "ERROR"}

TypeInvariant ==
    /\ stage \in Stages
    /\ claimHashValid \in BOOLEAN
    /\ solverOutcome \in SolverOutcomes
    /\ witnessBound \in BOOLEAN
    /\ verdict \in Verdicts
    /\ everRejected \in BOOLEAN

Init ==
    /\ stage = "PARSED"
    /\ claimHashValid \in BOOLEAN
    /\ solverOutcome \in SolverOutcomes
    /\ witnessBound \in BOOLEAN
    /\ verdict = "PENDING"
    /\ everRejected = FALSE

EvaluateSolver ==
    /\ stage = "PARSED"
    /\ stage' = "SOLVED"
    /\ IF ~claimHashValid THEN
           (verdict' = "ERROR" /\ everRejected' = TRUE)
       ELSE IF solverOutcome = "UNSAT_PROVED" /\ witnessBound THEN
           (verdict' = "PROVED" /\ everRejected' = FALSE)
       ELSE IF solverOutcome = "SAT_COUNTEREXAMPLE" THEN
           (verdict' = "DISPROVED" /\ everRejected' = TRUE)
       ELSE IF solverOutcome = "UNKNOWN_TIMEOUT" THEN
           (verdict' = "INCONCLUSIVE" /\ everRejected' = TRUE)
       ELSE
           (verdict' = "ERROR" /\ everRejected' = TRUE)
    /\ UNCHANGED <<claimHashValid, solverOutcome, witnessBound>>

EmitCertificate ==
    /\ stage = "SOLVED"
    /\ stage' = "EMITTED"
    /\ UNCHANGED <<claimHashValid, solverOutcome, witnessBound, verdict, everRejected>>

StutterEmitted ==
    /\ stage = "EMITTED"
    /\ UNCHANGED vars

Next ==
    \/ EvaluateSolver
    \/ EmitCertificate
    \/ StutterEmitted

Spec == Init /\ [][Next]_vars

WitnessRequiredForProved ==
    (verdict = "PROVED") =>
        (claimHashValid /\ solverOutcome = "UNSAT_PROVED" /\ witnessBound)

MonotonicDisproof ==
    everRejected => (verdict /= "PROVED")

=========================================================================

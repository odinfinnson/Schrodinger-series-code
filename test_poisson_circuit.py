# Copyright (c) 2026 Alpha 2 Omega AI Systems (David Hansen). All rights reserved.
# Companion code to the Schrödinger Series — see LICENSE.
"""Tests for poisson_circuit.py — Cao et al.'s quantum Poisson solver,
built and scored against the classical referee.

The correspondence checks are the point: the circuit must reproduce
numpy's solve of the SAME discretised system, for right-hand sides it
was not tuned on, or the disagreement gets logged, not smoothed over.
The known imperfections are tested as measured facts, not wished to
zero: the magnitude recovery overshoots by ~1.7% (phase estimation's
smearing across a convex 1/mu^2), and the phase register leaks ~1.5e-3.
"""
import math
import unittest

import numpy as np

from poisson_circuit import (DEMO_RHS, QuantumPoisson, analytic_eigenvalues,
                             classical_solve, poisson_matrix, sine_transform)

SOLVER = QuantumPoisson()
ONES = SOLVER.solve_statevector(DEMO_RHS)
SINE = SOLVER.solve_statevector([math.sin(math.pi * (k + 1) / 5) for k in range(4)])
ASYM = SOLVER.solve_statevector([1.0, 2.0, 0.5, 0.25])


class TestDiscretisation(unittest.TestCase):
    def test_analytic_spectrum_matches_numpy(self):
        numeric = np.linalg.eigvalsh(poisson_matrix())
        for analytic, found in zip(analytic_eigenvalues(), numeric):
            self.assertAlmostEqual(analytic, float(found), places=12)

    def test_sine_transform_diagonalises_T(self):
        V = sine_transform()
        rotated = V.T @ poisson_matrix() @ V
        off_diagonal = rotated - np.diag(np.diag(rotated))
        self.assertAlmostEqual(float(np.abs(off_diagonal).max()), 0.0, places=12)
        for j, mu in enumerate(analytic_eigenvalues()):
            self.assertAlmostEqual(float(rotated[j, j]), mu, places=12)


class TestQuantumPoissonSolve(unittest.TestCase):
    def test_state_fidelity_for_constant_rhs(self):
        # measured 0.99999966 on this bench, 2026-12-04
        self.assertGreater(ONES["fidelity"], 0.999999)

    def test_state_fidelity_for_sine_mode(self):
        # measured 1.00000000 to eight places
        self.assertGreater(SINE["fidelity"], 1.0 - 1e-7)

    def test_state_fidelity_for_asymmetric_rhs(self):
        # an RHS the demo never used: a state-preparation cheat keyed
        # to the demo would fail here. Measured 0.99999787.
        self.assertGreater(ASYM["fidelity"], 0.99999)

    def test_success_probabilities(self):
        self.assertAlmostEqual(ONES["success_probability"], 0.8230, delta=0.002)
        self.assertAlmostEqual(SINE["success_probability"], 0.8679, delta=0.002)

    def test_recovered_solution_matches_classical_within_measured_bias(self):
        # the recovered magnitude overshoots systematically (~1.7%:
        # 1/mu^2 is convex, phase estimation smears) — bounded, named,
        # and asserted as a band, not as zero.
        for report in (ONES, SINE, ASYM):
            self.assertGreater(report["solution_relative_error"], 0.01)
            self.assertLess(report["solution_relative_error"], 0.02)

    def test_recovered_solution_for_constant_rhs(self):
        # classical solve of T x = (1,1,1,1) is exactly (2, 3, 3, 2)
        for found, exact in zip(np.real(ONES["solution"]), [2.0, 3.0, 3.0, 2.0]):
            self.assertAlmostEqual(float(found), exact, delta=0.06)

    def test_phase_leak_is_small_and_nonzero(self):
        # finite-width phase estimation leaves ~1.5e-3 of the ancilla=1
        # weight on phase != 0 — reported, and held under 5e-3.
        self.assertGreater(ONES["phase_leak"], 0.0)
        self.assertLess(ONES["phase_leak"], 5e-3)

    def test_circuit_is_a_real_circuit(self):
        # no black-box state initialiser anywhere, and once the
        # inversion machinery (QPE + the 31-entry rotation lookup +
        # uncompute) is decomposed to basis gates it has real depth:
        # measured 2763 ops, depth 1695, on this bench.
        from qiskit import transpile
        qc = SOLVER.circuit(DEMO_RHS)
        names = {instruction.operation.name for instruction in qc.data}
        self.assertNotIn("initialize", names)
        decomposed = transpile(qc, basis_gates=["u3", "cx"])
        self.assertGreater(decomposed.size(), 2000)
        self.assertGreater(decomposed.depth(), 1000)


class TestCountsReadout(unittest.TestCase):
    def test_counts_agree_with_exact_distribution(self):
        report = SOLVER.solve_counts(DEMO_RHS, shots=8192, seed=20261204)
        # measured: 6637 of 8192 kept, L1 = 0.0061 (seed 20261204)
        self.assertGreater(report["kept_shots"] / report["shots"], 0.78)
        self.assertLess(report["kept_shots"] / report["shots"], 0.84)
        self.assertLess(report["l1_distance"], 0.02)
        # the exact distribution of |x|^2 for x = (2, 3, 3, 2)
        for found, exact in zip(report["exact_probabilities"],
                                [4 / 26, 9 / 26, 9 / 26, 4 / 26]):
            self.assertAlmostEqual(float(found), exact, places=12)


if __name__ == "__main__":
    unittest.main()

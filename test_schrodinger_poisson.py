# Copyright (c) 2026 Alpha 2 Omega AI Systems (David Hansen). All rights reserved.
# Companion code to the Schrödinger Series — see LICENSE.
"""Tests for schrodinger_poisson.py — the coupled Schrödinger–Poisson
loop with the quantum Poisson circuit inside it, scored against the
fully classical loop on the identical model.

The record being held (Aer statevector bench, 2026-12-04): both loops
converge in 31 iterations; densities agree to L1 = 3.5e-4; ground
energies to 0.0304; and the final potentials differ by 0.0338 — the
quantum fixed point's measured offset, asserted here as a band with a
floor, because an offset of exactly zero would mean the quantum step
was not really taken.
"""
import unittest

import numpy as np

from schrodinger_poisson import (COUPLING, POISSON_OPERATOR, classical_loop,
                                 compare, ground_state, preparation_fidelity)

RESULT = compare()
CLASSICAL = RESULT["classical"]
QUANTUM = RESULT["quantum"]


class TestClassicalLoop(unittest.TestCase):
    def test_converges_in_31_iterations(self):
        self.assertTrue(CLASSICAL["converged"])
        self.assertEqual(CLASSICAL["iterations"], 31)

    def test_ground_energy_matches_the_record(self):
        self.assertAlmostEqual(CLASSICAL["ground_energy"], 7.241841, places=5)

    def test_fixed_point_satisfies_the_poisson_equation(self):
        # at the classical fixed point, A V_H = s n up to the mixing
        # residual the tolerance allows
        residual = POISSON_OPERATOR @ CLASSICAL["hartree_potential"] \
            - COUPLING * CLASSICAL["density"]
        self.assertLess(float(np.abs(residual).max()), 1e-6)

    def test_density_normalised(self):
        self.assertAlmostEqual(float(CLASSICAL["density"].sum()), 1.0, places=12)


class TestQuantumLoop(unittest.TestCase):
    def test_converges_in_the_same_31_iterations(self):
        self.assertTrue(QUANTUM["converged"])
        self.assertEqual(QUANTUM["iterations"], 31)
        self.assertEqual(RESULT["iterations_quantum"], RESULT["iterations_classical"])

    def test_ground_energy_matches_the_record(self):
        self.assertAlmostEqual(QUANTUM["ground_energy"], 7.272282, places=5)

    def test_preparation_fidelity_is_exact(self):
        # the Schroedinger step's state is prepared by exact rotations
        # from the classically diagonalised ground state — preparation,
        # not eigensolving, and it must be perfect at it.
        for run in (CLASSICAL, QUANTUM):
            self.assertGreater(run["preparation_fidelity"], 1.0 - 1e-12)
        _, psi = ground_state(CLASSICAL["potential"])
        self.assertGreater(preparation_fidelity(psi), 1.0 - 1e-12)


class TestComparison(unittest.TestCase):
    def test_densities_agree(self):
        # measured L1 = 3.531e-04, max component 8.8e-05
        self.assertLess(RESULT["density_l1_diff"], 1e-3)
        self.assertLess(RESULT["density_max_abs_diff"], 2e-4)

    def test_energies_agree(self):
        # measured |dE| = 0.030441 on E0 ~ 7.24 (0.42%)
        self.assertLess(RESULT["energy_abs_diff"], 0.05)

    def test_potential_offset_is_real_and_bounded(self):
        # measured max|V_q - V_c| = 0.033843: the quantum Poisson
        # step's quantisation price, carried through the loop. The
        # floor matters as much as the ceiling — zero would be theatre.
        self.assertGreater(RESULT["potential_max_abs_diff"], 0.005)
        self.assertLess(RESULT["potential_max_abs_diff"], 0.05)


if __name__ == "__main__":
    unittest.main()

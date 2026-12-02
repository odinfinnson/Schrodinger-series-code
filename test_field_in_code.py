# Copyright (c) 2026 Alpha 2 Omega AI Systems (David Hansen). All rights reserved.
# Companion code to the Schrödinger Series — see LICENSE.
"""Tests — every claim the lectures make, asserted in code."""
import unittest

import numpy as np

from hybrid import Gate, OptionSpread, StationaryCheck
from schrodinger import gaussian_packet, grid, hamiltonian, harmonic_potential, propagate, stationary_states


class TestBornRule(unittest.TestCase):
    def test_books_always_balance(self):
        x, dx = grid()
        H = hamiltonian(x, dx, np.zeros_like(x))
        _, totals = propagate(gaussian_packet(x), H, dt=0.02, steps=25)
        for total in totals:
            self.assertAlmostEqual(total, 1.0, places=5)

    def test_only_certain_energies_allowed(self):
        x, dx = grid()
        energies, _ = stationary_states(x, dx, harmonic_potential(x))
        for got, want in zip(energies, [0.5, 1.5, 2.5, 3.5]):
            self.assertAlmostEqual(got, want, delta=0.05)


class TestGate(unittest.TestCase):
    def test_gate_is_metered(self):
        spread = OptionSpread(["a", "b"], [0.5, 0.5])
        result = Gate(spread).decide("a")
        self.assertGreater(result["uncertainty_removed"], 0.0)
        self.assertFalse(result["theatre"])

    def test_single_option_gate_is_theatre(self):
        spread = OptionSpread(["only"], [1.0])
        result = Gate(spread).decide("only")
        self.assertTrue(result["theatre"])


class TestStationary(unittest.TestCase):
    def test_flat_readings_are_done(self):
        self.assertTrue(StationaryCheck().is_done([2.0, 2.0005, 1.9997]))

    def test_drifting_readings_are_in_transit(self):
        self.assertFalse(StationaryCheck().is_done([2.0, 2.4, 1.7]))


if __name__ == "__main__":
    unittest.main()


class TestExpansion(unittest.TestCase):
    def test_registry_is_the_door(self):
        from modules import get_module, module_names
        for name in ("schrodinger", "gate", "stationary", "circuits", "certainty"):
            self.assertIn(name, module_names())
        self.assertEqual(get_module("gate").code, "hybrid.py")
        with self.assertRaises(KeyError):
            get_module("unregistered")

    def test_trend_toward_certainty(self):
        from certainty import CertaintyTrend
        t = CertaintyTrend()
        for u in (2.0, 1.6, 1.2, 0.8, 0.4):
            t.record(u)
        r = t.report()
        self.assertTrue(r["converging"])
        self.assertFalse(r["settled"])
        self.assertIsNotNone(r["measurements_to_target"])

    def test_flat_system_is_honest(self):
        from certainty import CertaintyTrend
        t = CertaintyTrend()
        for u in (1.0, 1.0, 1.0):
            t.record(u)
        self.assertFalse(t.converging())
        self.assertIsNone(t.measurements_to_target())

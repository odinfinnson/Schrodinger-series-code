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

    def test_H03_a_gate_credits_its_removal_exactly_once(self):
        # WS-1 red team, H-03: a second decide() re-committed the
        # gate to a different option and credited the same removed
        # bits a second time. A gate measures once — the second
        # call raises and the first decision stands.
        spread = OptionSpread(
            ["ship it", "one more pass", "park it"], [0.5, 0.3, 0.2])
        gate = Gate(spread)
        first = gate.decide("ship it")
        with self.assertRaises(RuntimeError):
            gate.decide("park it")
        self.assertEqual(gate.committed, "ship it")
        self.assertEqual(round(gate.removed, 6), first["uncertainty_removed"])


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


class TestCorpus(unittest.TestCase):
    def test_components_reassemble(self):
        import numpy as np
        from schrodinger import grid, harmonic_potential, stationary_states
        from components import check_reassembly, is_stationary
        x, dx = grid()
        V = harmonic_potential(x)
        self.assertLess(check_reassembly(x, dx, V), 1e-8)
        energies, states = stationary_states(x, dx, V, count=2)
        ok, e = is_stationary(states[0], dx, V)
        self.assertTrue(ok)
        self.assertAlmostEqual(e, energies[0], places=4)

    def test_thermo_ledger_balances(self):
        from thermo_hybrid import HybridThermo, field_entropy
        led = HybridThermo(initial_entropy_bits=field_entropy([0.5, 0.25, 0.25]))
        led.churn(0.5)
        led.gate(1.0, resource_cost=3.0)
        r = led.report()
        self.assertTrue(r["balances"])
        self.assertGreater(r["efficiency"], 0.0)
        self.assertEqual(r["cost_per_bit"], 3.0)
        with self.assertRaises(ValueError):
            led.gate(0.5, resource_cost=0.0)  # TP-4: erasure is never free

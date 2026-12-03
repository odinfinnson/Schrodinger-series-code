# Copyright (c) 2026 Alpha 2 Omega AI Systems (David Hansen). All rights reserved.
# Companion code to the Schrödinger Series — see LICENSE.
"""Tests for gate_circuit.py — B2, the Gate, on the quantum bench.

The correspondence checks are the point: the circuit Gate must report
the classical Gate's numbers (hybrid.py, Learning Log 2026-12-02:
1.485475 bits removed on the [0.5, 0.3, 0.2] spread), read back off the
meter's own ledger, or the disagreement gets logged, not smoothed over.
"""
import unittest

from qiskit.quantum_info import Statevector

from gate_circuit import DEMO_OPTIONS, DEMO_PROBABILITIES, QuantumGate, gate_circuit, option_field
from hybrid import Gate as ClassicalGate
from hybrid import OptionSpread

CLASSICAL = ClassicalGate(OptionSpread(DEMO_OPTIONS, DEMO_PROBABILITIES)).decide("ship it")


class TestOptionField(unittest.TestCase):
    def test_prepared_probabilities_match_the_spread(self):
        probs = Statevector.from_instruction(option_field(DEMO_PROBABILITIES)).probabilities()
        self.assertAlmostEqual(float(probs.sum()), 1.0, places=12)  # normalisation
        for i, expected in enumerate(DEMO_PROBABILITIES):
            self.assertAlmostEqual(float(probs[i]), expected, places=10)
        self.assertAlmostEqual(float(probs[3]), 0.0, places=12)  # no fourth option leaks in

    def test_two_option_field_is_a_fair_coin(self):
        probs = Statevector.from_instruction(option_field([0.5, 0.5])).probabilities()
        self.assertAlmostEqual(float(probs[0]), 0.5, places=10)
        self.assertAlmostEqual(float(probs[1]), 0.5, places=10)


class TestQuantumGate(unittest.TestCase):
    def setUp(self):
        self.gate = QuantumGate(DEMO_OPTIONS, DEMO_PROBABILITIES)

    def test_exact_numbers_match_the_classical_gate(self):
        report = self.gate.meter(shots=256, seed=1)
        self.assertEqual(report["uncertainty_before"], CLASSICAL["uncertainty_before"])
        self.assertEqual(report["uncertainty_removed"], CLASSICAL["uncertainty_removed"])
        self.assertEqual(report["uncertainty_before"], 1.485475)  # the logged number
        self.assertEqual(report["uncertainty_after"], 0.0)
        self.assertFalse(report["theatre"])

    def test_metered_entropy_agrees_within_shot_noise(self):
        report = self.gate.meter(shots=8192, seed=20261203)
        self.assertAlmostEqual(report["uncertainty_before_metered"], 1.485475, delta=0.05)
        self.assertAlmostEqual(report["uncertainty_removed_metered"], 1.485475, delta=0.05)

    def test_meter_agrees_with_system_on_the_ideal_bench(self):
        report = self.gate.meter(shots=2048, seed=7)
        self.assertEqual(report["meter_agreement"], 1.0)
        self.assertEqual(sum(report["counts"].values()), 2048)

    def test_counts_carry_no_fourth_option(self):
        report = self.gate.meter(shots=2048, seed=7)
        for key in report["counts"]:
            system_bits = key[2:]  # low two classical bits are the system's
            self.assertNotEqual(system_bits, "11")

    def test_decide_commits_and_the_meter_records_it(self):
        decision = self.gate.decide(seed=3)
        self.assertIn(decision["committed"], DEMO_OPTIONS)
        self.assertEqual(decision["uncertainty_removed"], CLASSICAL["uncertainty_removed"])
        self.assertEqual(decision["meter_recorded"], decision["committed"])
        self.assertTrue(decision["meter_agrees"])
        self.assertFalse(decision["theatre"])

    def test_one_option_field_is_theatre_on_both_benches(self):
        classical = ClassicalGate(OptionSpread(["only way"], [1.0])).decide("only way")
        quantum = QuantumGate(["only way"], [1.0]).meter(shots=256, seed=1)
        self.assertTrue(classical["theatre"])
        self.assertTrue(quantum["theatre"])
        self.assertEqual(quantum["uncertainty_removed"], 0.0)

    def test_unmetered_gate_leaves_a_blank_ledger(self):
        unmetered = QuantumGate(DEMO_OPTIONS, DEMO_PROBABILITIES, metered=False)
        report = unmetered.meter(shots=2048, seed=7)
        self.assertEqual(report["uncertainty_removed_metered"], 0.0)  # nothing was recorded
        self.assertEqual(report["meter_counts"]["ship it"], 2048)  # the meter never moved
        decision = unmetered.decide(seed=3)
        self.assertIsNone(decision["meter_recorded"])
        self.assertFalse(decision["meter_agrees"])

    def test_G04_unmetered_headline_claims_no_removal(self):
        # WS-1 red team, G-04: an unmetered gate's headline claimed
        # the full 1.485475 bits removed with theatre False, while
        # its own metered field read 0.0. The headline now credits
        # only what the meter recorded — nothing — and flags
        # theatre, in meter() and decide() alike.
        unmetered = QuantumGate(DEMO_OPTIONS, DEMO_PROBABILITIES, metered=False)
        report = unmetered.meter(shots=512, seed=7)
        self.assertEqual(report["uncertainty_removed"], 0.0)
        self.assertEqual(report["uncertainty_removed_metered"], 0.0)
        self.assertTrue(report["theatre"])
        decision = unmetered.decide(seed=3)
        self.assertEqual(decision["uncertainty_removed"], 0.0)
        self.assertTrue(decision["theatre"])

    def test_G04_metered_headline_keeps_the_logged_numbers(self):
        # The other half of G-04: a metered gate's ledger backs its
        # headline, so the logged numbers stand untouched.
        report = self.gate.meter(shots=256, seed=1)
        self.assertEqual(report["uncertainty_removed"], 1.485475)
        self.assertFalse(report["theatre"])


if __name__ == "__main__":
    unittest.main()

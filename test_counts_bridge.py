# Copyright (c) 2026 Alpha 2 Omega AI Systems (David Hansen). All rights reserved.
# Companion code to the Schrödinger Series — see LICENSE.
"""Tests for counts_bridge.py — the counts→entropy bridge (S-04).

The bridge is proven against the programme's own recorded numbers:
the three Dec 3 IBM hardware runs, read back from the counts the
Learning Log recorded. If the bridge cannot reproduce the log from
the counts alone, the disagreement gets logged, not smoothed over.
"""
import unittest

from certainty import CertaintyTrend
from counts_bridge import (
    GATE_SYSTEM_BITS,
    decode_counts,
    empirical_probabilities,
    entropy_report,
    tolerance_check,
    total_shots,
    uncertainty_feed,
)

# The Gate hardware run (Learning Log 2026-12-03, job
# dc8r8gc4hfqc73cj0pkg, ibm_marrakesh, 4096 shots). The log names
# four states and gives the other twelve bitstrings only as a total
# — "noise states total 160" — so the reconstruction spreads that
# 160 across the twelve; every quantity asserted below is invariant
# to how it is spread (the readback, fidelity, and agreement are
# carried by the named states alone).
GATE_COUNTS = {"0000": 1972, "0101": 1125, "1010": 830, "1111": 9}
for _i, _key in enumerate(
        k for k in (f"{i:04b}" for i in range(16)) if k not in GATE_COUNTS):
    GATE_COUNTS[_key] = 13 + (1 if _i < 4 else 0)
PREPARED = [0.5, 0.3, 0.2]

# Superposition, hardware (job dc8p80s4hfqc73citpe0) and simulator.
SUPERPOSITION_HW = {"0": 397, "1": 627}
SUPERPOSITION_SIM = {"0": 514, "1": 510}

# Deutsch–Jozsa balanced, hardware (job dc8phfviuias73adq0jg).
DJ_HW = {"11": 955, "01": 43, "10": 24, "00": 2}


class TestGateHardwareRun(unittest.TestCase):
    def setUp(self):
        self.decoded = decode_counts(GATE_COUNTS, n_options=3)

    def test_total_shots_and_the_logs_noise_total(self):
        self.assertEqual(total_shots(GATE_COUNTS), 4096)
        self.assertEqual(self.decoded["shots"], 4096)
        # The log's "noise states total 160" is the twelve unnamed
        # bitstrings; the bridge's noise also counts the separately
        # named non-option state 1111 (9 shots) — 160 + 9 = 169,
        # stated, not folded away.
        self.assertEqual(self.decoded["noise_shots"], 169)
        self.assertEqual(
            self.decoded["noise_shots"] - GATE_COUNTS["1111"], 160)

    def test_option_readback_reproduces_the_log(self):
        for got, expected in zip(self.decoded["option_readback"],
                                 [0.481, 0.275, 0.203]):
            self.assertAlmostEqual(got, expected, places=3)

    def test_the_two_agreements_kept_distinct(self):
        # G-06: option-state fidelity 3927/4096 ≈ 95.9%; raw
        # meter–system agreement 3936/4096 ≈ 96.1% (it includes the
        # 9 coincident 1111 shots). Different numbers, both reported.
        self.assertAlmostEqual(
            self.decoded["option_state_fidelity"], 3927 / 4096, places=6)
        self.assertAlmostEqual(
            self.decoded["meter_system_agreement"], 3936 / 4096, places=6)
        self.assertNotEqual(self.decoded["option_state_fidelity"],
                            self.decoded["meter_system_agreement"])
        # And on the option-state shots themselves, the meter agreed
        # on every one (the log's words, as a number).
        self.assertEqual(self.decoded["option_state_shots"], 3927)

    def test_tolerance_check_agrees(self):
        check = tolerance_check(PREPARED, self.decoded)
        self.assertEqual(check["verdict"], "AGREE")
        self.assertTrue(check["within_hardware_noise"])
        self.assertAlmostEqual(check["max_deviation"], 0.025, places=3)
        self.assertLessEqual(check["max_deviation"], check["tolerance"])
        self.assertGreaterEqual(check["option_state_fidelity"],
                                check["fidelity_floor"])

    def test_tolerance_check_can_disagree(self):
        # A readback this far off the prepared field must not pass.
        flat = decode_counts(
            {"0000": 1365, "0101": 1365, "1010": 1366}, n_options=3)
        self.assertEqual(tolerance_check(PREPARED, flat)["verdict"],
                         "DISAGREE")

    def test_uncertainty_feed_drops_into_the_trend(self):
        feed = uncertainty_feed(GATE_COUNTS, n_options=3,
                                system_bits=GATE_SYSTEM_BITS)
        self.assertAlmostEqual(sum(feed["option_probabilities"]), 1.0,
                               places=5)
        # The decoded field sits near the prepared field's entropy
        # (1.485475 bits) — near, labelled an estimate, never exact.
        self.assertAlmostEqual(feed["uncertainty_bits"], 1.485475,
                               delta=0.01)
        self.assertEqual(feed["entropy_estimate"], "miller-madow")
        self.assertGreater(feed["uncertainty_bits"],
                           feed["uncertainty_bits_plugin"])
        trend = CertaintyTrend()
        trend.record(feed["uncertainty_bits"])  # the whole integration
        self.assertEqual(trend.readings[-1], feed["uncertainty_bits"])


class TestRecordedEntropies(unittest.TestCase):
    def test_superposition_hardware_entropy(self):
        report = entropy_report(SUPERPOSITION_HW)
        self.assertAlmostEqual(report["plugin_bits"], 0.96, places=2)
        self.assertAlmostEqual(report["miller_madow_bits"], 0.96, places=2)
        self.assertGreater(report["miller_madow_bits"],
                           report["plugin_bits"])
        self.assertEqual(report["shots"], 1024)

    def test_superposition_simulator_entropy(self):
        report = entropy_report(SUPERPOSITION_SIM)
        self.assertAlmostEqual(report["plugin_bits"], 1.000, places=2)
        self.assertAlmostEqual(report["miller_madow_bits"], 1.000, places=2)

    def test_deutsch_jozsa_hardware_entropy_and_dominant_state(self):
        report = entropy_report(DJ_HW)
        self.assertLess(report["plugin_bits"], 1.0)
        self.assertLess(report["miller_madow_bits"], 1.0)
        empirical = empirical_probabilities(DJ_HW)
        self.assertEqual(empirical["shots"], 1024)
        self.assertAlmostEqual(empirical["probabilities"]["11"], 0.933,
                               places=3)
        dominant = max(empirical["probabilities"],
                       key=empirical["probabilities"].get)
        self.assertEqual(dominant, "11")

    def test_plain_uncertainty_feed(self):
        feed = uncertainty_feed(SUPERPOSITION_HW)
        self.assertAlmostEqual(feed["uncertainty_bits"], 0.96, places=2)
        self.assertEqual(feed["shots"], 1024)


class TestEdgeCases(unittest.TestCase):
    def test_empty_counts_raise_a_clear_error(self):
        for fn in (empirical_probabilities, entropy_report, total_shots):
            with self.assertRaises(ValueError):
                fn({})
        with self.assertRaises(ValueError):
            decode_counts({}, n_options=3)
        with self.assertRaises(ValueError):
            entropy_report({"0": 0, "1": 0})  # zero shots measured

    def test_undeclared_bitstring_is_noise_never_an_option(self):
        counts = {"0000": 500, "0101": 300, "1010": 150, "0111": 50}
        decoded = decode_counts(counts, n_options=3)
        # 0111: system names option 3 — no such option — and its
        # meter disagrees besides. It is itemised as noise; the
        # readback is untouched by it.
        self.assertEqual(decoded["noise_states"], {"0111": 50})
        self.assertEqual(decoded["noise_shots"], 50)
        self.assertAlmostEqual(decoded["option_readback"][0], 0.5,
                               places=6)
        self.assertAlmostEqual(sum(decoded["option_readback"]),
                               decoded["option_state_fidelity"], places=6)

    def test_meter_disagreement_is_noise_not_an_option(self):
        # System says option 0, meter says option 1: the shot names
        # an option but the meter never confirmed it — noise, and
        # the option-system agreement diagnostic shows the split.
        counts = {"0000": 900, "0100": 100}
        decoded = decode_counts(counts, n_options=3)
        self.assertEqual(decoded["noise_states"], {"0100": 100})
        self.assertAlmostEqual(decoded["option_readback"][0], 0.9,
                               places=6)
        self.assertAlmostEqual(
            decoded["meter_agreement_on_option_system"], 0.9, places=6)

    def test_bad_counts_are_clear_errors(self):
        with self.assertRaises(ValueError):
            empirical_probabilities({"0": -1, "1": 5})     # negative
        with self.assertRaises(ValueError):
            empirical_probabilities({"0": 5, "x": 5})      # not a bitstring
        with self.assertRaises(ValueError):
            empirical_probabilities({"0": 5, "01": 5})     # mixed widths
        with self.assertRaises(ValueError):
            decode_counts({"00": 10}, n_options=3)         # register too wide


if __name__ == "__main__":
    unittest.main()

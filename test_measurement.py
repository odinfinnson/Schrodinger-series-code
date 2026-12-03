# Copyright (c) 2026 Alpha 2 Omega AI Systems (David Hansen). All rights reserved.
# Companion code to the Schrödinger Series — see LICENSE.
"""Tests for measurement.py — the S-05 phase 1 harness.

The battery is run against the Dec 3 record, so the assertions are
the record's own numbers: the Gate hardware readback and fidelity
(S-04's reproductions), the morning runs' entropies, the fix
batch's and the FMV round's committed choices, and TP-4's first
real cost/bit. The declaration question — do the real-data
scenarios compose clean? — is answered by the success flags these
tests assert.
"""
import json
import math
import tempfile
import unittest
from pathlib import Path

import measurement
from measurement import (NOT_MEASURED, RecordedCountsStep, run_battery,
                         run_scenario, tp4_hardware_gate)
from hybrid import OptionSpread


class TestRecordedCountsStep(unittest.TestCase):
    def test_outcome_must_be_in_the_field(self):
        spread = OptionSpread(["a", "b"], [0.5, 0.5])
        with self.assertRaises(ValueError):
            RecordedCountsStep("g", spread, "not-an-option", 1.0, "record")

    def test_decide_replays_the_record(self):
        spread = OptionSpread(["a", "b"], [0.5, 0.5])
        step = RecordedCountsStep("g", spread, "a", 1.0, "the record")
        result = step.decide()
        self.assertEqual(result["committed"], "a")
        self.assertEqual(result["uncertainty_removed"], 1.0)
        self.assertFalse(result["theatre"])


class TestGateTwoBenches(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = run_scenario(measurement.scenario_ibm_gate_two_benches())

    def test_composed_success_on_real_data(self):
        self.assertTrue(self.record["composed_success"])
        self.assertEqual(len(self.record["gate_ledger"]), 2)
        self.assertTrue(self.record["stationary"]["done"])

    def test_bridge_reproduces_the_log(self):
        decoded = self.record["bridge"]["decoded"]
        self.assertEqual(decoded["option_readback"],
                         [0.481445, 0.274658, 0.202637])
        self.assertEqual(decoded["option_state_fidelity"], 0.95874)
        self.assertEqual(decoded["meter_system_agreement"], 0.960938)
        self.assertEqual(
            self.record["bridge"]["tolerance_check"]["verdict"], "AGREE")

    def test_two_benches_two_metered_removals(self):
        # The same prepared field, metered once per bench — the
        # log's label says exactly that; the arithmetic is 2x the
        # field's meter-backed removal.
        self.assertEqual(self.record["total_uncertainty_removed"],
                         round(2 * 1.485475, 6))

    def test_tp4_from_the_receipt(self):
        tp4 = tp4_hardware_gate()
        self.assertEqual(tp4["cost_total_ru"], 0.046392)
        self.assertAlmostEqual(tp4["cost_per_bit_ru_exact"],
                               0.046392 / 1.485475, delta=1e-6)
        self.assertTrue(0.0312 < tp4["cost_per_bit_ru_exact"] < 0.0313)
        self.assertTrue(0.0311 < tp4["cost_per_bit_ru_metered"] < 0.0312)
        self.assertEqual(tp4["energy_joules"], NOT_MEASURED)
        # and it rides in the preserved log
        logged = self.record["tp4"]["scenario_receipts"]
        self.assertEqual(logged["cost_per_bit_ru_exact"],
                         tp4["cost_per_bit_ru_exact"])


class TestMorningRuns(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = run_scenario(measurement.scenario_ibm_morning_runs())

    def test_composed_success(self):
        self.assertTrue(self.record["composed_success"])
        committed = {e["gate_id"]: e["committed"]
                     for e in self.record["gate_ledger"]}
        self.assertEqual(committed["superposition-marrakesh"], "1")
        self.assertEqual(committed["deutsch-jozsa-kingston"], "11")

    def test_removals_are_the_recorded_entropies(self):
        removals = self.record["metered_removals"]
        self.assertAlmostEqual(removals["superposition-marrakesh"],
                               0.963296, delta=1e-5)
        self.assertAlmostEqual(removals["deutsch-jozsa-kingston"],
                               0.430416, delta=1e-5)

    def test_unmeasured_stays_unmeasured(self):
        receipts = self.record["tp4"]["scenario_receipts"]
        self.assertEqual(receipts["cost_per_job_ru"], NOT_MEASURED)
        self.assertEqual(receipts["energy_joules"], NOT_MEASURED)


class TestReconstructions(unittest.TestCase):
    def test_ws1_fix_batch(self):
        record = run_scenario(measurement.scenario_ws1_fix_batch())
        self.assertTrue(record["composed_success"])
        self.assertIn("RECONSTRUCTION", record["label"])
        committed = [e["committed"] for e in record["gate_ledger"]]
        self.assertEqual(committed, [
            "fix the crash class now, queue the rest",
            "all four findings fixed and verified",
        ])
        self.assertAlmostEqual(record["total_uncertainty_removed"],
                               2 * round(math.log2(3), 6), delta=1e-6)

    def test_fmv_decision_round(self):
        record = run_scenario(measurement.scenario_fmv_decision_round())
        self.assertTrue(record["composed_success"])
        committed = [e["committed"] for e in record["gate_ledger"]]
        self.assertEqual(committed, [
            "kit floor $19 (Gemini)",
            "re-scope the trio",
            "bundle floor $99",
            "beta pool: kit buyers only",
        ])
        # the boundary's outside held: publishing was never inside
        audit = record["boundary_audit"]["boundary"]
        self.assertIn("publish the rate card now", audit["outside"])
        self.assertAlmostEqual(record["total_uncertainty_removed"],
                               2 * round(math.log2(3), 6) + 2.0, delta=1e-6)


class TestBatteryPreservation(unittest.TestCase):
    def test_battery_writes_dated_logs(self):
        with tempfile.TemporaryDirectory() as tmp:
            records = run_battery(Path(tmp))
            self.assertEqual(len(records), 4)
            self.assertTrue(all(r["composed_success"] for r in records))
            files = sorted(p.name for p in Path(tmp).glob("*.json"))
            self.assertEqual(len(files), 5)  # four logs + the index
            index = json.loads(
                (Path(tmp) / "2026-12-03--battery-index.json").read_text())
            self.assertTrue(index["all_composed_success"])
            for record in records:
                for field in ("scenario", "source_of_record",
                              "date_of_record", "inputs", "gate_ledger",
                              "boundary_audit", "stationary",
                              "certainty_trend", "metered_removals",
                              "composed_success"):
                    self.assertIn(field, record)
                # every log carries its honesty labels
                self.assertIn("label", record)
                self.assertEqual(
                    record["tp4"]["local_run"]["energy_joules"],
                    NOT_MEASURED)
                self.assertGreater(
                    record["tp4"]["local_run"]["wall_clock_seconds"], 0)


if __name__ == "__main__":
    unittest.main()

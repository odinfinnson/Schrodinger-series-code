# Copyright (c) 2026 Alpha 2 Omega AI Systems (David Hansen). All rights reserved.
# Companion code to the Schrödinger Series — see LICENSE.
"""Tests — S-03, the composed hybrid model, asserted in code.

Every assertion traces to the WS-2 coupling guarantees (one ledger;
sequential crossings; no Boundary mutation mid-run; a failure
leaves the Boundary known, logged, non-advanced; certainty never
inherited; composed success only with every sub-Gate log present
and clean), to B8's vet, or to the G-04 honesty rule applied end
to end: the headline credits only what the meters recorded.
"""
import unittest

from boundary import Boundary
from composed import (ClassicalGateStep, ComposedRun, CrossingStatus,
                      GateStep, QuantumGateStep)
from gate_circuit import QuantumGate
from hybrid import Gate, OptionSpread

DEMO_OPTIONS = ["ship it", "one more pass", "park it"]
DEMO_PROBABILITIES = [0.5, 0.3, 0.2]
SECOND_OPTIONS = ["write the log", "trust the memory"]
SECOND_PROBABILITIES = [0.6, 0.4]


def demo_spread():
    return OptionSpread(DEMO_OPTIONS, DEMO_PROBABILITIES)


def second_spread():
    return OptionSpread(SECOND_OPTIONS, SECOND_PROBABILITIES)


def make_boundary():
    return Boundary(
        "build-12",
        inside=DEMO_OPTIONS + SECOND_OPTIONS,
        outside=["new scope"],
    )


def step_a():
    return ClassicalGateStep("gate-a", "ship it", spread=demo_spread())


def step_b():
    return ClassicalGateStep("gate-b", "write the log", spread=second_spread())


class TestHappyPath(unittest.TestCase):
    def test_end_to_end_composed_run(self):
        report = ComposedRun(make_boundary(), [step_a(), step_b()]).run()
        self.assertTrue(report["success"])
        self.assertEqual(report["failures"], [])
        self.assertEqual(report["missing_gates"], [])
        crossings = report["crossings"]
        self.assertEqual(len(crossings), 2)
        self.assertEqual([c["status"] for c in crossings],
                         ["success", "success"])
        # The Boundary advanced once per successful crossing, and
        # each entry's post-state is the next entry's pre-state.
        self.assertEqual(crossings[0]["pre_state"]["version"], 0)
        self.assertEqual(crossings[0]["post_state"]["version"], 1)
        self.assertEqual(crossings[1]["pre_state"]["version"], 1)
        self.assertEqual(crossings[1]["post_state"]["version"], 2)
        self.assertEqual(report["boundary_version"], 2)
        # The headline total is exactly the sum of the two Gates'
        # own metered removals — nothing added, nothing rounded in.
        expected = round(demo_spread().uncertainty()
                         + second_spread().uncertainty(), 6)
        self.assertEqual(report["total_uncertainty_removed"], expected)
        self.assertEqual(report["total_uncertainty_removed"], 2.456426)
        # The trend converged to settled, and the finished run
        # holds still under the Stationary Check.
        self.assertTrue(report["certainty_trend"]["converging"])
        self.assertTrue(report["certainty_trend"]["settled"])
        self.assertTrue(report["stationary"]["done"])
        self.assertEqual(report["stationary"]["readings"], [0.0, 0.0])

    def test_certainty_is_never_inherited(self):
        # Gate B's certainty_before is read off Gate B's OWN spread —
        # not Gate A's after (0.0), not a running residue.
        report = ComposedRun(make_boundary(), [step_a(), step_b()]).run()
        a, b = report["crossings"]
        self.assertEqual(a["certainty_after"], 0.0)
        self.assertAlmostEqual(b["certainty_before"],
                               second_spread().uncertainty(), places=6)
        self.assertNotEqual(b["certainty_before"], a["certainty_after"])


class TestFailurePath(unittest.TestCase):
    def test_second_gate_crossing_outside_the_boundary_fails(self):
        boundary = Boundary(
            "build-12",
            inside=DEMO_OPTIONS + ["write the log"],
            outside=["new scope"],
        )
        rogue = ClassicalGateStep(
            "gate-b", "new scope",
            spread=OptionSpread(["write the log", "new scope"], [0.6, 0.4]))
        report = ComposedRun(boundary, [step_a(), rogue]).run()
        self.assertFalse(report["success"])
        crossings = report["crossings"]
        self.assertEqual(len(crossings), 2)
        self.assertEqual(crossings[0]["status"], "success")
        self.assertEqual(crossings[1]["status"], "failure")
        self.assertEqual(crossings[1]["committed"], "new scope")
        self.assertFalse(crossings[1]["vet_inside"])
        # The failed crossing did not advance the Boundary.
        self.assertEqual(crossings[1]["pre_state"]["version"], 1)
        self.assertEqual(crossings[1]["post_state"]["version"], 1)
        self.assertEqual(report["boundary_version"], 1)
        # The failure stands in the report as its own entry, and the
        # headline credits only Gate A's metered removal — Gate B's
        # own removal is on its entry but NOT in the total.
        self.assertEqual(len(report["failures"]), 1)
        self.assertEqual(report["failures"][0]["gate_id"], "gate-b")
        self.assertGreater(crossings[1]["uncertainty_removed"], 0.0)
        self.assertEqual(report["total_uncertainty_removed"], 1.485475)
        # B8's own test kept as data: the surprise traces.
        self.assertEqual(boundary.surprises_traced(), 1)


class TestCrashPath(unittest.TestCase):
    def test_gate_raising_mid_crossing_releases_and_logs(self):
        # A Gate that already measured (H-03) raises on a second
        # decide — a real Gate dying mid-crossing, not a stub.
        spent = Gate(second_spread())
        spent.decide("write the log")
        crash = ClassicalGateStep("gate-b", "trust the memory", gate=spent)
        boundary = make_boundary()
        run = ComposedRun(boundary, [step_a(), crash])
        report = run.run()
        self.assertFalse(report["success"])
        crossings = report["crossings"]
        self.assertEqual(len(crossings), 2)
        self.assertEqual(crossings[1]["status"], "failure")
        self.assertIn("RuntimeError", crossings[1]["detail"])
        self.assertIsNone(crossings[1]["committed"])
        # Known, logged, non-advanced — and the lock is released.
        self.assertEqual(crossings[1]["post_state"]["version"], 1)
        self.assertEqual(report["boundary_version"], 1)
        self.assertIsNone(run.locked_by)
        # The Boundary is not wedged: a fresh composed run across
        # the SAME boundary runs clean.
        report2 = ComposedRun(boundary, [step_a(), step_b()]).run()
        self.assertTrue(report2["success"])


class TestHonestyPath(unittest.TestCase):
    def test_unmetered_element_cannot_inflate_the_headline(self):
        # An unmetered quantum Gate in the chain: post-G-04 it
        # reports 0.0 removed and flags theatre. The composed
        # headline must believe it — not substitute its field
        # entropy (which would double-count the demo field).
        quantum = QuantumGateStep(
            "gate-q",
            QuantumGate(DEMO_OPTIONS, DEMO_PROBABILITIES, metered=False),
            seed=7)
        report = ComposedRun(make_boundary(), [step_a(), quantum]).run()
        self.assertTrue(report["success"])
        q = report["crossings"][1]
        self.assertEqual(q["status"], "success")
        self.assertEqual(q["uncertainty_removed"], 0.0)
        self.assertTrue(q["theatre"])
        # Only the classical Gate's metered removal is in the total.
        self.assertEqual(report["total_uncertainty_removed"], 1.485475)


class TestCouplingGuarantees(unittest.TestCase):
    def test_boundary_mutation_mid_crossing_fails_the_crossing(self):
        boundary = make_boundary()

        class MutatingStep(GateStep):
            def decide(self):
                boundary.declare_inside("sneaky")
                return {"committed": "ship it",
                        "uncertainty_before": self.spread.uncertainty(),
                        "uncertainty_after": 0.0,
                        "uncertainty_removed": self.spread.uncertainty(),
                        "theatre": False}

        run = ComposedRun(boundary, [
            MutatingStep("gate-a", demo_spread()), step_b()])
        report = run.run()
        self.assertFalse(report["success"])
        first = report["crossings"][0]
        self.assertEqual(first["status"], "failure")
        self.assertIn("CouplingError", first["detail"])
        self.assertEqual(first["post_state"]["version"], 0)
        self.assertIsNone(run.locked_by)

    def test_restrict_cuts_fields_to_the_named_scope(self):
        boundary = Boundary(
            "build-12",
            inside=["ship it", "one more pass"] + SECOND_OPTIONS,
            outside=["new scope"],
        )
        run = ComposedRun(boundary, [step_a(), step_b()],
                          restrict_spreads=True)
        report = run.run()
        self.assertTrue(report["success"])
        restrict = report["boundary_audit"]["restrict"]["gate-a"]
        self.assertEqual(restrict["removed_options"], ["park it"])
        self.assertEqual(restrict["removed_mass"], 0.2)
        # The restricted Gate's own removal — the renormalised
        # field's entropy — is what the headline carries for it.
        a = report["crossings"][0]
        restricted = OptionSpread(["ship it", "one more pass"], [0.5, 0.3])
        self.assertAlmostEqual(a["uncertainty_removed"],
                               restricted.uncertainty(), places=6)


if __name__ == "__main__":
    unittest.main()

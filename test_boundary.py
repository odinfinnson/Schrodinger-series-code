# Copyright (c) 2026 Alpha 2 Omega AI Systems (David Hansen). All rights reserved.
# Companion code to the Schrödinger Series — see LICENSE.
"""Tests — B8, the Boundary, asserted in code.

Every assertion traces to FORMULAS.md's statement of B8 ("the
hybrid's psi is defined only inside its named boundary"; the test
of it: "whether a build's surprises trace to an unnamed boundary")
or to consistency with the neighbouring constructs — the Gate (B2)
and the Stationary Check (B3) — that the Boundary exists to serve.
"""
import unittest

from boundary import Boundary
from hybrid import Gate, OptionSpread, StationaryCheck


def make_boundary():
    return Boundary(
        "build-12",
        inside=["ship it", "one more pass", "gate-log", "entropy-series"],
        outside=["new scope"],
    )


class TestNaming(unittest.TestCase):
    def test_unnamed_boundary_cannot_be_built(self):
        # B8's first demand is the naming itself. Real raises since
        # the B-02 fix — see TestGuaranteesSurviveOptimisation.
        with self.assertRaises(ValueError):
            Boundary("", inside=["ship it"])
        with self.assertRaises(ValueError):
            Boundary("   ", inside=["ship it"])
        with self.assertRaises(TypeError):
            Boundary(None, inside=["ship it"])

    def test_conflicting_declaration_is_rejected(self):
        # A boundary that claims an element both ways is not
        # honestly named.
        with self.assertRaises(ValueError):
            Boundary("b", inside=["x"], outside=["x"])

    def test_classify_is_three_way(self):
        b = make_boundary()
        self.assertEqual(b.classify("ship it"), "inside")
        self.assertEqual(b.classify("new scope"), "outside")
        # Never declared is its own class — not assumed outside.
        self.assertEqual(b.classify("park it"), "unnamed")

    def test_contains_matches_classify(self):
        b = make_boundary()
        self.assertTrue(b.contains("gate-log"))
        self.assertIn("gate-log", b)
        self.assertFalse(b.contains("new scope"))
        self.assertFalse(b.contains("park it"))


class TestAudit(unittest.TestCase):
    def test_fully_inside_spread_is_trustworthy(self):
        b = make_boundary()
        spread = OptionSpread(["ship it", "one more pass"], [0.6, 0.4])
        v = b.audit_spread(spread)
        self.assertTrue(v["fully_inside"])
        self.assertTrue(v["trustworthy"])
        self.assertEqual(v["probability_undefined"], 0.0)

    def test_unnamed_option_breaks_trust(self):
        # psi is defined only inside the named boundary: one unnamed
        # option and the spread's state is not fully defined.
        b = make_boundary()
        spread = OptionSpread(
            ["ship it", "one more pass", "park it"], [0.5, 0.3, 0.2])
        v = b.audit_spread(spread)
        self.assertFalse(v["trustworthy"])
        self.assertEqual(v["unnamed"], ["park it"])
        self.assertAlmostEqual(v["probability_unnamed"], 0.2, places=6)
        self.assertAlmostEqual(v["probability_undefined"], 0.2, places=6)

    def test_outside_option_breaks_trust(self):
        b = make_boundary()
        spread = OptionSpread(["ship it", "new scope"], [0.5, 0.5])
        v = b.audit_spread(spread)
        self.assertFalse(v["trustworthy"])
        self.assertEqual(v["outside"], ["new scope"])
        self.assertAlmostEqual(v["probability_outside"], 0.5, places=6)

    def test_empty_audit_trusts_nothing(self):
        v = make_boundary().audit([])
        self.assertTrue(v["fully_inside"])  # vacuous
        self.assertFalse(v["trustworthy"])  # but not a reading


class TestRestrict(unittest.TestCase):
    def test_restrict_keeps_only_inside_and_balances_books(self):
        b = make_boundary()
        spread = OptionSpread(
            ["ship it", "one more pass", "park it"], [0.5, 0.3, 0.2])
        restricted, report = b.restrict(spread)
        self.assertEqual(restricted.options, ["ship it", "one more pass"])
        # The books balance on the restricted spread, as OptionSpread
        # itself guarantees.
        self.assertAlmostEqual(float(restricted.probabilities.sum()), 1.0)
        self.assertAlmostEqual(report["removed_mass"], 0.2, places=6)
        self.assertEqual(report["removed_options"], ["park it"])

    def test_restrict_with_nothing_inside_raises(self):
        b = make_boundary()
        spread = OptionSpread(["park it"], [1.0])
        with self.assertRaises(ValueError):
            b.restrict(spread)


class TestNeighbourConsistency(unittest.TestCase):
    def test_gate_decision_inside_vets_clean(self):
        b = make_boundary()
        spread = OptionSpread(["ship it", "one more pass"], [0.5, 0.5])
        result = Gate(spread).decide("ship it")
        vet = b.vet_decision(result["committed"])
        self.assertTrue(vet["inside"])
        self.assertEqual(vet["classification"], "inside")

    def test_gate_decision_on_unnamed_option_is_flagged(self):
        # The Gate will happily decide an option nobody scoped; the
        # Boundary is what catches that the decision left the named
        # system.
        b = make_boundary()
        spread = OptionSpread(["ship it", "park it"], [0.5, 0.5])
        result = Gate(spread).decide("park it")
        vet = b.vet_decision(result["committed"])
        self.assertFalse(vet["inside"])
        self.assertEqual(vet["classification"], "unnamed")

    def test_stationary_check_consults_boundary(self):
        # The composed usage B3 + B8: done means flat readings AND a
        # source inside the named boundary.
        b = make_boundary()
        check = StationaryCheck()
        flat = [1.000, 1.0004, 0.9998]
        drifting = [1.0, 1.4, 0.8]
        self.assertTrue(check.is_done(flat) and b.contains("entropy-series"))
        self.assertFalse(check.is_done(flat) and b.contains("rumour-mill"))
        self.assertFalse(check.is_done(drifting) and b.contains("entropy-series"))


class TestSurprises(unittest.TestCase):
    def test_surprises_trace_to_unnamed_boundary(self):
        # B8's own test, as FORMULAS states it.
        b = make_boundary()
        b.note_surprise("gate-log", "inside, and still surprising")
        b.note_surprise("park it", "nobody had scoped parking it")
        b.note_surprise("new scope", "arrived from outside the wall")
        r = b.surprise_report()
        self.assertEqual(r["surprises"], 3)
        self.assertEqual(r["traced_to_boundary"], 2)
        self.assertAlmostEqual(r["fraction_traced"], 2 / 3, places=6)

    def test_late_declaration_does_not_rewrite_history(self):
        b = make_boundary()
        b.note_surprise("park it", "surprise first, naming after")
        b.declare_inside("park it")
        self.assertEqual(b.classify("park it"), "inside")
        # The record keeps the classification it was born with.
        self.assertEqual(b.surprises_traced(), 1)

    def test_declare_moves_element_between_sets(self):
        b = make_boundary()
        b.declare_outside("one more pass")
        self.assertEqual(b.classify("one more pass"), "outside")
        b.declare_inside("one more pass")
        self.assertEqual(b.classify("one more pass"), "inside")

    def test_B09_surprise_records_cannot_be_rewritten(self):
        # WS-1 red team, B-09: a recorded surprise is history — the
        # red team edited a record's classification after the fact
        # and the traced count changed. The record is frozen and
        # the collection a tuple, so neither edit is possible.
        import dataclasses

        b = make_boundary()
        record = b.note_surprise("park it", "nobody had scoped parking it")
        with self.assertRaises(dataclasses.FrozenInstanceError):
            record.classification = "inside"
        self.assertIsInstance(b.surprises, tuple)
        with self.assertRaises(AttributeError):
            b.surprises = []
        self.assertEqual(b.surprises[0].classification, "unnamed")
        self.assertEqual(b.surprises_traced(), 1)


class TestGuaranteesSurviveOptimisation(unittest.TestCase):
    def test_B02_checks_raise_under_python_O(self):
        # WS-1 red team, B-02: the naming guarantees were asserts,
        # and `python -O` strips asserts — an unnamed boundary
        # could be built in silence. They are real raises now;
        # prove it in an optimised interpreter.
        import subprocess
        import sys
        from pathlib import Path

        probe = (
            "from boundary import Boundary\n"
            "for kwargs in (dict(name='', inside=['x']),\n"
            "               dict(name='b', inside=['x'], outside=['x'])):\n"
            "    try:\n"
            "        Boundary(**kwargs)\n"
            "        print('NO-RAISE')\n"
            "    except (TypeError, ValueError):\n"
            "        print('RAISED')\n"
        )
        out = subprocess.run(
            [sys.executable, "-O", "-c", probe],
            cwd=Path(__file__).parent, capture_output=True, text=True)
        self.assertNotIn("NO-RAISE", out.stdout)
        self.assertEqual(out.stdout.count("RAISED"), 2,
                         out.stdout + out.stderr)


if __name__ == "__main__":
    unittest.main()

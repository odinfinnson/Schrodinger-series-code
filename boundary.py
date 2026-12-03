# Copyright (c) 2026 Alpha 2 Omega AI Systems (David Hansen). All rights reserved.
# Companion code to the Schrödinger Series — see LICENSE.
"""boundary.py — the Boundary (B8): the named scope a hybrid lives in.

STATUS: this is a TEAM HANSEN POSTULATION, labelled EXPLORATION —
the standing rule of the programme (see thermo_hybrid.py). Nothing
here borrows physics' authority; the postulation must earn its own,
by measurement, or be revised. That is what the Learning Log is for.

B8 (FORMULAS.md, Set B): "Every system lives inside a boundary;
name it honestly and the state can be trusted — the hybrid's psi
is defined only inside its named boundary." Stated on screen in
Series Part 4 (T17b) and carried into Part 5. The measurement that
tests it: whether a build's surprises trace to an unnamed boundary.

Until now B8 was the only Set B row with no code. The Boundary
existed as doctrine in FORMULAS and as geometry in the theory
module — the Tree in the Sphere, whose sphere refuses a node placed
outside its radius (QuantumAIhumanMultiverse.add_node). This module
is that same discipline in name-space, for the hybrid constructs:
a named scope declaring what is inside and what is outside, which
the Gate (B2) and the Stationary Check (B3) can consult before a
reading is trusted.

The load-bearing choice, stated plainly: an element that has been
declared NEITHER inside NOR outside is classified "unnamed" — not
assumed outside. B8's test turns on exactly that distinction: a
surprise that traces to an element nobody ever named is a different
finding from a surprise at a known wall. A closed-world reading
(undeclared = outside) would erase the distinction the postulation
exists to make, so this code keeps three classes, not two.

THE INTERFACE THE PART 5 COMPOSED MODEL CALLS
    boundary = Boundary(name, inside=[...], outside=[...])
    boundary.audit_spread(spread)     -> verdict dict: is this
        OptionSpread's psi defined, in full, inside the named
        boundary? Consult BEFORE trusting the spread (B1).
    boundary.vet_decision(option)     -> verdict dict: did the Gate
        commit to something inside? Consult AFTER Gate.decide (B2).
    boundary.contains(source_name)    -> bool: is the source of a
        series of readings inside? Consult BESIDE StationaryCheck
        (B3) — flat readings from an unnamed source are a state
        whose scope was never named.
    boundary.restrict(spread)         -> (OptionSpread, report):
        psi cut to the named scope, renormalised so the books
        balance, with the removed probability mass reported, never
        silently dropped.
    boundary.note_surprise(element, note="") -> record: B8's own
        test, kept as data. The classification is recorded as it
        stood when the surprise happened; declaring the element
        afterwards does not rewrite the record (a disagreement is
        never quietly fixed — the Learning Log rule, applied here).
Inputs are names (strings) — the same names used for options in
hybrid.OptionSpread and for reading sources beside
hybrid.StationaryCheck. Outputs are plain dicts in the bench's
report style, never a bare boolean where a reason exists.
"""
from __future__ import annotations

from dataclasses import dataclass

from hybrid import OptionSpread


@dataclass(frozen=True)
class SurpriseRecord:
    """One recorded surprise. Frozen on purpose (WS-1 red team,
    B-09): the record is history, and history is not editable —
    assigning to a field raises FrozenInstanceError. The
    classification is the one that stood when the surprise was
    noted; later declarations never rewrite it."""

    element: str
    classification: str
    note: str = ""


class Boundary:
    """A named scope: what is inside, what is outside, and — the
    honest third class — what was never named at all."""

    def __init__(self, name: str, inside, outside=()):
        # B8's first demand is the naming itself: an unnamed boundary
        # cannot be constructed, let alone trusted. Real raises, not
        # asserts — an assert is stripped under `python -O`, and a
        # guarantee that vanishes under an optimisation flag is not
        # a guarantee (WS-1 red team, B-02).
        if not isinstance(name, str):
            raise TypeError("a boundary's name must be a string (B8)")
        if not name.strip():
            raise ValueError("a boundary must be named (B8)")
        # Names arrive as an iterable OF names. A bare string is one
        # name, not a collection of them — iterating it would declare
        # every character inside (WS-1 red team, B-03). Refuse it.
        if isinstance(inside, (str, bytes)) or isinstance(outside, (str, bytes)):
            raise TypeError(
                "inside/outside must be iterables of names, not a single string")
        inside = list(dict.fromkeys(inside))
        outside = list(dict.fromkeys(outside))
        overlap = set(inside) & set(outside)
        if overlap:
            raise ValueError(
                f"declared both inside and outside: {sorted(overlap)}")
        self.name = name
        self._inside = set(inside)
        self._outside = set(outside)
        self._surprises: list[SurpriseRecord] = []

    @property
    def surprises(self) -> tuple[SurpriseRecord, ...]:
        """The recorded surprises: an immutable tuple of frozen
        records. Read all you like; rewrite nothing (B-09)."""
        return tuple(self._surprises)

    # -- the declaration ------------------------------------------------
    def classify(self, element: str) -> str:
        """'inside', 'outside', or 'unnamed' — never a guess."""
        if element in self._inside:
            return "inside"
        if element in self._outside:
            return "outside"
        return "unnamed"

    def contains(self, element: str) -> bool:
        return element in self._inside

    def __contains__(self, element: str) -> bool:
        return self.contains(element)

    def declare_inside(self, element: str) -> str:
        """Grow the declaration: name an element as inside. Naming
        late is allowed — builds discover their boundaries — but
        surprise records keep the classification they were born
        with (see note_surprise)."""
        self._outside.discard(element)
        self._inside.add(element)
        return self.classify(element)

    def declare_outside(self, element: str) -> str:
        self._inside.discard(element)
        self._outside.add(element)
        return self.classify(element)

    # -- consultation ---------------------------------------------------
    def audit(self, elements) -> dict:
        """Partition a set of names against the declaration."""
        elements = list(elements)
        inside = [e for e in elements if self.classify(e) == "inside"]
        outside = [e for e in elements if self.classify(e) == "outside"]
        unnamed = [e for e in elements if self.classify(e) == "unnamed"]
        fully_inside = len(inside) == len(elements)
        return {
            "boundary": self.name,
            "total": len(elements),
            "inside": inside,
            "outside": outside,
            "unnamed": unnamed,
            "fully_inside": fully_inside,
            # B8: the state can be trusted inside the named boundary.
            # An audit of nothing trusts nothing — vacuous truth is
            # not a reading.
            "trustworthy": fully_inside and len(elements) > 0,
        }

    def audit_spread(self, spread: OptionSpread) -> dict:
        """B8 applied to B1: psi is defined only inside the named
        boundary, so audit the spread's options AND its probability
        mass — the mass on outside or unnamed options is mass where
        psi is not defined."""
        verdict = self.audit(spread.options)
        mass = {"inside": 0.0, "outside": 0.0, "unnamed": 0.0}
        for option, p in zip(spread.options, spread.probabilities):
            mass[self.classify(option)] += float(p)
        verdict["probability_inside"] = round(mass["inside"], 6)
        verdict["probability_outside"] = round(mass["outside"], 6)
        verdict["probability_unnamed"] = round(mass["unnamed"], 6)
        verdict["probability_undefined"] = round(
            mass["outside"] + mass["unnamed"], 6)
        return verdict

    def vet_decision(self, option: str) -> dict:
        """B8 applied to B2: a gate that commits outside the named
        boundary has decided about a system that was never scoped."""
        classification = self.classify(option)
        return {
            "option": option,
            "classification": classification,
            "inside": classification == "inside",
        }

    def restrict(self, spread: OptionSpread) -> tuple[OptionSpread, dict]:
        """Cut a spread to the named scope. The surviving options are
        renormalised by OptionSpread itself (the books balance);
        the removed options and their total mass are reported, not
        dropped in silence."""
        kept = [(o, float(p)) for o, p in
                zip(spread.options, spread.probabilities)
                if self.contains(o)]
        if not kept:
            raise ValueError(
                f"no option of the spread is inside boundary {self.name!r}")
        removed = [(o, float(p)) for o, p in
                   zip(spread.options, spread.probabilities)
                   if not self.contains(o)]
        restricted = OptionSpread([o for o, _ in kept],
                                  [p for _, p in kept])
        report = {
            "boundary": self.name,
            "kept_options": [o for o, _ in kept],
            "removed_options": [o for o, _ in removed],
            "removed_mass": round(sum(p for _, p in removed), 6),
            "kept_mass": round(sum(p for _, p in kept), 6),
        }
        return restricted, report

    # -- B8's own test, kept as data -------------------------------------
    def note_surprise(self, element: str, note: str = "") -> SurpriseRecord:
        """Record a surprise and the element it arrived on, with the
        classification AS IT STANDS NOW. Later declarations do not
        rewrite this record — and neither can anyone else: the
        record is a frozen SurpriseRecord (B-09)."""
        record = SurpriseRecord(
            element=element,
            classification=self.classify(element),
            note=note,
        )
        self._surprises.append(record)
        return record

    def surprises_traced(self) -> int:
        """How many recorded surprises trace to the boundary — they
        arrived on an element that was outside it or never named."""
        return sum(1 for s in self.surprises
                   if s.classification != "inside")

    def surprise_report(self) -> dict:
        total = len(self.surprises)
        traced = self.surprises_traced()
        return {
            "boundary": self.name,
            "surprises": total,
            "traced_to_boundary": traced,
            "fraction_traced": round(traced / total, 6) if total else None,
        }

    def report(self) -> dict:
        return {
            "name": self.name,
            "inside": sorted(self._inside),
            "outside": sorted(self._outside),
            "inside_count": len(self._inside),
            "outside_count": len(self._outside),
            "surprises": len(self.surprises),
            "surprises_traced_to_boundary": self.surprises_traced(),
        }


if __name__ == "__main__":
    boundary = Boundary(
        "build-12",
        inside=["ship it", "one more pass", "gate-log"],
        outside=["new scope"],
    )
    spread = OptionSpread(
        ["ship it", "one more pass", "park it"], [0.5, 0.3, 0.2])
    print(boundary.audit_spread(spread))
    print(boundary.restrict(spread)[1])
    boundary.note_surprise("park it", "nobody had scoped parking it")
    print(boundary.surprise_report())

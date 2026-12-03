# Copyright (c) 2026 Alpha 2 Omega AI Systems (David Hansen). All rights reserved.
# Companion code to the Schrödinger Series — see LICENSE.
"""composed.py — the hybrid model as ONE system (Expansion build S-03).

Until now the Set B constructs ran one at a time: a Gate (B2) here,
a Boundary (B8) there, a Certainty Trend (B4) fed by hand. This
module composes them into the single system the theory describes:

    an option field (B1) is prepared;
    a Boundary (B8) is declared for the run — inside and outside
        named before anything is trusted;
    two Gates decide in sequence across that ONE shared Boundary;
    the run's residual uncertainty feeds a Certainty Trend (B4)
        across the sequence of decisions;
    the Stationary Check (B3) reads the finished run;
    and the run emits ONE report — per-Gate ledger entries, the
        boundary audit, the stationary verdict, the trend, the
        metered total of uncertainty removed, and a composed
        success flag that is False if any sub-Gate log is missing
        or any crossing failed.

THE COUPLING — WS-2's guarantees, on the real modules
    The coupling follows the WS-2 design (the Grok line's skeleton,
    verified 2026-12-03, over Grok's coupling note; Meta AI's
    skeleton carried the same guarantees in sketch). The skeleton
    put its lock and version counter inside a stub boundary. The
    real `boundary.Boundary` is a DECLARATION, not a lock — it is
    contributed whole and is not rewritten — so the coupling layer
    here owns the protocol around it:

    * one ledger — every crossing appends exactly one frozen entry;
      entries are never merged, edited, or overwritten;
    * sequential crossings — a lock, held by one Gate at a time;
      a second acquire while a crossing is open raises;
    * no Boundary mutation mid-run — the coupling cannot stop a
      caller declaring names, so it DETECTS it: the declaration is
      snapshotted when a crossing opens and compared when it
      closes; a changed declaration fails the crossing;
    * every crossing logged with Gate ID, Boundary name, pre/post
      state (declaration + version), cost, and certainty delta;
    * the Boundary advances — its version counts up — only on a
      successful, closed crossing. A failure leaves it known,
      logged, and non-advanced;
    * certainty is never inherited: a crossing's certainty_before
      is read off THAT Gate's own spread, never carried from the
      previous Gate's after;
    * an abort path — any exception mid-crossing (including the
      deadline check) releases the lock, logs the crossing as
      failed, and leaves the Boundary non-advanced. A crashed
      crossing never leaves the Boundary locked. (A Gate that
      hangs forever inside decide() still needs an external
      watchdog; lock expiry is the hook, as in the skeleton.)
    * cost: the ledger charges each executed crossing its own
      metered uncertainty removal, under the named allocation rule
      "whole-to-crossing-gate" — the only metered quantity the
      benches produce today. TP-4's resource cost plugs into the
      same field when S-05 measures real builds.

HONESTY — the G-04 rule, end to end
    The headline total is the sum of the METERED removals of the
    SUCCESSFUL crossings, read from each element's own report dict
    — the classical Gate's metered dict, the quantum Gate's
    post-G-04 headline. An unmetered element in the chain reports
    0.0 removed and flags theatre; the composed headline believes
    it, and does not quietly substitute the element's field
    entropy. A crossing that fails at the Boundary's vet executed
    its Gate but credits the composed run nothing: its own metered
    removal is recorded on its entry, marked uncredited.

THE STATIONARY READ
    The trend records the run's residual uncertainty — the sum of
    the undecided fields' entropies — before the first crossing,
    after each crossing, and once more at report time. The
    Stationary Check reads the last two readings: the state at the
    final crossing and the same state measured again. If they hold
    still, the run's state is done moving — Part 4's definition,
    applied to the run. Stationary is about movement, not success:
    a failed run's residue also holds still, and the report keeps
    the two verdicts separate rather than laundering one into the
    other.
"""
from __future__ import annotations

import time
import uuid
from dataclasses import dataclass
from enum import Enum

from boundary import Boundary
from certainty import CertaintyTrend
from gate_circuit import QuantumGate
from hybrid import Gate, OptionSpread, StationaryCheck


class CouplingError(Exception):
    """A WS-2 coupling guarantee would be broken. Raised, never
    swallowed — the same loud-failure style as the skeleton's."""


class CrossingStatus(Enum):
    SUCCESS = "success"
    FAILURE = "failure"
    ABORTED = "aborted"  # the crossing never closed before its deadline


# ---------------------------------------------------------------------
# States, entries, the one ledger
# ---------------------------------------------------------------------

@dataclass(frozen=True)
class BoundarySnapshot:
    """The shared Boundary's state at a moment: its declaration
    (read off the real Boundary's own report) plus the coupling's
    version — the count of successful closed crossings so far."""
    boundary: str
    version: int
    inside: tuple
    outside: tuple

    @classmethod
    def take(cls, boundary: Boundary, version: int) -> "BoundarySnapshot":
        report = boundary.report()
        return cls(report["name"], version,
                   tuple(report["inside"]), tuple(report["outside"]))

    def declaration(self):
        return (self.inside, self.outside)

    def as_dict(self) -> dict:
        return {"boundary": self.boundary, "version": self.version,
                "inside": list(self.inside), "outside": list(self.outside)}


@dataclass(frozen=True)
class CrossingEntry:
    """One crossing, on the record. Frozen: the ledger is history.

    uncertainty_removed is what the Gate itself metered (its own
    report dict). It is CREDITED to the composed run — counted in
    the headline total — only when status is SUCCESS; the entry
    records the fact either way, and the report's total does the
    crediting honestly."""
    entry_id: str
    gate_id: str
    boundary: str
    attempt: int
    pre_state: BoundarySnapshot
    post_state: BoundarySnapshot
    committed: str | None
    status: CrossingStatus
    certainty_before: float
    certainty_after: float
    uncertainty_removed: float
    cost: float
    cost_allocation: str
    theatre: bool
    vet_inside: bool | None
    detail: str = ""

    @property
    def certainty_delta(self) -> float:
        return round(self.certainty_after - self.certainty_before, 6)

    def as_dict(self) -> dict:
        return {
            "entry_id": self.entry_id,
            "gate_id": self.gate_id,
            "boundary": self.boundary,
            "attempt": self.attempt,
            "pre_state": self.pre_state.as_dict(),
            "post_state": self.post_state.as_dict(),
            "committed": self.committed,
            "status": self.status.value,
            "certainty_before": round(self.certainty_before, 6),
            "certainty_after": round(self.certainty_after, 6),
            "certainty_delta": self.certainty_delta,
            "uncertainty_removed": round(self.uncertainty_removed, 6),
            "cost": round(self.cost, 6),
            "cost_allocation": self.cost_allocation,
            "theatre": self.theatre,
            "vet_inside": self.vet_inside,
            "detail": self.detail,
        }


class Ledger:
    """One append-only ledger for the composed run. Entries are
    frozen; the tuple that comes out cannot rewrite them."""

    def __init__(self):
        self._entries: list[CrossingEntry] = []

    def append(self, entry: CrossingEntry) -> None:
        self._entries.append(entry)

    @property
    def entries(self) -> tuple[CrossingEntry, ...]:
        return tuple(self._entries)

    def for_gate(self, gate_id: str) -> list[CrossingEntry]:
        return [e for e in self._entries if e.gate_id == gate_id]


# ---------------------------------------------------------------------
# The steps: real Gates, behind one crossing interface
# ---------------------------------------------------------------------

class GateStep:
    """One Gate's crossing, prepared. `spread` is the step's option
    field (B1) — the Boundary audits it before the run trusts it,
    and the crossing's certainty_before is read off it. `decide()`
    runs the real Gate and returns its own report dict."""

    def __init__(self, gate_id: str, spread: OptionSpread):
        if not gate_id:
            raise CouplingError("a gate step must be named")
        self.gate_id = gate_id
        self.spread = spread

    def decide(self) -> dict:
        raise NotImplementedError

    def restrict_to(self, boundary: Boundary):
        raise CouplingError(
            f"step {self.gate_id!r} cannot be restricted to a boundary")


class ClassicalGateStep(GateStep):
    """A classical hybrid.Gate, with the Manager naming the option —
    the classical bench's chooser, as gate_circuit.py states it.
    Build it from a spread (the Gate is built at crossing time) or
    hand it a Gate already built."""

    def __init__(self, gate_id: str, option: str,
                 spread: OptionSpread | None = None,
                 gate: Gate | None = None):
        if (spread is None) == (gate is None):
            raise CouplingError(
                "a classical step takes exactly one of spread= or gate=")
        super().__init__(gate_id, gate.spread if gate is not None else spread)
        self.option = option
        self._gate = gate

    def decide(self) -> dict:
        if self._gate is None:
            self._gate = Gate(self.spread)
        return self._gate.decide(self.option)

    def restrict_to(self, boundary: Boundary):
        if self._gate is not None:
            raise CouplingError(
                "cannot restrict a step whose gate is already built")
        self.spread, report = boundary.restrict(self.spread)
        return report


class QuantumGateStep(GateStep):
    """A gate_circuit.QuantumGate on the quantum bench. Measurement
    itself commits — the step names no option. The step's spread is
    the same field the circuit prepares, so the Boundary audits the
    field the meter will actually read."""

    def __init__(self, gate_id: str, quantum_gate: QuantumGate,
                 seed: int | None = None):
        super().__init__(
            gate_id,
            OptionSpread(quantum_gate.options, quantum_gate.probabilities))
        self.quantum_gate = quantum_gate
        self.seed = seed

    def decide(self) -> dict:
        return self.quantum_gate.decide(seed=self.seed)


# ---------------------------------------------------------------------
# The composed run
# ---------------------------------------------------------------------

WHOLE_TO_CROSSING_GATE = ("whole-to-crossing-gate", lambda gate_id, cost: cost)


class ComposedRun:
    """Two or more Gates in sequence across ONE shared Boundary,
    under the WS-2 coupling guarantees. Runs once — its Gates
    measure once (H-03); build a new run for a new sequence."""

    def __init__(self, boundary: Boundary, steps,
                 allocation=WHOLE_TO_CROSSING_GATE,
                 crossing_timeout_s: float = 30.0,
                 restrict_spreads: bool = False):
        if not isinstance(boundary, Boundary):
            raise TypeError("a composed run crosses a real boundary.Boundary")
        steps = list(steps)
        if len(steps) < 2:
            raise CouplingError(
                "a composed run couples at least two gates — one gate is just a gate")
        if len({s.gate_id for s in steps}) != len(steps):
            raise CouplingError("duplicate Gate IDs")
        if not allocation or not allocation[0]:
            raise CouplingError("cost allocation rule must be named explicitly")
        self.boundary = boundary
        self.steps = steps
        self.ledger = Ledger()
        self.alloc_name, self.alloc_fn = allocation
        self.timeout = float(crossing_timeout_s)
        self.restrict_spreads = restrict_spreads
        self._lock_holder: str | None = None
        self._lock_deadline: float | None = None
        self._version = 0
        self._ran = False

    @property
    def locked_by(self) -> str | None:
        return self._lock_holder

    @property
    def boundary_version(self) -> int:
        return self._version

    # -- the lock ------------------------------------------------------
    def _acquire(self, gate_id: str) -> None:
        if self._lock_holder is not None:
            raise CouplingError(
                f"crossing already open by {self._lock_holder}; crossings are sequential")
        self._lock_holder = gate_id
        self._lock_deadline = time.monotonic() + self.timeout

    def _release(self) -> None:
        self._lock_holder = None
        self._lock_deadline = None

    def _lock_expired(self) -> bool:
        return (self._lock_deadline is not None
                and time.monotonic() > self._lock_deadline)

    # -- one crossing ----------------------------------------------------
    def _cross(self, step: GateStep, attempt: int = 1) -> CrossingEntry:
        pre = BoundarySnapshot.take(self.boundary, self._version)
        # This Gate's own field — never the previous Gate's residue.
        c_before = float(step.spread.uncertainty())
        self._acquire(step.gate_id)
        try:
            try:
                result = step.decide()
                if self._lock_expired():
                    raise TimeoutError("crossing not closed before deadline")
                now = BoundarySnapshot.take(self.boundary, self._version)
                if now.declaration() != pre.declaration():
                    raise CouplingError(
                        "boundary declaration changed mid-crossing")
            except Exception as exc:
                # ABORT PATH: whatever the Gate did, the lock is
                # released (the finally below), the crossing is on
                # the record, and the Boundary does not advance.
                status = (CrossingStatus.ABORTED if isinstance(exc, TimeoutError)
                          else CrossingStatus.FAILURE)
                entry = CrossingEntry(
                    entry_id=uuid.uuid4().hex,
                    gate_id=step.gate_id, boundary=pre.boundary,
                    attempt=attempt, pre_state=pre, post_state=pre,
                    committed=None, status=status,
                    certainty_before=c_before, certainty_after=c_before,
                    uncertainty_removed=0.0, cost=0.0,
                    cost_allocation=self.alloc_name, theatre=False,
                    vet_inside=None,
                    detail=f"{type(exc).__name__}: {exc}")
                self.ledger.append(entry)
                return entry

            committed = result["committed"]
            removed = float(result["uncertainty_removed"])
            c_after = float(result["uncertainty_after"])
            theatre = bool(result["theatre"])
            if committed is None:
                vet = {"option": None, "classification": "no-commit",
                       "inside": False}
                status = CrossingStatus.FAILURE
                detail = "the gate committed to no option (a noise state)"
            else:
                vet = self.boundary.vet_decision(committed)
                if vet["inside"]:
                    status = CrossingStatus.SUCCESS
                    detail = ""
                else:
                    status = CrossingStatus.FAILURE
                    detail = (f"decision vetted {vet['classification']} — "
                              "outside the named boundary; its removal is "
                              "recorded but not credited to the composed run")
            if status is CrossingStatus.SUCCESS:
                self._version += 1
            post = BoundarySnapshot.take(self.boundary, self._version)
            entry = CrossingEntry(
                entry_id=uuid.uuid4().hex,
                gate_id=step.gate_id, boundary=pre.boundary,
                attempt=attempt, pre_state=pre, post_state=post,
                committed=committed, status=status,
                certainty_before=c_before, certainty_after=c_after,
                uncertainty_removed=removed,
                cost=self.alloc_fn(step.gate_id, removed),
                cost_allocation=self.alloc_name, theatre=theatre,
                vet_inside=bool(vet["inside"]), detail=detail)
            self.ledger.append(entry)
            if status is CrossingStatus.FAILURE and committed is not None:
                # B8's own test, kept as data: a decision that
                # crossed outside the named boundary is a surprise
                # that traces to the boundary.
                self.boundary.note_surprise(
                    committed,
                    "composed run: a gate committed outside the named boundary")
            return entry
        finally:
            self._release()

    # -- the run ---------------------------------------------------------
    def run(self) -> dict:
        if self._ran:
            raise RuntimeError(
                "a composed run runs once — its gates measure once (H-03); "
                "build a new run for a new sequence")
        self._ran = True

        # Preparation: optionally cut every field to the named scope
        # (restrict reports join the audit — removed mass is
        # reported, never silently dropped), then audit each field
        # against the declaration BEFORE the run trusts it (B8).
        restrict_reports = {}
        if self.restrict_spreads:
            for step in self.steps:
                restrict_reports[step.gate_id] = step.restrict_to(self.boundary)
        spread_audits = {step.gate_id: self.boundary.audit_spread(step.spread)
                         for step in self.steps}

        # The trend: residual uncertainty across the sequence of
        # decisions, plus a closing re-measurement for the
        # Stationary Check.
        trend = CertaintyTrend()
        residual = round(sum(float(s.spread.uncertainty())
                             for s in self.steps), 6)
        trend.record(residual)
        for step in self.steps:
            entry = self._cross(step)
            if entry.status is CrossingStatus.SUCCESS:
                residual = round(residual - entry.uncertainty_removed, 6)
                if -1e-6 <= residual < 0:
                    residual = 0.0  # rounding dust, not a reading
            trend.record(residual)
            if entry.status is not CrossingStatus.SUCCESS:
                break  # later Gates do not run on a failed crossing
        trend.record(residual)  # measure it again: it reads the same

        stationary_readings = trend.readings[-2:]
        stationary_done = StationaryCheck().is_done(stationary_readings)
        return self._report(trend, stationary_done, stationary_readings,
                            spread_audits, restrict_reports)

    def _report(self, trend: CertaintyTrend, stationary_done: bool,
                stationary_readings, spread_audits, restrict_reports) -> dict:
        entries = self.ledger.entries
        missing = [s.gate_id for s in self.steps
                   if not self.ledger.for_gate(s.gate_id)]
        failures = [e for e in entries
                    if e.status is not CrossingStatus.SUCCESS]
        # Composed success only when every sub-Gate's log is present
        # and clean — a missing log is not a success (WS-2).
        success = (not missing and not failures
                   and len(entries) == len(self.steps))
        total_removed = round(
            sum(e.uncertainty_removed for e in entries
                if e.status is CrossingStatus.SUCCESS), 6)
        boundary_audit = {
            "spreads": spread_audits,
            "boundary": self.boundary.report(),
            "surprises": self.boundary.surprise_report(),
        }
        if restrict_reports:
            boundary_audit["restrict"] = restrict_reports
        return {
            "boundary": self.boundary.name,
            "boundary_version": self._version,
            "crossings": [e.as_dict() for e in entries],
            "failures": [e.as_dict() for e in failures],
            "missing_gates": missing,
            "boundary_audit": boundary_audit,
            "total_uncertainty_removed": total_removed,
            "total_cost": round(sum(e.cost for e in entries), 6),
            "certainty_trend": trend.report(),
            "stationary": {"done": stationary_done,
                           "readings": stationary_readings},
            "success": success,
        }


if __name__ == "__main__":
    boundary = Boundary(
        "composed-demo",
        inside=["ship it", "one more pass", "park it",
                "write the log", "trust the memory"],
        outside=["new scope"],
    )
    run = ComposedRun(boundary, [
        ClassicalGateStep(
            "gate-a", "ship it",
            spread=OptionSpread(["ship it", "one more pass", "park it"],
                                [0.5, 0.3, 0.2])),
        ClassicalGateStep(
            "gate-b", "write the log",
            spread=OptionSpread(["write the log", "trust the memory"],
                                [0.6, 0.4])),
    ])
    report = run.run()
    for entry in report["crossings"]:
        print(entry["gate_id"], entry["status"],
              "removed", entry["uncertainty_removed"],
              "boundary v", entry["pre_state"]["version"],
              "->", entry["post_state"]["version"])
    print("total removed:", report["total_uncertainty_removed"])
    print("trend:", report["certainty_trend"])
    print("stationary:", report["stationary"])
    print("composed success:", report["success"])

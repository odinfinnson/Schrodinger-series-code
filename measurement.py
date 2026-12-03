# Copyright (c) 2026 Alpha 2 Omega AI Systems (David Hansen). All rights reserved.
# Companion code to the Schrödinger Series — see LICENSE.
"""measurement.py — the S-05 measurement harness (Phase 1).

S-03 built the composed model and S-04 built the counts→entropy
bridge; both were proven on the canonical demo and on hand-fed
numbers. This harness is where the programme stops feeding its own
model test data and starts feeding it the RECORD: a battery of
scenarios drawn from the team's actual Dec 3, 2026 work, each run
through the composed model and PRESERVED as a dated Gate log
artefact (JSON) under measurement-logs/. A preserved log is the
stable artefact the Gate-log audit methodology (Register Rank 1)
is built on: scenario name, source of record, date, inputs, the
per-Gate ledger, the boundary audit, the stationary verdict, the
certainty trend, the metered removals, and the composed success
flag — the run as it stood, not a summary written afterwards.

THE SCENARIOS — real record, honestly labelled

* (a) `ibm-gate-two-benches` — the Dec 3 IBM Gate hardware run
  (ibm_marrakesh, job dc8r8gc4hfqc73cj0pkg) replayed through
  counts_bridge from its recorded counts, composed as ONE CLAIM
  ON TWO BENCHES: the hardware run and the Dec 3 Aer simulator
  meter run of the same prepared field [0.5, 0.3, 0.2], each
  metering the field separately across one Boundary. The total
  is two benches' metered removals of the same field — it is NOT
  one gate removing the field twice, and the log says so.
  The Learning Log records the hardware counts as four named
  states plus a 160-shot total over the other twelve bitstrings;
  their individual split was never recorded. The replay spreads
  that 160 as counts_bridge's own test does (13 each, +1 to the
  first four in numeric order) and labels the reconstruction in
  the log: every decoded figure is invariant to the split,
  because all twelve are non-option states.
* (b) `ibm-morning-runs` — the Dec 3 superposition (ibm_marrakesh,
  job dc8p80s4hfqc73citpe0) and Deutsch–Jozsa (ibm_kingston, job
  dc8phfviuias73adq0jg) hardware runs as measurement subjects:
  their recorded counts enter as recorded gates, their readback
  entropies metered through the bridge.
* (c) `ws1-fix-batch` and (d) `fmv-decision-round` — decision
  scenarios from the programme's own Dec 3 record (the WS-1 red
  team's fix batch; David's four FMV rulings). These are
  DOCUMENTED RECONSTRUCTIONS, labelled as such in every log
  header: the option names, the boundary, and the committed
  choices are the record's; the spread weights are the
  reconstruction's modelling choice (equal weights, unless the
  record weights them) — what is measured is the composed
  accounting running over real decision structure, not the day
  re-lived.

TP-4 — REAL COST PER BIT, FROM RECEIPTS ONLY
    The IBM Gate run's cost is a real receipt: 0.046392 RU for
    the run, against its metered removal — cost_per_bit computed
    with thermo_hybrid.HybridThermo, TP-4's own ledger. Local
    runs carry their measured wall-clock (an honest proxy for
    compute time on this VM, labelled as such — it is NOT an
    energy measurement). Anything with no receipt is reported
    NOT MEASURED: no per-job RU split for the morning jobs exists
    in the record (only the 0.098465 RU aggregate over the three
    morning jobs), and no energy measurement exists anywhere in
    the programme. NOT MEASURED is a finding, not a gap to fill
    with an estimate.

NO RE-CODING: this module composes hybrid, boundary, certainty,
composed, counts_bridge and thermo_hybrid through their public
interfaces. The one new class, RecordedCountsStep, is a GateStep
whose decide() replays a recorded measurement instead of taking
a new one — the record is the instrument.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

from boundary import Boundary
from composed import ClassicalGateStep, ComposedRun, GateStep
from counts_bridge import (decode_counts, entropy_report,
                           tolerance_check, uncertainty_feed)
from gate_circuit import DEMO_OPTIONS, DEMO_PROBABILITIES
from hybrid import OptionSpread
from thermo_hybrid import HybridThermo

HERE = Path(__file__).resolve().parent
DEFAULT_LOG_DIR = HERE / "measurement-logs"
RECORD_DATE = "2026-12-03"
SCHEMA = "s05-gate-log/v1"
NOT_MEASURED = "NOT MEASURED"


# ---------------------------------------------------------------------
# A gate whose measurement is already on the record
# ---------------------------------------------------------------------

class RecordedCountsStep(GateStep):
    """A GateStep backed by a RECORDED measurement (counts on the
    record), replayed — no new measurement is taken. decide()
    returns the bench's standard report dict: the committed option
    is the recorded run's plurality outcome (the option its meter
    confirmed most), and the removal credited is stated by the
    scenario that built the step, from the record, never invented
    at replay time."""

    def __init__(self, gate_id: str, spread: OptionSpread, committed: str,
                 uncertainty_removed: float, source: str):
        super().__init__(gate_id, spread)
        if committed not in spread.options:
            raise ValueError(f"recorded outcome {committed!r} is not in the field")
        self.committed = committed
        self.uncertainty_removed = float(uncertainty_removed)
        self.source = source

    def decide(self) -> dict:
        return {
            "committed": self.committed,
            "uncertainty_before": round(float(self.spread.uncertainty()), 6),
            "uncertainty_after": 0.0,
            "uncertainty_removed": round(self.uncertainty_removed, 6),
            "theatre": self.uncertainty_removed == 0.0,
            "recorded_source": self.source,
        }


# ---------------------------------------------------------------------
# Recorded data — Dec 3, 2026, as the Learning Log carries it
# ---------------------------------------------------------------------

# The Gate hardware counts: four named states + a 160-shot total
# over the other twelve bitstrings (split never recorded; the
# spread below is counts_bridge's established reconstruction and
# every decoded figure is invariant to it).
GATE_HARDWARE_NAMED = {"0000": 1972, "0101": 1125, "1010": 830, "1111": 9}
GATE_HARDWARE_NOISE_TOTAL = 160
# The Dec 3 Aer simulator meter run of the same field: the meter
# tally over the three options, keyed here by meter state.
GATE_SIM_METER_TALLY = {"00": 2003, "01": 1264, "10": 829}
SUPERPOSITION_HW_COUNTS = {"0": 397, "1": 627}          # ibm_marrakesh
DJ_HW_COUNTS = {"00": 2, "01": 43, "10": 24, "11": 955}  # ibm_kingston

GATE_HW_RU = 0.046392            # the Gate job's recorded cost
MORNING_RU_AGGREGATE = 0.098465  # three morning jobs, unsplit in the record
TOTAL_RU = 0.144857              # the day's recorded hardware spend


def gate_hardware_counts() -> dict:
    """The full 4096-shot counts dict, with the unrecorded noise
    split reconstructed (13 each, +1 to the first four in numeric
    order) — labelled wherever the result is used."""
    counts = dict(GATE_HARDWARE_NAMED)
    others = [f"{i:04b}" for i in range(16) if f"{i:04b}" not in counts]
    for i, key in enumerate(others):
        counts[key] = 13 + (1 if i < 4 else 0)
    assert sum(counts.values()) == 4096
    return counts


def _plurality(counts: dict) -> str:
    return max(sorted(counts), key=lambda k: counts[k])


def _jsonable(value):
    if isinstance(value, dict):
        return {str(k): _jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(v) for v in value]
    return value


# ---------------------------------------------------------------------
# TP-4 — cost per bit, from receipts only
# ---------------------------------------------------------------------

def tp4_hardware_gate() -> dict:
    """The IBM Gate run's real cost per bit removed. The receipt:
    0.046392 RU (Learning Log, job dc8r8gc4hfqc73cj0pkg). Two
    denominators, both from the record, kept distinct: the exact
    prepared-field entropy (the meter-backed headline, per
    gate_circuit.meter()) and the bridge's Miller–Madow estimate
    of the decoded field entropy (the metered readback)."""
    exact_bits = float(OptionSpread(DEMO_OPTIONS, DEMO_PROBABILITIES).uncertainty())
    decoded = decode_counts(gate_hardware_counts(), n_options=3)
    metered_bits = decoded["option_field_entropy"]["miller_madow_bits"]
    ledger = HybridThermo(initial_entropy_bits=exact_bits)
    ledger.gate(exact_bits, GATE_HW_RU)
    return {
        "instrument": "thermo_hybrid.HybridThermo.cost_per_bit (TP-4)",
        "resource": "IBM Quantum runtime units (RU) — a billing unit, not energy",
        "cost_total_ru": GATE_HW_RU,
        "bits_removed_exact_field": round(exact_bits, 6),
        "bits_removed_metered_miller_madow": metered_bits,
        "cost_per_bit_ru_exact": round(ledger.cost_per_bit(), 6),
        "cost_per_bit_ru_metered": round(GATE_HW_RU / metered_bits, 6),
        "energy_joules": NOT_MEASURED,
        "energy_note": "no power or energy receipt exists for the "
                       "hardware run; RU is not an energy unit",
    }


def tp4_wall_clock(wall_seconds: float, total_removed: float,
                   initial_entropy: float) -> dict:
    """A local run's TP-4 line: wall-clock seconds per bit removed,
    measured by this harness on this VM. An honest proxy for
    compute time — labelled, and never dressed as energy."""
    entry = {
        "instrument": "thermo_hybrid.HybridThermo.cost_per_bit (TP-4)",
        "resource": "wall-clock seconds on this VM — a proxy for "
                    "compute time, NOT an energy measurement",
        "wall_clock_seconds": round(wall_seconds, 6),
        "bits_removed": round(total_removed, 6),
        "energy_joules": NOT_MEASURED,
    }
    if total_removed > 0 and wall_seconds > 0:
        ledger = HybridThermo(initial_entropy_bits=initial_entropy)
        ledger.gate(total_removed, wall_seconds)
        entry["cost_per_bit_wall_seconds"] = round(ledger.cost_per_bit(), 6)
    else:
        entry["cost_per_bit_wall_seconds"] = None
    return entry


# ---------------------------------------------------------------------
# The battery — four scenarios from the Dec 3 record
# ---------------------------------------------------------------------

def scenario_ibm_gate_two_benches() -> dict:
    counts = gate_hardware_counts()
    decoded = decode_counts(counts, n_options=3)
    tolerance = tolerance_check(DEMO_PROBABILITIES, decoded)
    tally_entropy = entropy_report(GATE_SIM_METER_TALLY)
    prepared = OptionSpread(DEMO_OPTIONS, DEMO_PROBABILITIES)
    exact = float(prepared.uncertainty())
    boundary = Boundary(
        "dec-3-gate-claim",
        inside=list(DEMO_OPTIONS),
        outside=["a state naming no option"],
    )
    steps = [
        RecordedCountsStep(
            "gate-hardware-marrakesh", prepared, "ship it", exact,
            "IBM Quantum, ibm_marrakesh, job dc8r8gc4hfqc73cj0pkg, "
            "4096 shots — recorded counts replayed via counts_bridge"),
        RecordedCountsStep(
            "gate-simulator-aer",
            OptionSpread(DEMO_OPTIONS, DEMO_PROBABILITIES),
            "ship it", exact,
            "Aer simulator meter run, 2026-12-03 (Learning Log, "
            "gate_circuit row): meter tally 2003/1264/829"),
    ]
    return {
        "scenario": "a-ibm-gate-two-benches",
        "title": "The Gate claim, metered on two benches (hardware replay)",
        "kind": "hardware-replay",
        "label": "REPLAY of recorded runs — no new measurement taken. "
                 "One claim on two benches: each step meters the same "
                 "prepared field separately, so the composed total is "
                 "two benches' removals of that field, not one gate "
                 "removing it twice.",
        "source_of_record": "LEARNING-LOG.md rows 2026-12-03 (Gate "
                            "simulator row; Gate hardware row, job "
                            "dc8r8gc4hfqc73cj0pkg)",
        "inputs": {
            "prepared_field": {"options": list(DEMO_OPTIONS),
                               "probabilities": list(DEMO_PROBABILITIES)},
            "hardware_counts_named": GATE_HARDWARE_NAMED,
            "hardware_noise_total_unrecorded_split": GATE_HARDWARE_NOISE_TOTAL,
            "counts_reconstruction": "the 160 noise shots are spread "
                                     "13 each (+1 to the first four "
                                     "bitstrings in numeric order); every "
                                     "decoded figure is invariant to the "
                                     "split — all twelve are non-option "
                                     "states (counts_bridge, S-04)",
            "simulator_meter_tally": GATE_SIM_METER_TALLY,
        },
        "bridge": {
            "decoded": decoded,
            "tolerance_check": tolerance,
            "simulator_tally_entropy": tally_entropy,
            "uncertainty_feed": uncertainty_feed(
                counts, n_options=3,
                system_bits=(0, 1), meter_bits=(2, 3)),
        },
        "boundary": boundary,
        "steps": steps,
        "tp4_extra": tp4_hardware_gate(),
    }


def scenario_ibm_morning_runs() -> dict:
    sup_spread = OptionSpread(
        ["0", "1"],
        [SUPERPOSITION_HW_COUNTS["0"] / 1024, SUPERPOSITION_HW_COUNTS["1"] / 1024])
    dj_states = ["00", "01", "10", "11"]
    dj_spread = OptionSpread(
        dj_states, [DJ_HW_COUNTS[s] / 1024 for s in dj_states])
    boundary = Boundary(
        "dec-3-morning-runs",
        inside=["0", "1"] + dj_states,
        outside=[],
    )
    steps = [
        RecordedCountsStep(
            "superposition-marrakesh", sup_spread,
            _plurality(SUPERPOSITION_HW_COUNTS),
            float(sup_spread.uncertainty()),
            "IBM Quantum, ibm_marrakesh, job dc8p80s4hfqc73citpe0, "
            "1024 shots — recorded counts"),
        RecordedCountsStep(
            "deutsch-jozsa-kingston", dj_spread,
            _plurality(DJ_HW_COUNTS),
            float(dj_spread.uncertainty()),
            "IBM Quantum, ibm_kingston, job dc8phfviuias73adq0jg, "
            "1024 shots — recorded counts"),
    ]
    return {
        "scenario": "b-ibm-morning-runs",
        "title": "The Dec 3 morning hardware runs as measurement subjects",
        "kind": "hardware-replay",
        "label": "REPLAY of recorded runs — no new measurement taken. "
                 "Each step's removal is the plug-in entropy of its "
                 "recorded counts (what its meter read back); the "
                 "bridge's Miller–Madow estimates ride in the bridge "
                 "section, labelled.",
        "source_of_record": "LEARNING-LOG.md rows 2026-12-03 "
                            "(superposition hardware row, job "
                            "dc8p80s4hfqc73citpe0; Deutsch–Jozsa "
                            "hardware row, job dc8phfviuias73adq0jg)",
        "inputs": {
            "superposition_counts": SUPERPOSITION_HW_COUNTS,
            "deutsch_jozsa_counts": DJ_HW_COUNTS,
        },
        "bridge": {
            "superposition_feed": uncertainty_feed(SUPERPOSITION_HW_COUNTS),
            "deutsch_jozsa_feed": uncertainty_feed(DJ_HW_COUNTS),
            "superposition_entropy": entropy_report(SUPERPOSITION_HW_COUNTS),
            "deutsch_jozsa_entropy": entropy_report(DJ_HW_COUNTS),
        },
        "boundary": boundary,
        "steps": steps,
        "tp4_extra": {
            "resource": "IBM Quantum runtime units (RU)",
            "cost_per_job_ru": NOT_MEASURED,
            "note": "the record carries only the morning aggregate — "
                    f"{MORNING_RU_AGGREGATE} RU across the three morning "
                    f"jobs (day total {TOTAL_RU} RU with the Gate job's "
                    f"{GATE_HW_RU}); no per-job split was recorded, so "
                    "no per-job cost/bit is claimed",
            "energy_joules": NOT_MEASURED,
        },
    }


def _equal_weights(n: int) -> list[float]:
    return [1.0 / n] * n


def scenario_ws1_fix_batch() -> dict:
    boundary = Boundary(
        "ws1-fix-batch-2026-12-03",
        inside=[
            "fix the crash class now, queue the rest",
            "fix every finding now",
            "queue every finding",
            "all four findings fixed and verified",
            "fixed with regressions",
            "blocked on a finding that does not reproduce",
        ],
        outside=["leave the crash class unfixed"],
    )
    steps = [
        ClassicalGateStep(
            "triage-the-findings", "fix the crash class now, queue the rest",
            spread=OptionSpread(
                ["fix the crash class now, queue the rest",
                 "fix every finding now",
                 "queue every finding"],
                _equal_weights(3))),
        ClassicalGateStep(
            "run-the-fix-batch", "all four findings fixed and verified",
            spread=OptionSpread(
                ["all four findings fixed and verified",
                 "fixed with regressions",
                 "blocked on a finding that does not reproduce"],
                _equal_weights(3))),
    ]
    return {
        "scenario": "c-ws1-fix-batch",
        "title": "The WS-1 fix batch as a gated work item",
        "kind": "decision-reconstruction",
        "label": "DOCUMENTED RECONSTRUCTION from the written record — "
                 "not a re-run of the day. Option names, the boundary, "
                 "and the committed choices are the record's; spread "
                 "weights are equal (the reconstruction's modelling "
                 "choice, stated). What is measured is the composed "
                 "accounting over real decision structure.",
        "source_of_record": "WS1-REDTEAM-RETURN_v01.md and "
                            "WS1-FIX-BATCH-2026-12-03.md (expansion "
                            "goal files); David's Dec 3 order: crash "
                            "class fixed immediately, the rest queued "
                            "as the fix batch",
        "inputs": {
            "findings_in_batch": ["G-04", "B-02", "B-09", "H-03"],
            "crash_class_fixed_first": ["G-18", "G-08", "B-03"],
            "weights": "equal — reconstruction modelling choice",
        },
        "bridge": None,
        "boundary": boundary,
        "steps": steps,
        "tp4_extra": {
            "resource": "IBM Quantum runtime units (RU)",
            "cost_ru": 0.0,
            "note": "a classical-bench work item: no hardware was "
                    "spent; the only cost on the record is wall-clock, "
                    "carried in the run's TP-4 line",
            "energy_joules": NOT_MEASURED,
        },
    }


def scenario_fmv_decision_round() -> dict:
    boundary = Boundary(
        "fmv-decision-round-2026-12-03",
        inside=[
            "kit floor $29 as written", "kit floor $19 (Gemini)",
            "kit floor conditional (Copilot)",
            "disclose the overlap", "re-scope the trio",
            "disclose and state bundle inclusion",
            "bundle floor $129", "bundle floor $99",
            "beta pool: kit buyers only", "beta pool: invited pilot testers",
        ],
        outside=["publish the rate card now"],
    )
    steps = [
        ClassicalGateStep(
            "kit-floor", "kit floor $19 (Gemini)",
            spread=OptionSpread(
                ["kit floor $29 as written", "kit floor $19 (Gemini)",
                 "kit floor conditional (Copilot)"],
                _equal_weights(3))),
        ClassicalGateStep(
            "trio-scope", "re-scope the trio",
            spread=OptionSpread(
                ["disclose the overlap", "re-scope the trio",
                 "disclose and state bundle inclusion"],
                _equal_weights(3))),
        ClassicalGateStep(
            "bundle-floor", "bundle floor $99",
            spread=OptionSpread(
                ["bundle floor $129", "bundle floor $99"],
                _equal_weights(2))),
        ClassicalGateStep(
            "beta-pool", "beta pool: kit buyers only",
            spread=OptionSpread(
                ["beta pool: kit buyers only",
                 "beta pool: invited pilot testers"],
                _equal_weights(2))),
    ]
    return {
        "scenario": "d-fmv-decision-round",
        "title": "The FMV decision round: four rulings, one boundary",
        "kind": "decision-reconstruction",
        "label": "DOCUMENTED RECONSTRUCTION from the written record — "
                 "David's four button-tap rulings of Dec 3, with the "
                 "D2 publication chain as the boundary's outside: "
                 "publishing prices was never inside the round. "
                 "Weights are equal (reconstruction modelling choice, "
                 "stated); options and commitments are the record's.",
        "source_of_record": "DECISION-2026-12-03-FMV-KIT-FLOOR.md, "
                            "DECISION-2026-12-03-FMV-TRIO-RESCOPE.md, "
                            "DECISION-2026-12-03-FMV-BUNDLE-FLOOR.md, "
                            "DECISION-2026-12-03-FMV-BETA-POOL.md "
                            "(monetization goal files)",
        "inputs": {
            "rulings": ["kit floor $19", "trio re-scope",
                        "bundle floor $99", "beta pool: kit buyers only"],
            "weights": "equal — reconstruction modelling choice",
        },
        "bridge": None,
        "boundary": boundary,
        "steps": steps,
        "tp4_extra": {
            "resource": "IBM Quantum runtime units (RU)",
            "cost_ru": 0.0,
            "note": "a decision round, not a bench run: no hardware "
                    "was spent; the only cost on the record is "
                    "wall-clock, carried in the run's TP-4 line",
            "energy_joules": NOT_MEASURED,
        },
    }


SCENARIO_BUILDERS = [
    scenario_ibm_gate_two_benches,
    scenario_ibm_morning_runs,
    scenario_ws1_fix_batch,
    scenario_fmv_decision_round,
]


# ---------------------------------------------------------------------
# The runner
# ---------------------------------------------------------------------

def run_scenario(spec: dict) -> dict:
    """Run one scenario through the composed model and shape the
    preserved Gate log record (not yet written to disk)."""
    run = ComposedRun(spec["boundary"], spec["steps"])
    initial_entropy = round(
        sum(float(s.spread.uncertainty()) for s in spec["steps"]), 6)
    started = time.perf_counter()
    report = run.run()
    wall = time.perf_counter() - started
    tp4 = {"local_run": tp4_wall_clock(
        wall, report["total_uncertainty_removed"], initial_entropy)}
    if spec.get("tp4_extra"):
        tp4["scenario_receipts"] = spec["tp4_extra"]
    record = {
        "schema": SCHEMA,
        "scenario": spec["scenario"],
        "title": spec["title"],
        "kind": spec["kind"],
        "label": spec["label"],
        "source_of_record": spec["source_of_record"],
        "date_of_record": RECORD_DATE,
        "preserved_at": RECORD_DATE,
        "preserved_by": "measurement.py — S-05 phase 1 harness (Torque)",
        "inputs": spec["inputs"],
        "bridge": spec.get("bridge"),
        "gate_ledger": report["crossings"],
        "boundary_audit": report["boundary_audit"],
        "stationary": report["stationary"],
        "certainty_trend": report["certainty_trend"],
        "metered_removals": {
            e["gate_id"]: e["uncertainty_removed"]
            for e in report["crossings"]},
        "total_uncertainty_removed": report["total_uncertainty_removed"],
        "composed_success": report["success"],
        "composed_report": report,
        "wall_clock_seconds": round(wall, 6),
        "tp4": tp4,
    }
    return _jsonable(record)


def run_battery(log_dir=DEFAULT_LOG_DIR) -> list[dict]:
    """Run every scenario and preserve each log as a dated JSON
    artefact, plus a battery index. Returns the records."""
    log_dir = Path(log_dir)
    log_dir.mkdir(parents=True, exist_ok=True)
    records = []
    index = []
    for builder in SCENARIO_BUILDERS:
        record = run_scenario(builder())
        path = log_dir / f"{RECORD_DATE}--{record['scenario']}.json"
        path.write_text(json.dumps(record, indent=2) + "\n")
        records.append(record)
        index.append({
            "scenario": record["scenario"],
            "file": path.name,
            "composed_success": record["composed_success"],
            "total_uncertainty_removed": record["total_uncertainty_removed"],
        })
    index_path = log_dir / f"{RECORD_DATE}--battery-index.json"
    index_path.write_text(json.dumps({
        "schema": SCHEMA,
        "battery": "s05-phase-1",
        "date": RECORD_DATE,
        "scenarios": index,
        "all_composed_success": all(i["composed_success"] for i in index),
    }, indent=2) + "\n")
    return records


if __name__ == "__main__":
    for record in run_battery():
        print(record["scenario"],
              "success:", record["composed_success"],
              "removed:", record["total_uncertainty_removed"],
              "stationary:", record["stationary"]["done"],
              "wall:", record["wall_clock_seconds"], "s")
    tp4 = tp4_hardware_gate()
    print("TP-4 IBM Gate:", tp4["cost_per_bit_ru_exact"], "RU/bit (exact),",
          tp4["cost_per_bit_ru_metered"], "RU/bit (metered MM);",
          "energy:", tp4["energy_joules"])

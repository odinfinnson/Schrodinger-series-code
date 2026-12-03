# Copyright (c) 2026 Alpha 2 Omega AI Systems (David Hansen). All rights reserved.
# Companion code to the Schrödinger Series — see LICENSE.
"""B2, the Gate, as a circuit — the hybrid's signature construct on the
quantum bench.

The classical Gate (`hybrid.py`) takes a spread of live options, collapses
it to one committed state, and METERS the collapse: it reports how much
uncertainty it removed, and a gate that removes none is flagged theatre.
This module is the same construct drawn as a Qiskit circuit, so the two
benches can be compared number to number:

* Option field — the system register is prepared in the superposition the
  classical OptionSpread specifies: amplitude sqrt(p) on each option's
  basis state, built from explicit rotations (no black-box initialiser).
* The meter — a second register coupled to the system by CNOTs, the
  von Neumann model of measurement: the meter becomes entangled with the
  system and keeps the record. The gate's numbers are read back off the
  METER's ledger (its outcome distribution), not merely asserted.
* Readout — from the meter's counts we derive the same quantities the
  classical Gate reports: uncertainty before, uncertainty after, bits
  removed, and the theatre flag.

What carries over, and what honestly does not:

* `theatre` carries over exactly: it is computed the same way on both
  benches — removed == 0.0 on the exact field entropy — so a one-option
  field flags theatre here just as it does classically.
* The meter gives the flag empirical teeth the classical bench lacks.
  Build the gate unmetered (metered=False: no CNOTs) and the meter's
  ledger is blank — its recorded distribution is a single spike, the
  metered removal reads 0.0 bits no matter how wide the field was.
  That is theatre you can measure.
* The chooser differs, and we say so: classically the Manager names the
  option; on the circuit the measurement itself commits. The metering
  is identical; who decides is the physics.
* After = 0.0 on both benches, by different honest routes: classically
  one committed state carries no spread by definition; here, conditioned
  on any single meter record, the system sits in one basis state.
* The simulator is ideal, so meter and system agree on every shot. On
  real hardware they will not — the disagreement rate is the device's
  noise signature, to be named as such in the log, never hidden.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister, qasm2, transpile
from qiskit.circuit.library import RYGate
from qiskit_aer import AerSimulator

_THEORY = Path.home() / "workspace/goals/ai-production-warehouse-10-kit/files/quantum-ai-human-multiverse"
if _THEORY.exists():
    sys.path.insert(0, str(_THEORY))
from quantum_ai_human_multiverse import shannon_entropy  # noqa: E402

# The series' canonical example — the same spread hybrid.py demos and the
# Learning Log records: 1.485475 bits in, 1.485475 bits removed.
DEMO_OPTIONS = ["ship it", "one more pass", "park it"]
DEMO_PROBABILITIES = [0.5, 0.3, 0.2]


def _n_system_qubits(n_options: int) -> int:
    return max(1, math.ceil(math.log2(n_options)))


def _controlled_ry(qc: QuantumCircuit, target, theta: float, conditions) -> None:
    """RY(theta) on target, applied only where each (qubit, value) holds."""
    if theta == 0.0:
        return
    if not conditions:
        qc.ry(theta, target)
        return
    flips = [q for q, value in conditions if value == 0]
    for q in flips:
        qc.x(q)
    qc.append(RYGate(theta).control(len(conditions)), [q for q, _ in conditions] + [target])
    for q in flips:
        qc.x(q)


def _prepare_block(qc: QuantumCircuit, qubits, amplitudes, conditions) -> None:
    """Prepare `amplitudes` on `qubits` (LSB first) in the branch where
    every (qubit, value) in `conditions` holds. A rotation tree: each
    level splits the block's probability between its halves, then
    recurses into each half under its branch condition."""
    total = sum(a * a for a in amplitudes)
    if total == 0.0:
        return  # a branch that never happens needs no rotations
    if len(qubits) == 1:
        theta = 2.0 * math.atan2(amplitudes[1], amplitudes[0])
        _controlled_ry(qc, qubits[0], theta, conditions)
        return
    half = len(amplitudes) // 2
    low, high = amplitudes[:half], amplitudes[half:]
    p_low = sum(a * a for a in low)
    theta = 2.0 * math.atan2(math.sqrt(total - p_low), math.sqrt(p_low))
    _controlled_ry(qc, qubits[-1], theta, conditions)
    _prepare_block(qc, qubits[:-1], low, conditions + [(qubits[-1], 0)])
    _prepare_block(qc, qubits[:-1], high, conditions + [(qubits[-1], 1)])


def option_field(probabilities) -> QuantumCircuit:
    """The option field alone: the system register prepared in the
    superposition the classical OptionSpread specifies. Probabilities
    are normalised the way OptionSpread normalises them — the books
    balance: total is 1."""
    p = [float(x) for x in probabilities]
    assert len(p) > 0 and all(x >= 0 for x in p) and sum(p) > 0
    total = sum(p)
    p = [x / total for x in p]
    n_sys = _n_system_qubits(len(p))
    amplitudes = [math.sqrt(x) for x in p] + [0.0] * (2**n_sys - len(p))
    system = QuantumRegister(n_sys, "sys")
    qc = QuantumCircuit(system)
    _prepare_block(qc, list(system), amplitudes, [])
    return qc


def gate_circuit(probabilities, metered: bool = True) -> QuantumCircuit:
    """The full Gate: option field + meter coupling + readout of both
    registers. With metered=False the CNOTs are omitted — the gate still
    fires, but nothing records it."""
    n_sys = _n_system_qubits(len(probabilities))
    system = QuantumRegister(n_sys, "sys")
    meter = QuantumRegister(n_sys, "meter")
    out = ClassicalRegister(2 * n_sys, "out")
    qc = QuantumCircuit(system, meter, out)
    qc.compose(option_field(probabilities), qubits=list(system), inplace=True)
    if metered:
        for i in range(n_sys):
            qc.cx(system[i], meter[i])
    for i in range(n_sys):
        qc.measure(system[i], out[i])
        qc.measure(meter[i], out[n_sys + i])
    return qc


def _indices(counts_key: str, n_sys: int) -> tuple[int, int]:
    """Split a counts key into (system index, meter index); classical
    bit j sits at position j from the right of the key."""
    bits = [int(counts_key[len(counts_key) - 1 - j]) for j in range(2 * n_sys)]
    system_index = sum(bits[i] << i for i in range(n_sys))
    meter_index = sum(bits[n_sys + i] << i for i in range(n_sys))
    return system_index, meter_index


class QuantumGate:
    """The Gate on the quantum bench — mirrors hybrid.Gate's shape.

    decide() runs a single shot: the measurement commits to one option,
    and the report carries the classical dict's keys. meter() runs many
    shots and reads the gate's numbers back off the meter's ledger.
    """

    def __init__(self, options: list[str], probabilities, metered: bool = True):
        p = [float(x) for x in probabilities]
        assert len(options) == len(p) and len(options) > 0
        assert all(x >= 0 for x in p) and sum(p) > 0
        self.options = list(options)
        self.probabilities = [x / sum(p) for x in p]
        self.metered = metered
        self.before = float(shannon_entropy(self.probabilities))
        self.n_sys = _n_system_qubits(len(self.options))
        self.circuit = gate_circuit(self.probabilities, metered=metered)

    def _run(self, shots: int, seed: int | None) -> dict:
        sim = AerSimulator()
        kwargs = {"shots": shots}
        if seed is not None:
            kwargs["seed_simulator"] = seed
        # Transpile for the simulator: the preparation tree emits
        # multi-controlled rotations (ccry and wider) that Aer cannot
        # run as named instructions — at 5+ options the raw circuit
        # died with 'unknown instruction: ccry' (WS-1 red team, G-18).
        # Decomposition preserves the prepared state exactly.
        return sim.run(transpile(self.circuit, sim), **kwargs).result().get_counts()

    def decide(self, seed: int | None = None) -> dict:
        """One shot — one decision. Same dict shape as hybrid.Gate.decide,
        plus the meter's word that the decision was recorded."""
        counts = self._run(shots=1, seed=seed)
        (key, _), = counts.items()
        system_index, meter_index = _indices(key, self.n_sys)
        # A register can hold more states than there are options; on
        # noisy hardware a shot can land on a state that names no
        # option. Record that honestly (committed None, noise_state
        # set) instead of crashing on the index (WS-1 red team, G-08).
        noise_state = system_index >= len(self.options)
        committed = None if noise_state else self.options[system_index]
        # G-04 (WS-1 red team): the headline credits only what the
        # meter recorded. An unmetered shot still commits the system,
        # but no meter recorded the removal — the headline credits
        # 0.0 and flags theatre, however wide the field was.
        removed = (self.before - 0.0) if self.metered else 0.0
        return {
            "committed": committed,
            "noise_state": noise_state,
            "uncertainty_before": round(self.before, 6),
            "uncertainty_after": 0.0,
            "uncertainty_removed": round(removed, 6),
            "theatre": removed == 0.0,  # a gate that removes none
            "metered": self.metered,
            "meter_recorded": (self.options[meter_index]
                               if meter_index < len(self.options) else None) if self.metered else None,
            "meter_agrees": (system_index == meter_index) if self.metered else False,
        }

    def meter(self, shots: int = 4096, seed: int | None = None) -> dict:
        """Many shots: the gate's numbers read back off the meter's
        ledger — the distribution the meter actually recorded."""
        counts = self._run(shots=shots, seed=seed)
        meter_tally = [0] * len(self.options)
        agreed = 0
        for key, n in counts.items():
            system_index, meter_index = _indices(key, self.n_sys)
            if meter_index < len(self.options):
                meter_tally[meter_index] += n
            if system_index == meter_index:
                agreed += n
        metered_distribution = [n / shots for n in meter_tally]
        before_metered = float(shannon_entropy(metered_distribution))
        # G-04 (WS-1 red team): the headline reports only what the
        # meter recorded. Metered, the ledger backs the headline —
        # the exact field entropy, with the sampled readback carried
        # in the *_metered fields. Unmetered, the ledger is blank:
        # the headline removal is 0.0 and the gate is theatre,
        # however wide the field was. A headline that claimed the
        # field entropy for an unmetered gate would be claiming a
        # removal no meter ever recorded.
        headline_removed = self.before if self.metered else 0.0
        return {
            "uncertainty_before": round(self.before, 6),
            "uncertainty_before_metered": round(before_metered, 6),
            "uncertainty_after": 0.0,
            "uncertainty_removed": round(headline_removed, 6),
            "uncertainty_removed_metered": round(before_metered, 6),
            "theatre": headline_removed == 0.0,
            "metered": self.metered,
            "meter_agreement": agreed / shots,
            "meter_counts": dict(zip(self.options, meter_tally)),
            "counts": counts,
            "shots": shots,
        }


def export_qasm(path: str | Path, probabilities=DEMO_PROBABILITIES) -> Path:
    """The demo Gate as OpenQASM 2 — ready for the IBM platform route
    (Composer/OpenQASM), the same route the Dec 3 hardware runs used."""
    qc = transpile(gate_circuit(probabilities), basis_gates=["u1", "u2", "u3", "cx"])
    path = Path(path)
    path.write_text(qasm2.dumps(qc))
    return path


if __name__ == "__main__":
    gate = QuantumGate(DEMO_OPTIONS, DEMO_PROBABILITIES)
    print("one decision:", gate.decide())
    report = gate.meter(shots=4096, seed=20261203)
    for key in ("uncertainty_before", "uncertainty_before_metered", "uncertainty_removed",
                "uncertainty_removed_metered", "theatre", "meter_agreement", "meter_counts"):
        print(f"{key}: {report[key]}")
    qasm_path = export_qasm(Path(__file__).with_name("gate_circuit.qasm"))
    print("qasm:", qasm_path)

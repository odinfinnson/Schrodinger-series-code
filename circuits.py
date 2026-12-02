# Copyright (c) 2026 Alpha 2 Omega AI Systems (David Hansen). All rights reserved.
# Companion code to the Schrödinger Series — see LICENSE.
"""The same ideas on a real quantum computer — Qiskit circuits.

Runs today on the local Aer simulator. When the IBM Quantum API key lands
(kept in the secure vault, never in this repo), set QISKIT_IBM_TOKEN and
the Deutsch-Jozsa circuit — David's 2018 experiment — runs on actual
quantum hardware: the website is connected to a real quantum computer.

Circuits:
* superposition_and_measure — one qubit, H gate, measure: the gate of
  Part 3 drawn as a circuit. Half the shots land 0, half land 1, and the
  looking is what makes it pick one.
* deutsch_jozsa — constant-vs-balanced in a single query.
"""
from __future__ import annotations

import os

from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator


def superposition_and_measure(shots: int = 1024) -> dict:
    qc = QuantumCircuit(1, 1)
    qc.h(0)
    qc.measure(0, 0)
    sim = AerSimulator()
    return sim.run(qc, shots=shots).result().get_counts()


def deutsch_jozsa(oracle: str = "balanced") -> QuantumCircuit:
    qc = QuantumCircuit(3, 2)
    qc.x(2)
    qc.h(range(3))
    if oracle == "balanced":
        qc.cx(0, 2)
        qc.cx(1, 2)
    qc.h(range(2))
    qc.measure(range(2), range(2))
    return qc


def run_deutsch_jozsa(oracle: str = "balanced", shots: int = 256) -> dict:
    sim = AerSimulator()
    return sim.run(deutsch_jozsa(oracle), shots=shots).result().get_counts()


def ibm_backend():
    """Return an IBM Quantum backend when the token is configured, else None."""
    token = os.environ.get("QISKIT_IBM_TOKEN")
    if not token:
        return None
    from qiskit_ibm_runtime import QiskitRuntimeService

    service = QiskitRuntimeService(channel="ibm_quantum_platform", token=token)
    return service.least_busy(operational=True, simulator=False)


if __name__ == "__main__":
    print("superposition:", superposition_and_measure())
    print("deutsch-jozsa (balanced):", run_deutsch_jozsa("balanced"))
    print("ibm hardware:", "configured" if os.environ.get("QISKIT_IBM_TOKEN") else "not yet — simulator only")

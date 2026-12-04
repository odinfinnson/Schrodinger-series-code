# Copyright (c) 2026 Alpha 2 Omega AI Systems (David Hansen). All rights reserved.
# Companion code to the Schrödinger Series — see LICENSE.
"""The coupled Schrödinger–Poisson loop, with the quantum Poisson
circuit (`poisson_circuit.py`, Cao et al. 2013) inside it.

The research shelf established the gap this fills: each half has
published precedent — self-consistent Schrödinger–Poisson is the
standard classical model of confined electrons (Luscombe, Bouchard &
Luban 1992 for the classical side), and Cao et al. published the
quantum Poisson algorithm in 2013 — but no published end-to-end
demonstration of the coupled loop with the Poisson step solved by a
quantum circuit was found. This module is that demonstration, at the
Poisson circuit's instance of record, and it is scored against the
fully classical loop running the identical model beside it.

The model (dimensionless units throughout: hbar = m* = 1, the electron
charge and the permittivity folded into one coupling constant — a toy
model, named as one). A single electron confined in one dimension on
(0, 1), N = 4 interior grid points, h = 1/5:

* Schroedinger step: H = -(1/2) d2/dx2 + V, discretised as
  T/(2h^2) + diag(V), T the tridiagonal (2, -1) matrix. Ground state
  psi, density n_k = |psi_k|^2 (grid normalisation, sum n = 1).
* Poisson step: the electron's own Hartree potential solves
  -V_H'' = s * n, discretised as (T/h^2) V_H = s n, s = 60 the
  coupling. V_H is repulsive (it is the electron's potential energy in
  its own charge's field, in these units).
* External potential: a harmonic bowl, V_ext = (1/2)(2 pi)^2 (x-1/2)^2.
* Self-consistency: V = V_ext + V_H, simple mixing
  V_H <- (1-alpha) V_H + alpha V_H^new with alpha = 0.5, iterated
  until max|change in V| < 1e-9 or 500 iterations. Both loops use the
  same mixing, the same tolerance, the same cap — the ONLY difference
  between them is who solves the Poisson step.

What is quantum here, and what is not — labelled precisely:

* The Poisson step in the quantum loop is the real circuit: phase
  estimation and eigenvalue inversion in-circuit, every iteration
  (`poisson_circuit.QuantumPoisson`). Nothing classically inverts
  anything on that path.
* The Schroedinger step is NOT a quantum eigensolver. The ground state
  is obtained by classical diagonalisation (numpy), then prepared on
  a 2-qubit circuit by the house rotation tree (`gate_circuit.py`'s
  pattern) and its preparation fidelity measured — 1.0 to machine
  precision, as exact rotations must be. The circuit carries the
  state; it does not find it. A VQE/QPE eigensolver is future work
  and would be labelled differently.
* The iteration itself — mixing, convergence test, bookkeeping — is
  classical control in BOTH loops. The loop is a hybrid loop. That is
  not a confession; it is the architecture the series teaches.

Measured on the Aer simulator bench (statevector), 2026-12-04:

* Both loops converge in **31 iterations** at the stated tolerance.
* Final potentials differ by max|V_q - V_c| = 0.0338 (potentials run
  2.28-2.98; ~1.4% relative) — the quantum fixed point is offset from
  the classical one by the Poisson circuit's measured quantisation
  error (5-bit phase estimation + the magnitude-recovery overshoot),
  carried through the loop unchanged in character.
* Final densities agree to L1 = 3.5e-4 (max component 8.8e-5):
  the ground-state density is far less sensitive to the potential's
  offset than the potential is to itself.
* Ground energies: 7.241841 classical, 7.272282 quantum-loop —
  difference 0.0304 (0.42%).

Verdict discipline: the comparison is reported as measured. The loops
agree on the physics — same iteration count, densities to 3.5e-4,
energies to 0.4% — and the potential offset is the named price of the
quantum Poisson step at this phase width, not a discrepancy to be
tuned away. Widening the phase register is the known lever; the
instance of record stands as built.
"""
from __future__ import annotations

import math

import numpy as np
from qiskit import QuantumCircuit, QuantumRegister
from qiskit.quantum_info import Statevector

from gate_circuit import _prepare_block
from poisson_circuit import QuantumPoisson, poisson_matrix

N_POINTS = 4
H_STEP = 1.0 / (N_POINTS + 1)
X_GRID = np.array([(k + 1) * H_STEP for k in range(N_POINTS)])
COUPLING = 60.0          # s: charge-source strength in the Poisson step
MIXING = 0.5             # alpha: simple mixing on V_H
TOLERANCE = 1e-9         # convergence: max |change in total V|
MAX_ITERATIONS = 500

# External potential: harmonic bowl, omega = 2 pi, centred mid-domain.
V_EXT = 0.5 * (2.0 * math.pi) ** 2 * (X_GRID - 0.5) ** 2

_T = poisson_matrix(N_POINTS)
KINETIC = _T / (2.0 * H_STEP ** 2)        # -(1/2) d2/dx2, discretised
POISSON_OPERATOR = _T / H_STEP ** 2       # -d2/dx2, discretised


def hamiltonian(v_total) -> np.ndarray:
    return KINETIC + np.diag(np.asarray(v_total, dtype=float))


def ground_state(v_total):
    """Classical diagonalisation — labelled as such wherever this
    module's results are reported. Returns (E0, psi)."""
    energies, vectors = np.linalg.eigh(hamiltonian(v_total))
    return float(energies[0]), vectors[:, 0]


def prepare_state_circuit(amplitudes) -> QuantumCircuit:
    """The ground state carried on the quantum bench: explicit
    rotation-tree preparation (the `gate_circuit.py` pattern), no
    black-box initialiser. Preparation is not eigensolving — see the
    module header."""
    system = QuantumRegister(2, "sys")
    qc = QuantumCircuit(system)
    _prepare_block(qc, list(system), [float(a) for a in amplitudes], [])
    return qc


def preparation_fidelity(psi) -> float:
    """|⟨psi|prepared⟩|^2 for the rotation-tree preparation of psi.
    Exact rotations: anything below 1 - 1e-12 would be a bug, and the
    tests hold it to that."""
    prepared = Statevector.from_instruction(prepare_state_circuit(psi))
    return float(abs(np.vdot(np.asarray(psi, dtype=complex), prepared.data)) ** 2)


def _run_loop(poisson_step) -> dict:
    v_hartree = np.zeros(N_POINTS)
    v_total = V_EXT + v_hartree
    change = math.inf
    for iteration in range(1, MAX_ITERATIONS + 1):
        _, psi = ground_state(v_total)
        density = psi ** 2
        v_hartree = (1.0 - MIXING) * v_hartree + MIXING * poisson_step(density)
        new_total = V_EXT + v_hartree
        change = float(np.max(np.abs(new_total - v_total)))
        v_total = new_total
        if change < TOLERANCE:
            break
    energy, psi = ground_state(v_total)
    return {
        "iterations": iteration,
        "converged": change < TOLERANCE,
        "final_change": change,
        "potential": v_total,
        "hartree_potential": v_hartree,
        "density": psi ** 2,
        "ground_energy": energy,
        "preparation_fidelity": preparation_fidelity(psi),
    }


def classical_loop() -> dict:
    """The referee loop: identical model, numpy solves the Poisson
    step (A V_H = s n with A = T/h^2)."""
    def step(density):
        return np.linalg.solve(POISSON_OPERATOR, COUPLING * density)
    return _run_loop(step)


def quantum_loop(solver: QuantumPoisson | None = None) -> dict:
    """The loop under test: identical model, the quantum Poisson
    circuit solves the Poisson step. The circuit solves T x = b, and
    A = T/h^2, so V_H = h^2 * (the circuit's recovered solution)."""
    solver = solver or QuantumPoisson()

    def step(density):
        report = solver.solve_statevector(COUPLING * density)
        return H_STEP ** 2 * np.real(report["solution"])
    return _run_loop(step)


def compare() -> dict:
    """Both loops, and the comparison between them — the numbers the
    paper reports."""
    classical = classical_loop()
    quantum = quantum_loop()
    return {
        "classical": classical,
        "quantum": quantum,
        "iterations_classical": classical["iterations"],
        "iterations_quantum": quantum["iterations"],
        "potential_max_abs_diff": float(
            np.max(np.abs(quantum["potential"] - classical["potential"]))),
        "density_l1_diff": float(
            np.abs(quantum["density"] - classical["density"]).sum()),
        "density_max_abs_diff": float(
            np.max(np.abs(quantum["density"] - classical["density"]))),
        "energy_abs_diff": abs(quantum["ground_energy"] - classical["ground_energy"]),
    }


if __name__ == "__main__":
    result = compare()
    for name in ("classical", "quantum"):
        run = result[name]
        print(f"{name}: {run['iterations']} iterations, converged={run['converged']}, "
              f"E0={run['ground_energy']:.6f}, preparation fidelity "
              f"{run['preparation_fidelity']:.12f}")
        print(f"   V = {np.round(run['potential'], 6)}")
        print(f"   n = {np.round(run['density'], 6)}")
    print("potential max |diff|:", round(result["potential_max_abs_diff"], 6))
    print("density L1 diff:", f"{result['density_l1_diff']:.3e}")
    print("energy |diff|:", round(result["energy_abs_diff"], 6))

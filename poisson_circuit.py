# Copyright (c) 2026 Alpha 2 Omega AI Systems (David Hansen). All rights reserved.
# Companion code to the Schrödinger Series — see LICENSE.
"""The quantum Poisson solver — Cao, Papageorgiou, Petras, Traub & Kais
(2013), "Quantum algorithm and circuit design solving the Poisson
equation," New J. Phys. 15, 013021 (DOI 10.1088/1367-2630/15/1/013021;
arXiv:1207.2485), built and tested on this bench.

Cao et al. published the algorithm and its circuit design; the research
shelf found no published end-to-end test of the circuit, so this module
is that test at the largest small size the construction stays
transparent at: **N = 4 interior grid points** (2 system qubits), a
5-qubit phase register, 1 ancilla — 8 qubits in all.

The problem. -u'' = f on (0, 1), u(0) = u(1) = 0, discretised on N
interior points gives A x = b with A = T / h^2 and T the tridiagonal
(2, -1) matrix. The factor 1/h^2 is a global scalar: it scales the
solution but cannot change its direction, and a quantum solver returns
a state — a direction. This module therefore solves T x = b in-circuit
and recovers the magnitude from the ancilla's success probability (the
identity P(ancilla = 1) = C^2 ||T^-1 b_hat||^2, exact for the ideal
algorithm; its finite-precision error is measured below, not hidden).

The construction, as Cao et al. specify it (the HHL template with the
Poisson matrix's own structure doing the work):

* |b> is prepared by the house rotation tree (explicit rotations, no
  black-box initialiser — the `gate_circuit.py` pattern).
* Phase estimation of U = exp(2 pi i T tau), tau = 1/4. T is
  diagonalised by the discrete sine transform: T = V L V^T with V's
  columns the sine modes and L = diag(mu_j), mu_j = 2 - 2cos(j pi/5)
  = {0.382, 1.382, 2.618, 3.618}. The controlled evolution is built as
  V . (controlled diagonal phases) . V^T — controlling only the
  diagonal is exactly controlled-U, because V V^T = I when the control
  is off. Calibrated on this bench: an eigenvector input peaks the
  phase register at round(8 mu_j) = {3, 11, 21, 29} with 98.98% of the
  weight on the nearest grid point, for every mode.
* Eigenvalue inversion in-circuit: a rotation lookup keyed to the
  phase register's value y applies RY(2 arcsin(min(1, C / mu_tilde)))
  to the ancilla, with mu_tilde(y) = y / (2^m tau) = y/8 the value
  phase estimation actually wrote — not the exact eigenvalue — and
  C = 0.35 <= mu_min = 0.382 the rotation constant.
* Inverse phase estimation, then postselect ancilla = 1: the system
  register holds a state proportional to T^-1 |b>.

What is oracle, and what is never done classically. The sine transform
V and the diagonal phases are built from the grid operator's analytic
spectrum — knowledge the algorithm is allowed, exactly as Cao et al.
use the closed-form eigenvalues. The state preparation is explicit
rotations. What is NEVER computed classically is T^-1 b: no classical
inverse, no answer state prepared from a classical solve. The
inversion happens coherently, in the circuit, or the module would be
theatre — and this house does not ship theatre. The classical numpy
solve exists here only as the referee the circuit is scored against.

Measured on the Aer simulator (statevector unless noted), 2026-12-04:

* b = (1, 1, 1, 1): P(success) = 0.8230; postselected state fidelity
  vs the classical solve 0.99999966 (component agreement ~3e-4);
  magnitude recovered from P(success) within 1.7% (a systematic
  overshoot: 1/mu^2 is convex, so phase estimation's smearing biases
  the recovered norm upward — named here because the paper will).
  Shot readout (8192 shots, seed 20261204): 6637 shots kept,
  probability estimate within L1 = 0.0061 of the exact distribution.
* b = the first sine mode: P(success) = 0.8679, fidelity 1.00000000
  to eight places, the same 1.7% magnitude overshoot (the bias rides
  on the first mode's smearing in both cases).
* Phase-register leakage (ancilla 1 with phase register not back at
  zero): ~1.5e-3 of total probability — the finite-width cost of
  5-bit phase estimation, reported rather than rounded away.

The construction is parametric in the grid and the phase width; the
binding constraints at larger N are the phase register (the smallest
eigenvalue must clear the quantisation floor: at N = 8, mu_min = 0.121
would sit at y ~ 1 on this register) and the lookup's depth. The
instance of record is N = 4, m = 5. Simulator bench only — no
hardware run is claimed anywhere in this module.
"""
from __future__ import annotations

import math

import numpy as np
from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister, transpile
from qiskit.circuit.library import PhaseGate, QFTGate, RYGate, UnitaryGate
from qiskit.quantum_info import Statevector
from qiskit_aer import AerSimulator

from gate_circuit import _prepare_block

DEMO_RHS = [1.0, 1.0, 1.0, 1.0]

# The instance of record.
N_POINTS = 4
PHASE_QUBITS = 5
TAU = 0.25            # U = exp(2 pi i T * TAU); phases mu_j / 4 in (0, 1)
ROTATION_CONSTANT = 0.35   # C <= mu_min = 0.381966 for the N = 4 grid


def poisson_matrix(n: int = N_POINTS) -> np.ndarray:
    """T = tridiag(-1, 2, -1): the 1D Poisson operator on n interior
    points, up to the global 1/h^2 the quantum state cannot see."""
    return 2.0 * np.eye(n) - np.eye(n, k=1) - np.eye(n, k=-1)


def analytic_eigenvalues(n: int = N_POINTS) -> list[float]:
    """mu_j = 2 - 2 cos(j pi / (n+1)), j = 1..n — the closed-form
    spectrum Cao et al. build on."""
    return [2.0 - 2.0 * math.cos(j * math.pi / (n + 1)) for j in range(1, n + 1)]


def sine_transform(n: int = N_POINTS) -> np.ndarray:
    """V, the discrete sine transform: column j (mode j+1) is the
    eigenvector v[k] = sqrt(2/(n+1)) sin((j+1)(k+1) pi / (n+1)).
    T = V L V^T with L the analytic spectrum."""
    return np.array(
        [[math.sqrt(2.0 / (n + 1)) * math.sin((j + 1) * (k + 1) * math.pi / (n + 1))
          for j in range(n)] for k in range(n)]
    )


def classical_solve(b, n: int = N_POINTS) -> np.ndarray:
    """The referee: numpy's solve of the SAME discretised system.
    Never an input to the circuit — only the score it is marked by."""
    return np.linalg.solve(poisson_matrix(n), np.asarray(b, dtype=float))


class QuantumPoisson:
    """Cao et al.'s solver at the instance of record.

    solve_statevector() runs the circuit exactly and reads the
    postselected system state off the statevector; solve_counts()
    runs it on Aer with measurements and keeps the ancilla = 1 shots.
    Both score themselves against the classical referee and carry the
    scores in the report — the numbers travel with the result.
    """

    def __init__(self, n_points: int = N_POINTS, phase_qubits: int = PHASE_QUBITS,
                 rotation_constant: float = ROTATION_CONSTANT, tau: float = TAU):
        n = int(n_points)
        assert n >= 2 and (n & (n - 1)) == 0, "grid must be a power of two for the register"
        self.n = n
        self.n_sys = int(round(math.log2(n)))
        assert self.n_sys == 2, (
            "the controlled-evolution diagonal is written out for 2 system "
            "qubits — N = 4 is the instance of record (see module header)")
        self.m = int(phase_qubits)
        self.tau = float(tau)
        self.eigenvalues = analytic_eigenvalues(n)
        self.mu_min = min(self.eigenvalues)
        assert 0 < rotation_constant <= self.mu_min, "C must not exceed the smallest eigenvalue"
        self.C = float(rotation_constant)
        self.V = sine_transform(n)
        self.system = QuantumRegister(self.n_sys, "sys")
        self.phase = QuantumRegister(self.m, "phase")
        self.ancilla = QuantumRegister(1, "anc")
        self._qpe = self._build_qpe()

    # -- circuit pieces -------------------------------------------------

    def _controlled_evolution(self, qc: QuantumCircuit, power: int, control, sign: int = +1) -> None:
        """controlled-U^(sign * 2^power), U = exp(2 pi i T tau), built as
        V . (controlled diagonal) . V^T. Only the diagonal carries the
        control: control off gives V I V^T = I, control on gives U."""
        qc.append(UnitaryGate(self.V.T, label="DSTt"), list(self.system))
        theta = [sign * 2.0 * math.pi * self.eigenvalues[s] * self.tau * (2 ** power)
                 for s in range(self.n)]
        a = theta[1] - theta[0]
        b = theta[2] - theta[0]
        g = theta[3] - theta[2] - theta[1] + theta[0]
        qc.p(theta[0], control)
        qc.append(PhaseGate(a).control(1), [control, self.system[0]])
        qc.append(PhaseGate(b).control(1), [control, self.system[1]])
        qc.append(PhaseGate(g).control(2), [control, self.system[0], self.system[1]])
        qc.append(UnitaryGate(self.V, label="DST"), list(self.system))

    def _build_qpe(self) -> QuantumCircuit:
        qc = QuantumCircuit(self.system, self.phase, self.ancilla)
        for q in self.phase:
            qc.h(q)
        for k in range(self.m):
            self._controlled_evolution(qc, k, self.phase[k], sign=+1)
        qc.append(QFTGate(self.m).inverse(), list(self.phase))
        return qc

    def circuit(self, b) -> QuantumCircuit:
        """The full solver circuit for right-hand side b (unmeasured)."""
        amps = np.asarray(b, dtype=float)
        assert amps.shape == (self.n,) and np.linalg.norm(amps) > 0
        amps = amps / np.linalg.norm(amps)
        qc = QuantumCircuit(self.system, self.phase, self.ancilla)
        _prepare_block(qc, list(self.system), [float(a) for a in amps], [])
        qc.compose(self._qpe, inplace=True)
        # Eigenvalue inversion: one controlled rotation per phase value.
        # mu_tilde is what phase estimation wrote, y / (2^m * tau).
        for y in range(1, 2 ** self.m):
            mu_tilde = y / (2 ** self.m * self.tau)
            theta = 2.0 * math.asin(min(1.0, self.C / mu_tilde))
            flips = [self.phase[k] for k in range(self.m) if not (y >> k) & 1]
            for q in flips:
                qc.x(q)
            qc.append(RYGate(theta).control(self.m), list(self.phase) + [self.ancilla[0]])
            for q in flips:
                qc.x(q)
        qc.compose(self._qpe.inverse(), inplace=True)
        return qc

    # -- runs ------------------------------------------------------------

    def _postselect(self, statevector: Statevector):
        """Split the full statevector on the ancilla. Returns
        (success probability, phase-register leakage within the
        ancilla = 1 branch, the normalised postselected system state
        from the phase = 0 slice)."""
        p_success = 0.0
        leak = 0.0
        post = np.zeros(self.n, dtype=complex)
        for idx, amp in enumerate(statevector.data):
            if (idx >> (self.n_sys + self.m)) & 1:
                p_success += abs(amp) ** 2
                if ((idx >> self.n_sys) & (2 ** self.m - 1)) == 0:
                    post[idx & (self.n - 1)] += amp
                else:
                    leak += abs(amp) ** 2
        return p_success, leak, post / np.linalg.norm(post)

    def solve_statevector(self, b) -> dict:
        """Exact run. The report carries the recovered solution (state
        direction x success-probability magnitude), the classical
        referee's solution, and the scores between them."""
        b = np.asarray(b, dtype=float)
        sv = Statevector.from_instruction(self.circuit(b))
        p_success, leak, state = self._postselect(sv)
        recovered = state * (math.sqrt(p_success) / self.C) * np.linalg.norm(b)
        referee = classical_solve(b, self.n)
        referee_state = referee / np.linalg.norm(referee)
        fidelity = float(abs(np.vdot(referee_state, state)) ** 2)
        return {
            "state": state,
            "solution": recovered,
            "classical_solution": referee,
            "success_probability": float(p_success),
            "phase_leak": float(leak),
            "fidelity": fidelity,
            "solution_l2_error": float(np.linalg.norm(recovered - referee)),
            "solution_relative_error": float(
                np.linalg.norm(recovered - referee) / np.linalg.norm(referee)),
        }

    def solve_counts(self, b, shots: int = 8192, seed: int | None = None) -> dict:
        """Shot run on Aer: measure ancilla + system, keep ancilla = 1.
        The estimated distribution is over |x_j|^2 of the solution —
        the only thing counts can honestly report."""
        qc = self.circuit(b)
        out = ClassicalRegister(self.n_sys + 1, "out")
        qc.add_register(out)
        for i in range(self.n_sys):
            qc.measure(self.system[i], out[i])
        qc.measure(self.ancilla[0], out[self.n_sys])
        sim = AerSimulator()
        kwargs = {"shots": shots}
        if seed is not None:
            kwargs["seed_simulator"] = seed
        counts = sim.run(transpile(qc, sim), **kwargs).result().get_counts()
        kept = np.zeros(self.n)
        kept_total = 0
        for key, n_shots in counts.items():
            bits = key.replace(" ", "")
            if bits[0] == "1":  # ancilla is the highest classical bit
                kept[int(bits[1:], 2)] += n_shots
                kept_total += n_shots
        estimated = kept / kept_total if kept_total else kept
        referee = classical_solve(b, self.n)
        exact = referee ** 2 / float(np.sum(referee ** 2))
        return {
            "estimated_probabilities": estimated,
            "exact_probabilities": exact,
            "l1_distance": float(np.abs(estimated - exact).sum()),
            "kept_shots": int(kept_total),
            "shots": shots,
            "counts": counts,
        }


if __name__ == "__main__":
    solver = QuantumPoisson()
    for label, rhs in (("b = (1,1,1,1)", DEMO_RHS),
                       ("b = first sine mode",
                        [math.sin(math.pi * (k + 1) / 5) for k in range(4)])):
        report = solver.solve_statevector(rhs)
        print(label)
        print("  success probability:", round(report["success_probability"], 4))
        print("  phase leak:", f"{report['phase_leak']:.2e}")
        print("  fidelity vs classical:", f"{report['fidelity']:.8f}")
        print("  recovered solution:", np.round(report["solution"].real, 4),
              " classical:", np.round(report["classical_solution"], 4))
        print("  relative error:", f"{report['solution_relative_error']:.4f}")
    shots = solver.solve_counts(DEMO_RHS, shots=8192, seed=20261204)
    print("counts: kept", shots["kept_shots"], "of", shots["shots"],
          " L1:", round(shots["l1_distance"], 4))

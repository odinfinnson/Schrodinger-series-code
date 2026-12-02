# Copyright (c) 2026 Alpha 2 Omega AI Systems (David Hansen). All rights reserved.
# Companion code to the Schrödinger Series — see LICENSE.
"""The Schrödinger equation, in code — the Library of Awesome's lab bench.

Part 3 of the series ("What Psi Means") says: |psi|^2 is the probability of
finding the particle where you look, and the books always balance.
Part 4 ("Standing Still at Full Energy") says: H psi = E psi, and only
certain energies are allowed.

This module makes both claims runnable:

* stationary_states() diagonalises H on a grid and returns the allowed
  energies and their wavefunctions (quantisation falls out of the maths).
* propagate() evolves a wavepacket with the series' own theory module
  (quantum_ai_human_multiverse.schrodinger_step) and tracks the total
  probability, which must stay exactly 1.

Units: hbar = m = 1 throughout.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

# The team's field-theory module (v02, 31/31 tests) lives in the kit files.
_THEORY = Path.home() / "workspace/goals/ai-production-warehouse-10-kit/files/quantum-ai-human-multiverse"
if _THEORY.exists():
    sys.path.insert(0, str(_THEORY))
from quantum_ai_human_multiverse import schrodinger_step  # noqa: E402


def grid(x_min: float = -6.0, x_max: float = 6.0, n: int = 400):
    x = np.linspace(x_min, x_max, n)
    return x, x[1] - x[0]


def hamiltonian(x: np.ndarray, dx: float, potential: np.ndarray) -> np.ndarray:
    """H = -1/2 d^2/dx^2 + V(x), finite-difference kinetic term."""
    n = len(x)
    lap = (np.diag(np.full(n, -2.0)) + np.diag(np.ones(n - 1), 1) + np.diag(np.ones(n - 1), -1)) / dx**2
    return -0.5 * lap + np.diag(potential)


def stationary_states(x, dx, potential, count: int = 4):
    """The allowed energies and stationary wavefunctions of H psi = E psi."""
    H = hamiltonian(x, dx, potential)
    energies, states = np.linalg.eigh(H)
    psi = states[:, :count].T / np.sqrt(dx)  # normalise on the grid
    return energies[:count], psi


def harmonic_potential(x: np.ndarray, omega: float = 1.0) -> np.ndarray:
    return 0.5 * omega**2 * x**2


def gaussian_packet(x: np.ndarray, x0: float = -2.0, sigma: float = 0.6, k0: float = 2.0) -> np.ndarray:
    psi = np.exp(-((x - x0) ** 2) / (4 * sigma**2)) * np.exp(1j * k0 * x)
    return psi / np.sqrt(np.sum(np.abs(psi) ** 2))


def propagate(psi0: np.ndarray, H: np.ndarray, dt: float, steps: int):
    """Evolve psi under H; return (final psi, total probability at each step).

    The Born-rule bookkeeping of Part 3: the total must never drift.
    """
    psi = psi0.astype(complex).copy()
    totals = [float(np.sum(np.abs(psi) ** 2))]
    for _ in range(steps):
        psi = schrodinger_step(psi, H, dt)
        totals.append(float(np.sum(np.abs(psi) ** 2)))
    return psi, totals


def probability_density(psi: np.ndarray) -> np.ndarray:
    """|psi|^2 — the Born rule, as an array."""
    return np.abs(psi) ** 2


if __name__ == "__main__":
    x, dx = grid()
    V = harmonic_potential(x)
    energies, _ = stationary_states(x, dx, V)
    print("Harmonic well, allowed energies (expect ~0.5, 1.5, 2.5, 3.5):")
    print(np.round(energies, 3))
    H = hamiltonian(x, dx, np.zeros_like(x))  # free space, Part 2's V = 0
    psi, totals = propagate(gaussian_packet(x), H, dt=0.02, steps=50)
    print(f"Free packet after 50 steps: total probability {totals[0]:.6f} -> {totals[-1]:.6f}")

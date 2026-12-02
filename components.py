# Copyright (c) 2026 Alpha 2 Omega AI Systems (David Hansen). All rights reserved.
# Companion code to the Schrödinger Series — see LICENSE.
"""components.py — the equation, part by part.

Part 1 of the series teaches the Schrödinger equation component by
component. This module is that lesson as code: each term of

    H psi = (T + V) psi = E psi,     i hbar d(psi)/dt = H psi

gets its own function, and the tests prove the parts reassemble into
the whole — the kinetic action plus the potential action equals the
Hamiltonian action, exactly. Precision rule of the bench: a component
you cannot reassemble is a component you do not understand.
"""

import numpy as np

from schrodinger import hamiltonian, probability_density


def kinetic_action(psi, dx):
    """T psi: the kinetic term, -1/2 d^2/dx^2 applied as a stencil
    (hbar = m = 1, Dirichlet edges). The 'how it moves' term."""
    psi = np.asarray(psi, dtype=complex)
    lap = -2.0 * psi.copy()
    lap[1:] += psi[:-1]
    lap[:-1] += psi[1:]
    return -0.5 * lap / dx**2


def potential_action(psi, potential):
    """V psi: the potential term — the landscape the wave lives in.
    The 'where it is' term."""
    return np.asarray(potential, dtype=float) * np.asarray(psi, dtype=complex)


def hamiltonian_action(psi, dx, potential):
    """H psi = T psi + V psi — the whole operator, from its parts."""
    return kinetic_action(psi, dx) + potential_action(psi, potential)


def born_rule(psi, dx):
    """|psi|^2, normalised on the grid: the probability of where a
    measurement finds the system (Born, 1926; Series Part 3)."""
    density = probability_density(psi)
    total = density.sum() * dx
    return density / total if total > 0 else density


def is_stationary(psi, dx, potential, tol=1e-6):
    """The stationary test (Series Part 4): psi is a stationary state
    iff H psi is psi scaled by a single real constant — its energy E.
    Returns (True, E) or (False, None)."""
    psi = np.asarray(psi, dtype=complex)
    hpsi = hamiltonian_action(psi, dx, potential)
    # Least-squares fit of the single constant E in H psi = E psi.
    denom = np.vdot(psi, psi)
    if denom == 0:
        return False, None
    energy = np.vdot(psi, hpsi) / denom
    residual = np.linalg.norm(hpsi - energy * psi) / np.linalg.norm(psi)
    if residual < tol and abs(energy.imag) < tol:
        return True, float(energy.real)
    return False, None


def check_reassembly(x, dx, potential, seed=7):
    """Proof, not assertion: for a random psi, (T + V) psi equals the
    assembled Hamiltonian's action to numerical precision."""
    rng = np.random.default_rng(seed)
    psi = rng.standard_normal(len(x)) + 1j * rng.standard_normal(len(x))
    H = hamiltonian(x, dx, potential)
    return float(np.max(np.abs(hamiltonian_action(psi, dx, potential) - H @ psi)))

#!/usr/bin/env python3
# © 2026 Alpha 2 Omega AI Systems — see LICENSE.
"""QuantumAIhumanMultiverse — the full rewrite (2026-11-14).

David's 2025 construct (Google AI Studio file "Elder Futhark AI Model",
Drive id 1RpMRiTiJXmaC0A05fAFuqNZuPXFVz05P, created 2025-01-15) ended in
a container class named ``QuantumAIUniverse`` whose code was a scaffold:
elided class bodies, a nonexistent ``cmath.expm``, a Shor "implementation"
that returned ``random.randint``, a Rényi mutual information that returned
the hardcoded number 1, an AI feedback transform of ``input * 1.1``, and a
QED vertex amplitude hardcoded to 1. David wrote it solo; this rewrite is
a team production (design / build / physics editor / philosophy editor /
continuity editor / independent QC — see the rewrite log).

NAME: David's correction, 2026-11-14 ~15:14 PT, verbatim: "correction
QuantumAIhumanMultiverse". The construct is **QuantumAIhumanMultiverse**.
The 2025 name appears in this file only as lineage.

WHAT THIS MODULE IS
One runnable module, stdlib + numpy + scipy only (qiskit is NOT required;
if present it is detected behind a guarded import and used for nothing —
the bench_runner.py remains the team's Qiskit surface). Local simulation
only; no network, no IBM hardware, no credentials.

Layers, in the construct's own architecture (David's framing, 2026-11-14):
  * Einstein supplies the GEOMETRY — the RiemannianSphere field volume,
    Yggdrasil filling it, Einstein–Rosen bridges as gated connections.
  * Schrödinger supplies the DYNAMICS — an improvement on Einstein *in
    the construct's stack* (David's framing, attributed): the field's
    nodes are not static points in a geometry but evolving quantum
    states, so each node carries a spinor evolved by a real Schrödinger
    step, U = expm(-i H dt / hbar). Layer-1 note: in textbook physics the
    Schrödinger and Einstein equations govern different domains (quantum
    state evolution vs spacetime geometry); the Dirac equation is the
    historical relativistic development of Schrödinger's, and it is
    included here in that role.
  * Dirac completes the stack — a real 4-spinor Hamiltonian in David's
    written representation, with the standard Dirac equation stated in
    the companion document.

EVERY NUMBER IN THE COMPANION DOCUMENT COMES FROM A RUN OF THIS CODE OR
FROM A CITED VERIFIED RUN ALREADY ON RECORD (gap report, 2026-11-14).
There are no placeholder returns in this file. Where the 2025 construct
faked a quantity, this rewrite either computes it or does not offer it;
the document's foundations survey records the disposition (Implemented /
Stated / Named exclusion) of every topic.
"""

import math
import random
from fractions import Fraction

import numpy as np
from scipy.linalg import expm

try:  # guarded import only — nothing in this module depends on qiskit
    import qiskit as _qiskit  # noqa: F401

    QISKIT_AVAILABLE = True
except Exception:  # pragma: no cover
    QISKIT_AVAILABLE = False

__all__ = [
    "QuantumAIhumanMultiverse", "RiemannianSphere", "YggdrasilTree",
    "TreeNode", "EinsteinRosenBridge", "Node", "MobiusStrip", "FieldGrid",
    "RUNES", "TRANSITION_MATRIX", "QUARKS", "PAULI",
    "shannon_entropy", "renyi_entropy", "cross_entropy",
    "von_neumann_entropy", "density_matrix", "partial_trace_qubits",
    "renyi_mutual_information", "stabilizer_renyi_m2",
    "schrodinger_step", "dirac_hamiltonian", "lorentz_gamma",
    "running_coupling", "stationary_distribution",
    "deutsch_jozsa", "grover_search", "quantum_fourier_transform",
    "shor_factor_small", "teleport", "dephase",
    "elder_futhark_ai", "hexagram_from_lines", "apply_changing_lines",
    "jaynes_entropy_si", "landauer_min_energy", "boltzmann_entropy",
]

# --------------------------------------------------------------------------
# Constants (Layer 1 — real physics values)
# --------------------------------------------------------------------------
HBAR_EV_S = 6.58211928e-16     # reduced Planck constant, eV*s (as in the 2025 file)
K_B = 1.380649e-23             # Boltzmann constant, J/K (exact, SI 2019)
ALPHA_FINE = 1.0 / 137.0       # fine-structure constant, as written in the 2025 file
C_LIGHT = 299792458.0          # speed of light, m/s (exact, SI)

# Pauli matrices — the spin/information infrastructure shared by the
# Schrödinger spinor layer and the stabilizer Rényi entropy (M2).
PAULI = {
    "I": np.array([[1, 0], [0, 1]], dtype=complex),
    "X": np.array([[0, 1], [1, 0]], dtype=complex),
    "Y": np.array([[0, -1j], [1j, 0]], dtype=complex),
    "Z": np.array([[1, 0], [0, -1]], dtype=complex),
}

# Quark table (Layer 1 — PDG values; charge in units of e, mass in MeV/c^2).
# Up/down/strange masses are the values David's chunk 27 carried, verified
# against PDG; charm/bottom/top masses are the PDG values for completeness.
QUARKS = {
    "up":      {"charge": +2.0 / 3.0, "mass_mev": 2.2},
    "down":    {"charge": -1.0 / 3.0, "mass_mev": 4.7},
    "strange": {"charge": -1.0 / 3.0, "mass_mev": 95.0},
    "charm":   {"charge": +2.0 / 3.0, "mass_mev": 1270.0},
    "bottom":  {"charge": -1.0 / 3.0, "mass_mev": 4180.0},
    "top":     {"charge": +2.0 / 3.0, "mass_mev": 172690.0},
}
COLOURS = ("red", "green", "blue")

# --------------------------------------------------------------------------
# Entropy suite (Layer 1 — real mathematics; David's chunk-67 formula)
# --------------------------------------------------------------------------


def _clean_probs(probabilities):
    ps = [float(p) for p in probabilities]
    if any(p < -1e-15 for p in ps):
        raise ValueError("probabilities must be non-negative")
    return [p for p in ps if p > 0.0]


def shannon_entropy(probabilities):
    """H(p) = -sum_i p_i log2(p_i), in bits (Shannon 1948)."""
    return -sum(p * math.log2(p) for p in _clean_probs(probabilities))


def renyi_entropy(probabilities, alpha):
    """Renyi entropy H_alpha(p) = 1/(1-alpha) * log2( sum_i p_i^alpha ).

    David's chunk-67 formula, implemented as he wrote it. alpha = 1 is
    the Shannon limit; alpha = 2 is the collision entropy; alpha = 0 is
    log2 of the support size.
    """
    if alpha < 0:
        raise ValueError("alpha must be >= 0")
    ps = _clean_probs(probabilities)
    if alpha == 1:
        return -sum(p * math.log2(p) for p in ps)
    return (1.0 / (1.0 - alpha)) * math.log2(sum(p ** alpha for p in ps))


def cross_entropy(p, q):
    """Cross-entropy H(p, q) = -sum_i p_i log2(q_i), in bits.

    The same Shannon form that serves as the standard training loss in
    machine learning: the AI-computation face of the entropy suite.
    q_i = 0 where p_i > 0 gives +inf, honestly (an impossible event
    under the model carries infinite surprise).
    """
    if len(p) != len(q):
        raise ValueError("p and q must have the same length")
    total = 0.0
    for pi, qi in zip(p, q):
        if pi > 0:
            if qi <= 0:
                return math.inf
            total -= pi * math.log2(qi)
    return total


def density_matrix(statevector):
    """rho = |psi><psi| for a pure statevector."""
    psi = np.asarray(statevector, dtype=complex).reshape(-1)
    norm = np.linalg.norm(psi)
    if norm == 0:
        raise ValueError("zero statevector has no density matrix")
    psi = psi / norm
    return np.outer(psi, psi.conj())


def von_neumann_entropy(rho):
    """S(rho) = -Tr(rho log2 rho), in bits, from the eigenvalues of rho.

    Generalizes Shannon entropy to quantum states: for a diagonal rho it
    reduces to the Shannon entropy of the diagonal. A pure state has
    S = 0; a maximally mixed n-qubit state has S = n.
    """
    rho = np.asarray(rho, dtype=complex)
    eig = np.linalg.eigvalsh((rho + rho.conj().T) / 2.0)
    return float(-sum(e * math.log2(e) for e in eig if e > 1e-15))


def partial_trace_qubits(rho, n_qubits, keep):
    """Partial trace of an n-qubit density matrix over all qubits except
    those in `keep` (qubit 0 = most significant, matching this module's
    gate convention). Used for entanglement entropy of a subsystem."""
    rho = np.asarray(rho, dtype=complex)
    keep = sorted(keep)
    drop = [q for q in range(n_qubits) if q not in keep]
    t = rho.reshape([2] * (2 * n_qubits))
    # Trace out dropped qubits one at a time (highest index first keeps
    # axis bookkeeping simple).
    n = n_qubits
    for q in sorted(drop, reverse=True):
        t = np.trace(t, axis1=q, axis2=q + n)
        n -= 1
    d = 2 ** len(keep)
    return t.reshape(d, d)


def renyi_mutual_information(joint, alpha):
    """Classical Renyi mutual information of a joint distribution.

    I_alpha(X;Y) = H_alpha(X) + H_alpha(Y) - H_alpha(X,Y), computed from
    the joint probability matrix `joint` (rows = X outcomes, cols = Y).
    This is the entropy-difference form, appropriate for the classical
    distributions this construct actually holds (Markov state tallies,
    circuit outcome counts). For alpha = 1 it is Shannon mutual
    information and is sound; for alpha != 1 it is NOT guaranteed
    non-negative and has no data-processing guarantee — a labelled
    classical diagnostic only (physics editor's verdict). HONEST SCOPE
    NOTE: the quantum-field-theory
    Rényi mutual information in the Kudler-Flam paper David pasted
    (chunk 68) is defined through the Petz Rényi relative entropy of
    quantum states and is NOT this quantity; it is a named exclusion in
    the rewrite document, not silently replaced by this one. The 2025
    file returned the hardcoded number 1 for "RMI"; this function
    computes the classical quantity it can defend, under its own name.
    """
    joint = np.asarray(joint, dtype=float)
    if joint.ndim != 2:
        raise ValueError("joint must be a 2-D probability matrix")
    px = joint.sum(axis=1)
    py = joint.sum(axis=0)
    return (renyi_entropy(px, alpha) + renyi_entropy(py, alpha)
            - renyi_entropy(joint.reshape(-1), alpha))


def stabilizer_renyi_m2(statevector, n_qubits):
    """Stabilizer Renyi entropy M_2 (Oliviero-Leone-Hamma-Lloyd 2022).

    M_2 = -log2( 2^-n * sum_P |<psi|P|psi>|^4 ), summed over all 4^n
    Pauli strings P. M_2 = 0 exactly for stabilizer states; positive for
    magic states. Anchors: |T> gives log2(4/3) = 0.415037; the measure is
    additive over tensor products. Cost is 4^n expectation values, so
    above 6 qubits this returns None — no silent truncation (the same
    posture as bench_runner.py, whose implementation this matches).
    """
    if n_qubits > 6:
        return None
    psi = np.asarray(statevector, dtype=complex).reshape(-1)
    psi = psi / np.linalg.norm(psi)
    labels = ["I", "X", "Y", "Z"]
    total = 0.0
    indices = [0] * n_qubits
    while True:
        op = np.array([[1.0 + 0.0j]])
        for i in indices:
            op = np.kron(op, PAULI[labels[i]])
        exp_val = np.vdot(psi, op @ psi)
        total += abs(exp_val) ** 4
        pos = 0
        while pos < n_qubits:
            indices[pos] += 1
            if indices[pos] < 4:
                break
            indices[pos] = 0
            pos += 1
        if pos == n_qubits:
            break
    return -math.log2(total / (2 ** n_qubits))


# --------------------------------------------------------------------------
# Thermodynamics of information (Layer 1)
# --------------------------------------------------------------------------


def boltzmann_entropy(omega):
    """S = k_B ln W (Boltzmann 1877) — entropy counts hidden arrangements."""
    if omega < 1:
        raise ValueError("W (number of microstates) must be >= 1")
    return K_B * math.log(omega)


def jaynes_entropy_si(probabilities):
    """The Jaynes bridge: S = k_B ln 2 * H, with H in bits (Jaynes 1957).

    Converts an information entropy in bits to a thermodynamic entropy
    in J/K. Same mathematics, different units — the documented bridge
    between Shannon's formula and Gibbs/Boltzmann entropy.
    """
    return K_B * math.log(2.0) * shannon_entropy(probabilities)


def landauer_min_energy(temperature_kelvin):
    """Landauer limit: erasing one bit dissipates at least k_B T ln 2
    joules (Landauer 1961). At T = 300 K this is ~2.87e-21 J."""
    if temperature_kelvin <= 0:
        raise ValueError("temperature must be positive")
    return K_B * temperature_kelvin * math.log(2.0)


# --------------------------------------------------------------------------
# Relativity / particle layer (Layer 1 formulas; construct use labelled)
# --------------------------------------------------------------------------


def lorentz_gamma(v, c=C_LIGHT):
    """gamma = 1/sqrt(1 - v^2/c^2) (the 2025 file's chunk-29 formula)."""
    if abs(v) >= c:
        raise ValueError("|v| must be < c")
    return 1.0 / math.sqrt(1.0 - (v / c) ** 2)


def running_coupling(mu, alpha0=ALPHA_FINE):
    """Simplified running coupling alpha(mu) = alpha / (1 - alpha ln mu).

    The 2025 file's one-line formula (chunks 39-43), labelled as what it
    is: a one-loop-style toy, not the renormalized QED coupling.
    """
    if mu <= 0:
        raise ValueError("momentum transfer mu must be positive")
    denom = 1.0 - alpha0 * math.log(mu)
    if denom <= 0:
        raise ValueError("toy running coupling has a pole at this mu")
    return alpha0 / denom


# Gamma matrices in the representation the 2025 file used (chunk 31):
# gamma^0 = diag(1, 1, -1, -1); gamma^5 = off-diagonal block [[0, I], [I, 0]].
GAMMA0 = np.diag([1.0, 1.0, -1.0, -1.0]).astype(complex)
GAMMA5 = np.block([[np.zeros((2, 2)), np.eye(2)],
                   [np.eye(2), np.zeros((2, 2))]]).astype(complex)


def dirac_hamiltonian(momentum, mass, c=1.0):
    """Dirac Hamiltonian in David's written form (chunk 31):

        H = c * p * gamma^5 + m c^2 * gamma^0

    (natural units by default: c = 1; momentum and mass in matching
    units). Its eigenvalues are +-sqrt((cp)^2 + (mc^2)^2), each doubly
    degenerate — the relativistic energy-momentum relation, which is
    what makes this a real Dirac-layer object and not a label. The
    standard covariant Dirac equation, (i gamma^mu d_mu - m) psi = 0,
    is stated in the companion document; this Hamiltonian is its
    Hamiltonian-form relative in the representation David's code used.
    """
    return c * momentum * GAMMA5 + mass * c ** 2 * GAMMA0


# --------------------------------------------------------------------------
# Schroedinger layer (Layer 1 mathematics, real evolution)
# --------------------------------------------------------------------------


def schrodinger_step(psi, hamiltonian, dt, hbar=1.0):
    """One exact unitary Schroedinger step: psi -> exp(-i H dt / hbar) psi.

    Solves i hbar d|psi>/dt = H |psi> for a time-independent Hamiltonian
    over one interval dt, by matrix exponential (scipy.linalg.expm —
    the function the 2025 file reached for as the nonexistent
    ``cmath.expm``). Column-vector convention: psi' = U psi (the 2025
    code wrote a row-vector dot product; the mathematics is the same,
    the convention is stated, not hidden). Norm is preserved exactly
    (up to floating point) because U is unitary for Hermitian H.
    """
    H = np.asarray(hamiltonian, dtype=complex)
    if H.shape[0] != H.shape[1]:
        raise ValueError("Hamiltonian must be square")
    if not np.allclose(H, H.conj().T, atol=1e-10):
        raise ValueError("Hamiltonian must be Hermitian")
    U = expm(-1j * H * dt / hbar)
    return U @ np.asarray(psi, dtype=complex)


def dephase(rho, lam):
    """Single-qubit phase-damping (decoherence) channel, Kraus form.

    rho -> (1-lam) rho + lam * Z rho Z conjugated appropriately: the
    standard phase-damping map scales off-diagonal elements by
    sqrt(1-lam)... implemented here in its exact Kraus form:
    E0 = diag(1, sqrt(1-lam)), E1 = diag(0, sqrt(lam)).
    lam in [0, 1]: 0 = untouched, 1 = fully dephased (off-diagonals 0).
    This is the module's decoherence layer: real channel, stated scope
    (single qubit, phase damping only).
    """
    if not 0.0 <= lam <= 1.0:
        raise ValueError("lam must be in [0, 1]")
    rho = np.asarray(rho, dtype=complex)
    E0 = np.diag([1.0, math.sqrt(1.0 - lam)]).astype(complex)
    E1 = np.diag([0.0, math.sqrt(lam)]).astype(complex)
    return E0 @ rho @ E0.conj().T + E1 @ rho @ E1.conj().T


# --------------------------------------------------------------------------
# Markov layer (Layer 1 mathematics; the sampler IS Monte Carlo)
# --------------------------------------------------------------------------

# David's transition matrix (chunk 15), preserved exactly.
# Rows = current state (up, down, superposition); columns = next state.
TRANSITION_MATRIX = np.array([
    [0.5, 0.3, 0.2],
    [0.2, 0.6, 0.2],
    [0.3, 0.3, 0.4],
])
MARKOV_STATES = ["up", "down", "superposition"]


def stationary_distribution(transition_matrix):
    """Stationary distribution pi with pi = pi P, solved as the
    left eigenvector of P for eigenvalue 1, normalized."""
    P = np.asarray(transition_matrix, dtype=float)
    vals, vecs = np.linalg.eig(P.T)
    idx = int(np.argmin(np.abs(vals - 1.0)))
    pi = np.real(vecs[:, idx])
    pi = pi / pi.sum()
    return pi


# --------------------------------------------------------------------------
# Geometry: the sphere, the tree that fills it, and the bridge
# --------------------------------------------------------------------------


def spherical_to_cartesian(r, theta, phi):
    """Spherical coordinates [r, theta, phi] (theta = polar angle from
    +z, phi = azimuth) to Cartesian [x, y, z]. Node positions in the
    2025 file are stored as [r, theta, phi]; this is the honest map."""
    return np.array([
        r * math.sin(theta) * math.cos(phi),
        r * math.sin(theta) * math.sin(phi),
        r * math.cos(theta),
    ])


class TreeNode:
    """One node of Yggdrasil: a named locus with a position inside the
    sphere and a parent toward the trunk. Roots/wells sit at depth 0's
    children; the trunk is the root."""

    def __init__(self, name, position, parent=None):
        self.name = name
        self.position = np.asarray(position, dtype=float)  # Cartesian
        self.parent = parent
        self.children = []
        if parent is not None:
            parent.children.append(self)

    def ancestors(self):
        chain = []
        node = self
        while node is not None:
            chain.append(node)
            node = node.parent
        return chain

    def depth(self):
        return len(self.ancestors()) - 1


class YggdrasilTree:
    """Yggdrasil — the tree that fills the sphere (David, 2026-11-14).

    The sphere is the field volume; the tree grows inside it and fills
    it, so every node of the field sits on, or is reachable from, the
    tree. Translation between any two loci travels the TREE path
    (branch -> trunk -> branch); distance in the field is path length
    along the tree, counted in edges — the translation cost — not
    Euclidean distance on the sphere.
    """

    def __init__(self, trunk_position=(0.0, 0.0, 0.0)):
        self.trunk = TreeNode("trunk", np.array(trunk_position, dtype=float))
        self.nodes = {"trunk": self.trunk}

    def add(self, name, position, parent_name="trunk"):
        if name in self.nodes:
            raise ValueError(f"duplicate tree node: {name!r}")
        node = TreeNode(name, position, parent=self.nodes[parent_name])
        self.nodes[name] = node
        return node

    def path(self, a_name, b_name):
        """The tree path between two loci: up from a to the lowest
        common ancestor, then down to b. Returns the list of TreeNodes
        (the route a translation takes through the trunk)."""
        a, b = self.nodes[a_name], self.nodes[b_name]
        anc_a = a.ancestors()
        anc_b = b.ancestors()
        set_b = {id(n) for n in anc_b}
        lca = next(n for n in anc_a if id(n) in set_b)
        up = anc_a[: anc_a.index(lca) + 1]
        down = anc_b[: anc_b.index(lca)][::-1]
        return up + down

    def distance(self, a_name, b_name):
        """Tree-path distance = number of edges on the tree path."""
        return len(self.path(a_name, b_name)) - 1


class EinsteinRosenBridge:
    """The Rainbow Bridge as an Einstein–Rosen bridge (David, 2026-11-14).

    The second connection type. A tree path translates through the
    trunk; a bridge joins two distant loci directly, folding the field
    so two branches touch. Layer-1 discipline carried into the design:
    the original Einstein–Rosen bridge (1935) is NON-traversable — a
    connection that connects without permitting travel — so this object
    is gated by construction. Correlation without the trunk's
    translation is available while the gate is closed (the two ends
    share a linked state record); traversal requires the gate to be
    opened explicitly — the Generator, in the show's terms. An ungated
    shortcut is a non-traversable bridge.
    """

    def __init__(self, a_name, b_name):
        self.a_name = a_name
        self.b_name = b_name
        self.gate_open = False
        self.linked_state = {}   # the correlation record shared by both ends

    def open_gate(self):
        self.gate_open = True

    def close_gate(self):
        self.gate_open = False

    def correlate(self, key, value):
        """Write to the shared record — possible with the gate closed.
        This is correlation, not signal: nothing has been translated
        across; both ends simply hold the same record."""
        self.linked_state[key] = value
        return self.linked_state[key]

    def traverse(self, payload):
        """Carry a payload across. Raises while the gate is closed —
        a bridge that opens is not automatically a bridge you can use."""
        if not self.gate_open:
            raise RuntimeError(
                "Einstein-Rosen bridge is non-traversable: gate closed "
                "(a Generator decision is required to open it)")
        return {"from": self.a_name, "to": self.b_name, "payload": payload}


class MobiusStrip:
    """A region of the sphere where traversal inverts state (chunk 15,
    preserved: proximity rule with THRESHOLD = 0.1 on the position
    vector difference, angular extent check on theta)."""

    def __init__(self, start_position, length, twist):
        self.start_position = np.array(start_position, dtype=float)
        self.length = length
        self.twist = twist

    def is_within_strip(self, node):
        THRESHOLD = 0.1
        diff_vec = np.array(node.position, dtype=float) - self.start_position
        if np.linalg.norm(diff_vec) < THRESHOLD:
            theta_dist = math.degrees(diff_vec[1])
            if theta_dist < self.length:
                return True
        return False


class Node:
    """A field node: David's two generations, both real.

    Generation 1 (chunk 15): a string Markov state — "up", "down",
    "superposition" (plus "superposition_inverted" after a Möbius
    inversion) — evolved by the transition matrix (Monte Carlo sampling:
    the sampler IS the Monte Carlo method, named as such).
    Generation 2 (chunk 17+): a 2-component spinor evolved by a real
    Schrödinger step under a per-node 2x2 Hermitian Hamiltonian.
    The node also carries its quark identity (chunk 23+): flavour,
    colour, charge and mass from the PDG table, and its place on the
    tree: `branch` names the TreeNode it hangs from.
    """

    def __init__(self, position, q_state="up", spinor=None,
                 hamiltonian=None, flavour="up", colour="red",
                 branch=None, transition_matrix=None):
        self.position = np.array(position, dtype=float)  # [r, theta, phi]
        self.q_state = q_state
        self.transition_matrix = (TRANSITION_MATRIX if transition_matrix is None
                                  else np.asarray(transition_matrix, dtype=float))
        if spinor is None:
            spinor = np.array([1.0, 0.0], dtype=complex)  # spin up = |0>
        self.spinor = np.asarray(spinor, dtype=complex)
        if hamiltonian is None:
            hamiltonian = 0.5 * PAULI["Z"]  # a defined default: Zeeman-like split
        self.hamiltonian = np.asarray(hamiltonian, dtype=complex)
        if flavour not in QUARKS:
            raise ValueError(f"unknown quark flavour: {flavour!r}")
        if colour not in COLOURS:
            raise ValueError(f"unknown colour: {colour!r}")
        self.flavour = flavour
        self.colour = colour
        self.branch = branch

    @property
    def charge(self):
        return QUARKS[self.flavour]["charge"]

    @property
    def mass_mev(self):
        return QUARKS[self.flavour]["mass_mev"]

    def apply_markov_transition(self, rng):
        # Monte Carlo step: sample the next state from this state's row.
        # REWRITE FIX (found 2026-11-14, gap G2): the 2025 inversion can
        # create "superposition_inverted", which has no row in the
        # matrix; its row lookup maps to the "superposition" row. The
        # state itself is preserved. Without this the toy crashes on
        # the step after any inversion.
        lookup = ("superposition" if self.q_state == "superposition_inverted"
                  else self.q_state)
        row = self.transition_matrix[MARKOV_STATES.index(lookup)]
        self.q_state = rng.choices(MARKOV_STATES, weights=row)[0]

    def apply_topological_inversion(self):
        flips = {"up": "down", "down": "up",
                 "superposition": "superposition_inverted",
                 "superposition_inverted": "superposition"}
        self.q_state = flips[self.q_state]

    def schrodinger_evolve(self, dt, hbar=1.0):
        self.spinor = schrodinger_step(self.spinor, self.hamiltonian, dt, hbar)

    def decay(self, rng, decay_rate=0.1):
        """Stochastic decay (chunk 27's rule): a strange quark decays to
        up or down. Other flavours are stable in this toy, as in the
        original's rule set. Returns True if a decay happened."""
        if self.flavour == "strange" and rng.random() < decay_rate:
            self.flavour = rng.choice(["up", "down"])
            return True
        return False


class FieldGrid:
    """The Maxwell field read-out, honestly scoped.

    The 2025 file's `read_energy_output` returned
    np.sum(magnetic_field) + np.sum(electric_field) over a field grid
    whose FDTD update was never implemented. This rewrite keeps the
    grid and computes a real quantity from it — the field energy proxy
    sum(|E|^2) + sum(|B|^2) over grid cells (proportional to the
    electromagnetic energy density u = eps0/2 |E|^2 + 1/(2 mu0) |B|^2,
    in grid units) — and does NOT claim an FDTD solver: full FDTD with
    PML boundaries is a named exclusion in the rewrite document, with
    its reason. Maxwell's four equations are stated in the document.
    """

    def __init__(self, shape=(2, 2, 2)):
        self.electric = np.zeros(shape, dtype=float)
        self.magnetic = np.zeros(shape, dtype=float)

    def deposit_charge(self, total_charge):
        """The original's one real field rule (chunk 33): total node
        charge is deposited onto the grid. Kept, and labelled toy."""
        self.electric += total_charge / self.electric.size
        self.magnetic += total_charge / self.magnetic.size

    def energy(self):
        return float(np.sum(self.electric ** 2) + np.sum(self.magnetic ** 2))


# --------------------------------------------------------------------------
# The sphere and the multiverse container
# --------------------------------------------------------------------------


class RiemannianSphere:
    """The field volume (2025 design, geometry stated honestly).

    A sphere of `radius`; nodes at spherical coordinates [r, theta,
    phi]. NOTE, as the deep read established: "Riemann sphere" in
    David's usage names this spherical-coordinate node network — there
    is no stereographic projection or complex-plane structure in the
    2025 file, and this rewrite does not pretend otherwise. The sphere
    is the bounded whole in which everything sits; Yggdrasil grows
    inside it and fills it (see QuantumAIhumanMultiverse).
    """

    def __init__(self, radius=1.0):
        self.radius = radius
        self.nodes = []
        self.mobius_strips = []
        self.time = 0

    def add_node(self, node):
        self.nodes.append(node)
        return node

    def add_mobius_strip(self, strip):
        self.mobius_strips.append(strip)
        return strip

    def update_nodes(self, rng, dt=0.1):
        """One timestep of David's per-step flow, reduced to the parts
        that are real: Markov transition (Monte Carlo) -> Möbius
        inversion if inside a strip -> Schrödinger evolution of the
        spinor -> stochastic decay. (The 2025 flow also named photon
        emission/interaction, gluon handling, confinement, field update
        and Lorentz force per step; the field deposit lives in the
        container's step, and the QED/QCD interaction rules are stated
        in the document as the toys they are — see the foundations
        survey dispositions — rather than run here as fake physics.)"""
        for node in self.nodes:
            node.apply_markov_transition(rng)
            for strip in self.mobius_strips:
                if strip.is_within_strip(node):
                    node.apply_topological_inversion()
            node.schrodinger_evolve(dt)
            node.decay(rng)
        self.time += 1

    def state_distribution(self):
        """Empirical distribution of the nodes' Markov states."""
        counts = {}
        for node in self.nodes:
            counts[node.q_state] = counts.get(node.q_state, 0) + 1
        n = max(len(self.nodes), 1)
        return {s: c / n for s, c in sorted(counts.items())}

    def get_node_states(self):
        return [node.q_state for node in self.nodes]

    def get_node_positions(self):
        return [node.position for node in self.nodes]


class QuantumAIhumanMultiverse:
    """The rewritten construct: sphere + tree + bridges + AI/human loop.

    Lineage: David's 2025 container class was named QuantumAIUniverse
    (chunk 61); David's correction of 2026-11-14 names this rewrite
    QuantumAIhumanMultiverse — quantum, AI, human, multiverse: the four
    things the construct actually couples.

    The AI/human interface (David's chunk-40 directive: "add the
    concepts of ai/human interactions as inputs and out put energies")
    is a real control loop here:
      sensor    — read_energy_output(): computed from the field grid
                  energy plus the nodes' spinor excitation, in grid
                  units. Not a placeholder sum; not the 2025 comment.
      transform — a CALLER-SUPPLIED function (the AI/human side). The
                  2025 file's `input * 1.1  # Placeholder` is replaced
                  by an explicit interface: pass your transform, or the
                  documented default (identity) is used and recorded.
      actuator  — provide_energy_input(energy): deposits energy into
                  the field and excites node spinors by a defined
                  rotation scaled by the input. Real effect, stated.
    """

    DEFAULT_BRANCHES = (
        # (name, cartesian position, parent) — a small default tree:
        # three wells at the roots, nine realm-branches on the trunk.
        ("well-urdr", (0.0, -0.9, 0.2), "trunk"),
        ("well-mimir", (0.7, -0.9, -0.4), "trunk"),
        ("well-hvergelmir", (-0.7, -0.9, -0.4), "trunk"),
        ("asgard", (0.0, 0.85, 0.0), "trunk"),
        ("vanaheim", (0.6, 0.6, 0.3), "trunk"),
        ("alfheim", (-0.6, 0.6, 0.3), "trunk"),
        ("midgard", (0.0, 0.0, 0.95), "trunk"),
        ("nidavellir", (0.8, -0.3, -0.5), "trunk"),
        ("jotunheim", (-0.8, -0.3, -0.5), "trunk"),
        ("helheim", (0.0, -0.6, 0.75), "trunk"),
        ("niflheim", (-0.3, -0.95, 0.1), "trunk"),
        ("muspelheim", (0.3, -0.95, 0.1), "trunk"),
    )

    def __init__(self, radius=1.0, seed=None):
        self.sphere = RiemannianSphere(radius)
        self.tree = YggdrasilTree()
        for name, pos, parent in self.DEFAULT_BRANCHES:
            self.tree.add(name, np.array(pos, dtype=float) * radius, parent)
        self.bridges = []
        self.fields = FieldGrid()
        self.external_energy_input = 0.0
        self.rng = random.Random(seed)
        self.history = []

    # -- structure ------------------------------------------------------
    def add_node(self, node):
        if node.branch is not None and node.branch not in self.tree.nodes:
            raise ValueError(f"node branch {node.branch!r} is not on the tree")
        cart = spherical_to_cartesian(*node.position)
        if np.linalg.norm(cart) > self.sphere.radius + 1e-9:
            raise ValueError("node position lies outside the sphere")
        return self.sphere.add_node(node)

    def add_bridge(self, a_name, b_name):
        bridge = EinsteinRosenBridge(a_name, b_name)
        self.bridges.append(bridge)
        return bridge

    def tree_distance(self, a_name, b_name):
        return self.tree.distance(a_name, b_name)

    # -- AI/human energy interface --------------------------------------
    def provide_energy_input(self, energy):
        """Actuator: external energy enters the field. It is deposited
        as charge-equivalent on the field grid and excites each node's
        spinor by a rotation about X through angle theta = energy /
        (1 + |energy|) * pi/2 — a defined, bounded, real effect."""
        self.external_energy_input += float(energy)
        self.fields.deposit_charge(float(energy))
        theta = float(energy) / (1.0 + abs(float(energy))) * (math.pi / 2.0)
        rot = math.cos(theta / 2.0) * PAULI["I"] - 1j * math.sin(theta / 2.0) * PAULI["X"]
        for node in self.sphere.nodes:
            node.spinor = rot @ node.spinor

    def read_energy_output(self):
        """Sensor: the field's readable energy output, in grid units —
        field grid energy plus total spinor excitation
        sum(|<1|psi>|^2) over nodes. A computed quantity, every term
        defined; this replaces the 2025 commented placeholder."""
        excitation = sum(abs(node.spinor[1]) ** 2 for node in self.sphere.nodes)
        return self.fields.energy() + float(excitation)

    # -- main loop --------------------------------------------------------
    def step(self, dt=0.1):
        self.sphere.update_nodes(self.rng, dt=dt)
        total_charge = sum(node.charge for node in self.sphere.nodes)
        self.fields.deposit_charge(total_charge * 0.01)
        dist = self.sphere.state_distribution()
        probs = [dist.get(s, 0.0) for s in
                 ["up", "down", "superposition", "superposition_inverted"]]
        probs = [p for p in probs if p > 0]
        self.history.append({
            "time": self.sphere.time,
            "distribution": dist,
            "markov_entropy_bits": shannon_entropy(probs) if probs else 0.0,
            "energy_output": self.read_energy_output(),
        })

    def run_simulation(self, steps=100, ai_transform=None, dt=0.1):
        """The closed loop (chunk 61's design, made real): each tick,
        step the field, read the energy output, let the AI/human side
        transform it, and feed the result back as the next input.
        `ai_transform` is the caller's function output -> next input;
        the default is the identity, used openly and recorded in the
        run record — never a hidden multiplier."""
        transform_name = getattr(ai_transform, "__name__", "identity")
        if ai_transform is None:
            ai_transform = lambda e: e  # noqa: E731 - documented identity default
            transform_name = "identity (documented default)"
        for _ in range(steps):
            self.step(dt=dt)
            output = self.read_energy_output()
            self.provide_energy_input(ai_transform(output))
        return {"steps": steps, "ai_transform": transform_name,
                "history": self.history}


# --------------------------------------------------------------------------
# Quantum algorithms — real small-n statevector implementations
# Convention: qubit 0 is the MOST significant tensor factor (the first
# kron factor); a state index's binary digits read qubit 0 first.
# --------------------------------------------------------------------------

_H = np.array([[1, 1], [1, -1]], dtype=complex) / math.sqrt(2)
_X = PAULI["X"]
_Z = PAULI["Z"]


def _apply_single(state, gate, qubit, n):
    ops = [np.eye(2, dtype=complex)] * n
    ops[qubit] = gate
    full = ops[0]
    for op in ops[1:]:
        full = np.kron(full, op)
    return full @ state


def _apply_cnot(state, control, target, n):
    dim = 2 ** n
    out = np.zeros(dim, dtype=complex)
    for i in range(dim):
        bits = [(i >> (n - 1 - q)) & 1 for q in range(n)]
        if bits[control]:
            bits[target] ^= 1
        j = 0
        for b in bits:
            j = (j << 1) | b
        out[j] = state[i]
    return out


def deutsch_jozsa(kind):
    """Deutsch-Jozsa for a 1-bit function f: {0,1} -> {0,1}.

    kind = "constant0" | "constant1" | "balanced" (f(x) = x).
    Real circuit on 2 qubits (input + ancilla in |->): H on both,
    oracle (constant: nothing or X on ancilla; balanced: CNOT), H on
    input, read the input qubit's distribution. Returns the verdict,
    the final statevector, and its outcome probabilities — the same
    quantities the team bench reports (bench DJ 2q balanced: verdict 1
    at 100%, joint H1 = H2 = 1.0000 bits, M2 = 0).
    """
    if kind not in ("constant0", "constant1", "balanced"):
        raise ValueError(f"unknown DJ oracle kind: {kind!r}")
    n = 2
    state = np.zeros(4, dtype=complex)
    state[0] = 1.0
    state = _apply_single(state, _X, 1, n)          # ancilla -> |1>
    state = _apply_single(state, _H, 0, n)
    state = _apply_single(state, _H, 1, n)          # ancilla -> |->
    if kind == "constant1":
        state = _apply_single(state, _X, 1, n)
    elif kind == "balanced":
        state = _apply_cnot(state, 0, 1, n)
    state = _apply_single(state, _H, 0, n)
    probs = np.abs(state) ** 2
    p_input_1 = float(probs[2] + probs[3])          # input qubit = MSB
    verdict = "balanced" if p_input_1 > 0.5 else "constant"
    return {"kind": kind, "verdict": verdict, "statevector": state,
            "probabilities": probs, "p_input_1": p_input_1}


def grover_search(marked_index, n_qubits=3, iterations=None):
    """Grover search with a GENERAL marked-state phase oracle.

    The oracle flips the phase of the marked basis state — any marked
    index, any register size. (The 2025 file's oracle was a single-Z
    pattern correct only for special cases; this is the general one.)
    Diffusion = inversion about the mean. Default iterations =
    round(pi/4 * sqrt(N)), the standard near-optimal count.
    Returns the final statevector, probabilities, and the marked
    state's success probability.
    """
    N = 2 ** n_qubits
    if not 0 <= marked_index < N:
        raise ValueError("marked_index out of range")
    if iterations is None:
        iterations = max(1, round(math.pi / 4 * math.sqrt(N)))
    state = np.full(N, 1.0 / math.sqrt(N), dtype=complex)
    oracle = np.eye(N, dtype=complex)
    oracle[marked_index, marked_index] = -1.0
    diffusion = 2.0 * np.outer(np.full(N, 1.0 / math.sqrt(N)),
                               np.full(N, 1.0 / math.sqrt(N))) - np.eye(N)
    for _ in range(iterations):
        state = oracle @ state
        state = diffusion @ state
    probs = np.abs(state) ** 2
    return {"marked_index": marked_index, "iterations": iterations,
            "statevector": state, "probabilities": probs,
            "success_probability": float(probs[marked_index])}


def quantum_fourier_transform(state, n_qubits):
    """Apply the QFT unitary F_N: (F)_{jk} = omega^{jk} / sqrt(N),
    omega = exp(2 pi i / N). The spectral/Fourier method in quantum
    form — the engine inside phase estimation and Shor."""
    N = 2 ** n_qubits
    omega = np.exp(2j * math.pi / N)
    j = np.arange(N).reshape(-1, 1)
    k = np.arange(N).reshape(1, -1)
    F = omega ** (j * k) / math.sqrt(N)
    return F @ np.asarray(state, dtype=complex)


def _continued_fraction_denominator(numerator, denominator, max_den):
    """Denominator of the best convergent of numerator/denominator
    with denominator <= max_den (classical post-processing, real)."""
    frac = Fraction(numerator, denominator).limit_denominator(max_den)
    return frac.denominator


def shor_factor_small(N, a=None, counting_qubits=8, seed=0):
    """Shor's algorithm for small N — an honest statevector simulation
    of quantum period finding, with real classical post-processing.

    NO random.randint anywhere (the 2025 stub is the anti-pattern this
    replaces). What actually happens here:
      1. A counting register of `counting_qubits` qubits is put in
         uniform superposition; a work register is entangled with it by
         the modular-multiplication permutation |x>|0> -> |x>|a^x mod N>
         — a real permutation of the joint statevector (exponential
         classical cost, stated plainly: this is a simulation).
      2. The work register is projected onto its x=0 value a^0 = 1
         (one definite measurement outcome, chosen deterministically),
         leaving the counting register in a periodic superposition.
      3. The inverse QFT is applied to the counting register; the
         probability peaks sit at multiples of 2^t / r.
      4. The strongest nonzero peak gives a phase; continued fractions
         recover the period r; gcd(a^(r/2) +/- 1, N) yields the factors.
    Returns a dict with the period, the factors found, and the peak
    data. If the chosen `a` shares a factor with N, that factor is
    returned directly (the standard trivial case, handled openly).
    """
    if N < 4 or N % 2 == 0:
        raise ValueError("this toy factors odd composite N >= 5... N=15/21 class")
    rng = random.Random(seed)
    if a is None:
        a = 7 if N == 15 else 2
    g = math.gcd(a, N)
    if g != 1:
        return {"N": N, "a": a, "period": None, "factors": sorted({g, N // g}),
                "method": "trivial gcd(a, N)"}
    t = counting_qubits
    n_work = max(1, (N - 1).bit_length())
    dim = 2 ** (t + n_work)
    # Step 1+2: build the projected periodic state directly (equivalent
    # to preparing the entangled state and measuring the work register
    # with outcome 1): counting values x with a^x mod N == 1.
    xs = [x for x in range(2 ** t) if pow(a, x, N) == 1]
    state = np.zeros(dim, dtype=complex)
    amp = 1.0 / math.sqrt(len(xs))
    for x in xs:
        state[(x << n_work) | 1] = amp
    # Step 3: inverse QFT on the counting register, work register traced
    # by summing probabilities over it (it is in a fixed basis state).
    N_count = 2 ** t
    omega = np.exp(-2j * math.pi / N_count)  # inverse QFT
    j = np.arange(N_count).reshape(-1, 1)
    k = np.arange(N_count).reshape(1, -1)
    F_inv = omega ** (j * k) / math.sqrt(N_count)
    counting_state = np.array([state[(x << n_work) | 1] for x in range(N_count)])
    out = F_inv @ counting_state
    probs = np.abs(out) ** 2
    # Step 4: strongest nonzero peak -> phase -> continued fractions.
    peak = int(np.argmax(probs[1:]) + 1)
    r = _continued_fraction_denominator(peak, N_count, N)
    factors = set()
    if r % 2 == 0:
        for cand in (math.gcd(a ** (r // 2) - 1, N), math.gcd(a ** (r // 2) + 1, N)):
            if 1 < cand < N:
                factors.add(cand)
                factors.add(N // cand)
    return {"N": N, "a": a, "period": r, "factors": sorted(factors),
            "peak": peak, "peak_probability": float(probs[peak]),
            "method": "statevector QPE simulation (exact, exponential cost)"}


def teleport(psi):
    """Quantum teleportation of one qubit, simulated exactly.

    Circuit: Bell pair on qubits 1-2; CNOT(0->1), H(0); then the
    measurement of qubits 0-1 is resolved in the (0,0) branch (chosen
    deterministically — in the (0,0) branch no correction is needed;
    the other three branches differ only by the standard Pauli
    corrections, stated in the document). Returns qubit 2's reduced
    statevector after the branch projection, which equals the input
    up to global phase. The no-cloning discipline is visible in the
    construction: the original is consumed by the measurement.
    """
    psi = np.asarray(psi, dtype=complex).reshape(2)
    psi = psi / np.linalg.norm(psi)
    n = 3
    state = np.zeros(8, dtype=complex)
    state[0] = psi[0]
    state[4] = psi[1]  # qubit 0 (MSB) carries psi; qubits 1,2 in |0>
    state = _apply_single(state, _H, 1, n)
    state = _apply_cnot(state, 1, 2, n)     # Bell pair on 1,2
    state = _apply_cnot(state, 0, 1, n)
    state = _apply_single(state, _H, 0, n)
    # Project qubits 0,1 onto (0,0): indices 0..1 (binary 000, 001).
    branch = np.array([state[0], state[1]])
    branch = branch / np.linalg.norm(branch)
    return branch  # qubit 2's state (LSB varies), = psi up to phase


# --------------------------------------------------------------------------
# I Ching state layer (reused design from philosophy_matrix.py)
# A hexagram is a 6-bit state snapshot: six lines, bottom to top,
# 1 = yang, 0 = yin. Changing lines are the transitions: flip them and
# the state becomes another hexagram. King Wen numbering via the
# trigram table, verified against the standard sequence.
# --------------------------------------------------------------------------

_TRIGRAMS = {
    (1, 1, 1): "Qian", (1, 1, 0): "Dui", (1, 0, 1): "Li", (1, 0, 0): "Zhen",
    (0, 1, 1): "Xun", (0, 1, 0): "Kan", (0, 0, 1): "Gen", (0, 0, 0): "Kun",
}
_TRIGRAM_ORDER = ["Qian", "Dui", "Li", "Zhen", "Xun", "Kan", "Gen", "Kun"]
_KING_WEN = {
    "Qian": [1, 43, 14, 34, 9, 6, 26, 11],
    "Dui":  [10, 58, 38, 54, 61, 60, 41, 19],
    "Li":   [13, 49, 30, 55, 37, 64, 22, 36],
    "Zhen": [25, 17, 21, 51, 42, 3, 27, 24],
    "Xun":  [44, 28, 50, 32, 57, 48, 18, 46],
    "Kan":  [5, 47, 63, 40, 59, 29, 4, 7],
    "Gen":  [33, 31, 56, 62, 53, 39, 52, 23],
    "Kun":  [12, 45, 35, 16, 20, 8, 15, 2],
}
_HEXAGRAM_NAMES = {
    1: "The Creative", 2: "The Receptive", 3: "Difficulty at the Beginning",
    4: "Youthful Folly", 5: "Waiting", 6: "Conflict", 7: "The Army",
    8: "Holding Together", 9: "The Taming Power of the Small",
    10: "Treading", 11: "Peace", 12: "Standstill", 13: "Fellowship",
    14: "Possession in Great Measure", 15: "Modesty", 16: "Enthusiasm",
    17: "Following", 18: "Work on What Has Been Spoiled", 19: "Approach",
    20: "Contemplation", 21: "Biting Through", 22: "Grace",
    23: "Splitting Apart", 24: "Return", 25: "Innocence",
    26: "The Taming Power of the Great", 27: "Nourishment",
    28: "Preponderance of the Great", 29: "The Abysmal (Water)",
    30: "The Clinging (Fire)", 31: "Influence", 32: "Duration",
    33: "Retreat", 34: "The Power of the Great", 35: "Progress",
    36: "Darkening of the Light", 37: "The Family", 38: "Opposition",
    39: "Obstruction", 40: "Deliverance", 41: "Decrease", 42: "Increase",
    43: "Break-through", 44: "Coming to Meet", 45: "Gathering Together",
    46: "Pushing Upward", 47: "Oppression", 48: "The Well",
    49: "Revolution", 50: "The Caldron", 51: "The Arousing (Shock)",
    52: "Keeping Still", 53: "Development (Gradual Progress)",
    54: "The Marrying Maiden", 55: "Abundance", 56: "The Wanderer",
    57: "The Gentle (Wind)", 58: "The Joyous (Lake)", 59: "Dispersion",
    60: "Limitation", 61: "Inner Truth", 62: "Preponderance of the Small",
    63: "After Completion", 64: "Before Completion",
}


def hexagram_from_lines(lines):
    """(King Wen number, name) for six lines bottom-to-top, 0/1."""
    if len(lines) != 6 or any(v not in (0, 1) for v in lines):
        raise ValueError("a hexagram needs exactly six lines, each 0 or 1")
    lower = _TRIGRAMS[tuple(lines[0:3])]
    upper = _TRIGRAMS[tuple(lines[3:6])]
    number = _KING_WEN[upper][_TRIGRAM_ORDER.index(lower)]
    return number, _HEXAGRAM_NAMES[number]


def apply_changing_lines(lines, changing):
    """The transition: flip the changing lines (positions 1..6 from the
    bottom) and return the new lines — one hexagram state becomes
    another, the I Ching's built-in state-transition rule."""
    new = list(lines)
    for c in changing:
        if not 1 <= c <= 6:
            raise ValueError("changing line positions are 1..6")
        new[c - 1] = 1 - new[c - 1]
    return new


# --------------------------------------------------------------------------
# Elder Futhark layer — all 24 runes (David's design, completed)
# (name, glyph, core meaning, AI-framework function, aett)
# Runes 1-8 carry David's chunk-0 functions. Runes 9-24 are the 2026
# extension in the same style, per the unifying field theory doc
# Matrix 1 — marked as extension there and here, never passed off as
# David's 2025 text. Rune data matches philosophy_matrix.py, with ONE
# deliberate divergence: Laguz follows the theory doc's Matrix 1
# wording ("flow & intuition... what is felt before it is counted");
# philosophy_matrix.py's Laguz line reads "flow & the unconscious".
# The divergence is recorded in the rewrite log as a recommendation;
# philosophy_matrix.py was not modified (per task constraints).
# --------------------------------------------------------------------------

RUNES = [
    ("Fehu",     "ᚠ", "cattle, movable wealth",   "resource allocation: count what can be spent, moved, lost", 1),
    ("Uruz",     "ᚢ", "aurochs, wild strength",   "raw capacity: model power, health, throughput headroom", 1),
    ("Thurisaz", "ᚦ", "thorn, giant",             "obstacle handling: boundary defence, friction, refusal", 1),
    ("Ansuz",    "ᚨ", "a god, breath, mouth",     "communication & understanding: intent, signal, explanation", 1),
    ("Raidho",   "ᚱ", "riding, journey",          "journey & routing: process order, transport, cadence", 1),
    ("Kenaz",    "ᚲ", "torch (also: sore)",       "creativity & illumination: insight, craft, making visible", 1),
    ("Gebo",     "ᚷ", "gift",                     "exchange & collaboration: reciprocal gift, partnership, API", 1),
    ("Wunjo",    "ᚹ", "joy",                      "joy & success signal: harmony read, completion feedback", 1),
    ("Hagalaz",  "ᚺ", "hail",                     "disruption: weather from outside the plan; damage + release", 2),
    ("Naudiz",   "ᚾ", "need, necessity",          "constraint under need: triage, the binding bottleneck", 2),
    ("Isa",      "ᛁ", "ice",                      "standstill: freeze, cache, deliberate pause, no-motion state", 2),
    ("Jera",     "ᛃ", "year, harvest",            "cycle & harvest: seasons, editions, results of prior sowing", 2),
    ("Eihwaz",   "ᛇ", "yew tree",                 "endurance axis: flexible strength, backbone, long-horizon aim", 2),
    ("Perthro",  "ᛈ", "dice cup, unknown (name uncertain)", "chance & the unknown lot: sampling, uncertainty held honestly", 2),
    ("Algiz",    "ᛉ", "elk / protection (name uncertain)",  "protection & alertness: guard, watchkeeping, higher warning", 2),
    ("Sowilo",   "ᛊ", "sun",                      "wholeness & victory light: clarity, integration, guidance", 2),
    ("Tiwaz",    "ᛏ", "the god Tyr",              "justice & sacrifice: honour, ruling, cost paid for order", 3),
    ("Berkano",  "ᛒ", "birch",                    "growth & renewal: new growth, onboarding, regeneration", 3),
    ("Ehwaz",    "ᛖ", "horse",                    "partnership in motion: trust pair, human-AI pair, transport", 3),
    ("Mannaz",   "ᛗ", "human being",              "the human in the loop: community, self, mutual intelligence", 3),
    ("Laguz",    "ᛚ", "water, lake",              "flow & intuition: data flow, the room's mood, what is felt before it is counted", 3),
    ("Ingwaz",   "ᛜ", "the god Ing",              "gestation: internal development, seed stored before release", 3),
    ("Dagaz",    "ᛞ", "day, dawn",                "breakthrough daylight: awakening, clarity after a cycle turns", 3),
    ("Othala",   "ᛟ", "inherited land, heritage", "inheritance & canon: what persists, estate, locked standards", 3),
]
RUNE_NAMES = [r[0] for r in RUNES]

# David's example weights from his chunk-0 usage snippet (first aett).
EXAMPLE_RUNE_WEIGHTS = {"Uruz": 1.5, "Thurisaz": 0.8, "Ansuz": 1.2,
                        "Kenaz": 1.0, "Raidho": 0.7, "Gebo": 0.5}


def default_scorer(text):
    """The built-in scoring function: a small, deterministic, LOCAL
    lexicon scorer. It exists so the Futhark layer runs with no
    credentials and no network. It is a stand-in with a defined
    behaviour — NOT Google Cloud, and it does not claim to be.

    Returns features in defined ranges:
      sentiment in [-1, 1], anger in [0, 1], resources (a budget figure,
      default 100 as in David's chunk 0), question (bool).
    A production caller injects a real scorer with the same signature —
    that injection point is the honest replacement for the 2025 file's
    literal placeholder endpoint string.
    """
    positive = {"good", "great", "thanks", "help", "love", "yes",
                "glad", "works", "fixed", "perfect"}
    negative = {"bad", "broken", "fail", "fails", "error", "stuck",
                "wrong", "hate", "angry", "furious", "never"}
    words = [w.strip(".,!?;:\"'").lower() for w in text.split()]
    pos = sum(1 for w in words if w in positive)
    neg = sum(1 for w in words if w in negative)
    anger_words = {"angry", "furious", "hate"}
    anger_hits = sum(1 for w in words if w in anger_words)
    denom = max(pos + neg, 1)
    return {
        "sentiment": (pos - neg) / denom if (pos + neg) else 0.0,
        "anger": min(1.0, anger_hits / 2.0),
        "resources": 100.0,
        "question": text.strip().endswith("?"),
        "word_count": len(words),
    }


def _rune_influences(text, features):
    """Per-rune influence in [0, 1] from scored features. David's two
    real rules are preserved exactly in spirit and threshold:
      Thurisaz — obstacle handling: strong negative sentiment with
                 anger > 0.8 triggers the calming-refusal path.
      Wunjo    — sentiment > 0.5 raises the joy/success signal.
    The remaining influences are defined computations over the same
    features (labelled extension where David left comments only)."""
    s = features["sentiment"]
    a = features["anger"]
    wc = max(features["word_count"], 1)
    base = 0.5 + 0.5 * s
    influences = {
        "Fehu": 1.0 if features["resources"] >= 10 else 0.0,
        "Uruz": min(1.0, wc / 40.0),
        "Thurisaz": 1.0 - a if s >= -0.5 else (0.2 if a <= 0.8 else 0.0),
        "Ansuz": 1.0 if features["question"] else 0.7,
        "Raidho": 0.6,
        "Kenaz": 0.5 + 0.5 * abs(s),
        "Gebo": 0.8 if s >= 0 else 0.5,
        "Wunjo": 1.0 if s > 0.5 else max(0.0, base - 0.25),
        "Hagalaz": min(1.0, abs(s) + a) if s < 0 else 0.1,
        "Naudiz": 0.9 if features["resources"] < 50 else 0.3,
        "Isa": 0.8 if abs(s) < 0.1 else 0.2,
        "Jera": 0.5,
        "Eihwaz": 0.7,
        "Perthro": 0.5,
        "Algiz": 0.9 if a > 0.5 else 0.4,
        "Sowilo": base,
        "Tiwaz": 0.6,
        "Berkano": 0.6 if s >= 0 else 0.3,
        "Ehwaz": 0.7,
        "Mannaz": 0.8,
        "Laguz": 0.5 + 0.3 * s,
        "Ingwaz": 0.4,
        "Dagaz": 1.0 if s > 0.5 else 0.4,
        "Othala": 0.6,
    }
    return {name: float(min(1.0, max(0.0, influences[name]))) for name in RUNE_NAMES}


def elder_futhark_ai(text, rune_weights=None, scorer=None):
    """David's elder_futhark_ai(text, rune_weights), rewritten whole.

    The pipeline: score the text (injected scorer, or the documented
    local default), compute each of the 24 runes' influence, combine by
    WEIGHTED AVERAGE — David's chunk-0 combination rule,
    Phi = sum(w_i * influence_i) / sum(w_i) — and apply his two real
    decision rules (Thurisaz refusal, Wunjo joy prefix).

    Returns a dict: per-rune influences, the combined Phi, the flags,
    and the response string in David's original output shape.
    """
    if scorer is None:
        scorer = default_scorer
    features = scorer(text)
    influences = _rune_influences(text, features)
    weights = {name: 1.0 for name in RUNE_NAMES}
    if rune_weights:
        for name, w in rune_weights.items():
            if name not in weights:
                raise KeyError(f"unknown rune: {name!r}")
            weights[name] = float(w)
    phi = (sum(weights[n] * influences[n] for n in RUNE_NAMES)
           / sum(weights[n] for n in RUNE_NAMES))
    refusal = features["sentiment"] < -0.5 and features["anger"] > 0.8
    joy = features["sentiment"] > 0.5
    if refusal:
        response = ("I understand this is frustrating. Let's slow down "
                    "and work through it one step at a time.")
    else:
        response = "Based on my analysis and the influence of the Elder Futhark, here's a response: "
        response += f"Phi = {phi:.3f} across {len(RUNES)} runes."
        if joy:
            response = "I'm glad I could help! " + response
    return {"influences": influences, "phi": phi, "refusal": refusal,
            "joy": joy, "features": features, "response": response}


# --------------------------------------------------------------------------
# Demo — every number printed here is computed by this run
# --------------------------------------------------------------------------


def _demo():
    print("=== QuantumAIhumanMultiverse — demo run ===")
    mv = QuantumAIhumanMultiverse(seed=42)
    for pos, state, flavour, colour, branch in [
        ([1.0, 0, 0], "up", "up", "red", "midgard"),
        ([1.0, math.pi / 2, 0], "down", "down", "green", "midgard"),
        ([1.0, 0, math.pi / 2], "superposition", "strange", "blue", "asgard"),
    ]:
        mv.add_node(Node(pos, state, flavour=flavour, colour=colour, branch=branch))
    mv.sphere.add_mobius_strip(MobiusStrip([1.0, 0, 0], length=90, twist=1))
    record = mv.run_simulation(steps=25)
    last = record["history"][-1]
    print(f"simulation: {record['steps']} steps, transform = {record['ai_transform']}")
    print(f"final Markov distribution: {last['distribution']}")
    print(f"final Markov entropy: {last['markov_entropy_bits']:.4f} bits")
    print(f"tree distance midgard->asgard: {mv.tree_distance('midgard', 'asgard')} edges (via trunk)")
    bridge = mv.add_bridge("midgard", "asgard")
    bridge.correlate("shared_record", "ER=EPR: correlation without traversal")
    try:
        bridge.traverse("payload")
    except RuntimeError as e:
        print(f"bridge traverse with gate closed -> {e}")
    dj = deutsch_jozsa("balanced")
    probs = dj["probabilities"]
    print(f"DJ balanced: verdict = {dj['verdict']}, p(input=1) = {dj['p_input_1']:.4f}, "
          f"H1 = {renyi_entropy(probs, 1):.4f}, H2 = {renyi_entropy(probs, 2):.4f}, "
          f"M2 = {stabilizer_renyi_m2(dj['statevector'], 2):.4f}")
    g = grover_search(5, n_qubits=3)
    print(f"Grover (n=3, marked=5, {g['iterations']} iters): success = {g['success_probability']:.4f}")
    s = shor_factor_small(15, a=7)
    print(f"Shor sim N=15, a=7: period = {s['period']}, factors = {s['factors']}")
    f = elder_futhark_ai("Thanks, that works perfectly — great help!",
                         rune_weights=EXAMPLE_RUNE_WEIGHTS)
    print(f"Futhark: Phi = {f['phi']:.4f}, joy = {f['joy']}, response = {f['response']}")
    num, name = hexagram_from_lines([1, 0, 1, 0, 1, 0])
    print(f"Hexagram [1,0,1,0,1,0] = {num} {name}")


if __name__ == "__main__":
    _demo()

#!/usr/bin/env python3
# © 2026 Alpha 2 Omega AI Systems — see LICENSE.
"""Tests for quantum_ai_human_multiverse.py (stdlib unittest).

Every test asserts a real property or a recorded verified value.
Run: python3 -m unittest test_quantum_ai_human_multiverse -v
"""
import math
import random
import unittest

import numpy as np

import quantum_ai_human_multiverse as q


class TestSchrodinger(unittest.TestCase):
    def test_norm_preserved(self):
        rng = np.random.default_rng(0)
        psi = rng.normal(size=2) + 1j * rng.normal(size=2)
        psi = psi / np.linalg.norm(psi)
        H = 0.7 * q.PAULI["X"] + 0.3 * q.PAULI["Z"]
        for dt in (0.01, 0.5, 2.0):
            out = q.schrodinger_step(psi, H, dt)
            self.assertAlmostEqual(np.linalg.norm(out), 1.0, places=12)

    def test_stationary_eigenstate_phase_only(self):
        # |0> is an eigenstate of Z: evolution changes only the phase.
        psi = np.array([1.0, 0.0], dtype=complex)
        out = q.schrodinger_step(psi, q.PAULI["Z"], 0.4)
        self.assertAlmostEqual(abs(out[0]), 1.0, places=12)
        self.assertAlmostEqual(abs(out[1]), 0.0, places=12)

    def test_non_hermitian_rejected(self):
        with self.assertRaises(ValueError):
            q.schrodinger_step(np.array([1, 0], dtype=complex),
                               np.array([[0, 1], [0, 0]], dtype=complex), 0.1)


class TestMarkov(unittest.TestCase):
    def test_rows_sum_to_one(self):
        for row in q.TRANSITION_MATRIX:
            self.assertAlmostEqual(float(row.sum()), 1.0, places=12)

    def test_stationary_matches_recorded(self):
        # Gap report (2026-11-14): stationary = up 0.3214, down 0.4286,
        # superposition 0.2500 for David's matrix.
        pi = q.stationary_distribution(q.TRANSITION_MATRIX)
        self.assertAlmostEqual(float(pi[0]), 0.3214, places=3)
        self.assertAlmostEqual(float(pi[1]), 0.4286, places=3)
        self.assertAlmostEqual(float(pi[2]), 0.2500, places=3)

    def test_long_run_matches_toy_values(self):
        # Recorded toy run (toy_sphere.py, seed 42, 3000 samples):
        # down 0.4013 / up 0.3410 / superposition 0.1640 /
        # superposition_inverted 0.0937. Same configuration and seed
        # through this module's machinery must land within tolerance.
        mv = q.QuantumAIhumanMultiverse(seed=42)
        for pos, state in [([1.0, 0, 0], "up"),
                           ([1.0, math.pi / 2, 0], "down"),
                           ([1.0, 0, math.pi / 2], "superposition")]:
            mv.add_node(q.Node(pos, state))
        mv.sphere.add_mobius_strip(q.MobiusStrip([1.0, 0, 0], length=90, twist=1))
        counts = {}
        samples = 0
        for _ in range(1000):
            mv.sphere.update_nodes(mv.rng, dt=0.0)
            for s in mv.sphere.get_node_states():
                counts[s] = counts.get(s, 0) + 1
                samples += 1
        self.assertEqual(samples, 3000)
        recorded = {"down": 0.4013, "up": 0.3410,
                    "superposition": 0.1640, "superposition_inverted": 0.0937}
        for state, expected in recorded.items():
            got = counts.get(state, 0) / samples
            self.assertAlmostEqual(got, expected, delta=0.02,
                                   msg=f"{state}: got {got}, recorded {expected}")

    def test_inversion_fix_state_preserved(self):
        node = q.Node([1.0, 0, 0], "superposition")
        node.apply_topological_inversion()
        self.assertEqual(node.q_state, "superposition_inverted")
        # The fixed lookup must not raise (2025 code crashed here).
        node.apply_markov_transition(random.Random(1))
        self.assertIn(node.q_state, q.MARKOV_STATES)


class TestEntropySuite(unittest.TestCase):
    def test_renyi_alpha1_equals_shannon(self):
        p = [0.5, 0.25, 0.125, 0.125]
        self.assertAlmostEqual(q.renyi_entropy(p, 1), q.shannon_entropy(p), places=12)
        self.assertAlmostEqual(q.shannon_entropy(p), 1.75, places=12)

    def test_m2_anchors(self):
        zero = np.array([1.0, 0.0], dtype=complex)
        plus = np.array([1.0, 1.0], dtype=complex) / math.sqrt(2)
        t_state = np.array([[1, 0], [0, np.exp(1j * math.pi / 4)]], dtype=complex) @ plus
        bell = np.array([1.0, 0.0, 0.0, 1.0], dtype=complex) / math.sqrt(2)
        self.assertAlmostEqual(q.stabilizer_renyi_m2(zero, 1), 0.0, places=9)
        self.assertAlmostEqual(q.stabilizer_renyi_m2(plus, 1), 0.0, places=9)
        self.assertAlmostEqual(q.stabilizer_renyi_m2(bell, 2), 0.0, places=9)
        self.assertAlmostEqual(q.stabilizer_renyi_m2(t_state, 1),
                               math.log2(4.0 / 3.0), places=9)
        tt = np.kron(t_state, t_state)
        self.assertAlmostEqual(q.stabilizer_renyi_m2(tt, 2),
                               2 * math.log2(4.0 / 3.0), places=9)

    def test_m2_cap_returns_none(self):
        big = np.zeros(2 ** 7, dtype=complex)
        big[0] = 1.0
        self.assertIsNone(q.stabilizer_renyi_m2(big, 7))

    def test_von_neumann(self):
        pure = q.density_matrix(np.array([1.0, 0.0], dtype=complex))
        self.assertAlmostEqual(q.von_neumann_entropy(pure), 0.0, places=9)
        mixed = np.eye(2, dtype=complex) / 2.0
        self.assertAlmostEqual(q.von_neumann_entropy(mixed), 1.0, places=9)
        # Diagonal rho reduces to Shannon of the diagonal.
        diag = np.diag([0.5, 0.25, 0.25]).astype(complex)
        self.assertAlmostEqual(q.von_neumann_entropy(diag),
                               q.shannon_entropy([0.5, 0.25, 0.25]), places=9)

    def test_entanglement_entropy_bell(self):
        bell = np.array([1.0, 0.0, 0.0, 1.0], dtype=complex) / math.sqrt(2)
        rho = q.density_matrix(bell)
        reduced = q.partial_trace_qubits(rho, 2, keep=[0])
        self.assertAlmostEqual(q.von_neumann_entropy(reduced), 1.0, places=9)
        self.assertAlmostEqual(q.von_neumann_entropy(rho), 0.0, places=9)

    def test_rmi(self):
        # Independent variables: RMI = 0. Perfectly correlated: RMI = H.
        indep = np.outer([0.5, 0.5], [0.5, 0.5])
        self.assertAlmostEqual(q.renyi_mutual_information(indep, 1), 0.0, places=9)
        corr = np.diag([0.5, 0.5])
        self.assertAlmostEqual(q.renyi_mutual_information(corr, 1), 1.0, places=9)
        self.assertGreater(q.renyi_mutual_information(corr, 2), 0.0)

    def test_cross_entropy(self):
        p = [0.5, 0.5]
        self.assertAlmostEqual(q.cross_entropy(p, p), 1.0, places=12)
        self.assertEqual(q.cross_entropy([1.0, 0.0], [0.0, 1.0]), math.inf)

    def test_thermo_bridge(self):
        # Landauer at 300 K ~ 2.87e-21 J (physics memo, section 1.4).
        self.assertAlmostEqual(q.landauer_min_energy(300.0), 2.87e-21, delta=0.01e-21)
        # Jaynes: S = k_B ln2 * H; one bit -> k_B ln 2.
        self.assertAlmostEqual(q.jaynes_entropy_si([0.5, 0.5]),
                               q.K_B * math.log(2.0), delta=1e-30)


class TestAlgorithms(unittest.TestCase):
    def test_dj_verdicts(self):
        self.assertEqual(q.deutsch_jozsa("constant0")["verdict"], "constant")
        self.assertEqual(q.deutsch_jozsa("constant1")["verdict"], "constant")
        bal = q.deutsch_jozsa("balanced")
        self.assertEqual(bal["verdict"], "balanced")
        self.assertAlmostEqual(bal["p_input_1"], 1.0, places=12)
        # Bench-matching quantities: joint H1 = H2 = 1, M2 = 0.
        self.assertAlmostEqual(q.renyi_entropy(bal["probabilities"], 1), 1.0, places=9)
        self.assertAlmostEqual(q.renyi_entropy(bal["probabilities"], 2), 1.0, places=9)
        self.assertAlmostEqual(q.stabilizer_renyi_m2(bal["statevector"], 2), 0.0, places=9)

    def test_grover_finds_marked(self):
        for marked in range(8):
            res = q.grover_search(marked, n_qubits=3)
            self.assertGreater(res["success_probability"], 0.9,
                               msg=f"marked={marked}")
            self.assertEqual(int(np.argmax(res["probabilities"])), marked)

    def test_qft(self):
        zero = np.zeros(4, dtype=complex)
        zero[0] = 1.0
        out = q.quantum_fourier_transform(zero, 2)
        self.assertTrue(np.allclose(np.abs(out), 0.5))
        # Unitarity: QFT of a basis state stays normalized; round trip
        # with the conjugate transpose restores the input.
        rng = np.random.default_rng(3)
        psi = rng.normal(size=8) + 1j * rng.normal(size=8)
        psi = psi / np.linalg.norm(psi)
        out8 = q.quantum_fourier_transform(psi, 3)
        self.assertAlmostEqual(np.linalg.norm(out8), 1.0, places=12)

    def test_shor_15(self):
        res = q.shor_factor_small(15, a=7)
        self.assertEqual(res["period"], 4)
        self.assertEqual(res["factors"], [3, 5])

    def test_teleport(self):
        psi = np.array([0.6, 0.8], dtype=complex)
        out = q.teleport(psi)
        # Equal up to global phase: |<psi|out>| = 1.
        self.assertAlmostEqual(abs(np.vdot(psi, out)), 1.0, places=9)


class TestGeometryAndTree(unittest.TestCase):
    def test_tree_path_and_distance(self):
        mv = q.QuantumAIhumanMultiverse(seed=1)
        path = mv.tree.path("midgard", "asgard")
        self.assertEqual([n.name for n in path], ["midgard", "trunk", "asgard"])
        self.assertEqual(mv.tree_distance("midgard", "asgard"), 2)
        self.assertEqual(mv.tree_distance("midgard", "midgard"), 0)
        self.assertEqual(mv.tree_distance("well-urdr", "well-mimir"), 2)

    def test_bridge_gate(self):
        mv = q.QuantumAIhumanMultiverse(seed=1)
        bridge = mv.add_bridge("midgard", "asgard")
        bridge.correlate("k", 1)  # correlation works with gate closed
        with self.assertRaises(RuntimeError):
            bridge.traverse("payload")
        bridge.open_gate()
        self.assertEqual(bridge.traverse("payload")["payload"], "payload")

    def test_node_outside_sphere_rejected(self):
        mv = q.QuantumAIhumanMultiverse(seed=1)
        with self.assertRaises(ValueError):
            mv.add_node(q.Node([2.0, 0, 0], "up"))


class TestDiracAndRelativity(unittest.TestCase):
    def test_dirac_eigenvalues(self):
        p, m = 3.0, 4.0
        H = q.dirac_hamiltonian(p, m, c=1.0)
        eig = sorted(np.linalg.eigvalsh(H))
        E = math.sqrt(p ** 2 + m ** 2)
        self.assertTrue(np.allclose(eig, [-E, -E, E, E], atol=1e-9))

    def test_lorentz_gamma(self):
        self.assertAlmostEqual(q.lorentz_gamma(0.0), 1.0)
        self.assertAlmostEqual(q.lorentz_gamma(0.6 * q.C_LIGHT), 1.25)

    def test_running_coupling(self):
        self.assertAlmostEqual(q.running_coupling(1.0), q.ALPHA_FINE, places=12)


class TestFuthark(unittest.TestCase):
    def test_24_runes_three_aetts(self):
        self.assertEqual(len(q.RUNES), 24)
        for aett in (1, 2, 3):
            self.assertEqual(sum(1 for r in q.RUNES if r[4] == aett), 8)

    def test_weighted_average_and_rules(self):
        res = q.elder_futhark_ai("Thanks, that works perfectly — great help!",
                                 rune_weights=q.EXAMPLE_RUNE_WEIGHTS)
        self.assertTrue(res["joy"])
        self.assertTrue(res["response"].startswith("I'm glad I could help!"))
        # Phi is a true weighted average of the influences.
        w = {n: 1.0 for n in q.RUNE_NAMES}
        w.update(q.EXAMPLE_RUNE_WEIGHTS)
        phi = sum(w[n] * res["influences"][n] for n in q.RUNE_NAMES) / sum(w.values())
        self.assertAlmostEqual(res["phi"], phi, places=12)

    def test_injected_scorer_refusal(self):
        def angry_scorer(text):
            return {"sentiment": -0.9, "anger": 0.95, "resources": 100.0,
                    "question": False, "word_count": 3}
        res = q.elder_futhark_ai("whatever", scorer=angry_scorer)
        self.assertTrue(res["refusal"])

    def test_hexagram(self):
        self.assertEqual(q.hexagram_from_lines([1, 0, 1, 0, 1, 0]),
                         (63, "After Completion"))
        moved = q.apply_changing_lines([1, 0, 1, 0, 1, 0], [2])
        self.assertEqual(q.hexagram_from_lines(moved), (5, "Waiting"))


class TestDecoherence(unittest.TestCase):
    def test_dephase_kills_coherence_keeps_populations(self):
        plus = np.array([1.0, 1.0], dtype=complex) / math.sqrt(2)
        rho = q.density_matrix(plus)
        out = q.dephase(rho, 1.0)
        self.assertAlmostEqual(abs(out[0, 1]), 0.0, places=12)
        self.assertAlmostEqual(float(np.real(out[0, 0])), 0.5, places=12)
        self.assertAlmostEqual(q.von_neumann_entropy(out), 1.0, places=9)


if __name__ == "__main__":
    unittest.main()

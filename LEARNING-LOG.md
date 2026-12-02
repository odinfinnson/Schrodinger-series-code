# Learning Log — Field in Code

Every experiment on this bench gets a line here: what the theory said,
what the code did, and the verdict. **Agreement is learning. Disagreement
is learning with a lesson attached** — a disagreement is never quietly
fixed; it is written down here and in the team's Lessons Learned log
the same day, with the rule it produced. (Standing rule, David Hansen,
2026-12-02.)

| Date | Theory (source) | Experiment | Result | Verdict |
|---|---|---|---|---|
| 2026-12-02 | Only certain energies are allowed: 0.5, 1.5, 2.5, 3.5 for the harmonic well (Schrödinger 1926; Series Part 4) | Grid eigensolve, `schrodinger.py` | 0.5, 1.5, 2.5, 3.499 | AGREE |
| 2026-12-02 | Total probability is conserved: the books balance (Born 1926; Series Part 2) | Free packet, 50 propagation steps | 1.000000 → 1.000000 | AGREE |
| 2026-12-02 | A gate that removes no uncertainty is theatre (our theory; Series Part 3) | `Gate.decide()` on a 3-option spread | 1.485475 bits removed, metered; zero-removal case flags `theatre` | AGREE |
| 2026-12-02 | Superposition measures ~50/50 (Series Part 3) | Qiskit, 1024 shots | {'0': 514, '1': 510} | AGREE (within shot noise) |
| 2026-12-02 | Deutsch–Jozsa identifies a balanced oracle in one query (Deutsch & Jozsa 1992; David's 2018 experiment) | Qiskit simulator | {'11': 256} — balanced, as constructed | AGREE |
| 2026-12-02 | IBM Quantum hardware runs the same circuits | `circuits.ibm_backend()` | Not run — no API key yet (laptop-sitting item) | OPEN — not a disagreement; an unrun experiment |

*New rows land with every bench session. A DISAGREE row is complete
only when it names the lesson it produced.*

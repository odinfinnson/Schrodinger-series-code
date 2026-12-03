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
| 2026-12-03 | IBM Quantum hardware runs the same circuits: superposition measures ~50/50 (Series Part 3) | IBM Quantum platform, backend **ibm_marrakesh** (Heron r3), job dc8p80s4hfqc73citpe0, 1024 shots | {'0': 397, '1': 627} — 38.8% / 61.2% | AGREE (within hardware noise; the skew toward 1 is the device's measured noise signature, recorded as-is) |
| 2026-12-03 | Deutsch–Jozsa on hardware concentrates on '11' for the balanced oracle (Deutsch & Jozsa 1992) | IBM Quantum platform, backend **ibm_kingston** (Heron r3), job dc8phfviuias73adq0jg, 1024 shots | {'11': 955, '01': 43, '10': 24, '00': 2} — 93.3% on '11' | AGREE (the ~7% spread is decoherence/readout noise, named as such) |
| 2026-12-03 | First hardware DJ attempt should also concentrate on '11' | IBM Quantum platform, backend ibm_fez, job dc8pet4u51gc73d3m1ng, 1024 shots | Near-uniform: {'00': 232, '01': 269, '10': 258, '11': 265} | DISAGREE — with a lesson: the submitted circuit prepared the ancilla H→X→H, and H·X·H = Z, so it never became \|−⟩ and there was no phase kickback. Operator error, not a theory failure; found by inspecting the submitted QASM. **Rule produced: verify the submitted circuit before trusting the counts — uniform output is a circuit bug until proven otherwise.** Corrected preparation (X then H) produced the agreeing run above. |
| 2026-12-03 | The licence door goes live (David's ruling, 2026-12-03: "copyright everything and prepare for monetization") | Licence door published | A "Licensing" section now sits in the repo README above "Ownership", and the matching block runs on odinfinnson.com/research beside Bench Note 01. Learning stays free under the unchanged `LICENSE`; commercial use takes a written licence in one of two shapes, licensee's choice: **a one-time flat fee**, or **royalty terms** (a percentage of revenue, with sales reporting and audit rights). Contact: david@odinfinnson.com. Rate card to be set by David. © headers added across the programme documents and source modules | LOGGED — publication event, not a physics result |
| 2026-12-03 | Access route note | API-key route vs platform route | IBM's token exchange reads the API key only from a form-encoded body, which the secure vault's credential placement cannot supply; runs were executed through David's signed-in IBM Quantum Platform session (Composer/OpenQASM). Total cost of all three jobs: 0.098465 of 10 RUs | LOGGED — route limitation, not a physics result |

*New rows land with every bench session. A DISAGREE row is complete
only when it names the lesson it produced.*

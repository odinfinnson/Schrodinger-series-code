# Copyright (c) 2026 Alpha 2 Omega AI Systems (David Hansen). All rights reserved.
# Companion code to the Schrödinger Series — see LICENSE.
"""Addendum LITE to HARDWARE-RUN-PACKAGE-2026-12-04.md — a lighter
Kingston build of the same Poisson circuit.

## Why this file exists

Run 1 did not submit on 2026-12-04: with the build of record loaded
(10,357 operations), the IBM Composer page saturates — the run
dialog's QPU list failed to load on every attempt (0/4, against 3/3
with light circuits) and automated clicks time out
(HARDWARE-RUN-PACKAGE-ADDENDUM-1517.md, "Run 1 status"). David
approved the lighter-equivalent route the same day: re-transpile the
**same logical circuit** for a lighter Kingston layout, verified to
the same standard, so the page has less to carry. This addendum is
that build. **Nothing has been submitted. No RU was spent.**

`poisson_kingston_transpiled.qasm` remains the build of record and
is untouched (124,048 bytes, mtime 2026-12-04 17:58, md5
a78563f696ffeeb2217c1f49b1a24cb3). The LITE file is an alternative
submission form for the same job — same backend (ibm_kingston),
same 4,096 shots, same §4 logging sheet and decode.

## What changed — layout/seed search only

Same source circuit (`QuantumPoisson().circuit([1, 1, 1, 1])` with
all 8 qubits measured, exactly as exported in
`poisson_hardware.qasm`), same target (FakeKingston snapshot), same
optimisation level 3, sabre routing throughout. The only thing that
varied was the transpiler's layout/seed choice, swept over **87
configurations**: layout methods trivial / dense / sabre named
explicitly (47 configs) and the default opt-3 preset path — sabre
layout and routing as the preset configures them, the path the build
of record used (40 seeds). Winner, minimising CZ count then depth:

**default preset path, transpiler seed 137** (the build of record
used seed 20261204 on the same path).

| Quantity | Build of record (seed 20261204) | LITE (seed 137) | Δ |
|---|---|---|---|
| CZ gates | 2,174 | **2,140** | −34 (−1.6%) |
| Depth | 5,575 | **5,503** | −72 (−1.3%) |
| Total ops | 10,357 | **10,267** | −90 (−0.9%) |
| File size | 124,048 B (121.1 KiB) | **122,921 B (120.0 KiB)** | −1,127 B (−0.9%) |

LITE operation counts on reload: sx 4,814 · rz 3,203 · cz 2,140 ·
x 102 · measure 8. (No `id` gates survived; the set is a subset of
the basis either way.)

**Named plainly, because the paper will ask:** the win is real but
small. The CZ budget is dominated by the logical circuit's own
two-qubit content — the multi-controlled-rotation decompositions —
not by routing; layout and seed search only move the routing slice,
and across all 87 configurations CZ ranged only 2,140–2,945 (sabre
family 2,140–2,212; dense ~2,563–2,583; trivial ~2,904–2,945). The
§2 noise expectation is therefore essentially unchanged: error-free
traversal at a representative 0.3% CZ error is (1 − 0.003)^2140 ≈
0.16%, against 0.15% for the build of record. The hardware readout
will still be a noise-dominated echo. LITE's gain is submission
practicality — a lighter page for the Composer — not physics.

## Verification — basis

In the transpiled circuit object **and** in a reload of the
exported file: the instruction set is {cz, rz, sx, x} + measure, a
subset of {cz, id, rz, sx, x} + measure. There is no `rzz` anywhere
— the string does not occur in the file. Reloaded figures reproduce
exactly: depth 5,503, 10,267 ops, 2,140 CZ.

## Verification — correctness

Same method as the build of record's verification (addendum 1517):
exact Aer statevector of the transpiled circuit, measurements
stripped, its 8 active physical qubits {0, 1, 2, 3, 4, 5, 16, 23}
(the same set as the build of record) compressed to 8 wires, the
logical frame recovered through the final layout — here logical
qubit → compressed wire **[3, 4, 6, 5, 2, 7, 1, 0]**. The identical
pipeline run on the build of record first reproduced its published
figures exactly (P(ancilla = 1) 0.8230150898, slice 0.8214864227,
leak 1.5286671e-03, wire map [6, 3, 7, 2, 4, 1, 5, 0]) — the
pipeline is the same one, then the LITE file went through it:

| Quantity | LITE (Kingston) | Module reference | Agreement |
|---|---|---|---|
| P(ancilla = 1) | 0.8230150898 | 0.8230150898 | identical to 10 dp printed |
| Solution slice (anc = 1, phase = 00000) | 0.8214864227 | (slice + leak = P above) | identical to the build of record's slice |
| Phase-register leak (anc = 1, phase ≠ 0) | 0.0015286671 | 0.0015286671 | identical |
| Postselected distribution | [0.153579, 0.346421, 0.346421, 0.153579] | same | L1 = 2.3e-15, fidelity 1.000000000000 |
| Postselected state fidelity vs the classical (2, 3, 3, 2) direction | 0.99999966 | 0.99999966 (the module's own figure) | identical |

Counts cross-check (Aer, 32,768 shots, seed 20261204, compressed
circuit with the §4 decode applied): solution-slice fraction
**0.82083** against the exact 0.82149 — 0.31σ at σ ≈ 0.0021, inside
shot noise; ancilla = 1 fraction 0.82236; postselected distribution
L1 = 0.0081 against the exact distribution at 26,897 kept shots —
the same sampling-scatter class as the build of record's
cross-check (0.0088).

## Decode — how the counts must be read

The layout permutation is baked into the file's own measurement
lines, exactly as in the build of record, so **the package §4
decode applies unchanged**: count strings read
`anc phase4 phase3 phase2 phase1 phase0 sys1 sys0`, read as-is,
with the simulator references unchanged (solution slice 0.8230 by
the module's P(success) convention / 0.82149 exact slice; noise-model
expectation ≈ 0.054). For the record, the LITE file's measurement
lines are:

    out[0] = measure $3;    out[1] = measure $4;
    out[2] = measure $16;   out[3] = measure $5;
    out[4] = measure $2;    out[5] = measure $23;
    out[6] = measure $1;    out[7] = measure $0;

i.e. the final layout places logical qubit 0 on physical 3, 1 on 4,
2 on 16, 3 on 5, 4 on 2, 5 on 23, 6 on 1, and the ancilla (logical
7) on physical 0. If the LITE file is the one submitted, the job's
logging-sheet entry names `poisson_kingston_transpiled_LITE.qasm`
as `circuit_file` — the two forms are never to be confused in the
record.

## Status

Built and verified 2026-12-04 (Qiskit 2.6.2, FakeKingston
snapshot). **Not submitted; no RU spent.** Submission remains
David's, at the laptop sitting (checklist Job 3) or by his word —
and if the lighter page carries where the heavy one starved, from
whatever browser he chooses.

## Retry outcome (2026-12-04)

The LITE file was retried in the cloud browser the same day, in
three independent fresh Composer tabs. In each tab the file
uploaded and verified correctly — but clicking "Set up and run"
never completed and the run dialog never opened, even after the
page was left to settle for over two minutes before clicking.
Conclusion, now evidenced: **the failure is in the Composer
page's run-dialog step with a ~10k-operation circuit loaded, not
the circuit's size** — the LITE build is only 1.6% lighter than
the build of record (10,267 ops, 2,140 CZ, verified identical),
and the diet was not the lever. No job was submitted (the
workloads list still shows exactly 6 jobs, the latest being
Run 2, dc9g0rg6hquc73a5vj00), no RU was spent, and the balance
is unchanged at 9.780599 RU. Run 1 remains PARKED for the laptop
sitting (checklist Job 3), where the LITE file may be tried first
on the desktop; the trial expires ~2026-12-08.
"""

## Script-route connection diagnosis (2026-12-04)

The laptop script route (`submit_poisson_run1.py`, Qiskit Runtime
from David's laptop) failed repeatedly at the connection step with
IBM's message "Unable to retrieve instances. Please check that you
are using a valid API token." A bench read of qiskit-ibm-runtime
0.52.1 (the version installed on the laptop) establishes what that
message actually means:

- **Both channels are the same path.** `ibm_quantum_platform` and
  `ibm_cloud` both resolve to the one IBM Cloud code path in this
  version — the script's two-channel fallback was never two
  independent routes, so a failure "on both channels" is one
  failure seen twice, not corroboration.
- **The error is a blanket re-label.** Any failure in the Global
  Search instance lookup — IAM 401/403, a Global Search 403, an
  SSL/TLS or DNS failure — is re-labelled "Unable to retrieve
  instances," with the real underlying error chained as `__cause__`
  on the raised exception. The original script printed only the
  re-labelled message, so the true cause was never visible. The
  message is therefore **not evidence about the credential**: it
  fires identically for network and permission failures that have
  nothing to do with the key.
- **A real defect in our own script, found and fixed.** The script
  passed the pasted API key to `QiskitRuntimeService` **unstripped**
  (the CRN input was stripped; the key was not). Clipboard
  whitespace around a pasted key would silently corrupt an
  otherwise valid key. Fixed 2026-12-04: the `getpass` result is
  now `.strip()`ed, matching the CRN handling.
- **Full-traceback reporting is now in the script.** Each channel
  failure is captured with `traceback.format_exception(...)`
  (which includes the chained `__cause__`), printed in full to the
  console, stored per channel in `result["connect_errors"]` in
  `poisson_run1_result.json`, and the final RuntimeError message
  carries the last line of each channel's traceback. Repaired
  script verified byte-identical on the VM and the laptop
  (5,684 bytes, SHA-256
  021de71e68cd36b55e42b22967502a4e9c3d80220571918936f473101cea3014)
  and py_compile-clean in both environments.
- **The next run is diagnostic.** Its `connect_errors` will name
  the true cause. Candidates: IAM 401 (key genuinely rejected),
  Global Search 403 (key valid but not entitled to the lookup),
  TLS/SSL failure on the laptop's network path, or an account
  mismatch (key and instance under different accounts). Until that
  traceback is read, no further conclusion about the key is drawn.
- One further lever exists — `QISKIT_FUNCTIONS_EXPERIMENTAL=1` —
  noted here as a diagnostic-only possibility. **NOT applied.**

Status: repaired script in place on the laptop; **David has not
yet been asked to re-run.** No job submitted by this work; no RU
spent.

## Root cause proven (2026-12-04)

The diagnostic run's full tracebacks settled the question the
blanket error had been hiding.

- **What IBM actually answered.** On both channels
  (`ibm_quantum_platform` and `ibm_cloud`), the tracebacks are
  identical: the IAM token exchange itself was reached and
  rejected the presented credential with an **ApiException,
  HTTP 400 — "Provided API key could not be found."** That is
  IAM saying the key string it received is not an API key it
  knows at all — not an expired key, not a wrong-account key.
- **The instance value was also wrong.** The traceback passes
  through `_get_crn_from_instance_name` — the library treated
  the supplied instance string as an instance **name** to be
  resolved, i.e. it was not recognized as a CRN (a genuine CRN
  takes the direct path). The instance lookup
  (`list_instances`) was therefore attempted against a bad
  token and surfaced as the familiar blanket
  `InvalidAccountError: 'Unable to retrieve instances...'`.
- **What was never reached.** Network, TLS, and Global Search
  entitlement were never the issue — the failure happened at
  the IAM token exchange, before any of them. The earlier
  candidate causes (TLS/SSL failure, Global Search 403,
  account mismatch) are ruled out by the traceback.
- **Conclusion.** The pasted values themselves were wrong —
  crossed or truncated in the clipboard shuffle between the
  browser, Notepad, and the terminal (this sitting had already
  caught the CRN sitting in the clipboard where the key
  belonged, and the key field left unstripped in v1 of the
  script). It was not the key's validity, not the account, not
  the script's connection logic, and not the network. Several
  fresh keys were burned against a message that was never
  about them.
- **Script v3 response (applied 2026-12-04).**
  - The instance CRN is **hardcoded** as a module-level
    constant (`INSTANCE_CRN`) — it is a public identifier that
    appears in platform URLs, not a secret. The CRN prompt is
    removed entirely; the script prints the CRN at startup so
    it can be eyeballed. One of the two error-prone pastes no
    longer exists.
  - **Key shape guards** run after the (stripped) getpass read,
    before any connection attempt: a value starting with
    `crn:` is rejected with a plain message naming the mix-up;
    a value shorter than 30 characters is rejected with its
    length reported; otherwise the script prints only
    "API key received: N characters." No part of the key is
    ever printed. A guard rejection writes the result JSON
    with that message as the error and exits without
    connecting.
  - Everything else is unchanged from the repaired script:
    `.strip()` on the key, full-traceback `connect_errors`,
    same channels/order/kwargs, same circuit load, submission,
    polling, and result fields.
  - Verified: v3 script py_compile-clean on the VM and in the
    laptop venv; byte-identical on both (6,797 bytes, SHA-256
    b65700e8e566a3bba1fd4ecfefd8bdb06eafc866e7457e046b3ba3a0462f9658);
    both guards exercised in a scratch run (CRN-as-key and an
    11-character key each produced their message, wrote the
    JSON, and exited without connecting).

Status: v3 script in place on the laptop; **David has not yet
been asked to re-run.** No job submitted by this work; no RU
spent.

## Script v4 — key via file (2026-12-04)

- **Why v3's input mechanism had to go.** In David's Dec 4
  sitting the clipboard was proven good — pasting the key into
  Notepad showed the whole string — yet pasting at the script's
  hidden `getpass` prompt delivered **one character** (the v3
  length guard caught it and reported the count), and other
  pastes landed crossed. Python `getpass` on Windows reads
  char-by-char via `msvcrt`; console pastes truncate. The
  prompt is the fault surface, so v4 removes terminal pasting
  of the key entirely.
- **The v4 design.** The key travels via a file:
  - The script looks for `key.txt` in its own folder (and
    accepts `key.txt.txt`, the Notepad double-extension trap).
    If neither exists it prints plain instructions — paste the
    key into Notepad, save it as `key.txt` in the script's
    folder, run again — writes that as the result error, and
    exits without connecting.
  - **The key is selected from the note, not read raw.**
    David's note holds the whole sitting in one document —
    several key attempts, the CRN, labels — so the parser reads
    line by line, strips each line, and treats a line as a
    candidate only if it is one unbroken token of letters and
    numbers (`^[A-Za-z0-9]+$`) of length 30–60. CRN lines
    contain ':' and '-', labels contain spaces; neither can
    match. Exactly one candidate → it is used. Several → the
    **last** one is used (new keys are appended at the end of
    the note). Zero → a plain message ("No line in key.txt
    looks like an API key — it should be one unbroken line of
    letters and numbers, about 44 characters, with no dashes
    or labels on the same line."), written as the result error,
    exit without connecting. Selection is reported by line
    number and length only — never by value. The v3 crn:/
    too-short guards are superseded: a `crn:` line simply
    never matches the selector.
  - **Hygiene:** once the key file has been read — pass or
    fail, on every path — the `finally` block that writes the
    result JSON also overwrites the file that was read with
    zero bytes and prints "<name> cleared."
  - Everything else is unchanged from v3: `INSTANCE_CRN`
    hardcoded, channels/order/kwargs, `.strip()` discipline
    where it still applies, full-traceback `connect_errors`,
    circuit load, SamplerV2 at 4096 shots on `ibm_kingston`,
    polling, and all result fields.
- **Verification (2026-12-04).** v4 py_compile-clean on the VM
  and in the laptop venv; byte-identical on both (8,815 bytes,
  SHA-256 3f79d8a63df5c327625f62fa2341be200b334fafed89e8f9dbd2ae36bec70e33).
  Scratch tests in a temp copy (never the real folder):
  (a) no key file → instructions printed, result error written,
  clean exit, no connection; (b) single clean 44-char key →
  "API key found on line 1: 44 characters.", circuit loaded,
  connection attempted and failed on the IAM ApiException path
  (HTTP 400, "Provided API key could not be found" — the dummy
  key fully presented, as expected), file wiped; (c2) messy
  note — label line, a `crn:...` line, a dashed UUID line, an
  11-char line, then a 44-char line last → line 5 selected and
  reported by number and length, connection attempted, file
  wiped; (c3) two candidate lines → the last was chosen, with
  the count and chosen line reported; (z) zero candidates →
  the plain message verbatim, result error, exit, file wiped.

Status: v4 script in place on the laptop; **David has not yet
been asked to re-run.** No job submitted by this work; no RU
spent.

---

## Run 1 — COMPLETE (2026-12-04)

Submitted from David's laptop via the Qiskit Runtime script route
(`submit_poisson_run1.py` v4 — the key staged in `key.txt` and
selected from the note by shape, the CRN hardcoded; the Composer
route never opened its run dialog for this circuit class). The
LITE file is the circuit that was submitted, so per this
addendum's naming rule the logging entry names
`poisson_kingston_transpiled_LITE.qasm` as `circuit_file`.

| Field | Value |
|---|---|
| Job | dc9ju706hquc73a66o1g |
| Backend | ibm_kingston |
| Shots | 4,096 |
| Submitted → completed (UTC) | 2026-12-04T22:30:51.707891+00:00 → 2026-12-04T22:31:12.896629+00:00 (21 s end to end) |
| Usage as recorded | 4 — the value the script captured from `job.usage()`, i.e. seconds. The per-job RU figure awaits a platform balance read (F-2 discipline: no RU number is reconstructed here; the balance before this run was 9.780599 RU) |
| Result file | `poisson_run1_result.json` (this folder, copied from the laptop) |
| Counts | All 256 bitstrings observed; the counts sum to 4,096 ✓ (F-1 satisfied) |

Full counts (every bitstring, verbatim from the result file):

{"01010001": 20, "00110100": 30, "00100010": 21, "10110011": 18, "00111100": 21, "00100111": 16, "11111000": 9, "00110010": 21, "10010111": 23, "01100111": 12, "11000011": 20, "00000000": 21, "00001110": 27, "10111000": 19, "01110100": 14, "10110111": 24, "10101100": 21, "01111101": 14, "00111110": 20, "01110101": 17, "11101100": 9, "10100100": 28, "00001010": 15, "00110001": 18, "00100001": 23, "01011111": 11, "01001101": 11, "00011101": 14, "10000101": 20, "10011001": 16, "11001101": 12, "11111011": 13, "10101110": 19, "11000001": 18, "00000010": 27, "01000110": 16, "10110001": 26, "10011010": 28, "00000011": 21, "00110000": 24, "11010100": 11, "00000100": 19, "00111111": 16, "00000111": 18, "01110111": 13, "10110110": 22, "11100111": 17, "10110100": 24, "10101011": 19, "00010010": 21, "01010100": 16, "01011110": 18, "00000110": 26, "00101111": 15, "00001000": 15, "01010000": 17, "11101000": 16, "10110010": 22, "11001010": 11, "00001100": 23, "01100011": 17, "10111001": 12, "00100110": 19, "10010100": 24, "10010101": 17, "10100110": 17, "11011000": 5, "01001100": 15, "10011110": 23, "11001001": 10, "00010100": 22, "01010110": 20, "10111010": 22, "11110111": 18, "11101011": 15, "01010011": 12, "01100001": 10, "00111010": 21, "01010101": 16, "10110101": 23, "01011100": 16, "00001111": 19, "11111111": 12, "11110110": 12, "01111011": 14, "10010011": 13, "01111001": 17, "00101100": 21, "00101010": 26, "00010101": 22, "00001001": 12, "10101111": 17, "10001001": 15, "10111110": 19, "01100100": 19, "01101111": 10, "10000001": 21, "00001101": 17, "10010000": 20, "00101011": 23, "11010110": 18, "11010011": 16, "01111100": 12, "00111001": 21, "10111111": 20, "00011110": 22, "01000011": 12, "01000000": 10, "10100001": 13, "11010111": 13, "01101000": 13, "10001011": 20, "10000110": 20, "00100000": 18, "00110101": 25, "11010010": 13, "01000001": 14, "11001110": 9, "00010000": 19, "00110111": 18, "00111000": 21, "11000101": 21, "01100010": 21, "01001110": 12, "10001110": 20, "10001111": 12, "00011010": 18, "01111111": 14, "11111010": 11, "11111101": 10, "00110011": 22, "00011111": 13, "11001000": 6, "11010101": 9, "11011010": 15, "10000100": 22, "00100100": 25, "11100010": 10, "00111101": 9, "00011100": 18, "01110011": 16, "11000100": 14, "01000111": 18, "00011000": 23, "11100101": 13, "01000010": 10, "11010001": 8, "01011011": 13, "11100100": 12, "01101110": 15, "10010010": 23, "11110100": 15, "10100111": 25, "10100010": 21, "11011100": 6, "10111011": 15, "00011011": 13, "10101000": 19, "01110010": 14, "01011010": 13, "00000101": 19, "11111100": 14, "10100011": 17, "10001101": 8, "01111110": 14, "11100011": 15, "00010001": 24, "01100101": 14, "10001100": 15, "00010011": 13, "10011101": 25, "10000011": 15, "01111000": 16, "10000010": 29, "01111010": 15, "10000000": 16, "00110110": 23, "10011011": 15, "01001011": 16, "01101010": 15, "01110000": 15, "11110010": 26, "11011110": 13, "10011111": 20, "00101101": 11, "00011001": 18, "11011101": 6, "11000110": 14, "00001011": 17, "01000101": 15, "01010111": 19, "01000100": 15, "00000001": 21, "00100101": 11, "11101101": 11, "00101000": 18, "10011100": 19, "10101010": 18, "11101111": 16, "01001001": 12, "00101110": 13, "11011111": 10, "01010010": 12, "00100011": 17, "01011101": 17, "00101001": 14, "11101010": 7, "10100000": 23, "01101001": 13, "10010001": 24, "11100000": 12, "11001011": 7, "00010110": 18, "11011001": 12, "01110110": 8, "01011001": 14, "10000111": 15, "00010111": 31, "01100110": 7, "10101101": 11, "01110001": 23, "11110001": 12, "01001000": 12, "10001000": 11, "10001010": 10, "01101101": 8, "01011000": 14, "01101011": 6, "10100101": 10, "11000000": 8, "11101001": 8, "01100000": 6, "11000111": 14, "10101001": 14, "10010110": 13, "10011000": 19, "01101100": 7, "10111100": 7, "11100001": 14, "10111101": 13, "11100110": 13, "00111011": 24, "11000010": 14, "11110011": 7, "10110000": 11, "11101110": 10, "11110101": 11, "11001100": 15, "01001010": 17, "11010000": 9, "11111110": 9, "11001111": 9, "11111001": 11, "01001111": 12, "11011011": 9, "11110000": 8}

Decode (package §4; the layout permutation is baked into the
file's measurement lines, so the counts read as-is — string =
`anc phase4 phase3 phase2 phase1 phase0 sys1 sys0`):

| Quantity | Hardware (measured) | Noise model (package §2, FakeMarrakesh) | Simulator (exact) |
|---|---|---|---|
| Solution slice (anc = 1, phase = 00000) | **81 shots = 0.019775 (1.98%)** | 221 shots = 0.053955 (5.4%) | 0.8214864227 |
| anc = 1, any phase | 1,951 shots = 0.476318 | 0.488 | 0.8230150898 |
| Phase leakage (anc = 1, phase ≠ 00000) | 1,870 shots = 0.456543 | — | 0.0015286671 |
| Postselected distribution (sys 00, 01, 10, 11) | [0.197531, 0.259259, 0.358025, 0.185185] | [0.2308, 0.2760, 0.3394, 0.1538] | [0.153579, 0.346421, 0.346421, 0.153579] |
| Postselected L1 vs exact [4, 9, 9, 4]/26 | 0.1738 | 0.154 (the model's own L1) | — |
| Postselected fidelity vs the classical (2, 3, 3, 2) direction | 0.989482 | — | 0.99999966 |

**Reading, plainly.** No pass bar was pre-set for this job
(package §4), and none is invented now. The hardware returned a
noise-dominated readout, as §2 predicted in kind: the solution
slice kept 1.98% of shots against the simulator's 82.15% — below
even the FakeMarrakesh noise model's 5.4% expectation, though
above the fully mixed floor of 1/64 = 1.5625% (64 shots). The
ancilla marginal (47.6% measured vs 48.8% modelled) carries the
decohered-register signature the model predicted; the slice
magnitude says the day's real device was noisier for this
circuit than the snapshot model. The postselected shape rests on
81 kept shots (per-bin shot-noise σ ≈ 0.05) and reads as an echo:
L1 0.174 against exact, the same class as the model's predicted
0.154. The submitted file is the statevector-verified LITE build
(exact slice 0.8214864227, postselected fidelity 0.99999966), so
the gap is device noise, not construction. This is the measured
hardware datum the run existed to produce, and it goes in the
paper as it stands.

Status: **Run 1 COMPLETE.** Both Dec 4 hardware experiments are
now done — the ground-state preparation circuit (Run 2, AGREE
under the adopted criterion) and the full Poisson circuit
(Run 1, this section).

# IBM Quantum hardware submission — the working method (LOGGED, David's order, 2026-12-04)

Proven by Run 1: job **dc9ju706hquc73a66o1g**, ibm_kingston, 4096 shots, LITE Poisson circuit — submitted and completed 2026-12-04 via the laptop script route.

## Which key worked
- The key on **line 5 of David's note** (44 characters) — the LAST line matching the key shape, selected automatically by the script. It was created on the **IBM Quantum Platform** home page (API key → Create) and its secret was captured at creation.
- David's original note still holds it: `C:\Users\odinf\key.txt` (line 5). Reuse that key next time, or repeat the method below with a fresh note and a fresh key. (The key's value is never recorded here or anywhere in the project records — only its position and length.)

## The method (the correct way to do it)
1. **Create the key on the IBM Quantum Platform** (quantum.cloud.ibm.com home → API key → Create +). With IBM, the API key **is** the secret — there is no separate secret. List and details pages only ever show the key's **ID** (it has dashes; the secret never does). The secret is shown **once**, on the creation screen — copy it then, with that screen's Copy button.
2. **Paste the secret into the Notepad note** (`C:\Users\odinf\key.txt`). Never paste it into a terminal: Python's getpass on Windows truncates console pastes (the script once received exactly 1 character while Notepad showed the whole string), and clipboard pastes cross with the CRN.
3. **Stage the note** as `C:\Users\odinf\quantum-run\key.txt` (a copy; David's original stays in his user folder).
4. **Run** from a FRESH PowerShell window (a stale window may hold an old script instance waiting at its prompts):
   - `cd C:\Users\odinf\quantum-run`
   - `venv\Scripts\activate`
   - `python submit_poisson_run1.py`
5. The script (v4) prints the instance (CRN hardcoded — no CRN paste), selects the last line of key.txt matching `^[A-Za-z0-9]{30,60}$`, announces the line number and length, connects on channel `ibm_quantum_platform`, loads the circuit, submits, polls, writes `poisson_run1_result.json`, and **wipes the staged key.txt** after reading it.

## Environment prerequisites
- Smart App Control OFF on the laptop (David's decision, 2026-12-04 — Qiskit's unsigned `_accelerate.pyd` cannot load otherwise).
- venv at `C:\Users\odinf\quantum-run\venv` (Python 3.11.9, qiskit 2.6.3, qiskit-ibm-runtime 0.52.1).

## Diagnostic lessons baked in
- IBM's "Unable to retrieve instances. Please check that you are using a valid API token." is a **blanket wrapper**: any failure in the instance lookup (IAM 400 "Provided API key could not be found", permissions, TLS) is re-labelled with that sentence. The real cause is chained as `__cause__` — the script now records full tracebacks per channel in the result JSON's `connect_errors`.
- In qiskit-ibm-runtime 0.52.1, channels `ibm_quantum_platform` and `ibm_cloud` resolve to the **same** IBM Cloud IAM path — the "fallback" is the same door knocked twice.
- A string with dashes is a key **ID**, never the secret. A `crn:` string pasted as a key fails IAM with "could not be found" — the values were crossed in the clipboard, not expired.

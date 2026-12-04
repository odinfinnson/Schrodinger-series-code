#!/usr/bin/env python3
"""Submit IBM Poisson Run 1 (LITE circuit) to ibm_kingston via Qiskit Runtime.

Run this in your own terminal on the laptop:
    cd C:\\Users\\odinf\\quantum-run
    venv\\Scripts\\activate
    python submit_poisson_run1.py

Before running, paste your IBM Quantum API key into Notepad and save it as
key.txt in this folder. The script reads the key from that file (a terminal
paste at a hidden prompt truncates it), never prints any part of it, and
wipes key.txt once the key has been read. The instance CRN is built into
the script below (it is a public identifier, not a secret).
Results are written to poisson_run1_result.json in this folder.
"""

import json
import re
import sys
import time
import traceback
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
QASM_PATH = HERE / "poisson_kingston_transpiled_LITE.qasm"
RESULT_PATH = HERE / "poisson_run1_result.json"
BACKEND_NAME = "ibm_kingston"
SHOTS = 4096
# The instance CRN is a public identifier (it appears in platform URLs), not
# a secret, so it is hardcoded here to remove one error-prone paste.
INSTANCE_CRN = "crn:v1:bluemix:public:quantum-computing:us-east:a/1f626ad8cfe642d0b8bb543662583f69:52566bb1-e9bd-4ceb-80be-7685a1e3cc96::"


def now_iso():
    return datetime.now(timezone.utc).isoformat()


def write_result(data):
    try:
        RESULT_PATH.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")
        print(f"Result written to {RESULT_PATH}")
    except Exception as exc:  # noqa: BLE001
        print(f"WARNING: could not write result file: {exc}")


def main():
    result = {
        "circuit_file": QASM_PATH.name,
        "backend": BACKEND_NAME,
        "shots": SHOTS,
        "job_id": None,
        "submitted_at": None,
        "completed_at": None,
        "counts": None,
        "usage": None,
        "error": None,
    }
    key_file_used = None

    try:
        from qiskit import qasm3
        from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2

        print("IBM Poisson Run 1 - LITE circuit -> ibm_kingston, 4096 shots")
        print(f"Instance: {INSTANCE_CRN}")
        # The API key arrives via a file, not a terminal paste: getpass on
        # Windows reads pasted input char-by-char via msvcrt and a console
        # paste truncates to a character or two, so the key is staged in
        # key.txt next to this script instead. key.txt.txt is also accepted
        # (the Notepad double-extension trap). The file is wiped in the
        # finally block once the key has been read.
        key_path = None
        for candidate_name in ("key.txt", "key.txt.txt"):
            candidate_path = HERE / candidate_name
            if candidate_path.exists():
                key_path = candidate_path
                break
        if key_path is None:
            msg = (
                "No key.txt found. Paste the API key into Notepad, save it "
                f"as key.txt in this folder: {HERE} "
                "— then run the script again."
            )
            print(msg)
            result["error"] = msg
            return 1
        key_file_used = key_path
        # The note holds the whole sitting — several key attempts, the CRN,
        # labels — so the key is SELECTED from the file, not read raw. A
        # candidate line is one unbroken token of letters and numbers only,
        # 30-60 characters: CRN lines carry ':' and '-', labels carry
        # spaces, so neither can match. If several lines qualify, the LAST
        # one wins (new keys are appended at the end of the note). Only
        # line numbers and lengths are ever reported, never any value.
        note_lines = key_path.read_text(encoding="utf-8-sig").splitlines()
        candidates = []
        for line_number, raw_line in enumerate(note_lines, start=1):
            token = raw_line.strip()
            if re.fullmatch(r"[A-Za-z0-9]+", token) and 30 <= len(token) <= 60:
                candidates.append((line_number, token))
        if not candidates:
            msg = (
                "No line in key.txt looks like an API key — it should be "
                "one unbroken line of letters and numbers, about 44 "
                "characters, with no dashes or labels on the same line."
            )
            print(msg)
            result["error"] = msg
            return 1
        chosen_line, api_key = candidates[-1]
        if len(candidates) == 1:
            print(
                f"API key found on line {chosen_line}: "
                f"{len(api_key)} characters."
            )
        else:
            print(
                f"Found {len(candidates)} lines that look like API keys; "
                f"using the last one, line {chosen_line}: "
                f"{len(api_key)} characters."
            )

        if not QASM_PATH.exists():
            raise FileNotFoundError(f"Circuit file not found: {QASM_PATH}")
        # The LITE file is OpenQASM 3.0, so it must be loaded with qiskit.qasm3
        # (QuantumCircuit.from_qasm_file only parses OpenQASM 2.0).
        circuit = qasm3.load(str(QASM_PATH))
        print(f"Loaded circuit: {circuit.num_qubits} qubits, depth {circuit.depth()}")

        # An IBM Quantum Platform API key uses channel "ibm_quantum_platform";
        # an IBM Cloud IAM API key (cloud.ibm.com/iam/apikeys) uses "ibm_cloud".
        # Try the platform channel first, then fall back to IBM Cloud.
        service = None
        connect_errors = {}
        for channel in ("ibm_quantum_platform", "ibm_cloud"):
            try:
                candidate = QiskitRuntimeService(
                    channel=channel, token=api_key, instance=INSTANCE_CRN
                )
                # Force an authenticated call so a bad key fails here, not later.
                candidate.backends()
                service = candidate
                print(f"Connected via channel: {channel}")
                break
            except Exception as exc:  # noqa: BLE001
                tb_text = "".join(
                    traceback.format_exception(type(exc), exc, exc.__traceback__)
                )
                connect_errors[channel] = tb_text
                result["connect_errors"] = connect_errors
                print(f"Channel {channel} failed. Full traceback:\n{tb_text}")
        if service is None:
            last_lines = "; ".join(
                f"{channel}: {text.strip().splitlines()[-1]}"
                for channel, text in connect_errors.items()
            )
            raise RuntimeError(
                f"Could not connect on either channel. {last_lines}"
            )
        backend = service.backend(BACKEND_NAME)
        print(f"Connected. Backend: {backend.name}")

        sampler = SamplerV2(mode=backend)
        result["submitted_at"] = now_iso()
        job = sampler.run([circuit], shots=SHOTS)
        result["job_id"] = job.job_id()
        print(f"JOB ID: {result['job_id']}")
        print("Polling status every 20 seconds... (leave this window open)")

        while True:
            status = job.status()
            print(f"  {now_iso()}  status: {status}")
            if str(status) in ("JobStatus.DONE", "DONE"):
                break
            if str(status) in ("JobStatus.ERROR", "ERROR", "JobStatus.CANCELLED", "CANCELLED"):
                raise RuntimeError(f"Job ended with status {status}")
            time.sleep(20)

        result["completed_at"] = now_iso()
        job_result = job.result()
        counts = job_result[0].data.out.get_counts()
        # Normalise keys to plain strings for JSON.
        result["counts"] = {str(k): int(v) for k, v in counts.items()}
        try:
            result["usage"] = job.usage()
        except Exception as exc:  # noqa: BLE001
            result["usage"] = f"unavailable: {exc}"

        print("\n=== FULL COUNTS ===")
        for key in sorted(result["counts"]):
            print(f"  {key}: {result['counts'][key]}")
        print(f"Total shots counted: {sum(result['counts'].values())}")
        print(f"Usage: {result['usage']}")

    except Exception as exc:  # noqa: BLE001
        result["error"] = f"{type(exc).__name__}: {exc}"
        print(f"\nERROR: {result['error']}")
    finally:
        if result["completed_at"] is None and result["job_id"] is not None:
            result["completed_at"] = now_iso()
        write_result(result)
        if key_file_used is not None:
            try:
                key_file_used.write_bytes(b"")
                print(f"{key_file_used.name} cleared.")
            except Exception as exc:  # noqa: BLE001
                print(f"WARNING: could not clear {key_file_used.name}: {exc}")

    return 0 if result["error"] is None else 1


if __name__ == "__main__":
    sys.exit(main())

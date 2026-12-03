# Copyright (c) 2026 Alpha 2 Omega AI Systems (David Hansen). All rights reserved.
# Companion code to the Schrödinger Series — see LICENSE.
"""counts_bridge.py — the counts→entropy bridge (Expansion build S-04).

A run on the quantum bench — Aer simulator or IBM hardware — does not
come back as the quantities the hybrid model consumes. It comes back
as COUNTS: bitstrings and tallies. Until now the translation was done
by hand (the Dec 3 Gate hardware run was read off the platform by
eye: readback [0.481, 0.275, 0.203], fidelity 95.9%, agreement
96.1%). This module is that translation, written once, in code, so
the composed model and the audit workflow can drop any counts dict
straight in:

* counts → empirical probabilities (normalised; total shots stated);
* Shannon entropy of a readback, WITH finite-sample honesty: the
  plug-in estimate and a Miller–Madow bias-corrected estimate are
  both reported and labelled. A finite-shot entropy is an estimate,
  never an exact number, and this module never presents it as one;
* register decoding in the Gate's convention (gate_circuit.py):
  a counts key reads out[n-1]...out[1]out[0] — bit position j from
  the right — with the system register on the low positions and the
  meter register above it. The option-field readback counts a shot
  toward an option only where the METER's record confirms it (the
  von Neumann bargain: the meter's ledger is the record), restricted
  to the declared option states. The system and meter marginals are
  reported alongside, so nothing the readback sets aside is hidden;
* the two agreements, kept DISTINCT (WS-1 red team, G-06): raw
  meter–system agreement over all shots, and option-state fidelity —
  the share of shots landing on the declared option states, on every
  one of which (Dec 3) the meter agreed. The Dec 3 headline once
  folded 9 coincident noise-state shots into "agreement"; this
  module's whole reason for keeping the numbers separate is that
  correction. Bitstrings outside the declared option states are
  counted and reported as noise, never silently folded into an
  option;
* the tolerance check as a function — the criterion the Learning
  Log adopted 2026-12-03: per-option-state readback within 0.05 of
  prepared AND option-state fidelity at least 95% reads AGREE;
* an uncertainty feed in the shape the hybrid/composed accounting
  consumes (bits, plain dicts): the entropy of the decoded option
  field, ready for certainty.CertaintyTrend.record() or a crossing
  report, with no hand arithmetic between the hardware and the books.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

_THEORY = Path.home() / "workspace/goals/ai-production-warehouse-10-kit/files/quantum-ai-human-multiverse"
if _THEORY.exists():
    sys.path.insert(0, str(_THEORY))
from quantum_ai_human_multiverse import shannon_entropy  # noqa: E402

# The Gate's register convention (gate_circuit.py): the system sits
# on the low bit positions, the meter directly above it. Bit position
# j is counted from the right of the counts key, as in
# gate_circuit._indices.
GATE_SYSTEM_BITS = (0, 1)
GATE_METER_BITS = (2, 3)

# The adopted hardware-noise criterion (Learning Log, 2026-12-03).
TOLERANCE = 0.05
FIDELITY_FLOOR = 0.95


# ---------------------------------------------------------------------
# Counts in: validation, probabilities, entropy
# ---------------------------------------------------------------------

def _validate_counts(counts) -> tuple[dict, int]:
    """Counts are {bitstring: non-negative int}. Anything else is a
    clear error here, not a silent wrong number downstream."""
    if not isinstance(counts, dict) or not counts:
        raise ValueError("counts must be a non-empty dict of {bitstring: shots}")
    clean = {}
    lengths = set()
    for key, n in counts.items():
        if not isinstance(key, str) or not key or any(c not in "01" for c in key):
            raise ValueError(f"counts key is not a bitstring: {key!r}")
        if isinstance(n, bool) or not isinstance(n, int) or n < 0:
            raise ValueError(f"count for {key!r} is not a non-negative int: {n!r}")
        clean[key] = n
        lengths.add(len(key))
    if len(lengths) != 1:
        raise ValueError(f"counts keys disagree on register width: {sorted(lengths)}")
    total = sum(clean.values())
    if total == 0:
        raise ValueError("counts total zero shots — nothing was measured")
    return clean, total


def total_shots(counts) -> int:
    """The denominator every probability in this module stands on."""
    _, total = _validate_counts(counts)
    return total


def empirical_probabilities(counts) -> dict:
    """Counts → probabilities over exactly the states present in the
    dict, normalised, with the shot total stated beside them."""
    clean, total = _validate_counts(counts)
    return {
        "shots": total,
        "probabilities": {key: round(n / total, 6)
                          for key, n in sorted(clean.items())},
    }


def entropy_report(counts) -> dict:
    """The Shannon entropy of a counts distribution, in bits, with
    finite-sample honesty. `plugin_bits` is the raw plug-in estimate
    H(p̂); `miller_madow_bits` adds the first-order bias correction
    (K−1)/(2N ln 2), K the observed support, N the shots. Both are
    estimates from finite data; the corrected one is the headline
    this module stands behind, and neither is ever exact."""
    clean, total = _validate_counts(counts)
    probs = [n / total for n in clean.values() if n > 0]
    plugin = float(shannon_entropy(probs))
    support = len(probs)
    corrected = plugin + (support - 1) / (2 * total * math.log(2))
    return {
        "plugin_bits": round(plugin, 6),
        "miller_madow_bits": round(corrected, 6),
        "correction": "Miller-Madow: plugin + (K-1)/(2N ln 2)",
        "support": support,
        "shots": total,
    }


# ---------------------------------------------------------------------
# Register decoding
# ---------------------------------------------------------------------

def _register_value(key: str, positions) -> int:
    """The integer a register holds in a counts key: bit position j
    sits j from the right of the key (gate_circuit._indices)."""
    value = 0
    for i, pos in enumerate(positions):
        if key[len(key) - 1 - pos] == "1":
            value |= 1 << i
    return value


def decode_counts(counts, n_options=None, options=None,
                  system_bits=GATE_SYSTEM_BITS,
                  meter_bits=GATE_METER_BITS) -> dict:
    """Decode a two-register counts dict into the hybrid's quantities.

    A declared OPTION STATE is the bitstring whose system register
    names the option and whose meter register confirms it (meter ==
    system): the states the prepared circuit can ideally produce.
    Everything else — a system state that names no option, or a meter
    that disagrees — is reported as noise, itemised, never folded
    into an option.

    The option readback is the meter-confirmed distribution over the
    total shots (it sums to the option-state fidelity, not to 1 —
    the missing mass is the noise, stated). `option_probabilities`
    is the same readback renormalised over the option-state shots:
    the decoded option field itself, whose entropy the uncertainty
    feed reports.
    """
    clean, total = _validate_counts(counts)
    width = len(next(iter(clean)))
    for pos in tuple(system_bits) + tuple(meter_bits):
        if pos >= width:
            raise ValueError(
                f"register position {pos} exceeds counts width {width}")
    if options is not None:
        n_options = len(options)
    if n_options is None:
        n_options = 2 ** len(system_bits)
    if not 1 <= n_options <= 2 ** len(system_bits):
        raise ValueError(f"n_options {n_options} does not fit the system register")

    n_sys_states = 2 ** len(system_bits)
    n_meter_states = 2 ** len(meter_bits)
    system_marginal = [0] * n_sys_states
    meter_marginal = [0] * n_meter_states
    readback_shots = [0] * n_options
    option_system_shots = 0
    option_system_agreed = 0
    raw_agreed = 0
    noise_states = {}
    for key, n in clean.items():
        if n == 0:
            continue
        system_index = _register_value(key, system_bits)
        meter_index = _register_value(key, meter_bits)
        system_marginal[system_index] += n
        meter_marginal[meter_index] += n
        if system_index == meter_index:
            raw_agreed += n
        if system_index < n_options:
            option_system_shots += n
            if meter_index == system_index:
                option_system_agreed += n
                readback_shots[system_index] += n
            else:
                noise_states[key] = noise_states.get(key, 0) + n
        else:
            noise_states[key] = noise_states.get(key, 0) + n

    option_state_shots = sum(readback_shots)
    option_readback = [n / total for n in readback_shots]
    if option_state_shots:
        option_probabilities = [n / option_state_shots for n in readback_shots]
        field_plugin = float(shannon_entropy(option_probabilities))
        support = sum(1 for p in option_probabilities if p > 0)
        field_corrected = field_plugin + (
            (support - 1) / (2 * option_state_shots * math.log(2)))
    else:
        option_probabilities = [0.0] * n_options
        field_plugin = 0.0
        field_corrected = 0.0

    return {
        "shots": total,
        "probabilities": {key: round(n / total, 6)
                          for key, n in sorted(clean.items())},
        "system_bits": tuple(system_bits),
        "meter_bits": tuple(meter_bits),
        "n_options": n_options,
        "options": list(options) if options is not None else None,
        "system_marginal": [round(n / total, 6) for n in system_marginal],
        "meter_marginal": [round(n / total, 6) for n in meter_marginal],
        "option_readback": [round(p, 6) for p in option_readback],
        "option_probabilities": [round(p, 6) for p in option_probabilities],
        "option_state_shots": option_state_shots,
        "option_state_fidelity": round(option_state_shots / total, 6),
        "meter_system_agreement": round(raw_agreed / total, 6),
        "meter_agreement_on_option_system": (
            round(option_system_agreed / option_system_shots, 6)
            if option_system_shots else None),
        "noise_shots": total - option_state_shots,
        "noise_states": dict(sorted(noise_states.items())),
        "readback_entropy": entropy_report(clean),
        "option_field_entropy": {
            "plugin_bits": round(field_plugin, 6),
            "miller_madow_bits": round(field_corrected, 6),
            "correction": "Miller-Madow: plugin + (K-1)/(2N ln 2), "
                          "N = option-state shots",
            "support": sum(1 for p in option_probabilities if p > 0),
            "shots": option_state_shots,
        },
    }


# ---------------------------------------------------------------------
# The adopted tolerance criterion, as a function
# ---------------------------------------------------------------------

def tolerance_check(prepared, decoded,
                    tolerance: float = TOLERANCE,
                    fidelity_floor: float = FIDELITY_FLOOR) -> dict:
    """The Learning Log's criterion (adopted 2026-12-03), applied to
    a decode_counts report: AGREE within hardware noise when every
    option state's readback probability is within `tolerance` of the
    prepared probability AND the option-state fidelity is at least
    `fidelity_floor`. Both numbers travel with the verdict — a
    verdict without its numbers is a judgement call, and this bench
    retired those."""
    p = [float(x) for x in prepared]
    if len(p) != decoded["n_options"] or not p or sum(p) <= 0:
        raise ValueError("prepared field does not match the decoded option count")
    p = [x / sum(p) for x in p]
    deviations = [abs(r - q)
                  for r, q in zip(decoded["option_readback"], p)]
    max_deviation = max(deviations)
    fidelity = decoded["option_state_fidelity"]
    agree = max_deviation <= tolerance and fidelity >= fidelity_floor
    return {
        "verdict": "AGREE" if agree else "DISAGREE",
        "within_hardware_noise": agree,
        "max_deviation": round(max_deviation, 6),
        "deviations": [round(d, 6) for d in deviations],
        "option_state_fidelity": fidelity,
        "tolerance": tolerance,
        "fidelity_floor": fidelity_floor,
    }


# ---------------------------------------------------------------------
# The uncertainty feed
# ---------------------------------------------------------------------

def uncertainty_feed(counts, n_options=None, options=None,
                     system_bits=None, meter_bits=None) -> dict:
    """A counts dict in, the readback uncertainty out — in the shape
    the hybrid/composed accounting consumes (bits, a plain dict), so
    a simulator or hardware run drops into composed.py's world with
    no hand arithmetic: CertaintyTrend.record(feed["uncertainty_bits"])
    is the whole integration.

    With a register layout (system_bits/meter_bits), the uncertainty
    is the entropy of the DECODED option field (the renormalised
    meter-confirmed readback). Without one, the counts are a plain
    distribution over their states and its entropy is the feed.
    Either way the headline `uncertainty_bits` is the Miller–Madow
    corrected estimate, with the plug-in beside it, labelled — the
    corrected number is the one this bench stands behind, and
    neither is presented as exact.
    """
    if system_bits is None:
        report = entropy_report(counts)
        empirical = empirical_probabilities(counts)
        return {
            "uncertainty_bits": report["miller_madow_bits"],
            "uncertainty_bits_plugin": report["plugin_bits"],
            "entropy_estimate": "miller-madow",
            "probabilities": empirical["probabilities"],
            "shots": report["shots"],
        }
    decoded = decode_counts(
        counts, n_options=n_options, options=options,
        system_bits=system_bits,
        meter_bits=GATE_METER_BITS if meter_bits is None else meter_bits)
    field = decoded["option_field_entropy"]
    return {
        "uncertainty_bits": field["miller_madow_bits"],
        "uncertainty_bits_plugin": field["plugin_bits"],
        "entropy_estimate": "miller-madow",
        "option_probabilities": decoded["option_probabilities"],
        "option_readback": decoded["option_readback"],
        "option_state_fidelity": decoded["option_state_fidelity"],
        "meter_system_agreement": decoded["meter_system_agreement"],
        "noise_shots": decoded["noise_shots"],
        "shots": decoded["shots"],
    }


if __name__ == "__main__":
    # The Dec 3 Gate hardware run (job dc8r8gc4hfqc73cj0pkg,
    # ibm_marrakesh, 4096 shots), as the Learning Log records it:
    # four named states, the other twelve bitstrings totalling 160.
    gate_counts = {"0000": 1972, "0101": 1125, "1010": 830, "1111": 9}
    others = [f"{i:04b}" for i in range(16) if f"{i:04b}" not in gate_counts]
    for i, key in enumerate(others):
        gate_counts[key] = 13 + (1 if i < 4 else 0)
    decoded = decode_counts(gate_counts, n_options=3)
    print("readback:", decoded["option_readback"], "vs prepared [0.5, 0.3, 0.2]")
    print("option-state fidelity:", decoded["option_state_fidelity"])
    print("raw meter-system agreement:", decoded["meter_system_agreement"])
    print("tolerance:", tolerance_check([0.5, 0.3, 0.2], decoded))
    print("feed:", uncertainty_feed(gate_counts, n_options=3,
                                    system_bits=GATE_SYSTEM_BITS))
    print("superposition (hardware):", entropy_report({"0": 397, "1": 627}))

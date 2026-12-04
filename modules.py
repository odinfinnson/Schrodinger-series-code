# Copyright (c) 2026 Alpha 2 Omega AI Systems (David Hansen). All rights reserved.
# Companion code to the Schrödinger Series — see LICENSE.
"""modules.py — the turning points.

Every formula the lectures teach becomes a module behind one standard
plug: name, the claim it codifies, the lecture it belongs to, and where
its code lives. New modules register here and everything else — the
lectures, the dashboard, the circuits, an AI seat, a human at the gate —
reaches them through this one door. That is what makes the bench
scalable: a new theory is a new module, not a new mess.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Module:
    name: str          # the plug's name
    claim: str         # the formula or theory it codifies
    lecture: str       # where it is taught
    code: str          # the file that runs it
    backends: tuple    # which kinds of compute can run it


REGISTRY = {
    "schrodinger": Module(
        "schrodinger",
        "H psi = E psi, and psi evolves by the Schrödinger equation",
        "Schrödinger Series, Parts 1-5",
        "schrodinger.py / schrodinger.cu",
        ("classical", "parallel-cuda"),
    ),
    "gate": Module(
        "gate",
        "A measurement collapses a spread of live options and meters "
        "the uncertainty it removed; a gate that removes none is theatre",
        "Schrödinger Series, Part 3 (our theory)",
        "hybrid.py",
        ("classical",),
    ),
    "stationary": Module(
        "stationary",
        "Done = readings hold steady over time; drifting is in transit",
        "Schrödinger Series, Part 4 (our theory)",
        "hybrid.py",
        ("classical",),
    ),
    "boundary": Module(
        "boundary",
        "Every system lives inside a named boundary; name it "
        "honestly and the state can be trusted — psi is defined "
        "only inside its named boundary, and what was never named "
        "is classified unnamed, never assumed outside",
        "Schrödinger Series, Part 4 (our theory)",
        "boundary.py",
        ("classical",),
    ),
    "composed": Module(
        "composed",
        "The hybrid model as one system: option fields gated in "
        "sequence across one named boundary, every crossing on one "
        "ledger, the certainty trend and the stationary check read "
        "off the run — composed success only when every sub-gate's "
        "log is present and clean",
        "Schrödinger Series, Part 5 (our theory)",
        "composed.py",
        ("classical", "quantum-sim"),
    ),
    "counts_bridge": Module(
        "counts_bridge",
        "Raw measurement counts become the hybrid's quantities: "
        "empirical probabilities, finite-sample-honest entropies "
        "(plug-in and Miller-Madow, labelled), the meter-confirmed "
        "option readback, and the two agreements — raw meter-system "
        "agreement and option-state fidelity — kept distinct (G-06)",
        "Field in Code (expansion)",
        "counts_bridge.py",
        ("classical", "quantum-sim", "quantum-hardware"),
    ),
    "measurement": Module(
        "measurement",
        "The composed model fed the record, not test data: real "
        "runs preserved as dated Gate logs — ledger, boundary "
        "audit, stationary verdict, certainty trend, metered "
        "removals — and TP-4's cost per bit computed from receipts "
        "only, with what has no receipt reported NOT MEASURED",
        "Field in Code (expansion)",
        "measurement.py",
        ("classical", "quantum-sim", "quantum-hardware"),
    ),
    "poisson": Module(
        "poisson",
        "The Poisson equation solved by a quantum circuit: phase "
        "estimation writes the sine spectrum into a register, "
        "controlled rotations invert the estimated eigenvalues, and "
        "the solution is read off the postselected register — "
        "Cao et al. (2013), built and tested here at N = 4 against "
        "the classical solve of the same system",
        "Schrödinger Series, Part 5 (finale research)",
        "poisson_circuit.py",
        ("quantum-sim",),
    ),
    "schrodinger_poisson": Module(
        "schrodinger_poisson",
        "The coupled Schrödinger–Poisson loop with the quantum "
        "Poisson circuit inside it: a confined electron's density "
        "sources the very potential that confines it, iterated to "
        "self-consistency and scored against the fully classical "
        "loop on the identical model — the quantum fixed point "
        "carries the circuit's measured quantisation offset",
        "Schrödinger Series, Part 5 (finale research)",
        "schrodinger_poisson.py",
        ("classical", "quantum-sim"),
    ),
    "circuits": Module(
        "circuits",
        "Superposition and quantum algorithms, run on simulators today "
        "and on IBM Quantum hardware when the key exists",
        "Schrödinger Series, Parts 2-3 (bench)",
        "circuits.py",
        ("quantum-sim", "quantum-hardware"),
    ),
    "certainty": Module(
        "certainty",
        "Repeated gated measurements drive a system's uncertainty down "
        "over time — a trend toward certainty, whatever computer took "
        "the readings",
        "Field in Code (expansion)",
        "certainty.py",
        ("classical", "parallel-cuda", "quantum-sim", "quantum-hardware"),
    ),
    "components": Module(
        "components",
        "The equation part by part: H = T + V, the Born rule, the "
        "stationary test — the parts reassemble into the whole, exactly",
        "Schrödinger Series, Part 1 (and Parts 3-4)",
        "components.py",
        ("classical",),
    ),
    "thermo": Module(
        "thermo",
        "A thermodynamics of the hybrid BY ANALOGY (TP-1..TP-4): field "
        "entropy, gated work, ungated heat, the cost of erasing a bit — "
        "postulations, labelled exploration, kept as a ledger that "
        "must balance",
        "Field in Code (expansion)",
        "thermo_hybrid.py",
        ("classical",),
    ),
    "field": Module(
        "field",
        "QuantumAIhumanMultiverse — the team's full theory module: "
        "field geometry, Schrödinger/Dirac dynamics, entropies, "
        "Landauer limit, the Tree in the Sphere constructs",
        "The Tree in the Sphere (paper programme)",
        "quantum_ai_human_multiverse.py",
        ("classical",),
    ),
}


def get_module(name):
    """The one door. Raises KeyError for an unregistered plug — by
    design: an unregistered module does not exist to the system."""
    return REGISTRY[name]


def module_names():
    return sorted(REGISTRY)

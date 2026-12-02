# Copyright (c) 2026 Alpha 2 Omega AI Systems (David Hansen). All rights reserved.
# Companion code to the Schrödinger Series — see LICENSE.
"""thermo_hybrid.py — a thermodynamics of the human–AI hybrid, BY ANALOGY.

Physics has a thermodynamics: energy, entropy, work, heat, and laws
that bind them. Our theory postulates that a human–AI hybrid system —
a field of live options, gated by decisions — has an analogous set of
quantities, and that the analogy is computable: every quantity below
is a number this code actually keeps.

STATUS: these are TEAM HANSEN POSTULATIONS, labelled exploration —
the standing rule of the programme. The physics quantities they mirror
(Boltzmann and von Neumann entropy, Landauer's limit) live in
quantum_ai_human_multiverse.py, computed properly. Nothing here
borrows physics' authority; the analogy must earn its own, by
measurement, or be revised. That is what the Learning Log is for.

The postulations:
  TP-1 (Entropy)   The hybrid's entropy is the Shannon entropy, in
                   bits, of its live option field.
  TP-2 (Work)      A gated decision does work: it converts option
                   entropy into record — uncertainty removed, metered
                   (see hybrid.Gate). Work is ordered output.
  TP-3 (Heat)      Ungated activity dissipates as heat: option entropy
                   added with no decision and no record — churn.
  TP-4 (Landauer)  Erasing a bit of option-uncertainty is never free:
                   it costs real resource (attention, time, compute).
                   The hybrid analogue of Landauer's principle — a
                   postulate about cost, stated in whatever resource
                   units the ledger is kept in.
"""

from hybrid import shannon_entropy


class HybridThermo:
    """The hybrid's thermodynamic ledger.

    Bookkeeping (the first-law analogue): the field's entropy change
    equals heat in minus work out. The ledger either balances or the
    books are wrong — the same discipline as |psi|^2.
    """

    def __init__(self, initial_entropy_bits=0.0):
        self.entropy = float(initial_entropy_bits)  # TP-1: current field entropy
        self.work_total = 0.0    # TP-2: bits converted to record by gates
        self.heat_total = 0.0    # TP-3: bits added by ungated churn
        self.cost_total = 0.0    # TP-4: resource spent erasing bits
        self._initial = float(initial_entropy_bits)

    def gate(self, bits_removed, resource_cost):
        """A gated decision: entropy leaves the field as work, at a
        recorded cost. Cost must be positive (TP-4)."""
        if bits_removed < 0 or resource_cost <= 0:
            raise ValueError("a gate removes >= 0 bits at a positive cost")
        removed = min(float(bits_removed), self.entropy)
        self.entropy -= removed
        self.work_total += removed
        self.cost_total += float(resource_cost)
        return removed

    def churn(self, bits_added):
        """Ungated activity: entropy enters the field as heat."""
        if bits_added < 0:
            raise ValueError("heat cannot be negative")
        self.entropy += float(bits_added)
        self.heat_total += float(bits_added)

    def efficiency(self):
        """Ordered output over total throughput: work / (work + heat).
        1.0 = every change was a gated decision; 0.0 = pure churn."""
        total = self.work_total + self.heat_total
        return self.work_total / total if total > 0 else 1.0

    def cost_per_bit(self):
        """TP-4 made measurable: average resource spent per bit erased."""
        return self.cost_total / self.work_total if self.work_total > 0 else None

    def balances(self, tol=1e-9):
        """First-law analogue check: current entropy must equal the
        initial entropy plus heat in minus work out."""
        expected = self._initial + self.heat_total - self.work_total
        return abs(self.entropy - expected) < tol

    def report(self):
        return {
            "entropy_bits": round(self.entropy, 6),
            "work_bits": round(self.work_total, 6),
            "heat_bits": round(self.heat_total, 6),
            "efficiency": round(self.efficiency(), 6),
            "cost_per_bit": self.cost_per_bit(),
            "balances": self.balances(),
        }


def field_entropy(probabilities):
    """TP-1, directly: the entropy of a live option field."""
    return shannon_entropy(probabilities)

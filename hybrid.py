# Copyright (c) 2026 Alpha 2 Omega AI Systems (David Hansen). All rights reserved.
# Companion code to the Schrödinger Series — see LICENSE.
"""Our theory, in code — the human-AI hybrid constructs from the series.

The lectures state them; this module makes them testable objects.
Every construct is labelled theory, exactly as on screen:

* OptionSpread  — the crew's live options before a decision: a superposition.
  Its uncertainty is the Shannon entropy of the option probabilities
  (the theory module's own measure).
* Gate          — the measurement of Part 3: the Manager's yes collapses the
  spread to one committed state. The gate is METERED, not felt: it reports
  how much uncertainty it actually removed. A gate that removes none was
  theatre (Part 3, T16) — in code, that is an assertion you can run.
* StationaryCheck — Part 4's definition of done: readings that hold still.
  Measure it tomorrow and it reads the same, or it is still in transit.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

_THEORY = Path.home() / "workspace/goals/ai-production-warehouse-10-kit/files/quantum-ai-human-multiverse"
if _THEORY.exists():
    sys.path.insert(0, str(_THEORY))
from quantum_ai_human_multiverse import shannon_entropy  # noqa: E402


class OptionSpread:
    """A spread of live options with probabilities — psi for the hybrid."""

    def __init__(self, options: list[str], probabilities: list[float]):
        p = np.asarray(probabilities, dtype=float)
        assert len(options) == len(p) and len(options) > 0
        assert np.all(p >= 0) and p.sum() > 0
        self.options = list(options)
        self.probabilities = p / p.sum()  # the books balance: total is 1

    def uncertainty(self) -> float:
        return float(shannon_entropy(self.probabilities))


class Gate:
    """A measurement: collapse a spread to one committed option, metered.

    It measures ONCE: decide() credits the removal a single time,
    at the first decision, and a second call raises rather than
    re-deciding and crediting the same bits again (WS-1 red team,
    H-03). For a new decision, build a new Gate on the spread as
    it now stands."""

    def __init__(self, spread: OptionSpread):
        self.spread = spread
        self.before = spread.uncertainty()
        self.committed: str | None = None
        self.removed: float | None = None

    def decide(self, option: str) -> dict:
        if self.committed is not None:
            raise RuntimeError(
                f"gate already decided: {self.committed!r} "
                f"(removed {round(self.removed, 6)} bits); "
                "a gate measures once — build a new Gate for a new decision")
        assert option in self.spread.options, f"unknown option: {option}"
        after = 0.0  # one committed state carries no spread
        self.committed = option
        self.removed = self.before - after
        return {
            "committed": option,
            "uncertainty_before": round(self.before, 6),
            "uncertainty_after": after,
            "uncertainty_removed": round(self.removed, 6),
            "theatre": self.removed == 0.0,  # a gate that removes none
        }


class StationaryCheck:
    """Part 4's 'done': readings flat within tolerance over time."""

    def __init__(self, tolerance: float = 1e-3):
        self.tolerance = tolerance

    def is_done(self, readings) -> bool:
        r = np.asarray(readings, dtype=float)
        if len(r) < 2:
            return False  # one reading is a story, not a state
        return bool(np.max(r) - np.min(r) <= self.tolerance)


if __name__ == "__main__":
    spread = OptionSpread(["ship it", "one more pass", "park it"], [0.5, 0.3, 0.2])
    print(Gate(spread).decide("ship it"))
    print("done?", StationaryCheck().is_done([1.000, 1.0004, 0.9998]))
    print("in transit?", StationaryCheck().is_done([1.0, 1.4, 0.8]))

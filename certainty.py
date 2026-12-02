# Copyright (c) 2026 Alpha 2 Omega AI Systems (David Hansen). All rights reserved.
# Companion code to the Schrödinger Series — see LICENSE.
"""certainty.py — trends toward certainty.

One measurement is an event. A series of measurements is a trend.
Feed this tracker the uncertainty readings a system produces over
time — from gated decisions (hybrid.Gate), from simulations, from a
quantum backend — and it answers the management question: is this
system converging toward certainty, how fast, and at the current
rate, how many more gated measurements until it is settled enough
to trust?

The tracker does not care which kind of computer took the readings.
Classical, parallel (CUDA), or quantum — the interface is the same,
because the trend is a property of the system, not of the machine.
That is the expansion seam: better compute plugs in behind it.
"""

import math


class CertaintyTrend:
    """Tracks uncertainty (in bits) across repeated measurements."""

    def __init__(self, target_bits=0.05):
        # Settled = uncertainty at or below the target. 0.05 bits is
        # "one live option, for practical purposes."
        self.target = float(target_bits)
        self.readings = []

    def record(self, uncertainty_bits):
        u = float(uncertainty_bits)
        if u < 0:
            raise ValueError("uncertainty cannot be negative")
        self.readings.append(u)
        return self

    def slope(self):
        """Least-squares trend of uncertainty per measurement.
        Negative = converging toward certainty."""
        n = len(self.readings)
        if n < 2:
            return 0.0
        xs = list(range(n))
        mx = sum(xs) / n
        my = sum(self.readings) / n
        num = sum((x - mx) * (y - my) for x, y in zip(xs, self.readings))
        den = sum((x - mx) ** 2 for x in xs)
        return num / den if den else 0.0

    def converging(self):
        return len(self.readings) >= 2 and self.slope() < 0

    def settled(self):
        return bool(self.readings) and self.readings[-1] <= self.target

    def measurements_to_target(self):
        """Projected additional gated measurements to reach the target
        at the current trend. None when not converging — stated
        honestly rather than extrapolated from a flat or rising line."""
        if self.settled():
            return 0
        s = self.slope()
        if not self.readings or s >= 0:
            return None
        remaining = self.readings[-1] - self.target
        return max(0, math.ceil(remaining / -s))

    def report(self):
        return {
            "readings": len(self.readings),
            "current_bits": self.readings[-1] if self.readings else None,
            "slope_bits_per_measurement": round(self.slope(), 6),
            "converging": self.converging(),
            "settled": self.settled(),
            "measurements_to_target": self.measurements_to_target(),
        }

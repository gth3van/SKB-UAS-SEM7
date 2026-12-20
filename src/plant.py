"""Exact zero-order hold for the fixed-delay plant of Khodadadi et al. (2026)."""
from pathlib import Path
from dataclasses import dataclass
import csv
import json
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
CFG = json.loads((ROOT / "configs/experiment.json").read_text(encoding="utf-8"))
INPUTS, OUTPUTS = CFG["inputs"], CFG["outputs"]


@dataclass(frozen=True)
class PathModel:
    gain: float  # output units per numerical input unit
    tau_s: float | None
    delay_s: float | None

    def samples(self, dt):
        if not np.isfinite(dt) or dt <= 0:
            raise ValueError("dt must be positive and finite")
        if not self.gain:
            return 0
        if self.tau_s is None or self.tau_s <= 0 or self.delay_s is None or self.delay_s < 0:
            raise ValueError("Invalid nonzero path")
        n = self.delay_s / dt
        if abs(n - round(n)) > 1e-9:
            raise ValueError("Noninteger delay: choose another dt, do not round silently")
        return round(n)


def load(name):
    """Return a 2 x 2 tuple in CO, MAP rows and DPM, SNP columns."""
    def optional(v):
        return float(v) if v else None

    paths = {}
    with (ROOT / "configs/plant.csv").open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["scenario"] == name:
                key = r["output"], r["input"]
                if key in paths:
                    raise ValueError(f"Duplicate {key}")
                paths[key] = PathModel(float(r["K"]), optional(r["tau_s"]), optional(r["delay_s"]))
    if set(paths) != {(y, u) for y in OUTPUTS for u in INPUTS}:
        raise ValueError(f"Missing or unexpected paths for {name}")
    return tuple(tuple(paths[y, u] for u in INPUTS) for y in OUTPUTS)


def gains(model):
    return np.array([[p.gain for p in row] for row in model])


def simulate(model, inputs, dt, y0=(0., 0.)):
    """Return y[k] at k*dt. u[k] is held up to (k+1)*dt. No prehistory.

    Eq. (4): x[k+1] = a*x[k] + K*(1-a)*u[k-d]. Output is the
    offset plus the sum of path states. No clipping inside the linear plant.
    """
    u = np.asarray(inputs, dtype=float)
    if u.ndim != 2 or u.shape[1] != 2 or not len(u) or not np.isfinite(u).all():
        raise ValueError("Inputs must be a finite (n, 2) array")
    y = np.broadcast_to(np.asarray(y0, float), u.shape).copy()
    for i, row in enumerate(model):
        for j, p in enumerate(row):
            d = p.samples(dt)
            if p.gain == 0:
                continue
            a = np.exp(-dt / p.tau_s)
            b = -p.gain * np.expm1(-dt / p.tau_s)
            state = 0.
            for k in range(d, len(u) - 1):
                state = a * state + b * u[k-d, j]
                y[k+1, i] += state
    return y


def analytic_step(p, t):
    """Continuous unit step response for one path, computed without the recursion."""
    if not p.gain:
        return np.zeros_like(t, dtype=float)
    return p.gain * (1. - np.exp(-np.maximum(0., np.asarray(t) - p.delay_s) / p.tau_s))

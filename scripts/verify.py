"""Open-loop verification and conditional analytical checks. No tuning or controller."""
import csv
import itertools
import numpy as np
from src.plant import CFG, ROOT, INPUTS, OUTPUTS, analytic_step, gains, load, simulate

SCENARIOS = ("nominal", "case1", "case2")
TABLES = ROOT / "results/tables"


def save(filename, rows):
    TABLES.mkdir(parents=True, exist_ok=True)
    with (TABLES / filename).open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def open_loop():
    records = []
    for name, dt in itertools.product(SCENARIOS, CFG["step_dt_s"]):
        model = load(name)
        t = np.arange(round(CFG["step_horizon_s"] / dt) + 1) * dt
        for j, drug in enumerate(INPUTS):
            u = np.zeros((len(t), 2))
            u[:, j] = 1.
            y = simulate(model, u, dt)
            for i, output in enumerate(OUTPUTS):
                p = model[i][j]
                error = np.max(np.abs(y[:, i] - analytic_step(p, t)))
                nz = np.flatnonzero(y[:, i])
                first = t[nz[0]] if nz.size else None
                expected = p.delay_s + dt if p.gain else None
                tau_error = None
                if p.gain:
                    index = round((p.delay_s + p.tau_s) / dt)
                    tau_error = abs(y[index, i] / p.gain - (1. - np.exp(-1.)))
                end_error = abs(y[-1, i] - p.gain)
                ok = (error <= CFG["step_tolerance"] and first == expected
                      and (tau_error is None or tau_error < 1e-10) and end_error < 1e-7)
                records.append(dict(scenario=name, dt_s=dt, input=drug, output=output,
                                    first_nonzero_s=first, expected_first_s=expected,
                                    max_abs_error=error, tau_fraction_error=tau_error,
                                    abs_final_minus_K=end_error, passed=bool(ok)))
    return records


def steady():
    y0, ref = np.array(CFG["y0"]), np.array(CFG["reference"])
    corners = np.array(list(itertools.product(*zip(CFG["input_min"], CFG["input_max"]))))
    rows = []
    for name in SCENARIOS:
        k = gains(load(name))
        u = np.linalg.solve(k, ref - y0)
        box = y0 + corners @ k.T
        rga = k * np.linalg.inv(k).T
        feasible = np.all((u >= CFG["input_min"]) & (u <= CFG["input_max"]))
        rows.append(dict(scenario=name, det=np.linalg.det(k), rga_11=rga[0, 0],
                         dpm=u[0], snp=u[1], feasible=bool(feasible),
                         co_min=box[:, 0].min(), co_max=box[:, 0].max(),
                         map_min=box[:, 1].min(), map_max=box[:, 1].max(),
                         residual_inf=np.linalg.norm(k @ u + y0 - ref, np.inf)))
    return rows


def bounds():
    """Controller-independent lower sums for the paper's nominal box.

    For a decreasing nonnegative lower envelope g of |e|/|delta|,
    g(t_right) <= |e(t)|/|delta|, and t_left*g(t_right) is a lower
    bound on t*|e(t)|/|delta| throughout the interval.
    """
    dt = CFG["lower_bound_dt_s"]
    t = dt * np.arange(1, 1 + round(CFG["lower_bound_horizon_s"] / dt))
    rows = []
    for i, row in enumerate(load("nominal")):
        delta = CFG["reference"][i] - CFG["y0"][i]
        # Each path's impulse response is sign-definite. The most favorable
        # input history for that output alone is constant at the chosen bound.
        best = np.zeros_like(t)
        for j, p in enumerate(row):
            limit = CFG["input_max" if p.gain * delta > 0 else "input_min"][j]
            best += np.sign(delta) * limit * analytic_step(p, t)
        g = np.maximum(0., 1. - best / abs(delta))
        if g[-1] != 0 or (np.diff(g) > 0).any():
            raise ValueError("Check horizon and monotonicity")
        rows.append(dict(output=OUTPUTS[i], dt_s=dt, horizon_s=t[-1],
                         IAE_div_abs_delta_s=g.sum()*dt, ISE_div_delta2_s=(g*g).sum()*dt,
                         ITAE_div_abs_delta_s2=((t-dt)*g).sum()*dt))
    return rows


def main():
    records = open_loop()
    save("open_loop.csv", records)
    save("steady.csv", steady())
    save("bounds.csv", bounds())
    if not all(r["passed"] for r in records):
        raise SystemExit("FAILED: see results/tables/open_loop.csv")
    print(f"VERIFIED: {len(records)} path/grid checks. Largest error: "
          f"{max(r['max_abs_error'] for r in records):.4g}")


if __name__ == "__main__":
    main()

"""Independently trace article curves, then test consistency of measured traces.

Panels are from Khodadadi et al., Scientific Reports 16, 20973 (2026),
https://doi.org/10.1038/s41598-026-41657-2, CC BY 4.0. The frame coordinates
come from draft D1. This is not the draft's code or the authors' simulator.
"""
import csv
import hashlib
import numpy as np
import pymupdf
from src.plant import CFG, ROOT, OUTPUTS, load, simulate
from scripts.verify import save, TABLES, open_loop

DIG = ROOT / "data/digitized"
FIG = ROOT / "results/figures"
COLUMNS = "seconds,median,low_pixel_value,high_pixel_value,n_pixels"


def trace(pixels, row, color):
    x0, x1, y0, y1 = (int(row[k]) for k in ("x0", "x1", "y0", "y1"))
    red, green, blue = pixels[y0:y1+1, x0:x1+1].transpose(2, 0, 1)
    if color == "red":
        mask = (red > 170) & (green < 90) & (blue < 90)
    else:
        mask = (blue > 150) & (red < 90) & (green < 120)
    h, w = mask.shape
    left, right, top, bottom = (float(row["mask_"+k]) for k in ("left","right","top","bottom"))
    mask[round(top*h):round(bottom*h), round(left*w):round(right*w)] = False
    lo, hi = float(row["vmin"]), float(row["vmax"])
    data = np.full((w, 5), np.nan)
    data[:, 0] = np.linspace(0, float(row["t_end"]), w)
    data[:, 4] = mask.sum(axis=0)
    for x in np.flatnonzero(data[:, 4]):
        values = hi - np.flatnonzero(mask[:, x]) * (hi-lo)/(h-1)
        data[x, 1:4] = np.median(values), values.min(), values.max()
    return data


def digitize():
    pdf = ROOT / "references/s41598-026-41657-2.pdf"
    if hashlib.sha256(pdf.read_bytes()).hexdigest() != CFG["paper_pdf_sha256"]:
        raise ValueError("PDF changed: check image coordinates before use")
    DIG.mkdir(parents=True, exist_ok=True)
    curves, quality = {}, []
    offsets = [(x,y) for x in (-1,0,1) for y in (-1,0,1)]
    shifted = {offset: {} for offset in offsets}
    with pymupdf.open(pdf) as doc, (ROOT/"configs/panels.csv").open(encoding="utf-8") as f:
        last = None
        for row in csv.DictReader(f):
            page = int(row["page"])
            if page != last:
                pix = doc[page-1].get_pixmap(dpi=300, alpha=False, colorspace=pymupdf.csRGB)
                pixels = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, 3)
                last = page
            panel = row["panel"]
            labels = {"8": [("red","nominal")], "9": [("blue","nominal")],
                      "12": [("red","flst"), ("blue","mrac")]}.get(
                          panel[:-1], [("red","case1"), ("blue","case2")])
            for color, name in labels:
                data = trace(pixels, row, color)
                key = f"{panel}_{name}"
                curves[key] = data
                if name == "nominal":
                    for (dx,dy), collection in shifted.items():
                        box = row.copy()
                        for edge in ("0", "1"):
                            box["x"+edge] = int(row["x"+edge]) + dx
                            box["y"+edge] = int(row["y"+edge]) + dy
                        collection[key] = trace(pixels, box, color)
                np.savetxt(DIG/(key+".csv"), data, delimiter=",", header=COLUMNS,
                           comments="", fmt=["%.9f"]*4+["%d"])
                valid = data[:,4] > 0
                if valid.sum() < len(valid)*.25:
                    raise ValueError(f"Insufficient coverage: {key}")
                indices = np.flatnonzero(valid)
                quality.append(dict(trace=key, color=color, n_columns=len(data), missing=int((~valid).sum()),
                                    start_s=data[indices[0],0], end_s=data[indices[-1],0],
                                    max_spacing_s=np.diff(data[valid,0]).max(),
                                    max_vertical_span=np.nanmax(data[:,3]-data[:,2])))
    save("coverage.csv", quality)
    frame_sensitivity(shifted)
    return curves


def interpolate(data, time, col=1):
    # Linear across gaps and nearest endpoint beyond the first/last observed pixel.
    good = np.isfinite(data[:, col])
    return np.interp(time, data[good,0], data[good,col])


def metrics(t, y, y0, target):
    """Signed progress, linearly interpolated crossings and 2% of total step."""
    progress = (y-y0)/(target-y0)
    def crossing(level):
        hits = np.flatnonzero(progress >= level)
        if not hits.size:
            return np.nan
        j = hits[0]
        if j == 0:
            return t[0]
        return np.interp(level, progress[j-1:j+1], t[j-1:j+1])
    outside = np.flatnonzero(abs(progress-1.) > .02)
    idx = outside[-1]+1 if len(outside) else 0
    return dict(t10_s=crossing(.1), t90_s=crossing(.9), rise_s=crossing(.9)-crossing(.1),
                settling_s=t[idx] if idx < len(t) else np.nan,
                overshoot_pct=max(0., 100*(progress.max()-1.)),
                IAE_div_abs_delta_s=np.trapezoid(abs(progress-1),t))


def frame_sensitivity(shifted):
    """Translate all four nominal frames together by up to one pixel at 300 dpi."""
    t = np.arange(601.)
    results = []
    for (dx,dy), curves in shifted.items():
        u = np.column_stack([interpolate(curves[f"9{p}_nominal"], t) for p in "ab"])
        model = simulate(load("nominal"), u, 1., CFG["y0"])
        for i, p in enumerate("ab"):
            obs = interpolate(curves[f"8{p}_nominal"], t)
            met = metrics(t,obs,CFG["y0"][i],CFG["reference"][i])
            results.append(dict(output=OUTPUTS[i],dx_px=dx,dy_px=dy,
                                model_end=model[-1,i], observed_end=obs[-1],
                                rmse=np.sqrt(np.mean((model[:,i]-obs)**2)), **met))
    save("frame_sensitivity.csv", results)


def replay(curves):
    results, comparisons, chart = [], [], {}
    for name in ("nominal", "case1", "case2"):
        inp, out, end = ("9","8",600) if name=="nominal" else ("11","10",1000)
        for dt in CFG["replay_dt_s"]:
            t = np.arange(round(end/dt)+1)*dt
            u, low, high = [np.column_stack([interpolate(curves[f"{inp}{p}_{name}"], t, j)
                                            for p in "ab"]) for j in (1,2,3)]
            model = load(name)
            y = simulate(model, u, dt, CFG["y0"])
            # Pixel envelopes under monotone path dynamics, conditional on same interpolation.
            ymin, ymax = np.zeros_like(y), np.zeros_like(y)
            for i in range(2):
                positive = np.array([path.gain >= 0 for path in model[i]])
                ymin[:,i] = simulate(model, np.where(positive,low,high), dt, CFG["y0"])[:,i]
                ymax[:,i] = simulate(model, np.where(positive,high,low), dt, CFG["y0"])[:,i]
            obs = np.column_stack([interpolate(curves[f"{out}{p}_{name}"], t) for p in "ab"])
            for i, key in enumerate(OUTPUTS):
                diff = y[:,i] - obs[:,i]
                results.append(dict(scenario=name, dt_s=dt, output=key,
                                    rmse=np.sqrt(np.mean(diff**2)), max_abs=np.abs(diff).max(),
                                    observed_last=obs[-1,i], replay_last=y[-1,i],
                                    input_span_low_last=ymin[-1,i], input_span_high_last=ymax[-1,i]))
                if name=="nominal":
                    comparisons.append(dict(output=key,dt_s=dt,
                        **metrics(t,obs[:,i],CFG["y0"][i],CFG["reference"][i])))
            if dt == CFG["replay_dt_s"][0]:
                chart[name] = (t, obs, y, ymin, ymax)
                np.savetxt(TABLES/f"replay_{name}.csv", np.column_stack([t,u,obs,y,ymin,ymax]),
                           header="t_s,DPM,SNP,CO_obs,MAP_obs,CO_model,MAP_model,CO_low,MAP_low,CO_high,MAP_high",
                           comments="", delimiter=",", fmt="%.8f")
    save("replay.csv", results)
    save("figure8_metrics.csv", comparisons)
    return chart


def plot(chart):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    FIG.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(3,2,figsize=(11.5,9.5))
    fig.subplots_adjust(top=.83, left=.095, right=.97, bottom=.12, wspace=.22, hspace=.47)
    fig.text(.055,.953,"Apakah kurva masukan dan keluaran sesuai?",weight="bold",size=18,color="#142d44")
    fig.text(.055,.92,"Masukan hasil digitasi diterapkan pada model artikel dengan tunda tetap dan riwayat awal nol.",size=11)
    for row, (name, (t,obs,y,ymin,ymax)) in enumerate(chart.items()):
        label = ["Nominal  ·  Gbr. 9 → 8", "Kasus 1  ·  Gbr. 11 → 10", "Kasus 2  ·  Gbr. 11 → 10"][row]
        for i, ax in enumerate(axes[row]):
            ax.set_title(label,loc="left",size=11,color="#142d44",weight="bold")
            ax.set(xlim=(0,t[-1]), ylabel=["CO  [mL/(min·kg)]","MAP  [mmHg]"][i])
            if row==2: ax.set_xlabel("Waktu (s)")
            ax.spines[["top","right"]].set_visible(False)
            ax.grid(axis="y",color="#d7e0e6",lw=.7)
            p1, = ax.plot(t,obs[:,i],color="#12647b",lw=2.3,label="Keluaran pada grafik artikel")
            p2, = ax.plot(t,y[:,i],color="#bc481b",lw=1.9,ls="--",label="Keluaran model dari masukan grafik")
            p3 = ax.fill_between(t,ymin[:,i],ymax[:,i],color="#efaa62",alpha=.34,label="Rentang dari tebal garis masukan")
    fig.legend(handles=[p1,p2,p3],loc="upper left",bbox_to_anchor=(.045,.905),ncol=3,frameon=False,fontsize=10)
    fig.text(.055,.042,"Sumber grafik  ·  Khodadadi dkk. (2026), Gbr. 8–11, DOI 10.1038/s41598-026-41657-2, CC BY 4.0.",size=9)
    fig.text(.055,.022,"Garis putus-putus berasal dari simulasi loop terbuka. Arsiran hanya mencakup variasi vertikal piksel masukan.",size=9)
    fig.savefig(FIG/"audit_io.png",dpi=170)
    plt.close(fig)


if __name__ == "__main__":
    if not all(r["passed"] for r in open_loop()):
        raise SystemExit("Open-loop tests failed")
    traces = digitize()
    plot(replay(traces))
    print(f"{len(traces)} traces. See results/tables/coverage.csv for gaps.")

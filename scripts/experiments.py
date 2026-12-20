"""Evaluate locked controllers against the article, then challenge assumptions."""
from dataclasses import replace
import csv
import numpy as np
from src.plant import CFG, INPUTS, OUTPUTS, ROOT
from src.closed_loop import run, patient, NOMINAL, DELTA
from src.control import PARAM, ratios
from scripts.tune import read, OUTPUT
from scripts.verify import save, SCENARIOS
from scripts.audit_figures import metrics, interpolate, DIG


def observed(name,t):
    panels = ("8a","8b","9a","9b") if name=="nominal" else ("10a","10b","11a","11b")
    return np.column_stack([interpolate(np.loadtxt(DIG/f"{panel}_{name}.csv",
                                      delimiter=",",skiprows=1),t) for panel in panels])


def summarize(r):
    t = r["t"]
    mask = t>=t[-1]-PARAM["last_window_s"]
    rows = []
    for j,key in enumerate(OUTPUTS):
        y,u = r["y"][:,j], r["u"][:,j]
        error = CFG["reference"][j]-y
        m = metrics(t,y,CFG["y0"][j],CFG["reference"][j])
        tail = abs(error[mask]).mean()
        rows.append(dict(output=key,**m,final=y[-1],absolute_final_error=abs(error[-1]),
                         tail_mae=tail,tail_peak_to_peak=np.ptp(y[mask]),
                         measured_tail_mae=abs(CFG["reference"][j]-r["measurement"][mask,j]).mean(),
                         IAE=np.trapezoid(abs(error),t),ISE=np.trapezoid(error**2,t),
                         ITAE=np.trapezoid(t*abs(error),t),input=INPUTS[j],
                         final_input=u[-1],max_input=max(u),min_input=min(u),
                         clipped_pct=100*np.mean(abs(u[:-1]-r["request"][:-1,j])>1e-10),
                         total_variation=abs(np.diff(u,prepend=0.)).sum()))
    return rows


def export_trace(filename,r):
    fields = ["t_s"]
    arrays = [r["t"]]
    for key in ("y","measurement","feedback","residual","u","request"):
        arrays.append(r[key])
        labels = INPUTS if key in ("u","request") else OUTPUTS
        fields.extend(f"{key}_{v}" for v in labels)
    for i,key in enumerate(OUTPUTS):
        fields.extend(f"{g}_{key}" for g in ("Kp","Ki","Kd"))
        arrays.append(r["gains"][:,i,:])
    np.savetxt(OUTPUT/filename,np.column_stack(arrays),delimiter=",",fmt="%.12g",
               header=",".join(fields),comments="")


def primary(designs):
    with (ROOT/"configs/paper_table6.csv").open(encoding="utf-8") as f:
        printed = {(row["controller"],row["output"]):row for row in csv.DictReader(f)}
    rows,comparison = [],[]
    for case in SCENARIOS:
        horizon = PARAM["nominal_s" if case=="nominal" else "stress_s"]
        for name,design in designs.items():
            r = run(design,patient(case),horizon=horizon)
            export_trace(f"{case}_{name}.csv",r)
            rmse = np.sqrt(np.mean((np.column_stack([r["y"],r["u"]])-observed(case,r["t"]))**2,axis=0))
            for j,m in enumerate(summarize(r)):
                rows.append(dict(scenario=case,controller=name,**m,
                                 output_rmse_vs_fig=rmse[j] if design.fuzzy else "",
                                 input_rmse_vs_fig=rmse[j+2] if design.fuzzy else ""))
                if case=="nominal":
                    target = printed[name,m["output"]]
                    for sim,paper in (("rise_s","rise_time"),("settling_s","settling_time"),
                                      ("overshoot_pct","overshoot_pct"),("absolute_final_error","SSE"),
                                      ("IAE","IAE"),("ISE","ISE"),("ITAE","ITAE")):
                        ref = float(target[paper])
                        comparable = sim in ("rise_s","settling_s","overshoot_pct")
                        comparison.append(dict(controller=name,output=m["output"],article_field=paper,
                            value_printed=ref,model_field=sim,model_value=m[sim],
                            conditional_difference=m[sim]-ref if comparable else "",
                            note="only if definitions match" if comparable else "definition or scale unknown"))
    save("closed_loop.csv",rows)
    save("table6_comparison.csv",comparison)


def challenges(designs):
    rows = []
    horizon = PARAM["stress_s"]
    for name,design in designs.items():
        def record(label,model=NOMINAL,**kwargs):
            r = run(design,model,horizon=horizon,**kwargs)
            ms = summarize(r)
            passed = all(m["tail_mae"]<2 for m in ms)
            for m in ms:
                rows.append(dict(controller=name,challenge=label,seed=kwargs.get("seed",""),
                                 both_tail_mae_lt_2=passed,**m))
        record("nominal")
        for scale in (.5,1.5):
            record(f"gain_{scale}",patient(scale=scale))
        for shift in (-20,20):
            record(f"delay_{shift}",patient(shift=shift))
        record("variable_40_60",variable=True)
        for sd in PARAM["noise_sd"]:
            for seed in PARAM["noise_seeds"]:
                record(f"noise_{sd}",noise_sd=sd,seed=seed)
    save("robustness.csv",rows)
    summary = []
    for key in dict.fromkeys((r["controller"],r["challenge"]) for r in rows):
        subset = [r for r in rows if (r["controller"],r["challenge"])==key]
        entry = dict(controller=key[0],challenge=key[1],n=len(subset)//2,
                     passed=sum(r["both_tail_mae_lt_2"] for r in subset)//2)
        for col in OUTPUTS:
            for metric in ("tail_mae","IAE","tail_peak_to_peak","clipped_pct","total_variation","measured_tail_mae"):
                values = [r[metric] for r in subset if r["output"]==col]
                entry[f"{metric}_{col}"] = np.mean(values)
                if metric=="tail_mae":
                    entry[f"sd_{col}"] = np.std(values,ddof=1) if len(values)>1 else ""
        summary.append(entry)
    save("robustness_summary.csv",summary)


def sensitivity(design):
    rows = []
    def record(label,ctrl=design,model=NOMINAL,**kwargs):
        r = run(ctrl,model,**kwargs)
        for m in summarize(r):
            rows.append(dict(test=label,**m))
    record("base")
    record("dt_0.5",h=.5)
    record("dt_0.25",h=.25)
    record("no_antiwindup",antiwindup=False)
    record("no_D_filter",derivative_s=0.)
    record("diagonal_MSP",diagonal=True)
    record("MAP_fig7_inputs",map_shape="fig7")
    record("without_MSP",replace(design,predictor=False))
    frozen = tuple(replace(g,kp=g.kp*p,ki=g.ki*i,kd=g.kd*d)
                   for g in design.gains for p,i,d in [ratios(0.,0.)])
    record("center_frozen",replace(design,fuzzy=False,gains=frozen))
    for a in (.5,2.):
        record(f"E_x{a}",e_factor=a)
        record(f"CE_x{a}",rate_factor=a)
    for field in ("lam","mu"):
        for delta in (-.1,.1):
            gains = tuple(replace(g,**{field:getattr(g,field)+delta}) for g in design.gains)
            record(f"{field}_{delta:+.1f}",replace(design,gains=gains))
    for tf in (0,8,13,20):
        record(f"delay_minus20_tf{tf}",model=patient(shift=-20),tf=tf)
    save("controller_sensitivity.csv",rows)


def main():
    designs = read()
    primary(designs)
    challenges(designs)
    sensitivity(designs["FLST-FOPID-MSP"])


if __name__=="__main__":
    main()

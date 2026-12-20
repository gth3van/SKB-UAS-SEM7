"""Independent nominal search. No digitized curves or article scores are read."""
from dataclasses import asdict
import json
import numpy as np
from src.control import Gains, PARAM, ratios
from src.closed_loop import Design, DESIGNS, DELTA, NOMINAL, run
from src.plant import ROOT, CFG
from scripts.verify import save

SPEC = PARAM["tuning"]
OUTPUT = ROOT/"results/replication"
FILE = OUTPUT/"selected.json"


def decode(vector, name):
    # Parameterize the center gains in units of a diagonal FOPDT time scale.
    def logrange(x,key):
        lo, hi = SPEC[key]
        return lo*(hi/lo)**x

    def linear(x,key):
        lo,hi = SPEC[key]
        return lo+(hi-lo)*x

    fuzzy = name == DESIGNS[2]
    rp,ri,rd = ratios(0,0) if fuzzy else (1.,1.,1.)
    channels = []
    for j,(k,i,d,l,m) in enumerate(np.asarray(vector).reshape(2,5)):
        p = NOMINAL[j][j]
        kp = logrange(k,"Kp_factor") * p.tau_s/(abs(p.gain)*p.delay_s)
        lam,mu = (1.,1.) if name=="PID" else (linear(l,"lambda"),linear(m,"mu"))
        channels.append(Gains(kp/rp, kp/logrange(i,"Ti_s")**lam/ri,
                              kp*logrange(d,"Td_s")**mu/rd,lam,mu))
    return Design(tuple(channels),fuzzy,fuzzy,"PID" if name=="PID" else "GL")


def objective(r):
    t, y, u = r["t"], r["y"], r["u"]
    e = (CFG["reference"]-y)/DELTA
    itae = 2*np.trapezoid(t[:,None]*abs(e),t,axis=0)/t[-1]**2
    overshoot = np.maximum(0.,-e.min(axis=0))
    tv = np.abs(np.diff(u,axis=0,prepend=np.zeros((1,2)))).sum(axis=0)/CFG["input_max"]
    return np.mean(itae+SPEC["overshoot_penalty"]*overshoot+SPEC["variation_penalty"]*tv)


def search(name):
    rng = np.random.default_rng(SPEC["seed"])
    pool = []
    records = []
    def evaluate(x,stage):
        score = float(objective(run(decode(x,name))))
        if not np.isfinite(score):
            raise FloatingPointError(name)
        pool.append((score,len(records),x))
        records.append(dict(design=name,trial=len(records),stage=stage,objective=score,
                            **{f"x{j}":v for j,v in enumerate(x)}))
    for x in rng.random((SPEC["global_trials"],10)):
        evaluate(x,0)
    for stage in range(1,SPEC["rounds"]+1):
        sigma = .16*.6**(stage-1)
        for _,_,center in sorted(pool)[:SPEC["elite_count"]]:
            for delta in rng.normal(0,sigma,(SPEC["per_elite"],10)):
                evaluate(np.clip(center+delta,0,1),stage)
    score,idx,x = min(pool)
    return dict(trial=idx,score=score,design=asdict(decode(x,name))), records


def read():
    saved = json.loads(FILE.read_text(encoding="utf-8"))
    designs = {}
    for name,row in saved.items():
        obj = row["design"]
        obj["gains"] = tuple(Gains(**g) for g in obj["gains"])
        designs[name] = Design(**obj)
    return designs


def main():
    OUTPUT.mkdir(parents=True,exist_ok=True)
    selected, history = {}, []
    for name in DESIGNS:
        selected[name], trials = search(name)
        history.extend(trials)
        print(name,len(trials),selected[name],flush=True)
    FILE.write_text(json.dumps(selected,indent=2)+"\n",encoding="utf-8")
    save("tuning_history.csv",history)


if __name__=="__main__":
    main()

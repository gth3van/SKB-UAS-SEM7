"""Fixed-step feedback simulation. Physical time is seconds, column order CO/MAP."""
from dataclasses import dataclass, replace
from math import exp, expm1, floor, sin, pi
import numpy as np
from .plant import CFG, load
from .control import Channel, PARAM

NOMINAL = load("nominal")
DELTA = np.subtract(CFG["reference"], CFG["y0"])
DESIGNS = ("PID","FOPID","FLST-FOPID-MSP")


@dataclass(frozen=True)
class Design:
    gains: tuple
    fuzzy: bool = False
    predictor: bool = False
    engine: str = "GL"


def patient(name="nominal", scale=1., shift=0.):
    return tuple(tuple(replace(p, gain=p.gain*scale, delay_s=p.delay_s+shift)
                       if p.gain else p for p in row) for row in load(name))


def paths(model,h,fast=False,diagonal=False):
    terms = []
    for i,row in enumerate(model):
        for j,p in enumerate(row):
            if p.gain and (not diagonal or i==j):
                terms.append((i,j,0 if fast else p.samples(h),exp(-h/p.tau_s),
                              -p.gain*expm1(-h/p.tau_s),p.tau_s,p.gain))
    return terms


class Bank:
    """One state per active path. At k, accumulate inputs over [(k-1)h,kh)."""
    def __init__(self, model, h, **kwargs):
        self.terms = paths(model,h,**kwargs)
        self.x = [0.]*len(self.terms)
        self.h = h

    def read(self, u, k, profile=None):
        y = [0.,0.]
        if not k:
            return y
        for m,(i,j,d,a,b,tau,gain) in enumerate(self.terms):
            if profile is None:
                effect = b*u[k-1-d,j] if k>d else 0.
            else:
                # Piecewise-linear retarded time s=t-T(t). Integrate held input exactly.
                start = k-1-profile[k-1,j]/self.h
                stop = k-profile[k,j]/self.h
                if stop <= start or stop > k:
                    raise ValueError("Delay must be causal with increasing retarded time")
                effect = 0.
                for n in range(max(0,floor(start)), min(k,floor(stop)+1)):
                    left = max(0.,(n-start)/(stop-start))
                    right = min(1.,(n+1-start)/(stop-start))
                    effect += gain*u[n,j]*(exp(-(1-right)*self.h/tau)-exp(-(1-left)*self.h/tau))
            self.x[m] = a*self.x[m]+effect
            y[i] += self.x[m]
        return y


def delay_profile(t):
    """Assumed smooth input-specific delays, linearly interpolated at sample times."""
    return np.column_stack([52.5+7.5*np.cos(2*pi*t/300),50+10*np.sin(2*pi*t/300)])


def run(design, model=NOMINAL, *, horizon=PARAM["nominal_s"], h=PARAM["dt_s"],
        noise_sd=0., seed=None, tf=PARAM["predictor_filter_s"], variable=False,
        diagonal=False, **options):
    n = round(horizon/h)+1
    if h<=0 or abs((n-1)*h-horizon)>1e-9 or tf<0 or (noise_sd and seed is None):
        raise ValueError("Check grid, filter or noise seed")
    t = np.arange(n)*h
    profile = delay_profile(t) if variable else None
    noise = np.random.default_rng(seed).normal(0,noise_sd,(n,2)) if noise_sd else np.zeros((n,2))
    channels = [Channel(g,j,h,n,fuzzy=design.fuzzy,engine=design.engine,**options)
                for j,g in enumerate(design.gains)]
    plant = Bank(model,h)
    if design.predictor:
        fast = Bank(NOMINAL,h,fast=True,diagonal=diagonal)
        delayed = Bank(NOMINAL,h,diagonal=diagonal)
    filtered = [0.,0.]
    a = exp(-h/tf) if tf else 0.
    u, y, feedback, request, residual = [np.zeros((n,2)) for _ in range(5)]
    gains = np.empty((n,2,3))
    for k in range(n):
        actual = plant.read(u,k,profile)
        if design.predictor:
            nd = fast.read(u,k)
            yd = delayed.read(u,k)
        for j,sign in enumerate((1.,-1.)):
            y[k,j] = actual[j]+CFG["y0"][j]
            estimate = actual[j]+noise[k,j]
            if design.predictor:
                diff = estimate-yd[j]
                residual[k,j] = diff
                estimate = nd[j]+(filtered[j] if tf else diff)
                filtered[j] = a*filtered[j]+(1-a)*diff
            feedback[k,j] = estimate
            e = sign*(DELTA[j]-estimate)
            out = channels[j].step(e,-sign*estimate)
            u[k,j],request[k,j] = out[:2]
            gains[k,j,:] = out[2:]
    if not np.isfinite(request).all():
        raise FloatingPointError("Nonfinite requested input")
    return dict(t=t,y=y,u=u,request=request,gains=gains,feedback=feedback,
                residual=residual,measurement=y+noise)

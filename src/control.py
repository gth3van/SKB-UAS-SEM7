"""Two independent signed channels. No drug-unit conversion or clinical use."""
from dataclasses import dataclass
from math import exp
import csv
import json
import numpy as np
from .plant import ROOT, CFG

PARAM = json.loads((ROOT/"configs/replication.json").read_text(encoding="utf-8"))
LABELS = ("NL","NS","ZE","PS","PL")
LEVELS = ("PVS","PS","PMS","PM","PML","PL","PVL")


def rules():
    with (ROOT/"configs/paper_rules.csv").open(encoding="utf-8") as f:
        records = {(r["gain"],r["CE"]): r for r in csv.DictReader(f)}
    return tuple(tuple(tuple(LEVELS.index(records[g,c]["E_"+e])/6
                             for g in ("Kp","Ki","Kd")) for e in LABELS) for c in LABELS)


RULES = rules()

# Approximate vertices read from Fig. 7a and 7c. Diagnostic branch for MAP only.
FIG_E = ((-10,-10,6.5),(-1,5.5,23),(6.5,15,23),(6.5,23,31.5),(23,40,40))
FIG_DE = ((-5,-5,-1.5),(-4,-2.5,0),(-2,0,2),(0,2.5,4),(1.5,5,5))


def triangles(x,sets):
    x = min(sets[-1][2],max(sets[0][0],x))
    return [1. if x==b else (x-a)/(b-a) if a<x<b else (c-x)/(c-b) if b<x<c else 0.
            for a,b,c in sets]


def fig7_ratios(e,ce,floor):
    # Change input membership geometry only, holding output scaling fixed.
    w = np.minimum.outer(triangles(ce,FIG_DE),triangles(e,FIG_E))
    return floor+(1.-floor)*(w[:,:,None]*RULES).sum(axis=(0,1))/w.sum()


def active(x):
    """Two adjacent hat functions centered at -1,-0.5,0,0.5,1; endpoint shoulders."""
    location = min(4., max(0., 2.*(x+1.)))
    j = min(3, int(location))
    right = location - j
    return (j,1.-right), (j+1,right)


def ratios(e, ce, floor=PARAM["gain_floor"]):
    """Eqs. 7-8. Weights use min. Equal-spaced fixed centers are an assumption."""
    a = b = c = total = 0.
    cols = active(e)
    for i, x in active(ce):
        for j, y in cols:
            w = min(x,y)
            p, q, r = RULES[i][j]
            a += w*p
            b += w*q
            c += w*r
            total += w
    scale = (1.-floor)/total
    return floor+a*scale, floor+b*scale, floor+c*scale


@dataclass(frozen=True)
class Gains:
    kp: float
    ki: float
    kd: float
    lam: float
    mu: float


def weights(order, h, length):
    """Full Grünwald-Letnikov coefficients including h to the power -order."""
    if h <= 0 or length < 1:
        raise ValueError("Invalid GL grid")
    w = np.ones(length)
    w[1:] = 1. - (1.+order)/np.arange(1, length)
    return np.cumprod(w)*h**(-order)


class Channel:
    """e is already signed for actuator direction. D acts on negative feedback only."""
    def __init__(self, gains, index, h, length, *, fuzzy=False, antiwindup=True,
                 derivative_s=PARAM["derivative_filter_s"], rate_factor=1., e_factor=1.,
                 engine="GL", floor=PARAM["gain_floor"], map_shape="uniform"):
        self.use_fig = index==1 and map_shape=="fig7"
        self.g, self.h = gains, h
        self.fuzzy, self.aw, self.floor = fuzzy, antiwindup, floor
        self.emax = PARAM["error_scale"][index]*e_factor
        self.cemax = PARAM["rate_scale"][index]*rate_factor
        self.cap = CFG["input_max"][index]
        self.alpha = exp(-h/derivative_s) if derivative_s else 0.
        self.prev = self.rate = self.d = self.integral = 0.
        self.k = 0
        self.engine = engine
        if engine == "PID":
            if (gains.lam, gains.mu) != (1,1):
                raise ValueError("PID requires integer orders")
        elif engine == "GL":
            self.wi = weights(-gains.lam, h, length)
            self.wd = weights(gains.mu, h, length)
            self.ei = np.zeros(length)
            self.vd = np.zeros(length)
        else:
            raise ValueError(engine)

    def step(self, e, v):
        """v = -signed measured/predicted output deviation, zero before k=0."""
        k, g = self.k, self.g
        raw_rate = (v-self.prev)/self.h
        self.rate = self.alpha*self.rate + (1-self.alpha)*raw_rate
        p, i, d = ratios(e/self.emax, self.rate/self.cemax, self.floor) if self.fuzzy else (1.,1.,1.)
        if self.fuzzy and self.use_fig:
            p,i,d = fig7_ratios(e,self.rate,self.floor)
        kp, ki, kd = g.kp*p, g.ki*i, g.kd*d
        if self.engine == "PID":
            past, coeff = self.integral, self.h
            raw_d = raw_rate
        else:
            self.vd[k] = v
            raw_d = float(np.dot(self.wd[:k+1],self.vd[k::-1]))
            past = float(np.dot(self.wi[1:k+1],self.ei[:k][::-1]))
            coeff = self.wi[0]
        self.d = self.alpha*self.d + (1-self.alpha)*raw_d
        base = kp*e + ki*past + kd*self.d
        requested = base + ki*coeff*e
        u = min(self.cap, max(0., requested))
        # Limit only the new integral contribution that would drive further into clipping.
        admitted = e
        if self.aw and ki > 0 and (requested-u)*e > 0:
            admitted = e * min(1., max(0., (u-base)/(ki*coeff*e)))
        self.integral = past + coeff*admitted
        if self.engine == "GL":
            self.ei[k] = admitted
        self.prev = v
        self.k += 1
        return u, requested, kp, ki, kd

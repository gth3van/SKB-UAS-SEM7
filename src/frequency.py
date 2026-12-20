"""Frozen, unsaturated, infinite-history discrete return matrix L(q), q=z^-1."""
import numpy as np
from .closed_loop import NOMINAL, paths
from .control import PARAM, ratios


def transfer(model,q,h,fast=False):
    p = np.zeros((len(q),2,2),complex)
    for i,j,d,a,b,_,_ in paths(model,h,fast):
        p[:,i,j] = b*q**(d+1)/(1-a*q)
    return p


def response(design,model,q,snapshot="center",h=PARAM["dt_s"]):
    p = transfer(model,q,h)
    if design.predictor:
        b = np.exp(-h/PARAM["predictor_filter_s"])
        filt = (1-b)*q/(1-b*q)
        p = transfer(NOMINAL,q,h,True) + filt[:,None,None]*(p-transfer(NOMINAL,q,h))
    a = np.exp(-h/PARAM["derivative_filter_s"])
    filt_d = (1-a)/(1-a*q)
    rp,ri,rd = ratios(0.,0.) if design.fuzzy and snapshot=="center" else (1.,1.,1.)
    delta = (1-q)/h
    # M = (I + P C) diag(delta^lambda) has a finite limit even at q=1.
    scale = np.stack([delta**g.lam for g in design.gains],axis=1)
    numerator = np.column_stack([
        sign*(g.ki*ri + scale[:,i]*(g.kp*rp + g.kd*rd*delta**g.mu*filt_d))
        for i,(g,sign) in enumerate(zip(design.gains,(1,-1)))])
    m = p*numerator[:,None,:] + np.eye(2)*scale[:,None,:]
    characteristic = m[:,0,0]*m[:,1,1]-m[:,0,1]*m[:,1,0]
    nonzero = q!=1
    loop = p[nonzero]*(numerator[nonzero]/scale[nonzero])[:,None,:]
    return characteristic,loop


def winding(half):
    """Argument change along q=exp(+i theta), reflected by conjugate symmetry."""
    if np.min(abs(half))==0:
        raise ArithmeticError("Zero on contour")
    steps = np.angle(half[1:]/half[:-1])
    return int(round(steps.sum()/np.pi)),np.max(abs(steps))


def margins(w,z):
    """All crossings on 0 < omega <= Nyquist. Other loop opened."""
    def crossings(values):
        ix = np.flatnonzero((values[1:]*values[:-1]<0) | (values[1:]==0))
        for i in ix:
            if values[i]==values[i+1]:
                continue
            f = values[i]/(values[i]-values[i+1])
            yield w[i]+f*(w[i+1]-w[i]), z[i]+f*(z[i+1]-z[i])
    pm = [(freq,np.angle(-point,deg=True)) for freq,point in crossings(abs(z)-1)]
    # exp(-i*pi) has a tiny imaginary residue at the real Nyquist endpoint.
    im = z.imag.copy()
    if abs(im[-1]) < 1e-12*abs(z[-1]):
        im[-1] = 0.
    gm = [(freq,1/abs(point.real)) for freq,point in crossings(im) if point.real<0]
    return pm,gm


def analyze(design,model,snapshot="center",n=16384):
    theta = np.r_[0.,np.geomspace(1.e-9,.01,n//8,endpoint=False),np.linspace(.01,np.pi,n+1)]
    w = theta[1:]/PARAM["dt_s"]
    char,loop = response(design,model,np.exp(1j*theta),snapshot)
    roots,step = winding(char)
    # Real coefficients: q=exp(-i*theta) is the positive-frequency response.
    loop = loop.conj()
    s_peak = 1./np.linalg.svd(np.eye(2)+loop,compute_uv=False)[:,-1]
    return roots,step,w,loop,s_peak

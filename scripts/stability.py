"""Multivariable characteristic check and individual open-channel gain/phase margins."""
import math
import numpy as np
from src.frequency import analyze,margins,response
from src.closed_loop import patient
from src.plant import OUTPUTS
from scripts.tune import read
from scripts.verify import save


def main():
    records,all_crossings = [],[]
    for name,ctrl in read().items():
        for label,plant in [("nominal",patient()),("case1",patient("case1")),
                            ("gain_1.5",patient(scale=1.5)),("delay_-20",patient(shift=-20)),
                            ("delay_20",patient(shift=20))]:
            for freeze in (["center","upper"] if ctrl.fuzzy else ["fixed"]):
                results = [analyze(ctrl,plant,freeze,n) for n in (8192,32768)]
                roots,step,w,L,S = results[-1]
                for j,out in enumerate(OUTPUTS):
                    pm,gm = margins(w,L[:,j,j])
                    meta = dict(controller=name,scenario=label,freeze=freeze,channel=out)
                    for typ,points in (("PM_deg",pm),("GM_ratio",gm)):
                        for omega,value in points:
                            all_crossings.append(dict(**meta,kind=typ,omega_rad_s=omega,value=value))
                    wc,phase = min(pm,key=lambda m:abs(m[1]),default=("", ""))
                    wp,gain = min(gm,key=lambda m:abs(math.log(m[1])),default=("", ""))
                    records.append(dict(**meta,PM_deg=phase,omega_gc=wc,GM_ratio=gain,omega_pc=wp,
                                        n_pm=len(pm),n_gm=len(gm),roots_q_coarse=results[0][0],
                                        roots_q_fine=roots,max_phase_step_rad=step,
                                        peak_sigma_S_coarse=results[0][-1].max(),
                                        peak_sigma_S=S.max(),peak_rad_s=w[S.argmax()]))
    save("margins.csv",records)
    save("all_crossings.csv",all_crossings)
    # Independent of the winding count, refine one pair of characteristic zeros.
    ctrl = read()["FLST-FOPID-MSP"]
    model = patient("case1")
    zeros = []
    for sign in (-1,1):
        q = np.exp(sign*1j*.03)
        for _ in range(30):
            v,d = response(ctrl,model,np.array([q,q+1e-7]))[0]
            if abs(v)<1e-14:
                break
            q -= v*1e-7/(d-v)
        _,loop = response(ctrl,model,np.array([q]))
        residual = abs(np.linalg.det(np.eye(2)+loop[0]))
        if residual>1e-8 or abs(q)>=1:
            raise ArithmeticError("Reassess Case 1 roots for changed design")
        zeros.append(dict(scenario="case1",freeze="center",initial_angle=sign*.03,
                          q_real=q.real,q_imag=q.imag,z_real=(1/q).real,z_imag=(1/q).imag,
                          abs_z=abs(1/q),det_residual=residual))
    save("case1_characteristic_roots.csv",zeros)


if __name__=="__main__":
    main()

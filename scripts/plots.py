"""Rebuild the replication figures from saved traces and controller configuration."""
import csv
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
from src.control import LABELS, active, FIG_E, FIG_DE, triangles
from src.closed_loop import DESIGNS, patient
from src.frequency import analyze
from src.plant import ROOT
from scripts.tune import OUTPUT, read
from scripts.experiments import observed
from scripts.verify import TABLES

FIG = ROOT/"results/figures"
NAVY, TEAL, ORANGE, INDIGO = "#192f45","#007e78","#c74d24","#5965ab"
COLORS = (ORANGE,INDIGO,TEAL)
SRC = "Kurva artikel diolah dari Khodadadi dkk. (2026), DOI 10.1038/s41598-026-41657-2, CC BY 4.0."
plt.rcParams.update({"font.size":11,"axes.spines.top":False,"axes.spines.right":False,
                     "axes.titleweight":"bold","axes.titlelocation":"left","axes.titlepad":9,
                     "text.color":NAVY,"axes.labelcolor":NAVY,"axes.edgecolor":"#9aaab6",
                     "xtick.color":NAVY,"ytick.color":NAVY,"axes.grid":True,
                     "grid.color":"#e3eaef","axes.axisbelow":True,"axes.grid.axis":"y"})


def trace(case,name):
    return np.genfromtxt(OUTPUT/f"{case}_{name}.csv",delimiter=",",names=True)


def canvas(title,subtitle,h=6.55,rows=2):
    fig,ax=plt.subplots(rows,2,figsize=(11.6,h))
    fig.subplots_adjust(top=.78 if rows==2 else .69,bottom=.155 if rows==2 else .22,
                        left=.075,right=.965,wspace=.20,hspace=.49)
    fig.text(.045,.944,title,fontsize=18,weight="bold")
    fig.text(.045,.887 if rows==2 else .855,subtitle,fontsize=11)
    return fig,ax


def finish(fig,name,handles,note):
    fig.legend(handles=handles,loc="upper left",bbox_to_anchor=(.034,.88 if fig.get_figheight()>5 else .84),
               frameon=False,ncol=len(handles),columnspacing=1.5,fontsize=10.5)
    fig.text(.045,.025,note,color="#3c5668",fontsize=9.5)
    fig.savefig(FIG/f"{name}.png",dpi=165)
    plt.close(fig)


def legend(text,color,ls="-"):
    return Line2D([0],[0],color=color,ls=ls,lw=2.2,label=text)


def nominal():
    fig,axes=canvas("Respons nominal selama 600 detik","Gambar 8 dan 9 artikel dibandingkan dengan tiga pengendali yang ditala secara independen.")
    data=[trace("nominal",name) for name in DESIGNS]
    t=data[0]["t_s"]
    obs=observed("nominal",t)
    for j,(a,key,title) in enumerate(zip(axes.flat,("y_CO","y_MAP","u_DPM","u_SNP"),
            ("CO  ·  mL/(menit·kg)","MAP  ·  mmHg","DPM  ·  skala model","SNP  ·  skala model"))):
        if j<2:
            a.axhspan([99.6,119.6][j],[100.4,120.4][j],color="#dcebe6")
        for d,c in zip(data,COLORS):
            a.plot(t,d[key],c=c,lw=2 if c==TEAL else 1.4)
        a.plot(t,obs[:,j],c=NAVY,ls="--",lw=1.7)
        a.set(title=title,xlim=(0,600))
        if j>=2:
            a.set_xlabel("Waktu (s)")
            a.set_ylim(bottom=-.15)
    finish(fig,"nominal", [legend(n,c) for n,c in zip(DESIGNS,COLORS)]+[legend("Artikel, digitasi",NAVY,"--")],
           SRC+"  Pita hijau menunjukkan ±2% perubahan target.")


def extremes():
    fig,axes=canvas("Keluaran saat parameter plant berubah","Gain pengendali dan model internal MSP tetap sama dengan pengujian nominal.")
    for row,case in enumerate(["case1","case2"]):
        d=trace(case,DESIGNS[-1])
        t=d["t_s"]
        obs=observed(case,t)
        for j,key in enumerate(("y_CO","y_MAP")):
            a=axes[row,j]
            a.plot(t,d[key],c=TEAL,lw=1.8)
            a.plot(t,obs[:,j],c=NAVY,ls="--",lw=1.7)
            a.set(title=f"Kasus {row+1}   ·   "+["CO  [mL/(menit·kg)]","MAP  [mmHg]"][j],xlim=(0,1000))
            if row:
                a.set_xlabel("Waktu (s)")
                a.axhline([86,130][j],c=ORANGE,ls=":",lw=1.8)
    finish(fig,"extremes",[legend(DESIGNS[-1],TEAL),legend("Gambar 10, digitasi",NAVY,"--"),
                           legend("Batas tunak Kasus 2",ORANGE,":")],SRC)


def scheduling():
    fig,axes=canvas("Perubahan gain selama pelacakan nominal","Setiap kurva dibagi batas atas gain pada kanal yang sama. Garis putus-putus menunjukkan rasio pada galat nol.",4.6,1)
    d=trace("nominal",DESIGNS[-1])
    for j,g in enumerate(read()[DESIGNS[-1]].gains):
        a=axes[j]
        channel=["CO","MAP"][j]
        for key,color,base in zip(["Kp","Ki","Kd"],COLORS,[.25,.25,.10]):
            a.plot(d["t_s"],d[key+"_"+channel]/getattr(g,key.lower()),c=color,lw=1.65)
            a.axhline(base,c=color,ls="--",lw=.7)
        a.set(title=channel,xlim=(0,300),ylim=(0,1.04),xlabel="Waktu (s)")
    finish(fig,"gains",[legend(n,c) for n,c in zip(["Kp","Ki","Kd"],COLORS)],
           "Jendela 0–300 s memperlihatkan transien. Deret lengkap 0–600 s tersedia dalam CSV.")


def membership():
    fig,axes=canvas("Fungsi keanggotaan yang diuji","Baris atas memakai normalisasi simetris. Baris bawah memakai perkiraan geometri Gambar 7a dan 7c untuk MAP.")
    colors=[INDIGO,TEAL,NAVY,ORANGE,"#a34b88"]
    for j,a in enumerate(axes.flat):
        sets = (FIG_E,FIG_DE)[j%2]
        x = np.linspace(-1,1,301) if j<2 else np.linspace(sets[0][0],sets[-1][-1],301)
        m = np.array([[dict(active(v)).get(i,0.) for i in range(5)] if j<2 else triangles(v,sets) for v in x])
        for i,c in enumerate(colors):
            a.plot(x,m[:,i],c=c,lw=2.)
        a.set(title=["Galat / 20","Laju galat tersaring / 0,5","Galat bertanda MAP (mmHg)","Laju tersaring MAP (mmHg/s)"][j],
              xlim=(x.min(),x.max()),ylim=(0,1.05))
    finish(fig,"membership",[legend(n,c) for n,c in zip(LABELS,colors)],SRC)


def robustness():
    with (TABLES/"robustness_summary.csv").open(encoding="utf-8") as f:
        rows=list(csv.DictReader(f))
    fig,axes=canvas("Galat absolut rata-rata pada 100 detik terakhir","Skala logaritmik. Nilai lebih rendah berarti pelacakan lebih dekat dengan target pada akhir simulasi 1.000 s.",4.9,1)
    labels=["Nom.","K ×0,5","K ×1,5","−20 s","+20 s","T(t)","σ 0,5","σ 2"]
    for a,key in zip(axes,["CO","MAP"]):
        for j,(name,color) in enumerate(zip(DESIGNS,COLORS)):
            vals=[float(r["tail_mae_"+key]) for r in rows if r["controller"]==name]
            a.scatter(np.arange(len(vals))+(j-1)*.15,vals,c=color,marker=["o","s","D"][j],s=39,zorder=3)
        a.axhline(2.,color=NAVY,ls="--",lw=1.)
        a.set_xticks(np.arange(8),labels,fontsize=9)
        a.set(yscale="log",title=key+("  ·  mL/(menit·kg)" if key=="CO" else "  ·  mmHg"),ylim=(.0002,15))
    handles=[Line2D([0],[0],c=c,marker=m,ls="none",label=n) for c,m,n in zip(COLORS,"osD",DESIGNS)]
    finish(fig,"robustness",handles+[legend("Ambang 2",NAVY,"--")],
           "K dikalikan serentak. T(t) berkisar 40–60 s. Dua skenario derau menampilkan rata-rata 10 benih pada keluaran sebenarnya.")


def sensitivity():
    fig,axes=canvas("Sensitivitas multivariabel pada gain tetap","Nilai singular terbesar dari (I + L)⁻¹. Pengendali fuzzy dibekukan pada pusat aturan.",4.8,1)
    designs=read()
    for j,case in enumerate(["nominal","case1"]):
        for name,c in zip(DESIGNS,COLORS):
            _,_,w,_,s=analyze(designs[name],patient(case),n=8192)
            axes[j].semilogx(w,s,c=c,lw=1.6)
        axes[j].set(title=["Nominal","Kasus 1"][j],xlim=(1e-4,np.pi),xlabel="Frekuensi (rad/s)")
    finish(fig,"sensitivity",[legend(n,c) for n,c in zip(DESIGNS,COLORS)],
           "Pada Kasus 1 terdapat akar tak stabil. Besaran frekuensi pada panel kanan tidak dapat ditafsirkan sebagai norma sistem stabil.")


def main():
    FIG.mkdir(parents=True,exist_ok=True)
    for fn in (nominal,extremes,scheduling,membership,robustness,sensitivity):
        fn()


if __name__=="__main__":
    main()

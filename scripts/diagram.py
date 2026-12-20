"""Diagram blok rekonstruksi FLST-FOPID-MSP untuk makalah."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

def main():
    fig, ax = plt.subplots(figsize=(11.4, 4.05))
    fig.subplots_adjust(0, 0, 1, 1)
    ax.set(xlim=(0,11.4), ylim=(0,4.05))
    ax.axis('off')
    ink = '#152e46'
    teal = '#006c66'
    def box(x,y,w,h,t,highlight=False):
        ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.025,rounding_size=0.06',
            fc='#e2f3ef' if highlight else '#f0f4f8', ec=teal if highlight else ink, lw=1.5))
        ax.text(x+w/2,y+h/2,t,ha='center',va='center',color=ink,fontsize=14,linespacing=1.3)
    def arrow(*points,col=ink):
        ax.plot(*zip(*points[:-1]),color=col,lw=1.8)
        ax.annotate('',points[-1],points[-2],arrowprops=dict(color=col,arrowstyle='-|>',lw=1.8,mutation_scale=16,shrinkA=0,shrinkB=1))
    def label(x,y,s):
        ax.text(x,y,s,fontsize=14,ha='center',va='center',color=ink)
    box(.94,2.63,1.6,.95,'Galat\nbertanda')
    box(3.1,2.63,1.86,.95,'FLST dan\nFOPID',True)
    box(5.45,2.63,1.5,.95,'Batas\nmasukan')
    box(7.94,2.63,1.92,.95,'Pasien 2 × 2\ndengan tunda')
    label(.37,3.44,'Δr')
    arrow((.1,3.1),(.92,3.1))
    for a,b in [(2.56,3.07),(4.98,5.43),(6.97,7.91),(9.88,11.25)]:
        arrow((a,3.1),(b,3.1))
    label(2.81,3.41,'e')
    label(7.43,3.56,'u')
    label(10.6,3.51,'Δy')
    box(3.02,.42,5.48,1.32,'Prediktor Smith termodifikasi\nModel tanpa tunda + residual tersaring',True)
    box(9.09,.56,1.99,1.03,'Pengukuran\n+ derau')
    arrow((7.44,3.1),(7.44,1.77),col=teal)
    arrow((10.33,3.1),(10.33,1.62))
    arrow((9.06,1.08),(8.54,1.08),col=teal)
    arrow((3,1.08),(1.74,1.08),(1.74,2.60),col=teal)
    label(.92,1.77,'Δy fb')
    ax.scatter([7.44,10.33],[3.1,3.1],s=30,c=ink,zorder=4)
    fig.savefig(Path(__file__).resolve().parents[1]/'docs'/'diagram_blok.png',dpi=220)
    plt.close(fig)
if __name__ == "__main__":
    main()

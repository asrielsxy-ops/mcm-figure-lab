"""Transaction frequency and fee sensitivity, on two separate scales."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
HERE=Path(__file__).resolve().parent
def draw(rows,faithful):
    fig,(left,right)=plt.subplots(1,2,figsize=(160/25.4,(60 if faithful else 70)/25.4))
    fig.subplots_adjust(left=.105,right=.977,bottom=.32 if faithful else .25,top=.88,wspace=.38)
    for name,axis,color,label in [("Retained fraction",left,"#168111","Retained fraction"),("Fitted return",right,"#ff9933","fitted_curve" if faithful else "Fitted"),("Model return",right,"#3780bf","true_values" if faithful else "Model")]:
        points=[(float(r["setting"]),float(r["value"])) for r in rows if r["series"]==name]
        x,y=zip(*points);axis.plot(x,y,color=color,lw=1.35,label=label)
    left.set(xlim=(0,500),ylim=(0,1.03),xlabel="Number of transactions: n" if faithful else "Number of transactions",ylabel="Earnings discount ratio: aₙ/a₀" if faithful else "Retained fraction")
    right.set(xlim=(0,.20),ylim=(0,115000),xlabel="brokerage: α" if faithful else "Brokerage (%)",ylabel="final return: aₙ" if faithful else "Final return",yticks=[0,50000,100000])
    right.set_xticks([0,.05,.1,.15,.2])
    right.yaxis.set_major_formatter(FuncFormatter(lambda v,p:f"{v/1000:g}k" if v else '0'))
    if not faithful:right.xaxis.set_major_formatter(FuncFormatter(lambda v,p:f"{v*100:.0f}"))
    for ax in (left,right):
        ax.grid(color="#dbe1e8",lw=.55);ax.tick_params(labelsize=6.7,length=2)
        if faithful:
            for s in ax.spines.values():s.set_visible(False)
    if faithful:
        # Transcribe the displayed annotation for facsimile; Eq. 32 supplies the actual negative exponent.
        for ax,txt,xy,lab in [(left,r"$a_n/a_0=(1+0.01)^n$",(75,.48),(.53,.69)),(right,r"$a_n=a_0(1-\frac{\alpha k}{1+\alpha})^{28}$",(.045,34500),(.68,.62))]:
            ax.annotate(txt,xy,xytext=lab,textcoords="axes fraction",ha="center",fontsize=7.4,bbox=dict(boxstyle="square,pad=.22",fc="white",ec="black",lw=.65),arrowprops=dict(arrowstyle="-",lw=.65))
        fig.text(.274,.065,"(a) Transaction count and discount",ha="center",fontsize=7)
        fig.text(.77,.065,"(b) Brokerage and return",ha="center",fontsize=7)
    else:
        # The plotted decay follows equation (32) in the text. Alpha is a fraction.
        equations = [
            (left, r"$a_n/a_0=(1+0.01)^{-n}$", (80,.45), (.56,.69)),
            (right, r"$a_n=a_0(1-\frac{\alpha k}{1+\alpha})^{28}$", (.045,34500), (.60,.54)),
        ]
        for axis, equation, anchor, position in equations:
            axis.annotate(equation, anchor, xytext=position, textcoords="axes fraction",
                          ha="center", va="center", fontsize=7.4,
                          bbox=dict(boxstyle="square,pad=.24", fc="white", ec="black", lw=.6),
                          arrowprops=dict(arrowstyle="-", lw=.65))
        right.set_xlabel(r"Brokerage $\alpha$ (%)")
    right.legend(loc="upper right",fontsize=6.1,frameon=False,handlelength=1.6)
    fig.savefig(HERE/("faithful.pdf" if faithful else "variant.pdf"),metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)
if __name__=="__main__":
    with (HERE/"data.csv").open(encoding="utf8") as stream:rows=list(csv.DictReader(stream))
    with plt.rc_context({"pdf.fonttype":42,"font.family":"DejaVu Sans","font.size":8}):
        for faithful in (True,False):draw(rows,faithful)

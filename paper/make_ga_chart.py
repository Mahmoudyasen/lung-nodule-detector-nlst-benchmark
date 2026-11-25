"""Graphical-abstract chart: FPR at the radiologists' sensitivity (values from wp4_results.json)."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lungcad import config as C
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
R = json.load(open(C.WORK / "wp4" / "analysis" / "wp4_results.json"))["H1"]
OUT = Path(__file__).resolve().parent / "figures" / "ga_chart.png"; OUT.parent.mkdir(exist_ok=True)
INK, MUTED, BLUE = "#1f2430", "#5b6478", "#2a78d6"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": MUTED, "xtick.color": INK, "ytick.color": MUTED})
fig, ax = plt.subplots(figsize=(6.2, 4.4))
x, w = [0, 1], 0.36
for g, xi in zip(("baseline", "after"), x):
    h = R[g]
    for dx, v, c, lab in ((-w / 2, h["ref_fpr"], INK, "NLST radiologists"), (w / 2, h["sys_fpr"], BLUE, "Detection system")):
        ax.bar(xi + dx, 100 * v, w * 0.92, color=c, label=lab if g == "baseline" else None)
        ax.text(xi + dx, 100 * v + 1.5, f"{100 * v:.1f}%", ha="center", fontsize=13, color=INK, fontweight="bold")
ax.set_xticks(x, [f"Baseline screen\n(sensitivity {100*R['baseline']['ref_sens']:.1f}%)",
                  f"Later screens\n(sensitivity {100*R['after']['ref_sens']:.1f}%)"], fontsize=12)
ax.set_ylabel("Cancer-free exams called positive (%)", fontsize=12, color=INK); ax.set_ylim(0, 80)
ax.tick_params(axis="y", labelsize=11); ax.legend(frameon=False, fontsize=12, loc="upper left")
ax.set_title("False-positive rate at the radiologists' own sensitivity", fontsize=13, color=INK, loc="left")
fig.tight_layout(); fig.savefig(OUT, dpi=300); print(OUT)

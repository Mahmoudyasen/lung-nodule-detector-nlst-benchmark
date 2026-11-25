"""Paper 2 figures (European Radiology): the thesis NLST figures redrawn with the paper's labels.

Run from the repository root:  LUNGCAD_DATA=/path/to/data python paper/make_figures.py
Reads only the final WP4 outputs (wp4_results.json, systems.csv) and, for the ROC curves, the exam table built by
scripts/44_wp4_analysis.load_exams (the analysis itself is not rerun). Writes paper/figures/Figure_n.{tif,pdf,png}.
"""
from __future__ import annotations
import csv, importlib.util, json, sys
from pathlib import Path
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.metrics import roc_curve

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO))
from lungcad import config as C
OUT = REPO / "paper" / "figures"; OUT.mkdir(exist_ok=True)
WP4 = C.WORK / "wp4"; AN = WP4 / "analysis"
R = json.load(open(AN / "wp4_results.json"))
ROWS = {(r["system"], r["group"]): r for r in csv.DictReader(open(AN / "systems.csv"))}
INK, MUTED, BLUE, ORANGE, GREEN, GREY = "#1f2430", "#5b6478", "#2a78d6", "#eb6834", "#1baf7a", "#8a93a6"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False})
LABEL = {"max_fused_B_s0": "Primary system", "max_p1": "Detector alone", "max_p2_B_s0": "False-positive reducer alone",
         "max_fused_B_s1": "Primary system, second seed", "max_fused_B_s2": "Primary system, third seed",
         "max_fused_Bens": "Primary system, three-seed ensemble", "max_fused_A_s0": "Single-scale reducer, fused",
         "max_fused_C_s0": "Cross-scale attention reducer, fused", "gbm_single": "FeatureGBM (single scan)",
         "mil": "AttentionMIL"}
LUNGRADS = {"baseline": (0.849, 0.128), "after": (0.786, 0.053)}   # Pinsky et al. 2015, Table 4 (sensitivity, FPR)


def save(fig, n):
    for ext in ("tif", "pdf", "png"):
        kw = {"dpi": 600 if ext == "tif" else 300}
        if ext == "tif": kw["pil_kwargs"] = {"compression": "tiff_lzw"}
        fig.savefig(OUT / f"Figure_{n}.{ext}", **kw)
    plt.close(fig)


def count(rate, n):
    c = rate * n; assert abs(c - round(c)) < 1e-6, (rate, n); return int(round(c))


def fig1_flow():
    """Cohort flowchart at exam level, every count computed from the data (no hard-coded numbers)."""
    import pandas as pd
    from matplotlib.patches import FancyBboxPatch
    from lungcad.wp4.labels import exam_table
    from lungcad.data import nlst as N
    e = exam_table()
    inv = pd.read_csv(N.META / "nlst_primary_series.csv", usecols=["PatientID", "round"], low_memory=False).rename(columns={"PatientID": "pid"})
    u = N.usable_series(); u = u.rename(columns={"PatientID": "pid"}) if "PatientID" in u else u
    ex = N.exclusions()
    a = e.merge(inv.drop_duplicates(), on=["pid", "round"]); b = e.merge(u[["pid", "round"]].drop_duplicates(), on=["pid", "round"])
    no_ct = set(e.pid) - set(inv.pid)
    n_ex_noct = int(e.pid.isin(no_ct).sum())
    n_mask = int(ex.reason.str.contains('mask').sum()); n_conv = len(ex) - n_mask
    assert n_mask + n_conv == len(a) - len(b), (n_mask, n_conv)
    H = R["H1"]; reg = json.load(open(WP4 / "registration" / "summary.json"))
    assert len(b) == H["baseline"]["n_exams"] + H["after"]["n_exams"]
    g = lambda grp: ROWS[("max_fused_B_s0", grp)]

    def box(ax, x, y, w, h, text, fc, ec, fs=9.5):
        ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.01,rounding_size=0.015", fc=fc, ec=ec, lw=1.1))
        ax.text(x, y, text, ha="center", va="center", fontsize=fs, color=INK)

    def arrow(ax, x0, y0, x1, y1, c=MUTED):
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", color=c, lw=1.1))

    fig, ax = plt.subplots(figsize=(8.4, 8.2)); ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_axis_off()
    MX, MW, MH = 0.30, 0.56, 0.085
    steps = [(0.93, f"NLST CT arm, public clinical data:\n{len(e):,} screening exams with an official result\n({e.pid.nunique():,} participants)"),
             (0.70, f"Exams with a primary CT series\nin the public image collection:\n{len(a):,} ({a.pid.nunique():,} participants)"),
             (0.47, f"Analysed screening exams:\n{len(b):,} ({b.pid.nunique():,} participants)")]
    for y, txt in steps: box(ax, MX, y, MW, MH, txt, "#eef3fb", BLUE)
    for (y0, _), (y1, _) in zip(steps, steps[1:]): arrow(ax, MX, y0 - MH / 2, MX, y1 + MH / 2)
    EX, EW = 0.80, 0.37
    excl = [(0.815, f"Excluded: {len(e) - len(a):,} exams without a CT\nseries in the image collection, including\nall {n_ex_noct:,} exams of {len(no_ct):,} participants\nwithout any CT images"),
            (0.585, f"Excluded: {len(a) - len(b):,} series that failed\nconversion ({n_conv} defective DICOM files,\n{n_mask} lung-mask failures)")]
    for y, txt in excl:
        box(ax, EX, y, EW, 0.105, txt, "#fbf1ec", ORANGE, fs=8.8)
        ax.plot([MX, EX - EW / 2 - 0.004], [y, y], color=ORANGE, lw=1.1); arrow(ax, EX - EW / 2 - 0.03, y, EX - EW / 2, y, c=ORANGE)
    yb, BH = 0.24, 0.13
    box(ax, 0.20, yb, 0.36, BH, f"Baseline (first screen received)\n{int(g('baseline')['n_exams']):,} exams\n{int(g('baseline')['n_cancer'])} with cancer present", "#eefaf5", GREEN)
    box(ax, 0.705, yb, 0.53, BH, f"After baseline\n{int(g('after')['n_exams']):,} exams, {int(g('after')['n_cancer'])} with cancer present\n"
        f"first after baseline: {int(g('after1')['n_exams']):,} ({int(g('after1')['n_cancer'])})\nsecond after baseline: {int(g('after2')['n_exams']):,} ({int(g('after2')['n_cancer'])})", "#eefaf5", GREEN)
    ys = steps[-1][0] - MH / 2
    ax.plot([MX, MX], [ys, 0.335], color=MUTED, lw=1.1); ax.plot([0.20, 0.705], [0.335, 0.335], color=MUTED, lw=1.1)
    arrow(ax, 0.20, 0.335, 0.20, yb + BH / 2); arrow(ax, 0.705, 0.335, 0.705, yb + BH / 2)
    box(ax, 0.705, 0.07, 0.53, 0.08, f"Prior screen registered: {reg['ok']:,} of {reg['pairs']:,}\npairs passed quality control", "#f4f6fa", GREY, fs=9)
    arrow(ax, 0.705, yb - BH / 2, 0.705, 0.07 + 0.04)
    fig.tight_layout(); save(fig, 1)


def fig2_roc():
    spec = importlib.util.spec_from_file_location("a44", REPO / "scripts" / "44_wp4_analysis.py")
    a = importlib.util.module_from_spec(spec); spec.loader.exec_module(a)      # defines functions only; main() not run
    ex = a.load_exams()
    cols = {"max_fused_B_s0": BLUE, "max_p1": ORANGE, "gbm_single": GREEN}
    fig, axes = plt.subplots(1, 2, figsize=(7.4, 3.6))
    for ax, g, title in zip(axes, ("baseline", "after"), ("a  Baseline screen", "b  After baseline")):
        m = a.group_mask(ex, g); y = ex.cancer.values[m]
        for col, c in cols.items():
            fpr, tpr, _ = roc_curve(y, ex[col].values[m]); ax.plot(fpr, tpr, color=c, lw=1.6, label=LABEL[col])
        p = R["H1"][g]
        ax.plot(p["ref_fpr"], p["ref_sens"], "o", ms=8, color=INK, mec="white", mew=1.5, label="NLST radiologists")
        ax.plot(LUNGRADS[g][1], LUNGRADS[g][0], "s", ms=7, color=GREY, mec="white", mew=1.5, label="Lung-RADS (published)")
        ax.plot(p["sys_fpr"], p["ref_sens"], "o", ms=8, color="white", mec=BLUE, mew=2,
                label="Primary system at the\nradiologists' sensitivity")
        ax.set_xlim(0, 0.6); ax.set_ylim(0.5, 1.0); ax.grid(color="#e6e5e1", lw=0.6)
        ax.set_xlabel("False-positive rate (exams without cancer)"); ax.set_ylabel("Sensitivity (exams with cancer)")
        ax.set_title(title, loc="left", fontsize=9, fontweight="bold", color=INK)
    axes[1].legend(fontsize=6.8, frameon=False, loc="lower right"); fig.tight_layout(); save(fig, 2)


def fig3_confusion():
    fig, axes = plt.subplots(2, 2, figsize=(7.4, 6.2))
    for i, grp in enumerate(("baseline", "after")):
        h = R["H1"][grp]; nc = h["n_cancer"]; nn = h["n_exams"] - nc
        for j, (name, sens, fpr) in enumerate((("NLST radiologists", h["ref_sens"], h["ref_fpr"]),
                                                ("Primary system at the radiologists' sensitivity", h["sys_sens_at_thr"], h["sys_fpr"]))):
            tp, fp = count(sens, nc), count(fpr, nn); M = np.array([[tp, nc - tp], [fp, nn - fp]])
            frac = M / M.sum(1, keepdims=True); ax = axes[i, j]
            ax.imshow(frac, cmap="Blues", vmin=0, vmax=1.15)
            for r in range(2):
                for c in range(2):
                    ax.text(c, r, f"{M[r, c]:,}\n{100 * frac[r, c]:.1f}%", ha="center", va="center", fontsize=10,
                            color="white" if frac[r, c] > 0.6 else INK)
            ax.set_xticks([0, 1], ["Called positive", "Called negative"]); ax.set_yticks([0, 1], ["Cancer\npresent", "Cancer\nabsent"])
            ax.tick_params(length=0); [s.set_visible(False) for s in ax.spines.values()]
            letter = "abcd"[2 * i + j]; when = "Baseline screen" if grp == "baseline" else "After baseline"
            ax.set_title(f"{letter}  {when}: {name}", loc="left", fontsize=8, fontweight="bold", color=INK, wrap=True)
    fig.tight_layout(); save(fig, 3)


def fig4_forest():
    rows = [r for r in R["systems"] if r["group"] in ("baseline", "after")]
    fig, axes = plt.subplots(1, 2, figsize=(7.4, 3.6), sharey=True)
    for ax, g, title in zip(axes, ("baseline", "after"), ("a  Baseline screen", "b  After baseline")):
        rr = [r for r in rows if r["group"] == g]; yy = np.arange(len(rr))[::-1]
        ax.axvline(0, color=MUTED, lw=1)
        for yi, r in zip(yy, rr):
            ax.plot([100 * v for v in r["delta_ci95"]], [yi, yi], color=BLUE, lw=2, solid_capstyle="round")
            ax.plot(100 * r["delta_fpr_vs_rad"], yi, "o", ms=6, color=BLUE if r["system"] == "max_fused_B_s0" else "white", mec=BLUE, mew=1.6)
        ax.set_yticks(yy); ax.set_yticklabels([LABEL[r["system"]] for r in rr], fontsize=7.5)
        ax.set_xlim(-2, 60); ax.grid(axis="x", color="#e6e5e1", lw=0.6)
        ax.set_xlabel("ΔFPR vs radiologists (percentage points)", fontsize=8)
        ax.set_title(title, loc="left", fontsize=9, fontweight="bold", color=INK)
        ax.spines["left"].set_visible(False)
    fig.tight_layout(); save(fig, 4)


def fig5_temporal():
    H, H2 = R["H1"]["after"], R["H2"]
    det = float(ROWS[("max_p1", "after")]["fpr_matched"])
    bars = [("NLST\nradiologists", H["ref_fpr"], INK), ("Detector\nalone", det, GREY), ("Primary\nsystem", H["sys_fpr"], BLUE),
            ("Feature-\nGBM,\nsingle scan", H2["fpr_b"], GREEN), ("Feature-\nGBM,\n+ temporal", H2["fpr_a"], ORANGE)]
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.6, 3.4), gridspec_kw={"width_ratios": [1.6, 1]})
    a.bar(range(len(bars)), [100 * v for _, v, _ in bars], color=[c for *_, c in bars], width=0.62)
    for k, (_, v, _) in enumerate(bars): a.text(k, 100 * v + 1.2, f"{100 * v:.1f}%", ha="center", fontsize=8, color=INK)
    a.set_xticks(range(len(bars)), [n for n, *_ in bars], fontsize=7.2); a.set_ylabel("False-positive rate (%)"); a.set_ylim(0, 80)
    a.set_title("a  After-baseline exams, all at 93.9% sensitivity", loc="left", fontsize=8.5, fontweight="bold", color=INK)
    d = [("Temporal − single scan", H2["delta_fpr"], H2["delta_ci95"], ORANGE),
         ("Primary − radiologists", H["delta_fpr"], H["delta_ci95"], BLUE)]
    for k, (n, v, ci, c) in enumerate(d):
        b.plot([100 * ci[0], 100 * ci[1]], [k, k], color=c, lw=2.2); b.plot(100 * v, k, "o", color=c, ms=7)
        b.text(max(100 * (ci[0] + ci[1]) / 2, 22), k + 0.22, f"{100 * v:+.1f} ({100 * ci[0]:.1f}, {100 * ci[1]:.1f})", ha="center", fontsize=7.5)
    b.axvline(0, color=MUTED, lw=1); b.set_yticks(range(len(d)), [n for n, *_ in d], fontsize=7.5); b.set_ylim(-0.6, 1.7); b.set_xlim(-10, 62)
    b.set_xlabel("ΔFPR (percentage points)", fontsize=8)
    b.set_title("b  Paired differences, 95% CI", loc="left", fontsize=8.5, fontweight="bold", color=INK)
    fig.tight_layout(); save(fig, 5)


if __name__ == "__main__":
    fig1_flow(); fig2_roc(); fig3_confusion(); fig4_forest(); fig5_temporal()
    print("figures ->", OUT, sorted(p.name for p in OUT.iterdir()))

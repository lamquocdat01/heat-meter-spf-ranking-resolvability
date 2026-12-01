"""P4: vẽ lại hình 1 (bỏ chữ "confirmation data"; chép logic code/p3_figs.py hình 1) vào P4/figs. Các hình khác chép nguyên từ P3/figs; hình 8 do p4_e12.py vẽ."""
import json
from pathlib import Path
import pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
ROOT = Path(__file__).resolve().parent.parent; P2, P4 = ROOT / "P2", ROOT / "P4"; FIG = P4 / "figs"
plt.rcParams.update({"font.size": 8, "pdf.fonttype": 42})
NUMS = {k: v["text"] for k, v in json.load(open(P4 / "numbers.json", encoding="utf-8")).items()}
fs = json.load(open(P2 / "fetch_v1_summary.json", encoding="utf-8")); pre = open(P2 / "PREREG_P2_N08.sha256", encoding="utf-8").read().split()
fig, ax = plt.subplots(figsize=(6.6, 3.8)); ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0, 5)
def box(x, y, w, h, t, c="#eef3fa"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05", fc=c, ec="#333", lw=.7)); ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=8.5)
def arr(x1, y1, x2, y2): ax.annotate("", (x2, y2), (x1, y1), arrowprops=dict(arrowstyle="->", lw=.8))
box(0.1, 3.6, 2.1, 1.0, f"5-min data\n{NUMS['nMain']} systems,\none year")
box(2.7, 3.9, 2.3, 0.7, "Layer A: probabilistic\nMPE scenario", "#fdf2e6")
box(2.7, 3.0, 2.3, 0.7, f"Layer B: bench-informed\nscenario ({NUMS['benchMeters']} meters)", "#fdf2e6")
box(2.7, 2.1, 2.3, 0.7, "Generic per-system\nerror u (sweep)", "#fdf2e6")
box(5.5, 2.9, 1.9, 1.2, "Monte Carlo\n(JCGM 101),\nper system")
box(7.9, 3.7, 2.0, 0.8, "Rank intervals,\nunresolvable pairs", "#e8f5ec")
box(7.9, 2.7, 2.0, 0.8, "Error-to-rank curve,\nrequired u", "#e8f5ec")
box(7.9, 1.7, 2.0, 0.8, "Smallest\nresolvable ΔSPF", "#e8f5ec")
arr(2.2, 4.1, 2.7, 4.2); arr(2.2, 4.0, 2.7, 3.35); arr(2.2, 3.9, 2.7, 2.45)
for y in (4.25, 3.35, 2.45): arr(5.0, y, 5.5, 3.5)
for y in (4.1, 3.1, 2.1): arr(7.4, 3.5, 7.9, y)
ax.plot([0.3, 9.7], [0.9, 0.9], color="#555", lw=.8)
tl = [(0.6, f"Exploratory year\n({NUMS['exN']} systems)"), (3.0, "Pre-specification\nhashed " + pre[2][11:16]), (5.4, "First request for\nanalysis-year data " + fs["first_request_after_prereg"][11:16]),
      (7.9, "Analyses and\npost-review checks")]
for x, t in tl: ax.plot(x, 0.9, "o", color="#333", ms=3); ax.text(x, 0.75, t, ha="center", va="top", fontsize=7.5)
fig.tight_layout(); fig.savefig(FIG / "fig1_method.pdf"); plt.close(fig)
pd.DataFrame(tl, columns=["x", "label"]).to_csv(FIG / "fig1_method.csv", index=False)
print("fig1 ok")

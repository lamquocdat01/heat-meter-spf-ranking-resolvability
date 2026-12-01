"""P4b: hình v5 vào P4/figs (đọc file đã có, không tính mới): hình 1 chỉ sơ đồ (không dòng thời gian); hình 2 bỏ cột ΔT ≤ 0, nhãn ΔΘmin không đè legend;
hình 4 trục đếm nguyên; hình đường E12 (Supplementary) ba màu và nhãn tách; hình 7 drift legend ngoài vùng vẽ."""
import json
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.ticker import MaxNLocator
ROOT = Path(__file__).resolve().parent.parent; P2, P3, P4 = ROOT / "P2", ROOT / "P3", ROOT / "P4"; FIG = P4 / "figs"
plt.rcParams.update({"font.size": 9, "pdf.fonttype": 42, "axes.spines.top": False, "axes.spines.right": False})
NUMS = {k: v["text"] for k, v in json.load(open(P4 / "numbers_v5.json", encoding="utf-8")).items()}
# hình 1
fig, ax = plt.subplots(figsize=(6.6, 2.9)); ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(1.4, 5)
def box(x, y, w, h, t, c="#eef3fa"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05", fc=c, ec="#333", lw=.7)); ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=9)
def arr(x1, y1, x2, y2): ax.annotate("", (x2, y2), (x1, y1), arrowprops=dict(arrowstyle="->", lw=.8))
box(0.1, 3.0, 2.1, 1.2, f"5-min data\n{NUMS['nMain']} systems,\none year")
box(2.7, 3.9, 2.3, 0.7, "Legal-limit\nscenario", "#fdf2e6"); box(2.7, 3.0, 2.3, 0.7, "Bench-informed\nscenario", "#fdf2e6"); box(2.7, 2.1, 2.3, 0.7, "Generic error\nsweep", "#fdf2e6")
box(5.5, 2.9, 1.9, 1.2, "Monte Carlo,\nper system")
box(7.9, 3.7, 2.0, 0.8, "Rank intervals,\nunresolvable pairs", "#e8f5ec"); box(7.9, 2.7, 2.0, 0.8, "Error-to-rank\nrelation", "#e8f5ec"); box(7.9, 1.7, 2.0, 0.8, "Smallest\nresolvable ΔSPF", "#e8f5ec")
arr(2.2, 3.8, 2.7, 4.2); arr(2.2, 3.6, 2.7, 3.35); arr(2.2, 3.4, 2.7, 2.45)
for y in (4.25, 3.35, 2.45): arr(5.0, y, 5.5, 3.5)
for y in (4.1, 3.1, 2.1): arr(7.4, 3.5, 7.9, y)
fig.tight_layout(); fig.savefig(FIG / "fig1_method_v5.pdf"); plt.close(fig)
# hình 2
D2 = pd.read_csv(P4 / "figs" / "fig2_heat_by_dT.csv"); m = (D2.bin_lo >= 0) & (D2.bin_hi <= 12)
fig, ax = plt.subplots(figsize=(5.8, 3.4))
ax.bar(D2.bin_lo[m] + .25, D2.heat_frac[m] * 100, width=.48, color="#1f5fa8", alpha=.8, label="Share of fleet heat (running steps)")
ax.axvline(3, color="k", ls="--", lw=.8); ax.annotate("ΔΘmin = 3 K", (3, 0), xytext=(3.15, 1.0), textcoords=("data", "axes fraction"), fontsize=8, va="top")
ax2 = ax.twinx(); x = np.linspace(1, 12, 200); ax2.plot(x, (0.5 + 3 / x) + (0.5 + 9 / x) + 2.0, color="#c0504d", lw=1.1, label="Class 2 MPE (ΔΘmin 3 K, q ≥ qp)")
ax2.set_ylabel("MPE of heat (%)", color="#c0504d"); ax2.set_ylim(0, 16); ax2.spines["right"].set_visible(True)
ax.set_xlabel("Flow–return temperature difference ΔT (K)"); ax.set_ylabel("Share of annual heat (%)")
h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels(); ax.legend(h1 + h2, l1 + l2, fontsize=7.5, loc="upper right", bbox_to_anchor=(1, .9))
fig.tight_layout(); fig.savefig(FIG / "fig2_heat_by_dT_v5.pdf"); plt.close(fig)
# hình 4 (phân bố SPF + độ rộng khoảng hạng)
E = pd.read_csv(P2 / "e1_v1_by_system.csv", comment="#"); spf = E[E.status == "OK"].spf_rep_v1.to_numpy(); med = float(np.median(spf))
R = pd.read_csv(P4 / "figs" / "fig4_rank_intervals.csv")
fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.3), gridspec_kw={"width_ratios": [1, 1.3]})
ax = axs[0]; ax.hist(spf, bins=med + np.arange(-1.65, 2.0, 0.1), color="#7f7f7f", edgecolor="white", lw=.4); ax.axvline(med, color="k", lw=.8)
ax.yaxis.set_major_locator(MaxNLocator(integer=True)); ax.set_xlabel("Reported SPF"); ax.set_ylabel("Systems per 0.1-wide bin"); ax.set_title("(a)", loc="left", fontsize=9)
ax = axs[1]
for lab, mk, t, c in (("A", "s", "Legal-limit scenario", "#c0504d"), ("B_pooled", "o", "Bench-informed scenario (pooled)", "#1f5fa8")):
    r = R[R.layer == lab].sort_values("rank_nominal"); ax.scatter(r.rank_nominal, r.rank_width95, s=7, marker=mk, alpha=.7, label=t, color=c)
ax.set_xlabel("Nominal rank by reported SPF"); ax.set_ylabel("Width of 95 % rank interval (places)"); ax.set_title("(b)", loc="left", fontsize=9); ax.legend(fontsize=7.5)
fig.tight_layout(); fig.savefig(FIG / "fig4_rank_v5.pdf"); plt.close(fig)
# hình đường E12 (Supplementary)
C = pd.read_csv(P4 / "postreview_E12_curve.csv")
fig, ax = plt.subplots(figsize=(6.0, 3.6))
for var, ls, c, lab in (("normal", "-", "#1f5fa8", "normal errors"), ("rectangular", "--", "#2e8b57", "rectangular errors"), ("normal+brand0.05", ":", "#c0504d", "normal + shared brand term ±0.05")):
    g = C[C.variant == var].sort_values("u"); ax.plot(g.u, 100 * g.rank_width_frac, ls, color=c, lw=1.4, label=lab)
for p in (5, 10): ax.axhline(p, color="k", lw=.5, ls="-.")
ax.set_xlabel("Per-system SPF error u (95 % half-width at the median system)"); ax.set_ylabel("Median 95 % rank interval (% of fleet)"); ax.legend(fontsize=7.5, loc="upper left")
fig.tight_layout(); fig.savefig(FIG / "figS_e12_curve.pdf"); plt.close(fig)
# hình 7 drift (Supplementary): legend ngoài vùng vẽ
G7 = pd.read_csv(P4 / "figs" / "fig7_drift.csv"); m2r = json.load(open(P2 / "m2_summary.json", encoding="utf-8"))
fig, ax = plt.subplots(figsize=(6.6, 3.6)); col = {"A_T1": "#1f5fa8", "A_T2": "#7f7f7f", "B_pooled": "#2e8b57"}
nm7 = {"A_T1": "legal limits, fixed errors", "A_T2": "legal limits, 50 % day-to-day", "B_pooled": "bench-informed"}
for v in col:
    g = G7[G7.variant == v]; ax.plot(g.d_K, g.median_d95_within, color=col[v], lw=1.3, label=f"same system, {nm7[v]}")
    ax.axhline(m2r[v]["median_d95_between"], color=col[v], lw=.8, ls=":", label=f"two systems, {nm7[v]}")
ax.axhline(m2r["median_abs_dSPF_observed"], color="k", lw=.9, ls="--", label="median |observed year-on-year change|")
ax.set_xlabel("Temperature-pair drift bound (K)"); ax.set_ylabel("Median d95 of SPF-change error"); ax.legend(fontsize=7, loc="center left", bbox_to_anchor=(1.01, .5))
fig.tight_layout(); fig.savefig(FIG / "figS_drift.pdf"); plt.close(fig)
# hình quan hệ chuẩn hoá (thân bài): vẽ lại từ file E13, kịch bản trong legend (không nhãn đè)
from scipy.stats import gaussian_kde
e13 = json.load(open(P4 / "postreview_E13.json", encoding="utf-8")); K = pd.read_csv(P4 / "postreview_E13_checks.csv")
c2, s2v = e13["fit"]["s2_invdensity"]["c"], e13["fit"]["s2_invdensity"]["s"]
R0 = pd.read_csv(ROOT / "s0" / "dt_energy_weighted_by_system.csv"); s355 = R0[R0.status == "OK"].spf_site_H4.dropna().to_numpy()
s355v = 1 / float(gaussian_kde(s355)(np.median(s355))[0])
fig, ax = plt.subplots(figsize=(6.6, 5.6)); xx = np.linspace(0, 0.45, 50)
ax.plot(xx, 100 * c2 * xx, "k-", lw=1, label=f"approximation (c = {c2:.2f})")
g = C[C.variant == "normal"]; ax.plot(g.u / s2v, 100 * g.rank_width_frac, "o", ms=4, mfc="none", color="#1f5fa8", label="generic errors, this fleet")
kk = K[K.set == "exploratory355_seen"]; ax.plot(kk.u / s355v, 100 * kk.mc_rank_frac, "s", ms=4, mfc="none", color="#7f7f7f", label="generic errors, other year (355)")
for n, mk in ((50, "^"), (150, "v")):
    k2 = K[K.set == f"sub{n}"]; ax.plot(k2.groupby("u").u.first() / s2v, 100 * k2.groupby("u").mc_rank_frac.median(), mk, ms=4, mfc="none", color="#2e8b57", label=f"generic errors, subsamples n = {n}")
mk = {"BRE-only": ("v", "bench, BRE-only"), "OEM-only": ("^", "bench, OEM-only"), "Pooled, electricity ±2 %": ("o", "bench, pooled, electricity ±2 %"),
      "Pooled, electricity ±1 %": ("o", "bench, pooled, electricity ±1 %"), "Pooled, residual 50 % systematic": ("D", "bench, residual 50 % fixed"),
      "Pooled, residual 100 % systematic": ("P", "bench, residual 100 % fixed"), "Layer A": ("s", "legal limits"), "Layer A, in-service x2": ("X", "legal limits ×2 (in-service)")}
cols = plt.cm.tab10(np.linspace(0, 1, 10))
for i, (k, v) in enumerate(e13["scenarios"].items()):
    ax.errorbar(v["u_ns"] / s2v, 100 * v["full_model_rank_frac"], xerr=[[0], [(v["u_total"] - v["u_ns"]) / s2v]], fmt=mk[k][0], color=cols[i % 10], ms=6, capsize=2, lw=.8, label=mk[k][1])
for p in (5, 10): ax.axhline(p, color="k", lw=.5, ls="-.")
ax.set_xlabel("Non-shared per-system error / SPF spread (u_ns / s)"); ax.set_ylabel("Median 95 % rank interval (% of fleet)")
ax.set_xlim(0, None); ax.set_ylim(0, None); ax.legend(fontsize=6.8, loc="upper center", bbox_to_anchor=(.5, -.16), ncol=3, frameon=False); fig.tight_layout()
fig.savefig(FIG / "fig_e13_v5.pdf"); fig.savefig(FIG / "fig_e13_v5.png", dpi=150); plt.close(fig)
print("figs v5 ok")

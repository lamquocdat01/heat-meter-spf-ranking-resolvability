"""P3 Việc 3: hình 1–6 của bản thảo (PDF vector + CSV dữ liệu). Hình 7 do code/p3_drift.py vẽ. Không gọi mạng.
Nguồn: P2/* ; hình 2 tổng hợp lại phân bố nhiệt theo bin 0,5 K của V1 từ cache _data/N08/ts_v1_npz với đúng định nghĩa bước chạy của P2
(chỉ để vẽ; kiểm: phần < 3 K phải bằng H2 của P2)."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
sys.path.insert(0, str(Path(__file__).resolve().parent))
from p2_agg import load_v1
from b3_compute import BINS
ROOT = Path(__file__).resolve().parent.parent; P2, P3 = ROOT / "P2", ROOT / "P3"; FIG = P3 / "figs"; FIG.mkdir(exist_ok=True)
plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "pdf.fonttype": 42})
COL = {"Axioma": "#c0504d", "Sontex": "#2e8b57", "Kamstrup": "#1f5fa8", "Danfoss": "#7f7f7f", "Sharky": "#9467bd"}
E1 = pd.read_csv(P2 / "e1_v1_by_system.csv", comment="#"); OK = E1[E1.status == "OK"]
NUMS = {k: v["text"] for k, v in json.load(open(P3 / "numbers.json", encoding="utf-8")).items()}
fs = json.load(open(P2 / "fetch_v1_summary.json", encoding="utf-8")); pre = open(P2 / "PREREG_P2_N08.sha256", encoding="utf-8").read().split()

# ---- Hình 1: sơ đồ phương pháp + dòng thời gian
fig, ax = plt.subplots(figsize=(6.6, 3.8)); ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0, 5)
def box(x, y, w, h, t, c="#eef3fa"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05", fc=c, ec="#333", lw=.7)); ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=8.5)
def arr(x1, y1, x2, y2): ax.annotate("", (x2, y2), (x1, y1), arrowprops=dict(arrowstyle="->", lw=.8))
box(0.1, 3.6, 2.1, 1.0, f"5-min data\n{NUMS['nMain']} systems,\none year")
box(2.7, 3.9, 2.3, 0.7, "Layer A: probabilistic\nMPE scenario", "#fdf2e6")
box(2.7, 3.0, 2.3, 0.7, f"Layer B: bench-informed\nscenario ({NUMS['benchMeters']} meters)", "#fdf2e6")
box(2.7, 2.1, 2.3, 0.7, "Electricity: legal\nlimit by current band", "#fdf2e6")
box(5.5, 2.9, 1.9, 1.2, "Monte Carlo\n(JCGM 101),\nper system")
box(7.9, 3.7, 2.0, 0.8, "Rank intervals,\nunresolvable pairs", "#e8f5ec")
box(7.9, 2.7, 2.0, 0.8, "Smallest\nresolvable ΔSPF", "#e8f5ec")
box(7.9, 1.7, 2.0, 0.8, "Same system,\ntwo years", "#f2f2f2")
arr(2.2, 4.1, 2.7, 4.2); arr(2.2, 4.0, 2.7, 3.35); arr(2.2, 3.9, 2.7, 2.45)
for y in (4.25, 3.35, 2.45): arr(5.0, y, 5.5, 3.5)
for y in (4.1, 3.1, 2.1): arr(7.4, 3.5, 7.9, y)
ax.plot([0.3, 9.7], [0.9, 0.9], color="#555", lw=.8)
tl = [(0.4, f"Exploratory year\n({NUMS['exN']} systems)"), (2.6, "Pre-specification\nhashed " + pre[2][11:16]), (4.6, "First request for\nconfirmation data " + fs["first_request_after_prereg"][11:16]),
      (6.8, f"Pre-specified checks\n({NUMS['nMain']} systems)"), (8.9, "Drift sensitivity\nspecified, run")]
for x, t in tl: ax.plot(x, 0.9, "o", color="#333", ms=3); ax.text(x, 0.75, t, ha="center", va="top", fontsize=7.5)
fig.tight_layout(); fig.savefig(FIG / "fig1_method.pdf"); plt.close(fig)
pd.DataFrame(tl, columns=["x", "label"]).to_csv(FIG / "fig1_method.csv", index=False)

# ---- Hình 2: phân bố nhiệt theo ΔT (V1) + đường MPE
H = np.zeros(len(BINS) - 1)
for sid in OK.id:
    df, _ = load_v1(int(sid)); heat, elec = df.heatpump_heat.to_numpy(), df.heatpump_elec.to_numpy()
    dT = (df.heatpump_flowT - df.heatpump_returnT).to_numpy()
    valid = np.isfinite(df[["heatpump_flowT", "heatpump_returnT", "heatpump_heat"]].to_numpy()).all(1)
    run = valid & (heat > 0) & np.isfinite(elec) & (elec > 0)
    h, _ = np.histogram(np.clip(dT[run], BINS[0], BINS[-1] - 1e-9), bins=BINS, weights=heat[run] * 300 / 3.6e6); H += h
D2 = pd.DataFrame({"bin_lo": BINS[:-1], "bin_hi": BINS[1:], "heat_kwh": H, "heat_frac": H / H.sum()})
D2.to_csv(FIG / "fig2_heat_by_dT.csv", index=False)
chk = float(D2[D2.bin_hi <= 3].heat_frac.sum()); h2 = json.load(open(P2 / "e1_v1_summary.json", encoding="utf-8"))["H2"]["est"]
assert abs(chk - h2) < 0.005, (chk, h2)
fig, ax = plt.subplots(figsize=(5.6, 3.3)); m = (D2.bin_lo >= -1) & (D2.bin_hi <= 12)
ax.bar(D2.bin_lo[m] + .25, D2.heat_frac[m] * 100, width=.48, color="#1f5fa8", alpha=.8, label="Share of fleet heat (5-min, running)")
ax.axvline(3, color="k", ls="--", lw=.8); ax.text(3.1, ax.get_ylim()[1] * .92, "ΔΘmin = 3 K", fontsize=7)
ax2 = ax.twinx(); x = np.linspace(1, 12, 200); mpe = (0.5 + 3 / x) + (0.5 + 9 / x) + 2.0
ax2.plot(x, mpe, color="#c0504d", lw=1.1, label="Class 2 MPE envelope (ΔΘmin 3 K, q ≥ qp)"); ax2.set_ylabel("MPE of heat (%)", color="#c0504d"); ax2.set_ylim(0, 16)
ax.set_xlabel("Flow–return temperature difference ΔT (K)"); ax.set_ylabel("Share of annual heat (%)")
h1, l1 = ax.get_legend_handles_labels(); h2_, l2 = ax2.get_legend_handles_labels(); ax.legend(h1 + h2_, l1 + l2, fontsize=6.5, loc="upper right")
fig.tight_layout(); fig.savefig(FIG / "fig2_heat_by_dT.pdf"); plt.close(fig)

# ---- Hình 3: nửa độ rộng 95 % theo hệ, lớp A và lớp B, theo hãng
A = pd.read_csv(P2 / "e2_v1_layerA.csv", comment="#"); A = A[A.elec == "MID2_lt5"]
B = pd.read_csv(P2 / "e2_v1_layerB.csv", comment="#"); B = B[(B.variant == "pooled") & (B.elec == "MID2_lt5")]
D3 = A[["id", "brand", "spf_rep", "halfwidth95_layerA"]].merge(B[["id", "U95_B_halfwidth", "bias_expected"]], on="id")
D3.to_csv(FIG / "fig3_halfwidth.csv", index=False)
fig, axs = plt.subplots(1, 2, figsize=(7, 3.2), sharey=True)
for ax, c, t in zip(axs, ("halfwidth95_layerA", "U95_B_halfwidth"), ("Layer A: probabilistic MPE scenario", "Layer B: bench-informed scenario")):
    brands = ["Axioma", "Sontex", "Kamstrup"]                                          # P3c: bỏ hộp hãng n ≤ 2 (Danfoss, Sharky), nêu trong chú thích
    ax.boxplot([D3[D3.brand == b][c] for b in brands], tick_labels=[f"{b}\n(n={int((D3.brand == b).sum())})" for b in brands], widths=.5, showfliers=True,
               flierprops=dict(markersize=2)); ax.set_title(t, fontsize=8, loc="left")
axs[0].set_ylabel("Half-width of 95% interval of SPF"); fig.tight_layout(); fig.savefig(FIG / "fig3_halfwidth.pdf"); plt.close(fig)

# ---- Hình 4: khoảng hạng
R = pd.read_csv(P2 / "m1_v1_rank_intervals.csv", comment="#"); R = R[R.layer.isin(["A", "B_pooled"])]; R.to_csv(FIG / "fig4_rank_intervals.csv", index=False)
N = int(R.rank_nominal.max())
# P3b: panel (a) phân bố SPF báo cáo của đội hệ (mô tả), vạch ± nửa độ rộng lớp B trung vị quanh trung vị
spf = OK.spf_rep_v1.to_numpy(); med = float(np.median(spf)); hwB = float(NUMS["hwBpool"])
fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.4), gridspec_kw={"width_ratios": [1, 1.3]})
edges = med + np.arange(-1.65, 2.0, 0.1)                                    # P3c: bin 0,1 căn theo trung vị, như P3/spf_distribution.csv
ax = axs[0]; ax.hist(spf, bins=edges, color="#7f7f7f", edgecolor="white", lw=.4)
ax.axvspan(med - hwB, med + hwB, color="#2e8b57", alpha=.35, zorder=3, label=f"median ± {NUMS['hwBpool']}")
ax.axvline(med, color="k", lw=.8); ax.set_xlabel("Reported SPF", fontsize=9); ax.set_ylabel("Systems per 0.1-wide SPF bin", fontsize=9); ax.legend(fontsize=7.5, loc="upper right")
ax.set_title("(a) Fleet SPF distribution", fontsize=9, loc="left")
ax = axs[1]
for lab, mk, t in (("A", "s", "Layer A"), ("B_pooled", "o", "Layer B")):
    r = R[R.layer == lab].sort_values("rank_nominal")
    ax.scatter(r.rank_nominal, r.rank_width95, s=7, marker=mk, alpha=.7, label=t, color="#c0504d" if lab == "A" else "#1f5fa8")
ax.set_xlabel("Nominal rank by reported SPF", fontsize=9); ax.set_ylabel("Width of 95% rank interval (places)", fontsize=9)
ax.set_title("(b) Rank-interval width, MID-class electricity", fontsize=9, loc="left"); ax.legend(fontsize=7.5)
fig.tight_layout(); fig.savefig(FIG / "fig4_rank_intervals.pdf"); plt.close(fig)
pd.DataFrame({"spf_rep": spf}).to_csv(FIG / "fig4a_spf_distribution.csv", index=False)

# ---- Hình 5: chênh SPF nhỏ nhất phân giải được
m1 = json.load(open(P2 / "m1_v1_resolvability.json", encoding="utf-8")); rows = []
for s in m1["layers"]:
    if s["layer"] in ("A", "B_pooled", "B_oem", "B_bre"):
        for r in s["min_resolvable_dSPF_median_by"]: rows.append({"layer": s["layer"], **r})
D5 = pd.DataFrame(rows); D5.to_csv(FIG / "fig5_min_resolvable.csv", index=False)
fig, axs = plt.subplots(1, 4, figsize=(7.2, 3.1), sharey=True)
for ax, lab in zip(axs, ("B_pooled", "B_oem", "B_bre", "A")):
    g = D5[D5.layer == lab].pivot(index="spf_tercile", columns="same_brand", values="d95"); xs = np.arange(3)
    ax.bar(xs - .18, g[True], .36, color="#2e8b57", label="same meter brand"); ax.bar(xs + .18, g[False], .36, color="#c0504d", label="different meter brand")
    ax.set_xticks(xs); ax.set_xticklabels(["low", "mid", "high"]); ax.set_title({"B_pooled": "Layer B pooled", "B_oem": "Layer B, OEM bench only", "B_bre": "Layer B, BRE only", "A": "Layer A"}[lab], fontsize=7.5, loc="left")
    ax.set_xlabel("SPF tercile")
axs[0].set_ylabel("Smallest resolvable ΔSPF (median)")
h_, l_ = axs[0].get_legend_handles_labels(); fig.legend(h_, l_, fontsize=7.5, loc="upper center", ncol=2, frameon=False)
fig.tight_layout(rect=(0, 0, 1, .9)); fig.savefig(FIG / "fig5_min_resolvable.pdf"); plt.close(fig)
# ---- Hình 7 (P3c: vẽ lại từ P3/figs/fig7_drift.csv do p3_drift.py ghi; thêm nhãn cho đường chấm từng lớp)
G7 = pd.read_csv(FIG / "fig7_drift.csv"); m2r = json.load(open(P2 / "m2_summary.json", encoding="utf-8"))
fig, ax = plt.subplots(figsize=(5.8, 3.7)); col = {"A_T1": "#1f5fa8", "A_T2": "#7f7f7f", "B_pooled": "#2e8b57"}
nm7 = {"A_T1": "layer A (fixed errors)", "A_T2": "layer A (50 % day-to-day)", "B_pooled": "layer B"}
for v in col:
    g = G7[G7.variant == v]; ax.plot(g.d_K, g.median_d95_within, color=col[v], lw=1.3, label=f"within system, {nm7[v]}")
    ax.axhline(m2r[v]["median_d95_between"], color=col[v], lw=.8, ls=":", label=f"between systems, {nm7[v]}")
ax.axhline(m2r["median_abs_dSPF_observed"], color="k", lw=.9, ls="--", label="median |observed year-on-year ΔSPF|")
ax.set_xlabel("Temperature-pair drift bound d (K)", fontsize=9); ax.set_ylabel("Median d95 of ΔSPF error", fontsize=9)
ax.legend(fontsize=6.8, loc="upper left"); fig.tight_layout(); fig.savefig(FIG / "fig7_drift.pdf"); plt.close(fig)

# ---- Hình 6: trong-hệ so với giữa-hệ
M2 = pd.read_csv(P2 / "m2_paired_years.csv", comment="#"); m2s = json.load(open(P2 / "m2_summary.json", encoding="utf-8"))
g = M2[M2.variant == "B_pooled"]; g.to_csv(FIG / "fig6_within_between.csv", index=False)
fig, ax = plt.subplots(figsize=(5.4, 3.3)); bins = np.linspace(0, .8, 41)
ax.hist(g.d95_within, bins=bins, color="#2e8b57", alpha=.85, label="Measurement error on a system's year-on-year ΔSPF (d95; no drift)")
ax.hist(np.abs(g.dSPF_rep), bins=bins, histtype="step", color="k", lw=.9, label="|Observed year-on-year ΔSPF|")
ax.axvline(m2s["B_pooled"]["median_d95_between"], color="#c0504d", lw=1.4, label="Between two systems, same year (median d95)")
ax.set_xlabel("SPF"); ax.set_ylabel("Systems"); ax.legend(fontsize=6.5); fig.tight_layout(); fig.savefig(FIG / "fig6_within_between.pdf"); plt.close(fig)
print("figs ok; fig2 check", chk, h2)

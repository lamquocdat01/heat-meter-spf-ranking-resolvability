"""B3 hình: (1) ΔT trọng số năng lượng theo hệ; (2) tỉ lệ nhiệt toàn tập theo ΔT; (3) đường bao MPE trên SPF theo hệ.
PNG + CSV dữ liệu hình trong s0/figs/."""
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

S0 = Path(__file__).resolve().parent.parent / "s0"; FIG = S0 / "figs"; FIG.mkdir(exist_ok=True)
R = pd.read_csv(S0 / "dt_energy_weighted_by_system.csv"); R = R[R.status == "OK"]
F = pd.read_csv(S0 / "fleet_heat_by_dt.csv")
M = pd.read_csv(S0 / "mpe_by_system.csv"); M = M[M.id.isin(R.id)]
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})

# (1)
d1 = R[["id", "dT_w_mean", "dT_timemean_site_28_11", "dT_heatweighted_site_10s"]]
d1.to_csv(FIG / "fig1_dT_by_system.csv", index=False)
fig, ax = plt.subplots(figsize=(6.4, 3.6))
b = np.arange(0, 12.01, 0.25)
ax.hist(d1.dT_timemean_site_28_11.clip(0, 12), bins=b, color="#9aa4b1", alpha=.7, label="Time-mean ΔT (site stats, 28-11 method)")
ax.hist(d1.dT_w_mean.clip(0, 12), bins=b, histtype="step", lw=1.8, color="#1f5fa8", label="Heat-weighted ΔT (5-min, this study)")
ax.axvline(3, ls="--", c="k", lw=.8); ax.text(3.05, ax.get_ylim()[1] * .92, "ΔΘmin = 3 K", fontsize=8)
ax.set_xlabel("Flow − return ΔT per system (K)"); ax.set_ylabel("Systems"); ax.legend(frameon=False, fontsize=8)
ax.set_title(f"n = {len(d1)} systems (H4, MID, ≥330 d)", fontsize=9, loc="left")
fig.tight_layout(); fig.savefig(FIG / "fig1_dT_by_system.png", dpi=200); plt.close(fig)

# (2)
F.to_csv(FIG / "fig2_fleet_heat_by_dt.csv", index=False)
fig, ax = plt.subplots(figsize=(6.4, 3.6))
ax.bar(F.bin_lo + .25, F.heat_frac * 100, width=.45, color=np.where(F.bin_lo >= 4, "#1f5fa8", "#c0504d"))
ax2 = ax.twinx(); ax2.plot(F.bin_hi, F.cum_frac * 100, c="k", lw=1); ax2.set_ylabel("Cumulative heat (%)"); ax2.set_ylim(0, 100)
ax2.spines["top"].set_visible(False)
ax.axvline(4, ls="--", c="k", lw=.8); ax.set_xlim(-1, 14)
ax.set_xlabel("ΔT bin (K, 0.5 K)"); ax.set_ylabel("Share of fleet annual heat (%)")
ax.set_title("Red: ΔT < 4 K · Blue: ΔT ≥ 4 K (K1 threshold)", fontsize=9, loc="left")
fig.tight_layout(); fig.savefig(FIG / "fig2_fleet_heat_by_dt.png", dpi=200); plt.close(fig)

# (3)
d3 = M[M.qp_m3h == 1.5][["id", "heat_meter", "dTmin_K", "dTmin_status", "mpe_w_pct", "spf", "spf_band_pm"]]
d3.to_csv(FIG / "fig3_mpe_spf_band.csv", index=False)
fig, ax = plt.subplots(figsize=(6.4, 3.6))
for dtmin, c in [(1, "#9aa4b1"), (2, "#5b8bc6"), (3, "#1f5fa8")]:
    y = np.sort(d3[d3.dTmin_K == dtmin].spf_band_pm.dropna().to_numpy())
    ax.plot(np.arange(1, len(y) + 1) / len(y) * 100, y, c=c, lw=1.6, label=f"ΔΘmin = {dtmin} K")
ax.axhline(.25, ls="--", c="k", lw=.8); ax.text(1, .26, "±0.25 SPF", fontsize=8)
ax.set_xlabel("Systems, ranked (%)"); ax.set_ylabel("MPE envelope on SPF (± SPF units)")
ax.set_title("Heat-meter MPE envelope (OIML R 75-1 class 2, qp = 1.5 m³/h, elec fixed) — not U95", fontsize=8.5, loc="left")
ax.legend(frameon=False, fontsize=8); fig.tight_layout(); fig.savefig(FIG / "fig3_mpe_spf_band.png", dpi=200); plt.close(fig)
print("figs ok")

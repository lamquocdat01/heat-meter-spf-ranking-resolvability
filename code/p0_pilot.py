"""P0 Việc 8 — phép thử rẻ (THĂM DÒ, không phải kết quả của bài). Chỉ dùng s0/*.csv, _data/N08/systems.json, P0/lab_errors_by_dt.csv.
(1) Ngân sách hai phía: MPE nhiệt (trọng số năng lượng, s0/mpe_by_system.csv, qp 1,5) và MPE điện (±1 %, class 1, cờ UNVERIFIED)
    -> u chuẩn (chữ nhật: MPE/√3; tam giác: MPE/√6) -> SPF = Q/E: u_rel(SPF)² = u_Q² + u_E² (không tương quan) -> U95 = 2·u·SPF.
    Kịch bản ΔΘmin 1/2/3 K và "theo hãng" (VERIFIED 3 K: Axioma[E4], Sontex, Kamstrup, Danfoss; UNVERIFIED Sharky/Other -> 2 K);
    nhân 1 (kiểm định) và 2 (in-service, OIML §9.4). Coi MPE trọng số năm như một sai số năm duy nhất (bảo thủ: không triệt tiêu theo thời gian).
(2) Khả năng phân giải: cặp hệ |ΔSPF| > U kết hợp; nhóm hãng heat pump: phần ngẫu nhiên giảm theo √n, phần hệ thống (bias theo hãng meter,
    từ giàn OEM: Axioma −1,60 %, Sontex +0,57 %, Kamstrup −2,78 %) không giảm.
(3) Hình lab so với MPE nếu lab_errors_by_dt.csv có ≥ 20 điểm.
Bootstrap theo hệ 2000 lần, seed 20261130."""
import json
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent; S0 = ROOT / "s0"; P0 = ROOT / "P0"; (P0 / "figs").mkdir(exist_ok=True)
R = pd.read_csv(S0 / "dt_energy_weighted_by_system.csv"); R = R[R.status == "OK"]
M = pd.read_csv(S0 / "mpe_by_system.csv"); M = M[M.id.isin(R.id) & (M.qp_m3h == 1.5)]
W = M.pivot_table(index="id", columns="dTmin_K", values="mpe_w_pct").rename(columns=lambda c: f"mpe_{int(c)}K")
meta = pd.DataFrame(json.load(open(r"D:\NEW60\_data\N08\systems.json", encoding="utf-8")))[["id", "hp_manufacturer", "heat_meter", "electric_meter"]]
D = R[["id", "spf_site_H4", "heat_meter"]].merge(W, left_on="id", right_index=True).merge(meta[["id", "hp_manufacturer"]], on="id", how="left")
D = D.rename(columns={"spf_site_H4": "spf"})
ver3 = D.heat_meter.str.contains("Axioma|Sontex|Kamstrup|Danfoss")
D["mpe_brand"] = np.where(ver3, D.mpe_3K, D.mpe_2K)
assert len(D) == 355, len(D)
E_MPE = 1.0  # % class 1, UNVERIFIED (MID Annex V / IEC 62053-21 chưa đối chiếu; tải thấp < Imin không tính)
rng = np.random.default_rng(20261130); B = 2000; IDX = rng.integers(0, len(D), size=(B, len(D)))

def budget(mpe_q, dist, k):
    div = np.sqrt(3) if dist == "rect" else np.sqrt(6)
    uq, ue = k * mpe_q / 100 / div, k * E_MPE / 100 / div
    u = np.sqrt(uq ** 2 + ue ** 2)
    return 2 * u * D.spf.to_numpy(), uq ** 2 / (uq ** 2 + ue ** 2)

def ci(v, f):
    s = np.array([f(v[i]) for i in IDX]); return np.percentile(s, [2.5, 97.5]).round(4).tolist()

rows, U_store = [], {}
for sc in ["mpe_1K", "mpe_2K", "mpe_3K", "mpe_brand"]:
    for dist in ("rect", "tri"):
        for k in (1, 2):
            U, sh = budget(D[sc].to_numpy(), dist, k); U_store[(sc, dist, k)] = U
            rows.append({"heat_scenario": sc, "elec_mpe_pct": E_MPE, "elec_flag": "UNVERIFIED", "dist": dist, "mpe_mult": k,
                         "U95_spf_median": round(float(np.median(U)), 4), "U95_ci95": ci(U, np.median),
                         "U95_rel_pct_median": round(float(np.median(U / D.spf) * 100), 3),
                         "share_heat_pct_median": round(float(np.median(sh) * 100), 1), "share_elec_pct_median": round(float(100 - np.median(sh) * 100), 1),
                         "frac_sys_U95_ge_0.25": round(float(np.mean(U >= .25)), 4), "frac_ge_0.25_ci95": ci(U, lambda x: np.mean(x >= .25)),
                         "frac_sys_U95_ge_0.10": round(float(np.mean(U >= .10)), 4), "frac_ge_0.10_ci95": ci(U, lambda x: np.mean(x >= .10)), "n": len(D)})
S = pd.DataFrame(rows); S.to_csv(P0 / "pilot_budget_summary.csv", index=False, encoding="utf-8")

# (2) resolvability — kịch bản chính: theo hãng, chữ nhật, k=1 và k=2
BIAS = {"Axioma": -1.60, "Sontex": 0.57, "Kamstrup": -2.78}  # % từ giàn OEM (P0/lab_errors_by_dt.csv); hãng khác: 0
D["meter_bias_pct"] = D.heat_meter.map(lambda s: next((v for k_, v in BIAS.items() if k_ in s), 0.0))
res = []
spf = D.spf.to_numpy()
for (sc, dist, k) in [("mpe_brand", "rect", 1), ("mpe_brand", "rect", 2), ("mpe_brand", "tri", 1), ("mpe_3K", "rect", 1), ("mpe_1K", "rect", 1)]:
    U = U_store[(sc, dist, k)]; u = U / 2
    i, j = np.triu_indices(len(D), 1)
    Uc = 2 * np.sqrt(u[i] ** 2 + u[j] ** 2)
    res.append({"level": "pair", "scenario": f"{sc}|{dist}|x{k}", "n_pairs": len(i), "frac_pairs_resolvable": round(float(np.mean(np.abs(spf[i] - spf[j]) > Uc)), 4),
                "median_abs_dSPF": round(float(np.median(np.abs(spf[i] - spf[j]))), 3), "median_U_comb": round(float(np.median(Uc)), 3)})
    # nhóm hãng heat pump (n ≥ 15)
    G = D.assign(u=u).groupby("hp_manufacturer").filter(lambda g: len(g) >= 15).groupby("hp_manufacturer")
    g = G.agg(n=("spf", "size"), spf_mean=("spf", "mean"), spf_sd=("spf", "std"), u_rms=("u", lambda x: np.sqrt(np.mean(x ** 2))),
              bias_pct=("meter_bias_pct", "mean"))
    names = g.index.tolist()
    for a in range(len(names)):
        for b in range(a + 1, len(names)):
            A, Bb = g.loc[names[a]], g.loc[names[b]]
            d = A.spf_mean - Bb.spf_mean
            U_rand = 2 * np.sqrt(A.u_rms ** 2 / A.n + Bb.u_rms ** 2 / Bb.n)          # đo lường, ngẫu nhiên giữa hệ
            sys_b = abs(A.bias_pct * A.spf_mean - Bb.bias_pct * Bb.spf_mean) / 100   # hệ thống: khác thành phần hãng meter
            se_samp = 2 * np.sqrt(A.spf_sd ** 2 / A.n + Bb.spf_sd ** 2 / Bb.n)       # lấy mẫu (không phải đo lường), để so
            res.append({"level": "group", "scenario": f"{sc}|{dist}|x{k}", "group_a": names[a], "n_a": int(A.n), "group_b": names[b], "n_b": int(Bb.n),
                        "dSPF_mean": round(float(d), 3), "U_meas_random": round(float(U_rand), 4), "systematic_meter_mix": round(float(sys_b), 4),
                        "sampling_2se": round(float(se_samp), 3), "resolvable_vs_meas": bool(abs(d) > U_rand + sys_b)})
P = pd.DataFrame(res); P.to_csv(P0 / "pilot_resolvability.csv", index=False, encoding="utf-8")

# (3) lab vs MPE
L = pd.read_csv(P0 / "lab_errors_by_dt.csv"); Le = L[L.quantity == "energy_error_pct"]
if len(Le) >= 20:
    x = np.linspace(1, 11, 200)
    env = {f"{q}": [0.5 + 3 / t + 0.5 + 9 / t + min(2 + 0.02 * q / 1.0, 5) for t in x] for q in (1.5,)}
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    for src, mk, c in [("BRE/Butler 2016", "o", "#1f5fa8"), ("OpenEnergyMonitor bench 2024", "s", "#c0504d")]:
        s = Le[Le.source == src]; ax.scatter(s.dT_ref_K, s.error_reported, marker=mk, s=18, c=c, alpha=.8, label=f"{src} (n={len(s)})")
    e = np.array(env["1.5"]); ax.plot(x, e, "k--", lw=.9, label="Class 2 MPE envelope (ΔΘmin 3 K, q=1 m³/h, qp 1.5)"); ax.plot(x, -e, "k--", lw=.9)
    ax.axvspan(0, 3, color="#eeeeee", zorder=0); ax.text(1.1, -12, "below ΔΘmin\n(MPE extrapolated)", fontsize=7)
    ax.axhline(0, c="grey", lw=.5); ax.set_xlim(1, 11); ax.set_ylim(-14, 14)
    ax.set_xlabel("ΔT (K)"); ax.set_ylabel("Energy error (%)"); ax.legend(frameon=False, fontsize=7); ax.set_title("Lab / bench heat-meter errors vs MPE envelope (exploratory)", fontsize=8.5, loc="left")
    fig.tight_layout(); fig.savefig(P0 / "figs" / "pilot_lab_vs_mpe.png", dpi=200); plt.close(fig)
    pd.DataFrame({"dT_K": x, "mpe_pct": e}).to_csv(P0 / "figs" / "pilot_lab_vs_mpe_envelope.csv", index=False)
    Le.to_csv(P0 / "figs" / "pilot_lab_vs_mpe_points.csv", index=False, encoding="utf-8")
print(S[["heat_scenario", "dist", "mpe_mult", "U95_spf_median", "U95_ci95", "share_heat_pct_median", "frac_sys_U95_ge_0.25", "frac_sys_U95_ge_0.10"]].to_string())
print(P[P.level == "pair"].to_string())
print(P[(P.level == "group") & (P.scenario == "mpe_brand|rect|x1")].to_string())

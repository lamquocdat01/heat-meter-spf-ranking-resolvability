"""P1 ADDENDUM 1 §D: tái lập cách tính của Domoney 2026 (GUM LPU, MPE chữ nhật từng thành phần, cộng bình phương — suy ra từ Table 6,
tại điểm vận hành trung bình, điện ±1 %, k = 2) cho từng hệ N08, rồi so với lớp A (MC, phân bố cả năm), lớp B gộp và đường bao cộng số học S0.
Đầu ra P1/domoney_point_vs_distribution.csv + .json."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
from b3_compute import load
from p1_agg import dtmin_of
ROOT = Path(__file__).resolve().parent.parent; P1 = ROOT / "P1"; S0 = ROOT / "s0"
HDR = "# KHÁM PHÁ — tập khám phá 355 hệ S0; cách tính Domoney tái lập theo suy luận từ Table 6 (cộng bình phương)\n"
R = pd.read_csv(S0 / "dt_energy_weighted_by_system.csv"); R = R[R.status == "OK"].set_index("id")
RG = pd.read_csv(P1 / "e1_regimes.csv", comment="#").set_index("id")
A = pd.read_csv(P1 / "e2_layerA.csv", comment="#"); A = A[(A.dist == "rect") & (A.time_corr == "T1") & (A.mpe_mult == 1) & (A.dTmin == "std")].set_index("id")
B = pd.read_csv(P1 / "e2_layerB.csv", comment="#"); B = B[B.variant == "pooled"].set_index("id")
M = pd.read_csv(S0 / "mpe_by_system.csv"); M = M[(M.dTmin_K == 3) & (M.qp_m3h == 1.5)].set_index("id")
QP = 1.5


def U_dom(spf, dT, q, dtmin):
    d = max(dT, 0.5); ac = 0.5 + dtmin / d; at = 0.5 + 3 * dtmin / d
    af = min(2 + 0.02 * QP / q, 5) if np.isfinite(q) and q > 0 else 2.0
    uq = np.sqrt(ac ** 2 + at ** 2 + af ** 2) / np.sqrt(3) / 100; ue = 1 / np.sqrt(3) / 100
    return 2 * spf * np.sqrt(uq ** 2 + ue ** 2)


rows = []
for sid in R.index:
    lab = str(RG.loc[sid, "flow_unit"]); fu = 0.06 if lab.startswith("L/min") else (1.0 if lab.startswith("m3/h") else np.nan)
    df = load(int(sid)); heat, elec = df.heatpump_heat.to_numpy(), df.heatpump_elec.to_numpy()
    dT = (df.heatpump_flowT - df.heatpump_returnT).to_numpy(); q = df.heatpump_flowrate.to_numpy() * fu
    run = np.isfinite(dT) & (heat > 0) & (elec > 0)
    sh = run & ~(df.heatpump_dhw.fillna(0).to_numpy() >= 0.5)
    qop = float(np.nanmedian(q[run])) if np.isfinite(q[run]).any() else np.nan
    spf = R.loc[sid, "spf_site_H4"]; dtmin = dtmin_of(R.loc[sid, "heat_meter"])
    rows.append({"id": sid, "spf_rep": spf, "dT_op_timemean_run": R.loc[sid, "dT_timemean_run_300s"], "dT_op_energyw": R.loc[sid, "dT_w_mean"],
                 "dT_op_SH_timemean": float(np.mean(dT[sh])) if sh.any() else np.nan, "q_op_m3h": qop,
                 "U_dom_timemean": U_dom(spf, R.loc[sid, "dT_timemean_run_300s"], qop, dtmin),
                 "U_dom_energyw": U_dom(spf, R.loc[sid, "dT_w_mean"], qop, dtmin),
                 "U_dom_SH": U_dom(spf, float(np.mean(dT[sh])), qop, dtmin) if sh.any() else np.nan,
                 "hw_layerA_MC": A.loc[sid, "halfwidth95"], "U95_layerB": B.loc[sid, "U95_B_halfwidth"],
                 "envelope_arith_S0": M.loc[sid, "spf_band_pm"]})
D = pd.DataFrame(rows)
with open(P1 / "domoney_point_vs_distribution.csv", "w", encoding="utf-8", newline="") as f: f.write(HDR); D.to_csv(f, index=False)
bidx = np.random.default_rng(20261130).integers(0, len(D), (2000, len(D)))
out = {}
for c in ["U_dom_timemean", "U_dom_energyw", "U_dom_SH", "hw_layerA_MC", "U95_layerB", "envelope_arith_S0"]:
    v = D[c].to_numpy(dtype=float)
    out[c] = {"median": float(np.nanmedian(v)), "ci95": np.percentile(np.nanmedian(v[bidx], 1), [2.5, 97.5]).round(4).tolist(),
              "frac_ge010": float(np.nanmean(v >= .10)), "frac_ge025": float(np.nanmean(v >= .25)),
              "frac_within_Domoney_IM_range_0.10_0.15": float(np.nanmean((v >= .10) & (v <= .15)))}
out["ratio_layerA_over_Udom_timemean_median"] = float(np.nanmedian(D.hw_layerA_MC / D.U_dom_timemean))
out["ratio_layerB_over_Udom_timemean_median"] = float(np.nanmedian(D.U95_layerB / D.U_dom_timemean))
out["median_dT_op_timemean_run"] = float(D.dT_op_timemean_run.median()); out["median_dT_op_SH"] = float(D.dT_op_SH_timemean.median())
out["Domoney_reference"] = "IM1 ±0.15, IM2 ±0.12 SPF (k = 2), Table 6; theo nhà 0.10–0.15, Table 7"
out["n"] = len(D)
json.dump(out, open(P1 / "domoney_point_vs_distribution.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False))

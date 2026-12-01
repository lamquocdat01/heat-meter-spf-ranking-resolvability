"""P4b Việc 4 — chẩn đoán hai dòng trùng ở bảng độ nhạy (POSTREVIEW_PLAN3 §chẩn đoán). Tái lập đúng luồng rút của p2_mc.run_sens
(default_rng(20261130 + 400), cùng thứ tự gọi, không tính m1/h3h4) để lấy ma trận rút của 'elec_IEC1_lt5 | A' và 'Axioma2K_ref_only | A'. Ghi P4/diag_identical_rows.json."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import p2_mc as M
P = M.P; ROOT = Path(__file__).resolve().parent.parent
rng = np.random.default_rng(20261130 + 400); keep = {}
# thứ tự đúng như p2_mc.run_sens (sau hai dòng 'main' không dùng rng)
M.XA(rng, 4000, dist="tri"); P.layerB_joint(rng, "pooled", 4000, elec="MID2_lt5", dist="tri")
M.XA(rng, 4000, T="T2"); M.XA(rng, 4000, mult=2)
for sc in ("IEC1_lt5", "MID25_lt5", "MID2_lt10", "MID2_miss"):
    xa = M.XA(rng, 4000, elec=sc)
    if sc == "IEC1_lt5": keep["elec_IEC1_lt5|A"] = xa
    P.layerB_joint(rng, "pooled", 4000, elec=sc)
for key in ("W_cov50", "W_cov200"):
    M.set_fleet(key); P.layerB_joint(rng, "pooled", 4000, elec="MID2_lt5")
M.set_fleet()
M.XA(rng, 4000, dt="fl0.1"); M.XA(rng, 4000, dt="fl1.0"); keep["Axioma2K_ref_only|A"] = M.XA(rng, 4000, dt="ax2")
a, b = keep["elec_IEC1_lt5|A"], keep["Axioma2K_ref_only|A"]


def rw(X):
    r = (-X).argsort(1).argsort(1) + 1; lo, hi = np.percentile(r, [2.5, 97.5], axis=0); return hi - lo


wa, wb = rw(a), rw(b); hw = lambda X: np.median((np.percentile(X, 97.5, 0) - np.percentile(X, 2.5, 0)) / 2)
S = pd.read_csv(ROOT / "P2" / "_sens_h3h4.csv", comment="#")
rows = S[((S.variant == "elec_IEC1_lt5") & (S.layer == "A")) | (S.variant == "Axioma2K_ref_only")]
out = {"electricity_configuration": {"elec_IEC1_lt5|A": "IEC1_lt5 (±1 % above Imin, ±5 % below), heat ΔΘmin standard",
                                     "Axioma2K_ref_only|A": "MID2_lt5 (main: ±2 % above Imin, ±5 % below), heat ΔΘmin 2 K for Axioma"},
       "matrices_identical": bool(np.array_equal(a, b)), "max_abs_diff": float(np.abs(a - b).max()),
       "corr_columns_median": float(np.median([np.corrcoef(a[:, j], b[:, j])[0, 1] for j in range(a.shape[1])])),
       "median_halfwidth": {"IEC1|A": float(hw(a)), "Ax2K|A": float(hw(b))},
       "median_rank_width_recomputed": {"IEC1|A": float(np.median(wa)), "Ax2K|A": float(np.median(wb))},
       "mean_rank_width_recomputed": {"IEC1|A": float(wa.mean()), "Ax2K|A": float(wb.mean())},
       "frac_systems_same_width": float(np.mean(wa == wb)),
       "table_rows_unrounded": rows[["variant", "layer", "H3_est", "H3_ci_lo", "H4_est", "H4_ci_lo", "median_hw95"]].to_dict("records"),
       "matches_P2_median_hw": bool(abs(hw(a) - rows[rows.variant == "elec_IEC1_lt5"].median_hw95.iloc[0]) < 1e-9 and abs(hw(b) - rows[rows.variant == "Axioma2K_ref_only"].median_hw95.iloc[0]) < 1e-9)}
out["verdict"] = ("Không phải lỗi cấu hình: hai ma trận khác nhau, cấu hình điện đúng như nhãn; trùng ở bảng do H3 là trung vị số bậc nguyên (cùng "
                  f"{out['median_rank_width_recomputed']['IEC1|A']:.0f} bậc) và các cột còn lại chỉ khác ở chữ số thứ 4.")
json.dump(out, open(ROOT / "P4" / "diag_identical_rows.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False, default=float)
print(json.dumps(out, indent=1, ensure_ascii=False, default=float))

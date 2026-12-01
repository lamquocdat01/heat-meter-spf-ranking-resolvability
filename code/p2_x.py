"""P2 X (phụ lục, PREREG §8): như P1 §7 (code/p1_x.py) trên V1; chỉ chạy nếu n ≥ 100 ở S1. Quan sát, không nhân quả. OLS HC3.
Đầu ra P2/x_v1_meter_brand.csv (hoặc dòng 'không chạy' trong P2/x_v1_status.json)."""
import json
from pathlib import Path
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
ROOT = Path(__file__).resolve().parent.parent; P2 = ROOT / "P2"
HDR = "# XÁC NHẬN P2 — X phụ lục; quan sát, không nhân quả; tập V1\n"
R = pd.read_csv(P2 / "e1_v1_by_system.csv", comment="#"); R = R[R.status == "OK"]
M = pd.DataFrame(json.load(open(r"D:\NEW60\_data\N08\systems.json", encoding="utf-8")))
D = R[["id", "spf_rep_v1", "heat_meter", "heat_frac_dhw"]].merge(
    M[["id", "hp_manufacturer", "weighted_flow_temp", "weighted_average_flow_minus_outside", "hp_output", "hp_type", "latitude"]], on="id")
D["mb"] = D.heat_meter.str.extract(r"^(Axioma|Sontex|Kamstrup)")[0]; D = D[D.mb.notna()].copy()
for c in ["weighted_flow_temp", "weighted_average_flow_minus_outside", "hp_output", "latitude", "heat_frac_dhw"]: D[c] = pd.to_numeric(D[c], errors="coerce")
D["lspf"] = np.log(D.spf_rep_v1)
vc = D.hp_manufacturer.value_counts(); D["hpm"] = np.where(D.hp_manufacturer.map(vc) >= 5, D.hp_manufacturer, "other")
D["mb"] = pd.Categorical(D.mb, categories=["Sontex", "Axioma", "Kamstrup"])
SPEC = {"S1_min": "lspf ~ C(mb) + weighted_flow_temp + weighted_average_flow_minus_outside",
        "S2_full": "lspf ~ C(mb) + weighted_flow_temp + weighted_average_flow_minus_outside + heat_frac_dhw + hp_output + C(hp_type) + latitude",
        "S3_fe": "lspf ~ C(mb) + weighted_flow_temp + weighted_average_flow_minus_outside + heat_frac_dhw + hp_output + C(hp_type) + latitude + C(hpm)"}
VARS = {"S1_min": ["lspf", "mb", "weighted_flow_temp", "weighted_average_flow_minus_outside"]}
VARS["S2_full"] = VARS["S1_min"] + ["heat_frac_dhw", "hp_output", "hp_type", "latitude"]; VARS["S3_fe"] = VARS["S2_full"] + ["hpm"]
n1 = len(D.dropna(subset=VARS["S1_min"]))
st = {"n_S1": n1, "rule": "chỉ chạy nếu n ≥ 100 ở S1", "ran": n1 >= 100}
if n1 >= 100:
    rows = []
    for k, f in SPEC.items():
        d = D.dropna(subset=VARS[k]); m = smf.ols(f, d).fit(cov_type="HC3")
        for lev in ("Axioma", "Kamstrup"):
            b = m.params[f"C(mb)[T.{lev}]"]; lo, hi = m.conf_int().loc[f"C(mb)[T.{lev}]"]
            rows.append({"spec": k, "contrast": f"{lev} - Sontex", "n": int(m.nobs), "pct": (np.exp(b) - 1) * 100,
                         "ci95_lo_pct": (np.exp(lo) - 1) * 100, "ci95_hi_pct": (np.exp(hi) - 1) * 100, "p": float(m.pvalues[f"C(mb)[T.{lev}]"]), "r2": m.rsquared})
    X = pd.DataFrame(rows)
    with open(P2 / "x_v1_meter_brand.csv", "w", encoding="utf-8", newline="") as f: f.write(HDR); X.to_csv(f, index=False)
    print(X.to_string())
json.dump(st, open(P2 / "x_v1_status.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False); print(st)

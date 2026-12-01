"""P1 Việc 7 — X: dấu vết hãng meter trong SPF đội hệ (DESIGN §7). Quan sát, không nhân quả. OLS HC3.
Đầu ra P1/x_meter_brand.csv, P1/x_meter_brand_balance.csv."""
import json
from pathlib import Path
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
ROOT = Path(__file__).resolve().parent.parent; P1 = ROOT / "P1"
HDR = "# KHÁM PHÁ — quan sát, không nhân quả; tập khám phá 355 hệ S0\n"
R = pd.read_csv(ROOT / "s0" / "dt_energy_weighted_by_system.csv"); R = R[R.status == "OK"]
M = pd.DataFrame(json.load(open(r"D:\NEW60\_data\N08\systems.json", encoding="utf-8")))
D = R[["id", "spf_site_H4", "heat_meter", "heat_frac_dhw"]].merge(
    M[["id", "hp_manufacturer", "hp_model", "weighted_flow_temp", "weighted_average_flow_minus_outside", "hp_output", "hp_type", "latitude", "installer_name"]], on="id")
D["mb"] = D.heat_meter.str.extract(r"^(Axioma|Sontex|Kamstrup)")[0]
D = D[D.mb.notna()].copy()
for c in ["weighted_flow_temp", "weighted_average_flow_minus_outside", "hp_output", "latitude", "heat_frac_dhw"]:
    D[c] = pd.to_numeric(D[c], errors="coerce")
D["lspf"] = np.log(D.spf_site_H4)
vc = D.hp_manufacturer.value_counts(); D["hpm"] = np.where(D.hp_manufacturer.map(vc) >= 5, D.hp_manufacturer, "other")
D["mb"] = pd.Categorical(D.mb, categories=["Sontex", "Axioma", "Kamstrup"])
SPEC = {"S1_min": "lspf ~ C(mb) + weighted_flow_temp + weighted_average_flow_minus_outside",
        "S2_full": "lspf ~ C(mb) + weighted_flow_temp + weighted_average_flow_minus_outside + heat_frac_dhw + hp_output + C(hp_type) + latitude",
        "S3_fe": "lspf ~ C(mb) + weighted_flow_temp + weighted_average_flow_minus_outside + heat_frac_dhw + hp_output + C(hp_type) + latitude + C(hpm)"}
rows = []
for k, f in SPEC.items():
    cols = [c for c in ["lspf", "mb", "weighted_flow_temp", "weighted_average_flow_minus_outside", "heat_frac_dhw", "hp_output", "hp_type", "latitude", "hpm"] if c in f or c == "mb"]
    d = D.dropna(subset=[c for c in cols if c in D.columns])
    m = smf.ols(f, d).fit(cov_type="HC3")
    for lev in ("Axioma", "Kamstrup"):
        b = m.params[f"C(mb)[T.{lev}]"]; lo, hi = m.conf_int().loc[f"C(mb)[T.{lev}]"]
        rows.append({"spec": k, "contrast": f"{lev} - Sontex", "n": int(m.nobs), "pct": (np.exp(b) - 1) * 100,
                     "ci95_lo_pct": (np.exp(lo) - 1) * 100, "ci95_hi_pct": (np.exp(hi) - 1) * 100, "p": float(m.pvalues[f"C(mb)[T.{lev}]"]), "r2": m.rsquared})
raw = D.groupby("mb", observed=True).spf_site_H4.agg(["size", "median", "mean"]).reset_index()
for r in raw.itertuples(): rows.append({"spec": "raw", "contrast": f"{r.mb}", "n": r.size, "pct": np.nan, "median_spf": r.median, "mean_spf": r.mean})
X = pd.DataFrame(rows); X["bench_Axioma_minus_Sontex_pct"] = -2.17   # Axioma −1,60 % so với Sontex +0,57 % (giàn OEM)
with open(P1 / "x_meter_brand.csv", "w", encoding="utf-8", newline="") as f: f.write(HDR); X.to_csv(f, index=False)
ct = pd.crosstab(D.hpm, D.mb); ci = pd.crosstab(D.installer_name.fillna("NA"), D.mb); ci = ci.loc[ci.sum(1).sort_values(ascending=False).index[:10]]
bal = pd.concat({"hp_manufacturer": ct, "installer_top10": ci})
with open(P1 / "x_meter_brand_balance.csv", "w", encoding="utf-8", newline="") as f: f.write(HDR); bal.to_csv(f)
print(X.to_string()); print(ct.to_string()); print(ci.to_string())

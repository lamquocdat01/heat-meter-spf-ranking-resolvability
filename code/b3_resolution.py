"""Kiểm độ nhạy độ phân giải: 10 hệ × 7 ngày (12–19/01/2026), 10 s so với 300 s. -> s0/resolution_check.csv"""
import json, gzip
from pathlib import Path
import numpy as np, pandas as pd
RES = Path(r"D:\NEW60\_data\N08\ts_res"); OUT = Path(__file__).resolve().parent.parent / "s0"
F = ["heatpump_flowT", "heatpump_returnT", "heatpump_heat", "heatpump_elec"]
def frame(f):
    d = json.load(gzip.open(f, "rt", encoding="utf-8"))
    return pd.DataFrame({k: pd.Series(np.array(d[k], float)[:, 1], index=np.array(d[k], float)[:, 0]) for k in F if isinstance(d.get(k), list)})
def stats(df, step):
    v = df.dropna(); v = v[(v.heatpump_heat > 0) & (v.heatpump_elec > 0)]
    dT = (v.heatpump_flowT - v.heatpump_returnT).to_numpy(); E = v.heatpump_heat.to_numpy() * step
    return {"dT_w_mean": float((E * dT).sum() / E.sum()), "heat_frac_ge4": float(E[dT >= 4].sum() / E.sum()),
            "heat_frac_lt3": float(E[dT < 3].sum() / E.sum()), "heat_kwh": float(E.sum() / 3.6e6),
            "step_real_s": float(np.median(np.diff(df.index.to_numpy())))}
rows = []
for f10 in sorted(RES.glob("*_10s.json.gz")):
    sid = int(f10.name.split("_")[0])
    a = stats(frame(f10), 10); b = stats(frame(RES / f"{sid}_300s.json.gz"), 300)
    rows.append({"id": sid, **{f"{k}_10s": v for k, v in a.items()}, **{f"{k}_300s": v for k, v in b.items()}})
R = pd.DataFrame(rows)
R["diff_dT_w_mean_300_minus_10"] = R.dT_w_mean_300s - R.dT_w_mean_10s
R["diff_frac_ge4_300_minus_10"] = R.heat_frac_ge4_300s - R.heat_frac_ge4_10s
R.to_csv(OUT / "resolution_check.csv", index=False, encoding="utf-8-sig")
print(R.round(3).to_string()); print(R[["diff_dT_w_mean_300_minus_10", "diff_frac_ge4_300_minus_10"]].describe().round(3))

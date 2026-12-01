"""Bootstrap CI 95 % (theo hệ, 2000 lần, seed 20261130) cho các con số chính ngoài K1/K2 -> s0/key_numbers_ci.json."""
import json, numpy as np, pandas as pd
from pathlib import Path
S0 = Path(__file__).resolve().parent.parent / "s0"
R = pd.read_csv(S0 / "dt_energy_weighted_by_system.csv"); R = R[R.status == "OK"].reset_index(drop=True)
M = pd.read_csv(S0 / "mpe_by_system.csv"); M = M[M.id.isin(R.id) & (M.qp_m3h == 1.5)]
rng = np.random.default_rng(20261130); B = 2000; n = len(R)
idx = rng.integers(0, n, size=(B, n))
def ci(f):
    v = np.array([f(i) for i in idx]); return [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]
out = {"n": n}
x = R.dT_w_mean.to_numpy(); tm = R.dT_timemean_site_28_11.to_numpy()
out["median_dT_heatweighted_K"] = [float(np.median(x)), ci(lambda i: np.median(x[i]))]
out["median_dT_timemean_site_K"] = [float(np.nanmedian(tm)), ci(lambda i: np.nanmedian(tm[i]))]
d = x - tm
out["median_diff_heatweighted_minus_timemean_K"] = [float(np.nanmedian(d)), ci(lambda i: np.nanmedian(d[i]))]
h = R.heat_kwh_run.to_numpy()
for lab, col in [("fleet_heat_frac_lt3", None)]:
    lt3 = (R.heat_frac_lt2 + R.heat_frac_2to3).to_numpy() * h
    out["fleet_heat_frac_lt3K"] = [float(lt3.sum() / h.sum()), ci(lambda i: lt3[i].sum() / h[i].sum())]
for dtmin in (1, 2, 3):
    m = M[M.dTmin_K == dtmin].set_index("id").reindex(R.id)
    b = m.spf_band_pm.to_numpy(); e = m.mpe_w_pct.to_numpy()
    out[f"median_spf_band_dTmin{dtmin}"] = [float(np.nanmedian(b)), ci(lambda i: np.nanmedian(b[i]))]
    out[f"median_mpe_pct_dTmin{dtmin}"] = [float(np.nanmedian(e)), ci(lambda i: np.nanmedian(e[i]))]
    out[f"frac_sys_band_ge0.25_dTmin{dtmin}"] = [float(np.nanmean(b >= .25)), ci(lambda i: np.nanmean(b[i] >= .25))]
# phụ: DHW vs space, theo hãng
out["median_dT_w_space"] = float(R.dT_w_mean_space.median()); out["median_dT_w_dhw"] = float(R.dT_w_mean_dhw.median())
out["fleet_heat_frac_ge4_space"] = float((R.heat_frac_ge4_space * R.heat_frac_space * h).sum() / (R.heat_frac_space * h).sum())
out["fleet_heat_frac_ge4_dhw"] = float((R.heat_frac_ge4_dhw * R.heat_frac_dhw * h).sum() / (R.heat_frac_dhw * h).sum())
g = R.groupby("heat_meter").agg(n=("id", "size"), dT_w_median=("dT_w_mean", "median"))
g["fleet_frac_ge4"] = R.assign(w=R.heat_frac_ge4 * h, h=h).groupby("heat_meter").apply(lambda q: q.w.sum() / q.h.sum())
out["by_heat_meter"] = g.reset_index().to_dict("records")
out["frac_sys_timemean_le3"] = float(np.nanmean(tm <= 3)); out["frac_sys_heatweighted_lt4"] = float(np.mean(x < 4))
json.dump(out, open(S0 / "key_numbers_ci.json", "w", encoding="utf-8"), indent=1, default=float)
print(json.dumps(out, indent=1, default=float))

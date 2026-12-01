"""P2 Việc 3 (5 phút so với 10 s trên mẫu V1, PREREG §7): nguyên logic P1/p1_res10s.py, đổi cửa sổ và nguồn cache V1.
Đầu ra P2/e1_v1_resolution.csv, P2/e1_v1_resolution_summary.json."""
import gzip, json, sys, calendar
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import spearmanr
sys.path.insert(0, str(Path(__file__).resolve().parent))
from p1_agg import regimes, comps, dtmin_of, V, IMIN, ITR
from p2_agg import load_v1, HDR
ROOT = Path(__file__).resolve().parent.parent; P2 = ROOT / "P2"
FEEDS = ["heatpump_flowT", "heatpump_returnT", "heatpump_heat", "heatpump_elec", "heatpump_flowrate", "heatpump_dhw"]
WEEKS = [(2025, 1, 13), (2025, 4, 14), (2025, 7, 14), (2025, 10, 13)]
S = pd.read_csv(P2 / "v1_sample10s.csv")
E1 = pd.read_csv(P2 / "e1_v1_by_system.csv", comment="#").set_index("id")
meta = pd.DataFrame(json.load(open(r"D:\NEW60\_data\N08\systems.json", encoding="utf-8"))).set_index("id")


def unit_factor(sid):
    lab = str(E1.loc[sid, "flow_unit"])
    return 0.06 if lab.startswith("L/min") else (1.0 if lab.startswith("m3/h") else np.nan)


def load10(sid, w):
    d = json.load(gzip.open(Path(r"D:\NEW60\_data\N08\ts_v1_10s") / f"{sid}_{w[0]}{w[1]:02d}{w[2]:02d}.json.gz", "rt", encoding="utf-8"))
    if "success" in d: return None
    s = calendar.timegm(w + (0, 0, 0)); idx = np.arange(s, s + 7 * 86400, 10); cols = {}
    for k in FEEDS:
        v = d.get(k)
        if isinstance(v, list) and v:
            a = np.array([(t, np.nan if x is None else x) for t, x in v], dtype=float)
            cols[k] = pd.Series(a[:, 1], index=a[:, 0].astype(np.int64)).groupby(level=0).first().reindex(idx).to_numpy()
        else: cols[k] = np.full(len(idx), np.nan)
    return pd.DataFrame(cols, index=idx)


def metrics(df, step, fu, dtmin):   # = p1_res10s.metrics
    heat, elec = df.heatpump_heat.to_numpy(), df.heatpump_elec.to_numpy()
    dT = (df.heatpump_flowT - df.heatpump_returnT).to_numpy(); q = df.heatpump_flowrate.to_numpy() * fu
    valid = np.isfinite(heat) & np.isfinite(dT); run = valid & (heat > 0) & np.isfinite(elec) & (elec > 0)
    E = np.where(run, heat, 0) * step / 3.6e6
    if E.sum() < 1: return None
    m = comps(dT[run], q[run], dtmin).sum(0)
    out = {"heat_kwh": E.sum(), "dT_w": float(np.sum(E[run] * dT[run]) / E.sum()), "frac_lt3K": float(E[run][dT[run] < 3].sum() / E.sum()),
           "mpe_w": float(np.sum(E[run] * m) / E.sum())}
    r, _ = regimes(heat, elec, dT, q, step, 100); out.update({f"reg_{k}": v for k, v in r.items()})
    ev = np.isfinite(elec) & (elec > 0); P = elec[ev]; I = P / (V * 0.8)
    out["elec_ltItr_pf0.8"] = float(P[I < ITR].sum() / P.sum()) if P.sum() > 0 else np.nan
    out["elec_ltImin_pf0.8"] = float(P[I < IMIN].sum() / P.sum()) if P.sum() > 0 else np.nan
    return out


rows = []
for sid in S.id:
    fu = unit_factor(sid); dtmin = dtmin_of(meta.loc[sid].heat_meter); full5, _ = load_v1(int(sid))
    for w in WEEKS:
        s = calendar.timegm(w + (0, 0, 0)); e = s + 7 * 86400
        d10 = load10(sid, w)
        m10 = metrics(d10, 10, fu, dtmin) if d10 is not None else None
        m5 = metrics(full5[(full5.index >= s) & (full5.index < e)], 300, fu, dtmin) if full5 is not None else None
        if m10 is None or m5 is None:
            rows.append({"id": sid, "week": f"{w[0]}-{w[1]:02d}-{w[2]:02d}", "excluded": True}); continue
        r = {"id": sid, "week": f"{w[0]}-{w[1]:02d}-{w[2]:02d}", "excluded": False, "brand": S.set_index("id").loc[sid, "brand"]}
        r.update({f"{k}_10s": v for k, v in m10.items()}); r.update({f"{k}_5m": v for k, v in m5.items()}); rows.append(r)
D = pd.DataFrame(rows)
with open(P2 / "e1_v1_resolution.csv", "w", encoding="utf-8", newline="") as f: f.write(HDR); D.to_csv(f, index=False)
K = D[~D.excluded]
summ = {"n_system_weeks": int(len(K)), "n_excluded_lt1kWh_or_missing": int(D.excluded.sum()), "n_systems": int(K.id.nunique())}
for m in ["dT_w", "frac_lt3K", "mpe_w", "reg_frac_a_first5min", "reg_frac_c_dTlt1p4", "reg_frac_covered", "elec_ltItr_pf0.8", "elec_ltImin_pf0.8", "reg_starts_per_runday_median"]:
    d = (K[f"{m}_5m"] - K[f"{m}_10s"]).to_numpy(dtype=float); d = d[np.isfinite(d)]
    rho = spearmanr(K[f"{m}_5m"] - K[f"{m}_10s"], K["dT_w_10s"], nan_policy="omit")
    summ[m] = {"median_diff_5m_minus_10s": float(np.median(d)), "p5": float(np.percentile(d, 5)), "p95": float(np.percentile(d, 95)),
               "median_10s": float(K[f"{m}_10s"].median()), "median_5m": float(K[f"{m}_5m"].median()), "spearman_diff_vs_dTw10s": float(rho.statistic)}
w = K.heat_kwh_10s.to_numpy()
for m in ["reg_frac_a_first5min", "reg_frac_c_dTlt1p4", "reg_frac_covered", "frac_lt3K"]:
    summ[m]["heat_weighted_10s"] = float(np.sum(K[f"{m}_10s"] * w) / w.sum()); summ[m]["heat_weighted_5m"] = float(np.sum(K[f"{m}_5m"] * K.heat_kwh_5m) / K.heat_kwh_5m.sum())
json.dump(summ, open(P2 / "e1_v1_resolution_summary.json", "w", encoding="utf-8"), indent=1)
print(json.dumps(summ, indent=1))

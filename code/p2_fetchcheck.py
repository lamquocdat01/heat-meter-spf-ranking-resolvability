"""P2 Việc 2 (kiểm): độ phân giải thực nhận, số request, tỉ lệ thiếu theo hệ, hình ΔT 5 hệ ngẫu nhiên (seed 20261130).
Đọc _data/N08/p2_fetch.log, fetch_log.tsv, cache ts_v1 / ts_v1_10s, P2/e1_v1_by_system.csv. Ghi P2/fetch_v1_summary.json, P2/figs/selfcheck_v1_5systems.png."""
import gzip, json, sys
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0, str(Path(__file__).resolve().parent))
from p2_agg import load_v1
ROOT = Path(__file__).resolve().parent.parent; P2 = ROOT / "P2"; DATA = Path(r"D:\NEW60\_data\N08")
L = pd.read_csv(DATA / "p2_fetch.log", sep="\t", header=None, names=["t", "id", "s", "e", "iv", "res", "att", "n"])
FL = pd.read_csv(DATA / "fetch_log.tsv", sep="\t", header=None, names=["t", "code", "url", "bytes", "dur"], dtype=str)
FL = FL[FL.t >= "2026-12-01T06:38:31"]


def step_of(f):
    d = json.load(gzip.open(f, "rt", encoding="utf-8"))
    if "success" in d: return np.nan
    v = d.get("heatpump_heat") or d.get("heatpump_flowT")
    if not isinstance(v, list) or len(v) < 3: return np.nan
    return float(np.median(np.diff([x[0] for x in v])))


st5 = [step_of(f) for f in sorted((DATA / "ts_v1").glob("*.json.gz"))]
st10 = [step_of(f) for f in sorted((DATA / "ts_v1_10s").glob("*.json.gz"))]
R = pd.read_csv(P2 / "e1_v1_by_system.csv", comment="#")
out = {"requests_p2_log": int(len(L)), "requests_fetch_log_after_prereg": int(len(FL)), "http_codes_after_prereg": FL.code.value_counts().to_dict(),
       "first_request_after_prereg": FL.t.min(), "last_request": FL.t.max(), "results": L.res.value_counts().to_dict(),
       "max_attempts": L.att.max(), "min_gap_s": float(pd.to_datetime(FL.t).diff().dt.total_seconds().min()),
       "step_received_5m_files": {"median_s": float(np.nanmedian(st5)), "n_files": len(st5), "n_not_300": int(np.sum(np.array(st5) != 300))},
       "step_received_10s_files": {"median_s": float(np.nanmedian(st10)), "n_files": len(st10), "n_not_10": int(np.sum(np.array(st10) != 10))},
       "status_counts": R.status.value_counts().to_dict(), "missing_frac_median_ok": float(R[R.status == "OK"].missing_frac.median()),
       "missing_frac_p90_ok": float(R[R.status == "OK"].missing_frac.quantile(.9))}
json.dump(out, open(P2 / "fetch_v1_summary.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False, default=str); print(json.dumps(out, indent=1, default=str))
ok = sorted(R[R.status == "OK"].id); pick = sorted(np.random.default_rng(20261130).choice(ok, 5, replace=False))
fig, axs = plt.subplots(5, 1, figsize=(8, 9), sharex=True)
for ax, sid in zip(axs, pick):
    df, _ = load_v1(int(sid)); t = pd.to_datetime(df.index, unit="s"); dT = df.heatpump_flowT - df.heatpump_returnT
    run = (df.heatpump_heat > 0) & (df.heatpump_elec > 0)
    ax.plot(t, dT.where(run).rolling(288, min_periods=20).mean(), lw=.8, color="#1f5fa8"); ax.axhline(3, color="grey", lw=.5, ls="--")
    ax.set_ylabel("ΔT (K)", fontsize=7); ax.set_title(f"id {sid} — daily mean ΔT on running steps (V1, 5-min)", fontsize=7.5, loc="left")
fig.tight_layout(); fig.savefig(P2 / "figs" / "selfcheck_v1_5systems.png", dpi=150); plt.close(fig); print(pick)

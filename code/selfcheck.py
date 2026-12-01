"""Tự kiểm: (a) chạy lại B3 từ cache -> so sánh hash/giá trị với lần trước; (b) 5 hệ ngẫu nhiên: vẽ ΔT theo thời gian;
(c) quét log/kết quả tìm chuỗi giống khoá API."""
import json, hashlib, re, subprocess, sys, random
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent; S0 = HERE.parent / "s0"; FIG = S0 / "figs"
FILES = ["dt_energy_weighted_by_system.csv", "fleet_heat_by_dt.csv", "mpe_by_system.csv", "s0_summary.json"]
out = {}
h1 = {f: hashlib.sha256((S0 / f).read_bytes()).hexdigest() for f in FILES}
r = subprocess.run([sys.executable, str(HERE / "b3_compute.py")], capture_output=True, text=True, encoding="utf-8")
h2 = {f: hashlib.sha256((S0 / f).read_bytes()).hexdigest() for f in FILES}
out["rerun_identical"] = {f: h1[f] == h2[f] for f in FILES}

sys.path.insert(0, str(HERE)); from b3_compute import load
R = pd.read_csv(S0 / "dt_energy_weighted_by_system.csv"); ok = R[R.status == "OK"].id.tolist()
pick = sorted(random.Random(20261130).sample(ok, 5))
fig, axs = plt.subplots(5, 1, figsize=(7, 9), sharex=True)
chk = []
for ax, sid in zip(axs, pick):
    df = load(sid); t = pd.to_datetime(df.index, unit="s")
    dT = df.heatpump_flowT - df.heatpump_returnT; run = (df.heatpump_heat > 0) & (df.heatpump_elec > 0)
    ax.plot(t, dT.where(run), lw=.3, c="#1f5fa8"); ax.axhline(0, c="k", lw=.5)
    ax.set_ylabel(f"id {sid}\nΔT (K)", fontsize=8); ax.set_ylim(-3, 15)
    neg = (dT[run] < 0)
    # độ dài chuỗi âm liên tiếp dài nhất (bước 5 phút) khi đang chạy
    m = neg.to_numpy(); longest = 0; cur = 0
    for v in m:
        cur = cur + 1 if v else 0; longest = max(longest, cur)
    chk.append({"id": sid, "frac_run_steps_dT_neg": float(neg.mean()), "longest_neg_run_steps": int(longest),
                "dT_run_std": float(dT[run].std()), "n_unique_dT_run": int(dT[run].round(2).nunique())})
fig.tight_layout(); fig.savefig(FIG / "selfcheck_dT_timeseries_5systems.png", dpi=150); plt.close(fig)
out["five_systems"] = chk

pat = re.compile(r"apikey=[0-9a-fA-F]{16,}|api_key=[A-Za-z0-9]{12,}|Bearer [A-Za-z0-9]{12,}")
hits = []
for f in list(S0.rglob("*")) + list(Path(r"D:\NEW60\_data\N08").glob("*.log")) + [Path(r"D:\NEW60\_data\N08\fetch_log.tsv"), Path(r"D:\NEW60\_data\N08\pdf_log.tsv")] + list(HERE.glob("*.py")):
    if f.is_file() and f.suffix in (".md", ".csv", ".json", ".log", ".tsv", ".py", ".txt"):
        if pat.search(f.read_text(encoding="utf-8", errors="ignore")):
            hits.append(str(f))
out["key_like_strings"] = hits
json.dump(out, open(S0 / "selfcheck_result.json", "w", encoding="utf-8"), indent=1)
print(json.dumps(out, indent=1))

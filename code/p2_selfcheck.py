"""P2 tự kiểm: (1) chạy lại Việc 3–5 từ cache, so hash file đầu ra; (2) băm PREREG không đổi; (3) request V1 đầu tiên sau giờ băm;
(4) số request ≤ 900, không song song; (5) số hệ khớp v1_ids.csv; (6) không có khoá API / email trong log. Ghi P2/p2_selfcheck_result.json."""
import hashlib, json, re, subprocess, sys
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parent.parent; P2 = ROOT / "P2"; CODE = ROOT / "code"; DATA = Path(r"D:\NEW60\_data\N08")
PY = sys.executable
OUTS = ["e1_v1_by_system.csv", "e2_v1_elec_bands.csv", "e1_v1_resolution.csv", "e1_v1_summary.json", "e2_v1_layerA.csv", "e2_v1_layerB.csv",
        "e2_v1_elec.csv", "e2_v1_summary.json", "e2_v1_domoney_point_vs_distribution.csv", "m1_v1_resolvability.json", "m1_v1_rank_intervals.csv",
        "m2_paired_years.csv", "m2_summary.json", "_sens_h3h4.csv", "sensitivity_v1.csv"]
h = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
res = {}
before = {f: h(P2 / f) for f in OUTS}
for s in ["p2_agg.py", "p2_res10s.py", "p2_e1.py", "p2_mc.py", "p2_sens.py"]:
    r = subprocess.run([PY, str(CODE / s)], cwd=CODE, capture_output=True, text=True); res[f"rerun_{s}_rc"] = r.returncode
after = {f: h(P2 / f) for f in OUTS}
res["rerun_identical"] = {f: before[f] == after[f] for f in OUTS}; res["rerun_all_identical"] = all(res["rerun_identical"].values())
rec = (P2 / "PREREG_P2_N08.sha256").read_text(encoding="utf-8").split()
res["prereg_hash_recorded"] = rec[0]; res["prereg_hash_now"] = h(P2 / "PREREG_P2_N08.md"); res["prereg_hash_unchanged"] = rec[0] == res["prereg_hash_now"]
res["prereg_time"] = rec[2]
FL = pd.read_csv(DATA / "fetch_log.tsv", sep="\t", header=None, names=["t", "code", "url", "bytes", "dur"], dtype=str)
ts = FL[FL.url.str.contains("/timeseries/data", regex=False)].copy()
ts["s"] = ts.url.str.extract(r"start=(\d+)")[0].astype(int); ts["e"] = ts.url.str.extract(r"end=(\d+)")[0].astype(int)
v1 = ts[(ts.s >= 1733011200) & (ts.e <= 1764547200)]                      # cửa sổ V1 [2024-12-01; 2025-12-01)
res["first_v1_request"] = v1.t.min(); res["n_v1_requests_fetch_log"] = int(len(v1))
res["first_v1_after_prereg"] = v1.t.min() > rec[2][:19]
L = pd.read_csv(DATA / "p2_fetch.log", sep="\t", header=None, names=["t", "id", "s", "e", "iv", "res", "att", "n"])
res["n_requests_p2"] = int(len(L)); res["le_900"] = len(L) <= 900
post = FL[FL.t >= rec[2][:19]]; gaps = pd.to_datetime(post.t).diff().dt.total_seconds().dropna()
res["min_gap_s_after_prereg"] = float(gaps.min()); res["timestamps_monotonic"] = bool(pd.to_datetime(post.t).is_monotonic_increasing)
ids = set(pd.read_csv(P2 / "v1_ids.csv").id); req_ids = set(L.id)
R = pd.read_csv(P2 / "e1_v1_by_system.csv", comment="#")
res["n_v1_ids"] = len(ids); res["requested_ids_subset_of_v1"] = req_ids <= ids; res["e1_rows_match_v1_ids"] = set(R.id) == ids
res["all_5m_requested"] = len(L[L.iv == 300].id.unique()) == len(ids)
pat = re.compile(r"(apikey|api_key|[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,})")
hits = {}
for f in [DATA / "p2_fetch.log", DATA / "p2_fetch_stdout.log", DATA / "fetch_log.tsv"] + list(P2.glob("*.md")) + list(P2.glob("*.json")):
    if f.exists():
        m = pat.findall(f.read_text(encoding="utf-8", errors="ignore"))
        if m: hits[f.name] = m[:5]
res["key_or_email_hits"] = hits
json.dump(res, open(P2 / "p2_selfcheck_result.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False, default=str)
print(json.dumps(res, indent=1, ensure_ascii=False, default=str))

"""P1 tự kiểm: chạy lại p1_mc A B M (cùng seed) -> so hash; băm DESIGN; log tải: chỉ cửa sổ S0, chỉ hệ S0, ≤ 2 500 request, không song song;
quét khoá API / email. Ghi P1/p1_selfcheck_result.json."""
import hashlib, subprocess, sys, json, re, calendar
from pathlib import Path
import pandas as pd
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent; P1 = ROOT / "P1"
F = ["e2_layerA.csv", "e2_layerA_summary.json", "e2_layerB.csv", "e2_layerB_G1.json", "m1_resolvability.csv", "m1_rank_intervals.csv", "m1_resolvability.json"]
h = lambda p: hashlib.sha256((P1 / p).read_bytes()).hexdigest()
h1 = {f: h(f) for f in F}
r = subprocess.run([sys.executable, "-W", "ignore", str(HERE / "p1_mc.py"), "A", "B", "M"], capture_output=True, text=True, encoding="utf-8", errors="replace")
out = {"rerun_rc": r.returncode, "rerun_identical": {f: h1[f] == h(f) for f in F}}
rec = (P1 / "DESIGN_P1_N08.sha256").read_text().split()
out["design_hash_unchanged"] = hashlib.sha256((P1 / "DESIGN_P1_N08.md").read_bytes()).hexdigest() == rec[0]; out["design_hash_time"] = rec[2]
rec2 = (P1 / "DESIGN_P1_N08_ADDENDUM_1.sha256").read_text().split()
out["addendum1_hash_unchanged"] = hashlib.sha256((P1 / "DESIGN_P1_N08_ADDENDUM_1.md").read_bytes()).hexdigest() == rec2[0]; out["addendum1_hash_time"] = rec2[2]
L = pd.read_csv(r"D:\NEW60\_data\N08\fetch_log.tsv", sep="\t", header=None, usecols=[0, 1, 2], names=["t", "code", "url"], dtype=str)
L["t"] = pd.to_datetime(L.t, errors="coerce"); p1 = L[L.t >= "2026-11-30T21:07:22"].copy()
S0START, S0END = calendar.timegm((2025, 11, 30, 0, 0, 0)), calendar.timegm((2026, 11, 30, 0, 0, 0))
s0ids = set(pd.read_csv(ROOT / "s0" / "dt_energy_weighted_by_system.csv").id)
def parse(u):
    q = dict(kv.split("=", 1) for kv in u.split("?", 1)[1].split("&")) if "?" in u else {}
    return int(q.get("id", -1)), int(q.get("start", 0) or 0), int(q.get("end", 0) or 0)
P = p1.url.map(parse)
p1["sid"] = [x[0] for x in P]; p1["s"] = [x[1] for x in P]; p1["e"] = [x[2] for x in P]
out["hpm_requests_P1"] = int(len(p1)); out["by_code"] = p1.code.value_counts().to_dict()
out["all_timeseries"] = bool(p1.url.str.startswith("/timeseries/data").all())
out["all_ids_in_S0"] = bool(p1.sid.isin(s0ids).all())
out["all_within_S0_window"] = bool(((p1.s >= S0START) & (p1.e <= S0END)).all())
out["any_V1_window_2024_12_to_2025_11"] = bool((p1.s < S0START).any())
g = p1.t.sort_values().diff().dt.total_seconds().dropna()
out["min_gap_s"] = float(g.min()) if len(g) else None; out["parallel_suspected"] = bool(len(g) and g.min() < 1.0)
pat = re.compile(r"apikey=[0-9a-fA-F]{16,}|api_key=[A-Za-z0-9]{12,}|Bearer [A-Za-z0-9]{12,}|[A-Za-z0-9._%+-]+@(gmail|yahoo|outlook|hotmail)\.com")
hits = []
for f in list(P1.rglob("*")) + list(HERE.glob("p1_*.py")) + list(Path(r"D:\NEW60\_data\N08").glob("*.log")) + [Path(r"D:\NEW60\_data\N08\fetch_log.tsv")]:
    if f.is_file() and f.suffix in (".md", ".csv", ".json", ".log", ".tsv", ".py", ".txt"):
        m = pat.search(f.read_text(encoding="utf-8", errors="ignore"))
        if m: hits.append(f"{f.name}: {m.group(0)[:10]}…")
out["key_or_email_like"] = hits
json.dump(out, open(P1 / "p1_selfcheck_result.json", "w", encoding="utf-8"), indent=1)
print(json.dumps(out, indent=1))

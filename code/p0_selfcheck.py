"""P0 tự kiểm: chạy lại p0_lab_errors, p0_pilot, verify_refs từ cache -> so hash; đếm request HeatpumpMonitor mới trong P0 và kiểm không song song;
quét log/kết quả tìm chuỗi giống khoá API hoặc email. Đầu ra P0/p0_selfcheck_result.json."""
import hashlib, subprocess, sys, json, re
from pathlib import Path
import pandas as pd
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent; P0 = ROOT / "P0"; LIT = ROOT / "lit"
F = [P0 / "lab_errors_by_dt.csv", P0 / "pilot_budget_summary.csv", P0 / "pilot_resolvability.csv", LIT / "verify_refs_result.csv", P0 / "validation_counts.json"]
h = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
h1 = {p.name: h(p) for p in F}
out = {"runs": {}}
for s in ["p0_lab_errors.py", "p0_pilot.py", "verify_refs.py", "p0_validation.py"]:
    r = subprocess.run([sys.executable, str(HERE / s)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    out["runs"][s] = r.returncode
    if s == "verify_refs.py": out["verify_refs_stdout"] = r.stdout.splitlines()[0]
h2 = {p.name: h(p) for p in F}
out["rerun_identical"] = {k: h1[k] == h2[k] for k in h1}
L = pd.read_csv(r"D:\NEW60\_data\N08\fetch_log.tsv", sep="\t", header=None, usecols=[0, 1, 2], names=["t", "code", "url"], dtype=str)
L["t"] = pd.to_datetime(L.t, errors="coerce"); p0 = L[L.t >= "2026-11-30T19:40:00"]
out["hpm_requests_P0"] = int(len(p0)); out["hpm_requests_P0_by_code"] = p0.code.value_counts().to_dict()
gaps = p0.t.sort_values().diff().dt.total_seconds().dropna()
out["hpm_min_gap_s_P0"] = float(gaps.min()) if len(gaps) else None
out["parallel_fetch_suspected"] = bool(len(gaps) and gaps.min() < 1.0)
pat = re.compile(r"apikey=[0-9a-fA-F]{16,}|api_key=[A-Za-z0-9]{12,}|Bearer [A-Za-z0-9]{12,}|[A-Za-z0-9._%+-]+@(gmail|yahoo|outlook|hotmail)\.com")
hits = []
files = list(P0.rglob("*")) + list(LIT.rglob("*")) + list(HERE.glob("*.py")) + list(Path(r"D:\NEW60\_data\N08").glob("*.tsv")) + list(Path(r"D:\NEW60\_data\N08").glob("*.log"))
for f in files:
    if f.is_file() and f.suffix in (".md", ".csv", ".json", ".log", ".tsv", ".py", ".txt", ".bib"):
        m = pat.search(f.read_text(encoding="utf-8", errors="ignore"))
        if m: hits.append(f"{f}: {m.group(0)[:12]}…")
out["key_or_email_like_strings"] = hits
json.dump(out, open(P0 / "p0_selfcheck_result.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False))

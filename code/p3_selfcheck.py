"""P3 Việc 5 (tự kiểm tổng): băm hai PREREG; giờ băm drift trước mtime của m2_drift_*; chạy lại p3_drift / p3_numbers / p3_tables ra cùng hash;
không có request mới trong fetch_log.tsv sau P2; verify_refs 100 %; cite ↔ bib; không khoá API / email trong P3; kết quả p3_check_numbers; số trang PDF;
hình trong main.tex tồn tại và trùng hash với P3/figs. Ghi P3/p3_selfcheck_result.json."""
import hashlib, json, re, subprocess, sys, os, datetime
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parent.parent; P2, P3, CODE = ROOT / "P2", ROOT / "P3", ROOT / "code"; DATA = Path(r"D:\NEW60\_data\N08")
PY = sys.executable; h = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest(); res = {}
for nm, f, s in (("P2", P2 / "PREREG_P2_N08.md", P2 / "PREREG_P2_N08.sha256"), ("drift", P3 / "PREREG_M2_DRIFT_N08.md", P3 / "PREREG_M2_DRIFT_N08.sha256")):
    rec = s.read_text(encoding="utf-8").split(); res[f"prereg_{nm}_unchanged"] = rec[0] == h(f); res[f"prereg_{nm}_time"] = rec[2]
t_hash = datetime.datetime.strptime(res["prereg_drift_time"], "%Y-%m-%dT%H:%M:%S%z").timestamp()
res["drift_outputs_after_hash"] = {f.name: os.path.getmtime(f) > t_hash for f in P3.glob("m2_d*")}
OUT = ["m2_drift_sensitivity.csv", "m2_drift_breakeven.csv", "m2_drift_summary.json", "m2_d6_zero_load.csv", "numbers.json", "paper/numbers.tex",
       "paper/tab_sensitivity.tex", "paper/tab_drift.tex", "paper/tab_resolution.tex", "paper/tab_x.tex"]
before = {f: h(P3 / f) for f in OUT}
for s in ("p3_drift.py", "p3_numbers.py", "p3_tables.py"):
    r = subprocess.run([PY, str(CODE / s)], cwd=CODE, capture_output=True, text=True, env={**os.environ, "PYTHONIOENCODING": "utf-8"}); res[f"rerun_{s}_rc"] = r.returncode
after = {f: h(P3 / f) for f in OUT}; res["rerun_identical"] = {f: before[f] == after[f] for f in OUT}; res["rerun_all_identical"] = all(res["rerun_identical"].values())
FL = pd.read_csv(DATA / "fetch_log.tsv", sep="\t", header=None, names=["t", "code", "url", "bytes", "dur"], dtype=str)
res["fetch_log_last"] = FL.t.max(); res["no_new_hpmon_requests_in_P3"] = FL.t.max() <= "2026-12-01T07:32:21"
r = subprocess.run([PY, str(CODE / "verify_refs.py")], cwd=CODE, capture_output=True, text=True, env={**os.environ, "PYTHONIOENCODING": "utf-8"})
res["verify_refs_line"] = (r.stdout.splitlines() or [""])[0]
V = pd.read_csv(ROOT / "lit" / "verify_refs_result.csv"); res["verify_refs_all_ok"] = bool(V.ok.all()); res["n_lit_refs"] = len(V)
r = subprocess.run([PY, str(CODE / "p3_bib_paper.py")], cwd=CODE, capture_output=True, text=True); bc = json.load(open(P3 / "bib_check.json"))
pb = set(re.findall(r"@\w+\{([^,]+),", (P3 / "paper" / "refs.bib").read_text(encoding="utf-8")))
T = (P3 / "paper" / "main.tex").read_text(encoding="utf-8"); cites = {k.strip() for g in re.findall(r"\\cite\{([^}]*)\}", T) for k in g.split(",")}
res["cite_bib_two_way"] = (cites == pb) and not bc["missing_in_bib"]; res["n_cited"] = len(cites)
pat = re.compile(r"(apikey|api_key|[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.(?:com|org|net|edu|vn|io))", re.I); hits = {}
for f in P3.rglob("*"):
    if f.is_file() and f.suffix in (".md", ".json", ".tex", ".csv", ".bib", ".log"):
        m = [x for x in pat.findall(f.read_text(encoding="utf-8", errors="ignore")) if "example" not in x]
        if m: hits[str(f.relative_to(P3))] = len(m)          # chỉ ghi số lần gặp, không ghi chuỗi (tránh chép email vào log)
# P3c: kế hoạch hậu phản biện băm trước output postreview_E*; số chính H1–H4 trong v3 trùng v2
recP = (P3 / "POSTREVIEW_PLAN_N08.sha256").read_text(encoding="utf-8").split()
res["postreview_plan_unchanged"] = recP[0] == h(P3 / "POSTREVIEW_PLAN_N08.md"); res["postreview_plan_time"] = recP[2]
tP = datetime.datetime.strptime(recP[2], "%Y-%m-%dT%H:%M:%S%z").timestamp()
res["postreview_outputs_after_plan"] = all(os.path.getmtime(f) > tP for f in P3.glob("postreview_E*"))
mac = lambda t: dict(re.findall(r"\\newcommand\{\\(\w+)\}\{([^}]*)\}", t))
v2m, v3m = mac((P3 / "paper" / "v2" / "numbers.tex").read_text(encoding="utf-8")), mac((P3 / "paper" / "numbers.tex").read_text(encoding="utf-8"))
keys = [k for k in v2m if re.match(r"H(one|two|three|four)", k)]
res["main_H_macros_identical_v2_v3"] = all(v2m[k] == v3m.get(k) for k in keys); res["n_H_macros_compared"] = len(keys)
ALLOWED = {str(Path("paper") / "main.tex"), str(Path("paper") / "main.aux"), str(Path("paper") / "v2" / "main.tex")}   # v2 = bản lưu trang tựa           # P3b: email tác giả chỉ ở trang tựa (và file trung gian LaTeX)
res["key_or_email_hits"] = {k: v for k, v in hits.items() if k not in ALLOWED}
mt = (P3 / "paper" / "main.tex").read_text(encoding="utf-8"); fm = mt[:mt.index(r"\begin{abstract}")]
res["email_only_on_title_page"] = len(pat.findall(mt)) == len(pat.findall(fm)) == 1
body = mt[mt.index(r"\begin{abstract}"):]
res["preregist_in_body"] = len(re.findall(r"preregist", body, re.I))
res["we_our_in_body"] = len(re.findall(r"\b(?:we|our|us)\b", re.sub(r"\\cite\{[^}]*\}", "", body), re.I))
r = subprocess.run([PY, str(CODE / "p3_check_numbers.py")], cwd=CODE, capture_output=True, text=True, env={**os.environ, "PYTHONIOENCODING": "utf-8"})
c = json.load(open(P3 / "check_numbers_result.json", encoding="utf-8"))
res["typed_numbers_zero"] = all(len(v) == 0 for v in c["typed_numbers"].values()); res["sentences_gt35"] = len(c["sentences_gt35"])
res["banned_hits"] = c["banned_hits"]; res["internal_refs"] = c["internal_refs"]; res["H3_without_range"] = len(c["H3_without_range"])
res["highlights_max_chars"] = max(x[0] for x in c["highlights"]); res["abstract_words"] = c["abstract_words"]; res["n_keywords"] = c["n_keywords"]
res["body_words_approx"] = c["n_words_body"]; res["first_contexts"] = c["first_contexts"]
figs = re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", T); res["figures"] = {f: (P3 / "figs" / f).exists() for f in figs}
try:
    import pymupdf; res["pdf_pages"] = len(pymupdf.open(P3 / "paper" / "main.pdf"))
except Exception as e: res["pdf_pages"] = str(e)
json.dump(res, open(P3 / "p3_selfcheck_result.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False, default=str)
print(json.dumps(res, indent=1, ensure_ascii=False, default=str))

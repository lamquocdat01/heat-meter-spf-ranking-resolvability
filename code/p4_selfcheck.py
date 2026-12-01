"""P4 Việc 4: tự kiểm v4 và gói nộp. Ghi P4/p4_selfcheck_result.json (không chép chuỗi email/khoá vào kết quả)."""
import hashlib, json, re, subprocess, sys, os, datetime
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parent.parent; P2, P3, P4, CODE = ROOT / "P2", ROOT / "P3", ROOT / "P4", ROOT / "code"; DATA = Path(r"D:\NEW60\_data\N08")
PY = sys.executable; h = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest(); ENV = {**os.environ, "PYTHONIOENCODING": "utf-8"}; res = {}
for nm, f in (("P2", P2 / "PREREG_P2_N08"), ("drift", P3 / "PREREG_M2_DRIFT_N08"), ("plan1", P3 / "POSTREVIEW_PLAN_N08"), ("plan2", P4 / "POSTREVIEW_PLAN2_N08")):
    rec = Path(str(f) + ".sha256").read_text(encoding="utf-8").split(); res[f"hash_{nm}_unchanged"] = rec[0] == h(str(f) + ".md"); res[f"hash_{nm}_time"] = rec[2]
t2 = datetime.datetime.strptime(res["hash_plan2_time"], "%Y-%m-%dT%H:%M:%S%z").timestamp()
res["E11_E12_outputs_after_plan2"] = all(os.path.getmtime(f) > t2 for f in [P4 / "E11_SEARCH_LOG.md", *P4.glob("postreview_E12*")])
mac = lambda p: dict(re.findall(r"\\newcommand\{\\(\w+)\}\{([^}]*)\}", Path(p).read_text(encoding="utf-8")))
v3, v4 = mac(P3 / "paper" / "numbers.tex"), mac(P4 / "paper" / "numbers.tex")
res["all_v3_macros_identical_in_v4"] = all(v4.get(k) == v for k, v in v3.items()); res["n_v3_macros"] = len(v3)
res["H_and_E1_E10_identical"] = all(v4.get(k) == v for k, v in v3.items() if re.match(r"(H(one|two|three|four)|e(One|Two|Three|Four|Five|Six|Seven|Eight|Nine|Ten))", k))
OUT = ["postreview_E12.json", "postreview_E12_curve.csv", "numbers.json", "paper/numbers.tex", "paper/tab_e12.tex"]
before = {f: h(P4 / f) for f in OUT}
for s in ("p4_e12.py", "p4_numbers.py", "p4_tables.py"):
    r = subprocess.run([PY, str(CODE / s)], cwd=CODE, capture_output=True, text=True, env=ENV); res[f"rerun_{s}_rc"] = r.returncode
res["rerun_identical"] = {f: before[f] == h(P4 / f) for f in OUT}; res["rerun_all_identical"] = all(res["rerun_identical"].values())
FL = pd.read_csv(DATA / "fetch_log.tsv", sep="\t", header=None, names=["t", "code", "url", "bytes", "dur"], dtype=str)
res["no_new_hpmon_requests"] = FL.t.max() <= "2026-12-01T07:32:21"
subprocess.run([PY, str(CODE / "verify_refs.py")], cwd=CODE, capture_output=True, text=True, env=ENV)
V = pd.read_csv(ROOT / "lit" / "verify_refs_result.csv"); res["verify_refs_all_ok"] = bool(V.ok.all()); res["n_lit_refs"] = len(V)
subprocess.run([PY, str(CODE / "p4_bib_paper.py")], cwd=CODE, capture_output=True, text=True, env=ENV)
T = (P4 / "paper" / "main.tex").read_text(encoding="utf-8")
cites = {k.strip() for g in re.findall(r"\\cite\{([^}]*)\}", T) for k in g.split(",")}
pb = set(re.findall(r"@\w+\{([^,]+),", (P4 / "paper" / "refs.bib").read_text(encoding="utf-8"))); res["cite_bib_two_way"] = cites == pb; res["n_cited"] = len(cites)
subprocess.run([PY, str(CODE / "p4_check_numbers.py")], cwd=CODE, capture_output=True, text=True, env=ENV)
c = json.load(open(P4 / "check_numbers_result.json", encoding="utf-8"))
for k in ("sentences_gt35", "banned_hits", "internal_refs", "H3_without_range", "abstract_words", "n_keywords", "n_words_body"):
    res[k] = len(c[k]) if isinstance(c[k], list) else c[k]
res["typed_numbers_zero"] = all(len(v) == 0 for v in c["typed_numbers"].values()); res["highlights_max_chars"] = max(x[0] for x in c["highlights"]); res["n_highlights"] = len(c["highlights"])
body = T[T.index(r"\begin{abstract}"):]
res["preregist_in_body"] = len(re.findall("preregist", body, re.I)); res["we_our_in_body"] = len(re.findall(r"\b(?:we|our|us)\b", re.sub(r"\\cite\{[^}]*\}", "", body), re.I))
em = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.(?:com|org|net)\b"); fm = T[:T.index(r"\begin{abstract}")]
res["email_only_on_title_page"] = len(em.findall(T)) == len(em.findall(fm)) == 1
hits = {}
for f in P4.rglob("*"):
    if f.is_file() and f.suffix in (".md", ".json", ".tex", ".csv", ".bib", ".txt", ".py") and "repo_staging" not in f.parts:
        n = len(em.findall(f.read_text(encoding="utf-8", errors="ignore")))
        if n: hits[str(f.relative_to(P4))] = n
res["email_files_P4_outside_repo"] = hits
sc = json.load(open(P4 / "sensitive_scan.json", encoding="utf-8")); res["sensitive_scan_violations"] = sc["violations_outside_allowed"]
figs = re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", T); res["figures_exist"] = all((P4 / "figs" / f).exists() for f in figs); res["n_figures"] = len(figs)
try:
    import pymupdf; res["pdf_pages"] = len(pymupdf.open(P4 / "paper" / "main.pdf"))
except Exception as e: res["pdf_pages"] = str(e)
json.dump(res, open(P4 / "p4_selfcheck_result.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False, default=str)
print(json.dumps(res, indent=1, ensure_ascii=False, default=str))

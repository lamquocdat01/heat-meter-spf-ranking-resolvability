"""P4b Việc 5: tự kiểm v5 + gói nộp. Ghi P4/p4b_selfcheck_result.json (không chép email/khoá vào kết quả)."""
import hashlib, json, re, subprocess, sys, os, datetime
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parent.parent; P2, P3, P4, CODE = ROOT / "P2", ROOT / "P3", ROOT / "P4", ROOT / "code"; DATA = Path(r"D:\NEW60\_data\N08")
PY = sys.executable; h = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest(); ENV = {**os.environ, "PYTHONIOENCODING": "utf-8"}; res = {}
for nm, f in (("P2", P2 / "PREREG_P2_N08"), ("drift", P3 / "PREREG_M2_DRIFT_N08"), ("plan1", P3 / "POSTREVIEW_PLAN_N08"),
              ("plan2", P4 / "POSTREVIEW_PLAN2_N08"), ("plan3", P4 / "POSTREVIEW_PLAN3_N08")):
    rec = Path(str(f) + ".sha256").read_text(encoding="utf-8").split(); res[f"hash_{nm}_unchanged"] = rec[0] == h(str(f) + ".md"); res[f"hash_{nm}_time"] = rec[2]
t3 = datetime.datetime.strptime(res["hash_plan3_time"], "%Y-%m-%dT%H:%M:%S%z").timestamp()
OUT13 = [P4 / "postreview_E13.json", P4 / "postreview_E13_checks.csv", P4 / "postreview_E14.json", P4 / "postreview_E14.csv", P4 / "diag_identical_rows.json"]
res["plan3_hash_before_E13_E14_diag_outputs"] = all(os.path.getmtime(f) > t3 for f in OUT13)
res["plan3_hash_before_first_creation_of_p4b_code"] = all(os.path.getctime(CODE / s) > t3 for s in ("p4b_e13.py", "p4b_e14.py", "p4b_diag.py"))
mac = lambda p: dict(re.findall(r"\\newcommand\{\\(\w+)\}\{([^}]*)\}", Path(p).read_text(encoding="utf-8")))
v4 = {k: v["text"] for k, v in json.load(open(P4 / "numbers.json", encoding="utf-8")).items()}; v5 = mac(P4 / "paper" / "numbers.tex")
v4tex = mac(P4 / "paper" / "v4" / "numbers.tex")
res["all_v4_macros_identical_in_v5"] = all(v5.get(k) == v for k, v in v4tex.items()); res["n_v4_macros"] = len(v4tex)
res["H1_H4_E1_E12_identical"] = all(v5.get(k) == v for k, v in v4tex.items() if re.match(r"(H(one|two|three|four)|e(One|Two|Three|Four|Five|Six|Seven|Eight|Nine|Ten|Eleven|Twelve))", k))
OUT = ["postreview_E13.json", "postreview_E13_checks.csv", "postreview_E14.json", "postreview_E14.csv", "diag_identical_rows.json", "numbers_v5.json",
       "paper/numbers.tex", "paper/tab_scen.tex", "paper/tab_e14.tex", "paper/tab_e13check.tex", "paper/tab_sensitivity_s.tex"]
before = {f: h(P4 / f) for f in OUT}
for s in ("p4b_e13.py", "p4b_e14.py", "p4b_diag.py", "p4b_numbers.py", "p4b_tables.py"):
    r = subprocess.run([PY, str(CODE / s)], cwd=CODE, capture_output=True, text=True, env=ENV); res[f"rerun_{s}_rc"] = r.returncode
res["rerun_identical"] = {f: before[f] == h(P4 / f) for f in OUT}; res["rerun_all_identical"] = all(res["rerun_identical"].values())
FL = pd.read_csv(DATA / "fetch_log.tsv", sep="\t", header=None, names=["t", "code", "url", "bytes", "dur"], dtype=str)
res["no_new_hpmon_requests"] = FL.t.max() <= "2026-12-01T07:32:21"
subprocess.run([PY, str(CODE / "verify_refs.py")], cwd=CODE, capture_output=True, text=True, env=ENV)
V = pd.read_csv(ROOT / "lit" / "verify_refs_result.csv"); res["verify_refs_all_ok"] = bool(V.ok.all()); res["n_lit_refs"] = len(V)
res["verify_refs_failed"] = V[~V.ok].iloc[:, 0].tolist()
subprocess.run([PY, str(CODE / "p4_bib_paper.py")], cwd=CODE, capture_output=True, text=True, env=ENV)
T = (P4 / "paper" / "main.tex").read_text(encoding="utf-8"); TS = (P4 / "paper" / "supplementary.tex").read_text(encoding="utf-8")
cites = {k.strip() for g in re.findall(r"\\cite\{([^}]*)\}", T) for k in g.split(",")}
pb = set(re.findall(r"@\w+\{([^,]+),", (P4 / "paper" / "refs.bib").read_text(encoding="utf-8"))); res["cite_bib_two_way"] = cites == pb; res["n_cited"] = len(cites)
res["supp_has_no_cite"] = "\\cite" not in TS
subprocess.run([PY, str(CODE / "p4b_check_numbers.py")], cwd=CODE, capture_output=True, text=True, env=ENV)
c = json.load(open(P4 / "check_numbers_result_v5.json", encoding="utf-8"))
for k in ("sentences_gt35", "banned_hits", "internal_refs", "H3_without_range", "abstract_words", "n_keywords", "n_words_body", "macros_undefined", "todo_count", "post_review_in_body", "post_review_in_supp"):
    res[k] = len(c[k]) if isinstance(c[k], list) else c[k]
res["typed_numbers_zero"] = all(len(v) == 0 for v in c["typed_numbers"].values()); res["highlights_max_chars"] = max(x[0] for x in c["highlights"]); res["n_highlights"] = len(c["highlights"])
res["post_review_in_main_tex_all"] = len(re.findall("post-review", T, re.I))
body = T[T.index(r"\begin{abstract}"):]
res["preregist_in_body"] = len(re.findall("preregist", body, re.I)); res["we_our_in_body"] = len(re.findall(r"\b(?:we|our|us)\b", re.sub(r"\\cite\{[^}]*\}", "", body), re.I))
res["hhmm_in_supp_or_fig1"] = len(re.findall(r"\b\d{1,2}:\d{2}\b", TS))
em = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.(?:com|org|net)\b"); fm = T[:T.index(r"\begin{abstract}")]
res["email_only_on_title_page"] = len(em.findall(T)) == len(em.findall(fm)) == 1 and not em.findall(TS)
hits = {}
for f in P4.rglob("*"):
    if f.is_file() and f.suffix in (".md", ".json", ".tex", ".csv", ".bib", ".txt", ".py") and not {"repo_staging", "v4", "submission_v4"} & set(f.parts):
        n = len(em.findall(f.read_text(encoding="utf-8", errors="ignore")))
        if n: hits[str(f.relative_to(P4))] = n
res["email_files_P4"] = hits
sc = json.load(open(P4 / "sensitive_scan.json", encoding="utf-8")); res["sensitive_scan_violations"] = sc["violations_outside_allowed"]
res["cover_letter_words"] = sc["cover_letter_words"]
figs = re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", T + TS); res["figures_exist"] = all((P4 / "figs" / f).exists() for f in figs); res["n_figures_main_supp"] = len(figs)
import pymupdf
d = pymupdf.open(P4 / "paper" / "main.pdf"); res["pdf_pages_total"] = len(d)
pa = next(i for i, p in enumerate(d, 1) if "Appendix A" in p.get_text() and "Worked example" in p.get_text())
res["body_pages_through_declarations"] = pa; res["body_pages_note"] = "trang 1 (highlights) đến trang có Appendix A; Appendix A và References bắt đầu cùng trang đó"
res["supp_pages"] = len(pymupdf.open(P4 / "paper" / "supplementary.pdf"))
json.dump(res, open(P4 / "p4b_selfcheck_result.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False, default=str)
print(json.dumps(res, indent=1, ensure_ascii=False, default=str))

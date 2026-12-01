"""P5b Việc 4: tự kiểm gói nộp P5b. Ghi P5/p5b_selfcheck_result.json (không chép email/khoá vào kết quả)."""
import hashlib, json, re, subprocess, sys, os, zipfile
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parent.parent; P2, P3, P4, P5, CODE = ROOT / "P2", ROOT / "P3", ROOT / "P4", ROOT / "P5", ROOT / "code"; DATA = Path(r"D:\NEW60\_data\N08")
PY = sys.executable; h = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest(); ENV = {**os.environ, "PYTHONIOENCODING": "utf-8"}; res = {}
for nm, f in (("P2", P2 / "PREREG_P2_N08"), ("drift", P3 / "PREREG_M2_DRIFT_N08"), ("plan1", P3 / "POSTREVIEW_PLAN_N08"),
              ("plan2", P4 / "POSTREVIEW_PLAN2_N08"), ("plan3", P4 / "POSTREVIEW_PLAN3_N08"), ("plan4", P5 / "PLAN4_N08")):
    rec = Path(str(f) + ".sha256").read_text(encoding="utf-8").split(); res[f"hash_{nm}_unchanged"] = rec[0] == h(str(f) + ".md"); res[f"hash_{nm}_time"] = rec[2]
    res[f"hash_{nm}_repo_copy_identical"] = h(P5 / "repo_staging" / "prespecification" / (f.name + ".md")) == h(str(f) + ".md")
mac = lambda p: dict(re.findall(r"\\newcommand\{\\(\w+)\}\{([^}]*)\}", Path(p).read_text(encoding="utf-8")))
v5p4, v5p5 = mac(P5 / "_archive_v5" / "paper" / "numbers.tex"), mac(P5 / "paper" / "numbers.tex")
res["all_archive_v5_macros_identical"] = all(v5p5.get(k) == v for k, v in v5p4.items()); res["n_macros"] = len(v5p5); res["n_new_macros"] = len(set(v5p5) - set(v5p4))
import datetime
t4 = datetime.datetime.strptime(res["hash_plan4_time"], "%Y-%m-%dT%H:%M:%S%z").timestamp()
res["plan4_hash_before_E15_E16_last_modified"] = os.path.getmtime(P5 / "postreview_E15_E16.json") > t4 and os.path.getctime(CODE / "p5b_e15_e16.py") > t4
E = json.load(open(P5 / "postreview_E15_E16.json", encoding="utf-8")); res["E15_E16_reproduce_main"] = E["checks"]["reproduces_main"]
pat = r"(H(one|two|three|four)|e(One|Two|Three|Four|Five|Six|Seven|Eight|Nine|Ten|Eleven|Twelve|Thirteen))|tAhw|tCov|tLtThree|tDtMax|cTwo|sTwo|xTen|xFive|err|scenErr|shared|uns"
res["H1_H4_E1_E14_identical"] = all(v5p5.get(k) == v for k, v in v5p4.items() if re.match(pat, k))
FL = pd.read_csv(DATA / "fetch_log.tsv", sep="\t", header=None, names=["t", "code", "url", "bytes", "dur"], dtype=str)
res["no_new_hpmon_requests"] = FL.t.max() <= "2026-12-01T07:32:21"
V = pd.read_csv(ROOT / "lit" / "verify_refs_result.csv"); res["verify_refs_ok"] = f"{int(V.ok.sum())}/{len(V)}"
T = (P5 / "paper" / "main.tex").read_text(encoding="utf-8"); TS = (P5 / "paper" / "supplementary.tex").read_text(encoding="utf-8")
cites = {k.strip() for g in re.findall(r"\\cite\{([^}]*)\}", T) for k in g.split(",")}
pb = set(re.findall(r"@\w+\{([^,]+),", (P5 / "paper" / "refs.bib").read_text(encoding="utf-8"))); res["cite_bib_two_way"] = cites == pb; res["n_cited"] = len(cites)
res["repo_url_in_data_availability"] = "https://github.com/lamquocdat01/heat-meter-spf-ranking-resolvability}" in T and ".git}" not in T and "v1.1-submission" in T and "v1.0-submission" not in T
res["brand_names_in_abstract_highlights_conclusions"] = len(__import__("re").findall(r"Axioma|Sontex|Kamstrup", T[T.index(r"\begin{abstract}"):T.index(r"\end{keyword}")] + T[T.index(r"\section{Conclusions}"):T.index(r"\section*{Data availability}")]))
subprocess.run([PY, str(CODE / "verify_refs.py")], cwd=CODE, capture_output=True, text=True, env=ENV)
V = pd.read_csv(ROOT / "lit" / "verify_refs_result.csv"); res["verify_refs_ok"] = f"{int(V.ok.sum())}/{len(V)}"
subprocess.run([PY, str(CODE / "p5b_check_numbers.py")], cwd=CODE, capture_output=True, text=True, env=ENV)
c = json.load(open(P5 / "check_numbers_result_v5b.json", encoding="utf-8"))
for k in ("sentences_gt35", "banned_hits", "internal_refs", "H3_without_range", "abstract_words", "n_keywords", "macros_undefined", "todo_count", "post_review_in_body", "post_review_in_supp"):
    res[k] = len(c[k]) if isinstance(c[k], list) else c[k]
res["typed_numbers_zero"] = all(len(v) == 0 for v in c["typed_numbers"].values()); res["highlights_max_chars"] = max(x[0] for x in c["highlights"]); res["n_highlights"] = len(c["highlights"])
res["ai_section_title_exact"] = r"\section*{Declaration of generative AI and AI-assisted technologies in the manuscript preparation process}" in T
import pymupdf
for nm in ("main.pdf", "supplementary.pdf"):
    t = "".join(p.get_text() for p in pymupdf.open(P5 / "submission" / nm))
    res[f"{nm}_TODO"] = len(re.findall("TODO", t)); res[f"{nm}_post_review"] = t.lower().count("post-review"); res[f"{nm}_pages"] = len(pymupdf.open(P5 / "submission" / nm))
# refs đánh số theo thứ tự xuất hiện: thứ tự \bibitem trong bbl == thứ tự cite đầu tiên trong main.tex
order = []
for g in re.findall(r"\\cite\{([^}]*)\}", T):
    for k in g.split(","):
        if k.strip() not in order: order.append(k.strip())
bbl = re.findall(r"\\bibitem\{([^}]+)\}", (P5 / "paper" / "main.bbl").read_text(encoding="utf-8")); res["refs_in_citation_order"] = bbl == order
sc = json.load(open(P5 / "sensitive_scan.json", encoding="utf-8")); res["sensitive_scan_violations"] = sc["violations_outside_allowed"]
res["clean_build"] = sc["clean_build"]; res["cover_letter_words"] = sc["cover_letter_words"]
R = P5 / "repo_staging"; files = [p for p in R.rglob("*") if p.is_file()]
res["repo_no_env_file"] = not any(p.name == ".env" or p.suffix == ".env" for p in files)
res["repo_no_raw_platform_data"] = not any(p.suffix in (".parquet", ".pkl", ".feather", ".h5") for p in files)
refpdfs = {q.name for q in Path(r"D:\NEW60\99 Ref").rglob("*.pdf")}; res["repo_no_99ref_pdf"] = not any(p.name in refpdfs for p in files)
res["repo_pdfs_only_paper_figures"] = all(p.parent.name == "paper" for p in files if p.suffix == ".pdf")
res["repo_gitattributes"] = (R / ".gitattributes").read_text() == "* -text\n"
man = (R / "MANIFEST.md").read_text(encoding="utf-8"); res["manifest_covers_all"] = all(f"`{p.relative_to(R).as_posix()}`" in man for p in files if p.name != "MANIFEST.md")
res["n_repo_files"] = len(files)
with zipfile.ZipFile(P5 / "submission" / "source" / "latex_source.zip") as z: zn = z.namelist()
res["zip_has_supplementary_and_figs"] = "supplementary.tex" in zn and all(f in zn for f in re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", T + TS))
json.dump(res, open(P5 / "p5b_selfcheck_result.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False, default=str)
print(json.dumps(res, indent=1, ensure_ascii=False, default=str))

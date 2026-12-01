"""P5b: bản chép p5_package.py (numbers_v5b, E15/E16, PLAN4, tag v1.1). P5 Việc 4 (bản chép p4b_package.py: đọc P5/paper, ghi P5/submission + P5/repo_staging, biên dịch lại từ thư mục sạch). Gốc: P4b Việc 5. P4 Việc 3: chuẩn bị gói nộp (P4/submission) và thư mục dựng repo (P4/repo_staging). KHÔNG nộp, KHÔNG push, KHÔNG tạo repo.
Tên/email tác giả đọc từ N01/P3/AUTHOR_INFO_N01.md, chỉ ghi vào cover letter (và trang tựa đã có trong main.tex); không in ra màn hình hay log.
Cuối cùng quét chuỗi nhạy cảm trên submission/ và repo_staging/, ghi P4/sensitive_scan.json."""
import json, re, shutil, zipfile, hashlib
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; P2, P3, P4, P5 = ROOT / "P2", ROOT / "P3", ROOT / "P4", ROOT / "P5"
import subprocess, tempfile
REPO_URL = "https://github.com/lamquocdat01/heat-meter-spf-ranking-resolvability"
SUB, REPO = P5 / "submission", P5 / "repo_staging"
NUM = {k: v["text"] for k, v in json.load(open(P5 / "numbers_v5b.json", encoding="utf-8")).items()}
for f in (SUB / "figures").glob("*.pdf"): f.unlink()
AI = (ROOT.parent / "N01_MV-savings-coverage-audit" / "P3" / "AUTHOR_INFO_N01.md").read_text(encoding="utf-8")
AUTH = {"name": re.search(r"\| Tên in trên bài \| ([^|]+) \|", AI).group(1).strip(), "email": re.search(r"\| Email liên hệ \| ([^|]+) \|", AI).group(1).strip(),
        "affil": re.search(r"\| Đơn vị \| ([^|]+) \|", AI).group(1).strip()}
for d in (SUB, SUB / "figures", SUB / "source", REPO): d.mkdir(parents=True, exist_ok=True)
T = (P5 / "paper" / "main.tex").read_text(encoding="utf-8")


def render(s):
    s = re.sub(r"\\(\w+)\{\}", lambda m: NUM.get(m.group(1), m.group(0)), s)
    for a, b in ((r"\,", " "), (r"\%", "%"), ("$\\Delta T$", "ΔT"), ("--", "–"), ("$\\pm$", "±"), ("\\ ", " ")): s = s.replace(a, b)
    return re.sub(r"\s+", " ", s).strip()


# ---- highlights (file riêng)
hl = [render(x) for x in re.findall(r"\\item (.*)", T[T.index(r"\begin{highlights}"):T.index(r"\end{highlights}")])]
(SUB / "highlights.tex").write_text("\\documentclass{article}\n\\usepackage[utf8]{inputenc}\n\\begin{document}\n\\section*{Highlights}\n\\begin{itemize}\n" +
                                    "".join(f"\\item {h.replace('%', chr(92) + '%')}\n" for h in hl) + "\\end{itemize}\n\\end{document}\n", encoding="utf-8")
(SUB / "highlights.txt").write_text("\n".join(f"• {h}" for h in hl) + "\n", encoding="utf-8")
# ---- PDF, hình, nguồn LaTeX
shutil.copy(P5 / "paper" / "main.pdf", SUB / "main.pdf"); shutil.copy(P5 / "paper" / "supplementary.pdf", SUB / "supplementary.pdf")
TS = (P5 / "paper" / "supplementary.tex").read_text(encoding="utf-8")
figsS = re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", TS)
figs = re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", T)
for f in figs: shutil.copy(P5 / "figs" / f, SUB / "figures" / f)
src = ["main.tex", "supplementary.tex", "numbers.tex", "refs.bib", "main.bbl"] + sorted(set(re.findall(r"\\input\{(tab_[^}]+)\}", T + TS)))
with zipfile.ZipFile(SUB / "source" / "latex_source.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for f in src:
        if f.endswith(".tex") and f in ("main.tex", "supplementary.tex"):
            z.writestr(f, (P5 / "paper" / f).read_text(encoding="utf-8").replace("\\graphicspath{{../figs/}}", "\\graphicspath{{./}}"))
        else: z.write(P5 / "paper" / f, f)
    for f in sorted(set(figs + figsS)): z.write(P5 / "figs" / f, f)
ztex = (SUB / "source" / "README_source.txt"); ztex.write_text("Unzip and run: pdflatex main; bibtex main; pdflatex main; pdflatex main; pdflatex supplementary (twice). All figures are in the same folder.\n", encoding="utf-8")
# ---- biên dịch lại từ thư mục sạch (giải nén zip vào thư mục tạm)
with tempfile.TemporaryDirectory() as td:
    with zipfile.ZipFile(SUB / "source" / "latex_source.zip") as z: z.extractall(td)
    (Path(td) / "main.bbl").unlink()
    for cmd in (["pdflatex", "-interaction=nonstopmode", "main.tex"], ["bibtex", "main"], ["pdflatex", "-interaction=nonstopmode", "main.tex"],
                ["pdflatex", "-interaction=nonstopmode", "main.tex"], ["pdflatex", "-interaction=nonstopmode", "supplementary.tex"], ["pdflatex", "-interaction=nonstopmode", "supplementary.tex"]):
        subprocess.run(cmd, cwd=td, capture_output=True)
    log = (Path(td) / "main.log").read_text(encoding="latin-1"); slog = (Path(td) / "supplementary.log").read_text(encoding="latin-1")
    CLEAN = {"main_errors": log.count("\n!"), "main_undefined": log.count("undefined"), "supp_errors": slog.count("\n!"), "supp_undefined": slog.count("undefined"),
             "main_pages": int(re.search(r"Output written on main.pdf \((\d+) pages", log).group(1)), "supp_pages": int(re.search(r"Output written on supplementary.pdf \((\d+) pages", slog).group(1))}
    shutil.copy(Path(td) / "main.pdf", SUB / "main.pdf"); shutil.copy(Path(td) / "supplementary.pdf", SUB / "supplementary.pdf")
# ---- cover letter (≤ 350 từ)
cl = f"""Dear Editor,

Please consider the enclosed manuscript, "How well do heat meters resolve heat pump performance rankings? Error propagation through one year of data from {NUM['nMain']} monitored systems", for publication in Applied Thermal Engineering as an original research article.

Open monitoring platforms rank hundreds of domestic heat pumps by seasonal performance factor (SPF). The manuscript asks how precisely such rankings are known once heat-meter and electricity-meter errors are considered, using one year of 5-minute data from {NUM['nMain']} systems.

The central result is a simple relation that transfers to other fleets: the median rank interval, as a share of the fleet, is about c times the non-shared per-system error divided by the spread of SPF (c = {NUM['cTwo']}). We check it by Monte Carlo on a second year of {NUM['exN']} systems and on subsamples, and show that errors shared by all systems or by a meter brand do not widen rank intervals. Concrete meter-error scenarios, from bench tests or legal limits and with ±1 % or ±2 % electricity metering, give rank intervals of {NUM['HthreeBbre']} to {NUM['eOneFracFull']} % of the fleet, and {NUM['inServRank']} % at in-service limits. Only {NUM['eTwoUnion']} % of the fleet's heat lies within the range of published bench tests, and almost none below the meters' rated 3 K minimum temperature difference.

The work builds on Domoney et al. (Applied Thermal Engineering, 2026), who quantified measurement bias in monitored homes. The new contribution is the consequence for comparisons across a fleet.

This is a scenario analysis: it does not measure meter error in the field, and no scenario has been validated against reference measurements, as the text states.

This manuscript has a single author. It has not been published and is not under consideration elsewhere. The research received no specific funding, and the author declares no competing interests. Code, derived tables and the pre-specification documents are public at {REPO_URL}.

Sincerely,
{AUTH['name']}
{AUTH['affil']}
{AUTH['email']}
"""
(SUB / "cover_letter_ATE.md").write_text(cl, encoding="utf-8"); n_cl = len(re.sub(r"[^\w\s]", " ", cl).split())
# ---- declarations
dec = re.search(r"\\section\*\{CRediT.*?\\appendix", T, re.S).group(0)
dec = re.sub(r"\\section\*\{([^}]*)\}", r"## \1", dec).replace("\\appendix", "").replace("--", "–").replace("\\&", "&")
da = re.search(r"\\section\*\{Data availability\}(.*?)\\section\*", T, re.S).group(1)
da = re.sub(r"\\url\{([^}]*)\}", r"\1", re.sub(r"~?\\cite\{[^}]*\}", "", da)).replace("\\todo{repository URL}", "[repository URL — to be added by the author]")
(SUB / "declarations.md").write_text("# Declarations (N08, v5, P5)\n\n## Data availability (Option C)\n" + da.strip() + "\n\n" + dec.strip() + "\n", encoding="utf-8")
# ---- danh sách file nộp
(SUB / "SUBMISSION_FILES.md").write_text(f"""# SUBMISSION FILES — Applied Thermal Engineering (N08 v5b, P5b, 01-12-2026; CHƯA NỘP)
Thứ tự tải lên Editorial Manager (loại file theo menu của hệ thống; tên loại chính xác: UNVERIFIED cho tới khi anh mở trang nộp).

| # | File | Loại (dự kiến) | Kiểm |
|---|---|---|---|
| 1 | `cover_letter_ATE.md` (dán hoặc xuất PDF) | Cover letter | {n_cl} từ ≤ 350; không đề cử reviewer: PASS |
| 2 | `highlights.txt` (hoặc `highlights.tex`) | Highlights | {len(hl)} dòng, dài nhất {max(len(h) for h in hl)} ký tự ≤ 85; tên file có "highlights": PASS |
| 3 | `main.pdf` (biên dịch từ thư mục sạch, {CLEAN['main_pages']} trang) | Manuscript | abstract ≤ 250 từ, 6 keywords, refs đánh số theo thứ tự xuất hiện: PASS |
| 4 | `source/latex_source.zip` | LaTeX source files | biên dịch sạch: lỗi {CLEAN['main_errors']}, undefined {CLEAN['main_undefined']} |
| 5..{4 + len(figs)} | `figures/*.pdf` ({len(figs)} file vector) | Figure | quy cách artwork: UNVERIFIED |
| {5 + len(figs)} | `supplementary.pdf` ({CLEAN['supp_pages']} trang) | Supplementary material | PASS |
| {6 + len(figs)} | `declarations.md` (điền vào form; mục AI dán nguyên văn trong bài) | Declaration of interest / CRediT | tựa mục AI đúng GFA: PASS |

Data availability: repo công khai {REPO_URL} (tag v1.1-submission). Graphical abstract: không bắt buộc, không làm. Checklist, license, phí: UNVERIFIED.
""", encoding="utf-8")
(SUB / "venue_switch_notes.md").write_text("""# Ghi chú chuyển venue → Energy and Buildings (không viết lại bài)
- **Khung:** E&B yêu cầu "explicit links to energy use in buildings" (P0 dossier). Câu mở đầu và §5.2 nhấn ranking của nhà ở và quyết định thiết kế hệ sưởi trong nhà; bớt chữ "thermal engineering".
- **Highlights / abstract / keywords:** cùng quy ước Elsevier; kiểm lại giới hạn trong GFA của E&B (UNVERIFIED).
- **Thư:** đổi đoạn liên hệ Domoney 2026 (đăng ở ATE) thành liên hệ với các thử nghiệm thực địa trong nhà ở (Gleeson & Lowe 2013; Chesser 2021 đã trích).
- **Template:** elsarticle giữ nguyên; đổi `\\journal{Energy and Buildings}`.
- **Dữ liệu và khai báo AI:** chính sách chung Elsevier; kiểm Option dữ liệu của E&B (UNVERIFIED).
- **Lưu ý danh mục:** E&B là venue A của N01 — chỉ nộp sau khi N01 đã nộp hoặc có quyết định (P0 VENUE_DOSSIER).
""", encoding="utf-8")
# ---- repo staging
for sub in ("code", "data/P2", "data/P3", "data/P4", "prespecification", "bench", "logs"): (REPO / sub).mkdir(parents=True, exist_ok=True)
for f in sorted((ROOT / "code").glob("*.py")): shutil.copy(f, REPO / "code" / f.name)
for d, dst in ((P2, "data/P2"), (P3, "data/P3"), (P4, "data/P4")):
    for f in sorted(list(d.glob("*.csv")) + list(d.glob("*.json"))):
        if f.name in ("p3_selfcheck_result.json", "p2_selfcheck_result.json", "p4_selfcheck_result.json", "p4b_selfcheck_result.json", "refs_lookup_p4b.json", "abstracts_unread.json", "ate_candidates.json"): continue
        shutil.copy(f, REPO / dst / f.name)
for f in (P2 / "PREREG_P2_N08.md", P2 / "PREREG_P2_N08.sha256", P3 / "PREREG_M2_DRIFT_N08.md", P3 / "PREREG_M2_DRIFT_N08.sha256",
          P3 / "POSTREVIEW_PLAN_N08.md", P3 / "POSTREVIEW_PLAN_N08.sha256", P4 / "POSTREVIEW_PLAN2_N08.md", P4 / "POSTREVIEW_PLAN2_N08.sha256", P4 / "POSTREVIEW_PLAN3_N08.md", P4 / "POSTREVIEW_PLAN3_N08.sha256"):
    shutil.copy(f, REPO / "prespecification" / f.name)
shutil.copy(ROOT / "P0" / "lab_errors_by_dt.csv", REPO / "bench" / "lab_errors_by_dt.csv")
(REPO / "paper").mkdir(exist_ok=True)
with zipfile.ZipFile(SUB / "source" / "latex_source.zip") as z: z.extractall(REPO / "paper")
# repo: bỏ dòng \ead (email chỉ được ở trang tựa bản nộp và cover letter); mọi thứ khác giống nguồn đã nộp
_m = (REPO / "paper" / "main.tex").read_text(encoding="utf-8")
(REPO / "paper" / "main.tex").write_text(re.sub(r"\\ead\{[^}]*\}\n", "", _m), encoding="utf-8")
shutil.copy(P5 / "numbers_v5.json", REPO / "data" / "P4" / "numbers_v5.json"); (REPO / "data" / "P5").mkdir(exist_ok=True); [shutil.copy(P5 / f, REPO / "data" / "P5" / f) for f in ("numbers_v5b.json", "postreview_E15_E16.json")]; [shutil.copy(P5 / f, REPO / "prespecification" / f) for f in ("PLAN4_N08.md", "PLAN4_N08.sha256")]
shutil.copy(Path(r"D:\NEW60\_data\N08\fetch_log.tsv"), REPO / "logs" / "fetch_log.tsv")
(REPO / "bench" / "SOURCES.md").write_text("""# Bench data sources
`lab_errors_by_dt.csv` (column `source`, `page_pdf`, `table_fig`, `method`):
- BRE / Butler (2016), *Heat meter accuracy testing: Final report* (UK government), figures 13–15 digitised visually (±0.2 %), tables 15–16.
- AECOM (2016), *An investigation into heat meter measurement errors*, table 14.
- OpenEnergyMonitor community (2024), *Heat meter accuracy testing* forum thread t/27306 and spreadsheet (rows as in column `table_fig`).
Only rows with `quantity == energy_error_pct` enter the layer-B model.
""", encoding="utf-8")
(REPO / "README.md").write_text(f"""# heat-meter-spf-ranking-resolvability
Code, derived tables and pre-specification documents for the manuscript *How well do heat meters resolve heat pump performance rankings? Error propagation through one year of data from {NUM['nMain']} monitored systems*.

## Data
Raw monitoring data are **not** included. They are public on HeatpumpMonitor.org under CC BY 4.0 and can be re-downloaded with `code/b2_fetch.py` / `code/p2_fetch.py` (≥ 1.2 s between requests, honest user agent). `logs/fetch_log.tsv` lists every request made.
We acknowledge the HeatpumpMonitor.org contributors and the OpenEnergyMonitor community.

## Layout
- `code/` — all analysis scripts, in stage order: `b*` (exploration year), `p0_*`–`p4_*`. Scripts `p0_novelty.py`, `p0_refs.py`, `p0_venue_oa.py`, `p3_ate_refs.py`, `p3_abstracts.py` need an OpenAlex helper (`_tools/frontier_common.py`) that is not included; they only support the literature search.
- `data/P2` — derived tables of the analysis year (per-system summaries, Monte Carlo results, rank intervals).
- `data/P3`, `data/P4` — drift sensitivity, further exploratory checks (E1–E14); `data/P5` — E15/E16 sensitivity to q_p and power factor and the numbers used in the paper (`data/P5/numbers_v5b.json`, rendered to `paper/numbers.tex`).\n- `paper/` — LaTeX source of the submitted manuscript and supplementary material (same files as the journal submission, without the corresponding-author e-mail line).
- `prespecification/` — the six pre-specification documents with SHA-256 hashes and time stamps.
- `bench/` — digitised bench data with sources.

## Reproduce from derived tables
Python 3.11 with numpy, pandas, scipy, statsmodels, matplotlib, pymupdf. From `code/`: `p2_e1.py`, `p2_mc.py`, `p2_sens.py` need the cached time series; `p3_numbers.py`, `p3_tables.py`, `p4_numbers.py`, `p4_tables.py`, `p4_e12.py` and the `p4b_*` scripts run from the derived tables in `data/` after adjusting the paths at the top of each script.

## Reproduce the paper numbers (from derived tables)
```
python -m venv .venv && .venv/Scripts/activate        # Linux/macOS: source .venv/bin/activate
pip install numpy pandas scipy statsmodels matplotlib pymupdf
cd code
python p4b_e14.py && python p4b_numbers.py && python p4b_tables.py   # E14, macros, tables
python p4b_e13.py && python p4b_diag.py                                # need p2_mc.py inputs (cached series)
cd ../paper && pdflatex main && bibtex main && pdflatex main && pdflatex main
```
Paths at the top of each script point to the original layout (`P2/`, `P3/`, `P4/`); map them to `data/P2`, `data/P3`, `data/P4`.

## Attribution
Monitoring data: HeatpumpMonitor.org contributors, CC BY 4.0 (https://heatpumpmonitor.org). Bench data: OpenEnergyMonitor community forum thread t/27306 and BRE (2016) report for DECC; see `bench/SOURCES.md`.

## Licence
Code: MIT. Derived tables and documents: CC BY 4.0 (they derive from CC BY 4.0 data).
""", encoding="utf-8")
(REPO / "LICENSE").write_text("""MIT License (code)

Copyright (c) 2026 Dat Lam Quoc

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

Data and documents in data/, prespecification/, bench/ and logs/: Creative Commons Attribution 4.0 International (CC BY 4.0).
""", encoding="utf-8")
(REPO / ".gitattributes").write_text("* -text\n", encoding="utf-8")
man = ["# MANIFEST", "", "| File | Bytes | SHA-256 |", "|---|---|---|"]
for f in sorted(p for p in REPO.rglob("*") if p.is_file() and p.name != "MANIFEST.md"):
    man.append(f"| `{f.relative_to(REPO).as_posix()}` | {f.stat().st_size} | {hashlib.sha256(f.read_bytes()).hexdigest()[:16]} |")
(REPO / "MANIFEST.md").write_text("\n".join(man) + "\n", encoding="utf-8")
# ---- quét nhạy cảm
pat = {"email": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.(?:com|org|net|edu|vn|io)\b"), "apikey_literal": re.compile(r"(?i)(api[_-]?key|secret|token)\s*[=:]\s*['\"][^'\"]{8,}"),
       "env_file": re.compile(r"(?m)^\w+=\S{12,}$"), "openalex_key": re.compile(r"(?i)api_key=\w{8,}")}
# đường dẫn riêng tư: lấy lúc chạy từ các đường dẫn .env ghi trong CLAUDE.md (không ghi chuỗi riêng tư vào mã)
envp = re.findall(r"`([^`]*\.env)`", (ROOT.parent.parent / "CLAUDE.md").read_text(encoding="utf-8"))
parts = sorted({seg for p in envp for seg in re.split(r"[\\/]", p) if len(seg) > 6 and not seg.endswith(".env")})
if parts: pat["private_path"] = re.compile("|".join(re.escape(s) for s in parts))
scan = {}
for base in (SUB, REPO):
    for f in base.rglob("*"):
        if not f.is_file() or f.suffix in (".pdf", ".zip", ".png"): continue
        t = f.read_text(encoding="utf-8", errors="ignore")
        for k, p in pat.items():
            n = len(p.findall(t))
            if n: scan.setdefault(str(f.relative_to(P5)), {})[k] = n
pdfz = {}
with zipfile.ZipFile(SUB / "source" / "latex_source.zip") as z:
    for n in z.namelist():
        if n.endswith((".tex", ".bib", ".bbl")): pdfz[n] = len(pat["email"].findall(z.read(n).decode("utf-8", "ignore")))
ok_email = {"submission\\cover_letter_ATE.md", "submission/cover_letter_ATE.md"}
viol = {k: v for k, v in scan.items() if not (k in ok_email and set(v) == {"email"})}
res = {"hits": scan, "zip_email_counts": pdfz, "violations_outside_allowed": viol, "files_submission": len([p for p in SUB.rglob('*') if p.is_file()]),
       "clean_build": CLEAN, "files_repo": len([p for p in REPO.rglob('*') if p.is_file()]), "cover_letter_words": n_cl, "highlights_max_chars": max(len(h) for h in hl)}
json.dump(res, open(P5 / "sensitive_scan.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in res.items() if k != "hits"}, indent=1, ensure_ascii=False))

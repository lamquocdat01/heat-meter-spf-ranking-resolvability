# P4b: bản sao p4_check_numbers.py cho v5 (numbers_v5.json, NUMBER_TRACE_v5.md); thêm đếm "post-review" thân bài
"""P3 Việc 5: (1) 0 số gõ tay trong Highlights, Abstract, Results (kể cả chú thích hình/bảng trong Results); (2) mọi macro số dùng trong main.tex
có trong numbers.tex và NUMBER_TRACE.md; (3) liệt kê câu > 35 từ; (4) từ cấm; (5) mọi chỗ '20 %'-kiểu (H3 % đội hệ) có kèm dải; (6) không dẫn file nội bộ.
Ghi P3/check_numbers_result.json."""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; P3 = ROOT / "P4"; T = (P3 / "paper" / "main.tex").read_text(encoding="utf-8")
NUMTEX = (P3 / "paper" / "numbers.tex").read_text(encoding="utf-8"); MAC = set(re.findall(r"\\newcommand\{\\(\w+)\}", NUMTEX))
TRACE = (P3 / "NUMBER_TRACE_v5.md").read_text(encoding="utf-8")
WL = [r"\b95\\,\\%", r"\bH[1-4]\b", r"\bRQ[1-4]\b", r"95\\,\\% (?:rank|bootstrap|interval|CI)"]


def strip(s):
    s = re.sub(r"(?<!\\)%.*", "", s)
    s = re.sub(r"\\(?:input|ref|label|cite|includegraphics|bibliography|bibliographystyle|graphicspath|begin|end)(?:\[[^\]]*\])?\{[^}]*\}", " ", s)
    s = re.sub(r"\\(\w+)\{\}", " ", s)                       # macro số dạng \Name{}
    s = re.sub(r"\\[a-zA-Z]+", " ", s)
    s = re.sub(r"\b95(?=\\,\\%)", " ", s)                    # mức tin cậy 95 %
    s = re.sub(r"\b(?:H|RQ)[1-4]\b", " ", s)
    s = re.sub(r"class~2", " ", s)                          # tên cấp chính xác (OIML), không phải số đo
    s = re.sub(r"_\{95\}|\^\{-1\}", " ", s)                  # ký hiệu d_95, h_95 và đơn vị K^-1
    return s


def section(a, b):
    i = T.index(a); j = T.index(b, i); return T[i:j]


parts = {"highlights": section(r"\begin{highlights}", r"\end{highlights}"), "abstract": section(r"\begin{abstract}", r"\end{abstract}"),
         "results": section(r"\section{Results}", r"\section{Discussion}")}
res = {"typed_numbers": {}}
for k, s in parts.items():
    st = strip(s); hits = re.findall(r"(?<![A-Za-z])\d+(?:\.\d+)?", st); res["typed_numbers"][k] = hits
    res.setdefault("typed_contexts", {})[k] = [re.sub(r"\s+", " ", st[max(0, m.start() - 50):m.end() + 30]) for m in re.finditer(r"(?<![A-Za-z])\d+(?:\.\d+)?", st)]
used = set(re.findall(r"\\(\w+)\{\}", T)); num_used = {m for m in used if m in MAC}
res["macros_used"] = len(num_used); res["macros_undefined"] = sorted(m for m in used if m not in MAC and m not in ("todo",))
res["macros_not_in_trace"] = sorted(m for m in num_used if f"`\\{m}`" not in TRACE)
# câu > 35 từ (thân bài, bỏ bảng/hình/toán)
body = T[T.index(r"\begin{abstract}"):T.index(r"\appendix")]
body = re.sub(r"\\begin\{(table|figure|tabular|equation)\}.*?\\end\{\1\}", " ", body, flags=re.S)
txt = re.sub(r"\$[^$]*\$", "X", body); txt = re.sub(r"\\(\w+)\{\}", "N", txt); txt = re.sub(r"\\cite\{[^}]*\}", "", txt)
txt = re.sub(r"\\[a-zA-Z]+\*?(\[[^\]]*\])?(\{[^}]*\})?", " ", txt); txt = re.sub(r"[{}~]", " ", txt)
sents = [x.strip() for x in re.split(r"(?<=[.!?])\s+|\n\s*\n", txt) if x.strip()]
long = [(len(x.split()), x[:160]) for x in sents if len(x.split()) > 35]; res["sentences_gt35"] = long
res["n_words_body"] = len(" ".join(sents).split())
low = T.lower()
BAN = ["larger than previously reported", "underestimate", "meaningless", "tracking is reliable", "reliable tracking"]
res["banned_hits"] = {b: low.count(b) for b in BAN if b in low}
res["first_occurrences"] = [m.start() for m in re.finditer(r"\bfirst\b", low)]
res["first_contexts"] = [T[max(0, i - 60):i + 60].replace("\n", " ") for i in res["first_occurrences"]]
# H3 % đội hệ phải kèm dải (\HthreeBpool{} trong cùng câu với \HthreeBbre hoặc CI)
s3 = [x for x in re.split(r"(?<=[.!?])\s+", T) if r"\HthreeBpool{}" in x]
res["H3_without_range"] = [x[:150] for x in s3 if not any(t in x for t in (r"\HthreeBbre{}", r"\HthreeBpoolLo{}", r"\HthreeA{}"))]
res["internal_refs"] = re.findall(r"\b(?:S0|P0|P1|P2|P3|CP[0-9]|PREREG_|\.csv|\.json)\b", T)
res["todo_count"] = T.count(r"\todo{")
# đo theo VENUE_SPEC: highlight ≤ 85 ký tự (sau khi thay macro), abstract ≤ 250 từ, keywords 1–7
NV = {k: v["text"] for k, v in json.load(open(P3 / "numbers_v5.json", encoding="utf-8")).items()}
def render(s):
    s = re.sub(r"\\(\w+)\{\}", lambda m: NV.get(m.group(1), m.group(0)), s)
    for a, b in ((r"\,", " "), (r"\%", "%"), ("$\\Delta T$", "ΔT"), ("--", "–"), ("$\\pm$", "±"), ("$k=2$", "k=2"), ("\\ ", " ")): s = s.replace(a, b)
    return re.sub(r"\s+", " ", s).strip()
hl = T[T.index(r"\begin{highlights}"):T.index(r"\end{highlights}")]
res["highlights"] = [(len(render(x)), render(x)) for x in re.findall(r"\\item (.*)", hl)]
ab = T[T.index(r"\begin{abstract}") + 16:T.index(r"\end{abstract}")]; res["abstract_words"] = len(render(ab).split())
kw = T[T.index(r"\begin{keyword}") + 15:T.index(r"\end{keyword}")]; res["n_keywords"] = len(kw.split(r"\sep"))
json.dump(res, open(P3 / "check_numbers_result_v5.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(json.dumps(res, indent=1, ensure_ascii=False))
res["post_review_in_body"] = len(re.findall(r"post-review", T[:T.index(r"\bibliographystyle")], flags=re.I))
res["post_review_in_supp"] = len(re.findall(r"post-review", (P3 / "paper" / "supplementary.tex").read_text(encoding="utf-8"), flags=re.I))
json.dump(res, open(P3 / "check_numbers_result_v5.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("post-review body/supp:", res["post_review_in_body"], res["post_review_in_supp"])

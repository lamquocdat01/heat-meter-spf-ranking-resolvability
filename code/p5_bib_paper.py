# P5: bản chép p4_bib_paper.py, trỏ sang P5
# P4: bản sao của p3_bib_paper.py, trỏ sang P4 (v4)
"""P3/P3b: P3/paper/refs.bib = đúng các mục được \\cite trong main.tex, chép từ lit/refs.bib (đã verify). Kiểm cite ↔ bib hai chiều.
P3b: (i) bọc tựa trong ngoặc kép {{…}} để giữ chữ hoa (WPsmart, OIML, EN, CC BY, …); (ii) ghi đè tựa marshall1998 — Crossref gộp tựa bài bình luận
đi kèm ("Commentary: How robust are rankings? …") vào tựa bài; bản trong bài chỉ giữ tựa bài nghiên cứu. lit/refs.bib giữ nguyên bản Crossref để verify.
Ghi P3/bib_check.json."""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; P3 = ROOT / "P5"
T = (P3 / "paper" / "main.tex").read_text(encoding="utf-8"); B = (ROOT / "lit" / "refs.bib").read_text(encoding="utf-8")
OVERRIDE_TITLE = {"marshall1998": "Reliability of league tables of in vitro fertilisation clinics: retrospective analysis of live birth rates"}
cites = sorted({k.strip() for g in re.findall(r"\\cite\{([^}]*)\}", T) for k in g.split(",")})
ent = {re.search(r"@\w+\{([^,]+),", e).group(1): e.strip() for e in re.split(r"\n(?=@)", B.strip())}
missing = [c for c in cites if c not in ent]


def fix(k, e):
    m = re.search(r"\n(\s*)title = \{(.*)\},\n", e)
    t = OVERRIDE_TITLE.get(k, m.group(2))
    if not (t.startswith("{") and t.endswith("}")): t = "{" + t + "}"
    return e[:m.start()] + f"\n{m.group(1)}title = {{{t}}},\n" + e[m.end():]


(P3 / "paper" / "refs.bib").write_text("\n\n".join(fix(c, ent[c]) for c in cites if c in ent) + "\n", encoding="utf-8")
out = {"n_cited": len(cites), "missing_in_bib": missing, "n_lit_bib": len(ent), "lit_not_cited": sorted(set(ent) - set(cites)), "title_override": OVERRIDE_TITLE}
json.dump(out, open(P3 / "bib_check.json", "w", encoding="utf-8"), indent=1); print({k: out[k] for k in ("n_cited", "missing_in_bib", "n_lit_bib")})

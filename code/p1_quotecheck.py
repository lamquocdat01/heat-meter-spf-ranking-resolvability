"""P1 Việc 1: đối chiếu trích dẫn nguyên văn trong ghi chú (lit/READ_Domoney_2026.md, lit/READ_MID_N08_*.md) với text trích ĐỘC LẬP
bằng PyMuPDF từ PDF trong 99 Ref/N08 (hoặc text EUR-Lex đã lưu). Chuẩn hoá khoảng trắng, dấu nháy, gạch nối cuối dòng. Ghi P1/quote_check_N08.csv."""
import re, sys, unicodedata
from pathlib import Path
import fitz, pandas as pd
ROOT = Path(__file__).resolve().parent.parent; REF = Path(r"D:\NEW60\99 Ref\N08"); TXT = Path(r"D:\NEW60\_data\N08\txt")
def norm(s):
    s = unicodedata.normalize("NFKC", s).replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    s = re.sub("\u00ad\\s*", "", s).replace("\u2013", "-").replace("\u2014", "-").replace("\u2212", "-").replace("±", "+/-")
    s = re.sub(r"-\s*\n\s*", "", s)            # gạch nối ngắt dòng
    return re.sub(r"\s+", " ", s).strip().lower()
def pdf_text(p):
    out = TXT / (p.stem + "_p1check.txt")
    if not out.exists():
        d = fitz.open(p); out.write_text("\n".join(pg.get_text() for pg in d), encoding="utf-8")
    return out.read_text(encoding="utf-8")
rows = []
jobs = [("Domoney 2026", ROOT / "lit" / "READ_Domoney_2026.md", norm(pdf_text(REF / "Domoney_2026_ATE_measurement_bias.pdf")), "## Bổ sung 30-11-2026")]
mid_notes = sorted((ROOT / "lit").glob("READ_MID_N08_*.md"))
if mid_notes and (REF / "MID_2014_32_EU_AnnexV_VI_eurlex_text.txt").exists():
    jobs.append(("MID 2014/32/EU", mid_notes[0], norm((REF / "MID_2014_32_EU_AnnexV_VI_eurlex_text.txt").read_text(encoding="utf-8")), None))
for doc, note, src, after in jobs:
    t = note.read_text(encoding="utf-8")
    if after and after in t: t = t[t.index(after):]
    for q in re.findall(r'"([^"]{25,400})"', t):
        if re.search(r"[|*`\n]|[ăâđêôơưạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹ]", q.lower()): continue   # chỉ trích dẫn tiếng Anh
        parts = [p.strip() for p in re.split(r"\.\.\.|…", q) if len(p.strip()) > 12]
        ok = all(norm(p).rstrip(".") in src for p in parts)
        rows.append({"doc": doc, "note": note.name, "quote": q[:160], "n_parts": len(parts), "match": ok})
D = pd.DataFrame(rows); D.to_csv(ROOT / "P1" / "quote_check_N08.csv", index=False, encoding="utf-8")
print(D.groupby("doc").match.agg(["sum", "size"])); print(D[~D.match].to_string())

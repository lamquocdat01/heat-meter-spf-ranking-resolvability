"""P4b Việc 4: hoàn thiện lit/refs.bib từ P4/refs_lookup_p4b.json (OpenAlex theo DOI): volume, number, pages/article number;
thêm 3 tài liệu thống kê xếp hạng reviewer gợi ý đã khớp tác giả + tiêu đề + DOI; EN 1434: bỏ link trang bán, ghi tổ chức ban hành.
Sao lưu lit/refs.bib → lit/refs_v4.bib trước khi sửa."""
import json, re, shutil
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; LIT = ROOT / "lit" / "refs.bib"
if not (ROOT / "lit" / "refs_v4.bib").exists(): shutil.copy(LIT, ROOT / "lit" / "refs_v4.bib")
B = LIT.read_text(encoding="utf-8"); L = json.load(open(ROOT / "P4" / "refs_lookup_p4b.json", encoding="utf-8"))
log = []
for k, v in L["by_doi"].items():
    m = re.search(r"@\w+\{" + re.escape(k) + r",.*?\n\}", B, re.S); e = m.group(0); new = e
    add = []
    if v.get("volume") and "volume" not in e: add.append(f"  volume = {{{v['volume']}}},")
    if v.get("issue") and "number" not in e: add.append(f"  number = {{{v['issue']}}},")
    fp, lp = v.get("first_page"), v.get("last_page")
    if fp and "pages" not in e: add.append(f"  pages = {{{fp}--{lp}}}," if lp and lp != fp else f"  pages = {{{fp}}},")
    if add:
        new = re.sub(r"\n\}$", ",\n" + "\n".join(add).rstrip(",") + "\n}", e.rstrip()) if not e.rstrip()[:-1].rstrip().endswith(",") else e.rstrip()[:-1] + "\n".join(add).rstrip(",") + "\n}"
        new = new.replace(",,", ","); B = B.replace(e, new); log.append((k, add))
# EN 1434: trang bán → tổ chức ban hành, không URL (URL trang CEN chưa kiểm được → việc tay)
B = B.replace("  url = {https://evs.ee/en/evs-en-1434-1-2022},\n", "  address = {Brussels},\n")
NEWE = {
 "klein2020": """@article{klein2020,
  author = {Klein, Martin and Wright, Tommy and Wieczorek, Jerzy},
  title = {{A joint confidence region for an overall ranking of populations}},
  journal = {Journal of the Royal Statistical Society Series C: Applied Statistics},
  year = {2020},
  volume = {69},
  number = {3},
  pages = {589--606},
  doi = {10.1111/rssc.12402}
}""",
 "xie2009": """@article{xie2009,
  author = {Xie, Minge and Singh, Kesar and Zhang, Cun-Hui},
  title = {{Confidence intervals for population ranks in the presence of ties and near ties}},
  journal = {Journal of the American Statistical Association},
  year = {2009},
  volume = {104},
  number = {486},
  pages = {775--788},
  doi = {10.1198/jasa.2009.0142}
}""",
 "laird1989": """@article{laird1989,
  author = {Laird, Nan M. and Louis, Thomas A.},
  title = {{Empirical Bayes ranking methods}},
  journal = {Journal of Educational Statistics},
  year = {1989},
  volume = {14},
  number = {1},
  pages = {29--46},
  doi = {10.3102/10769986014001029}
}"""}
for k, e in NEWE.items():
    if "{" + k + "," not in B: B = B.rstrip() + "\n\n" + e + "\n"; log.append((k, "added"))
LIT.write_text(B, encoding="utf-8"); print(log)

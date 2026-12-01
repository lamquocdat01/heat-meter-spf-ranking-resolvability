"""P3 Việc 2: bổ sung lit/refs.bib. Mục có DOI sinh từ siêu dữ liệu Crossref (cache verify_refs: _data/N08/p0_crossref), không gõ tay.
Mục không DOI có url. Không ghi trùng khoá. Sau đó chạy code/verify_refs.py."""
import re, sys, json, time, hashlib
from pathlib import Path
import requests
LIT = Path(__file__).resolve().parent.parent / "lit"; C = Path(r"D:\NEW60\_data\N08\p0_crossref")
UA = {"User-Agent": "NEW60-research-fetch/0.1 (academic research)"}
DOIS = {  # khoá: DOI
    "goldstein1996": "10.2307/2983325", "marshall1998": "10.1136/bmj.316.7146.1701", "hall2009": "10.1214/09-AOS699",
    "mogstad2024": "10.1093/restud/rdad006",
    "ate_inverter2026": "10.1016/j.applthermaleng.2026.130133", "ate_co2field2026": "10.1016/j.applthermaleng.2026.132684",}
MISC = r"""
@techreport{en1434_2022,
  author = {{CEN}},
  title = {EN 1434-1:2022 Thermal energy meters -- Part 1: General requirements},
  institution = {European Committee for Standardization},
  year = {2022},
  url = {https://evs.ee/en/evs-en-1434-1-2022},
}

@misc{oem_bench_2024,
  author = {{OpenEnergyMonitor community}},
  title = {Heat meter accuracy testing (forum thread and bench spreadsheet)},
  year = {2024},
  url = {https://community.openenergymonitor.org/t/heat-meter-accuracy-testing/27306},
}

@techreport{guenther2020,
  author = {G{\"u}nther, Danny and Wapler, Jeannette and Langner, Robert and Helmling, Sebastian and Miara, Marek and Fischer, David and Zimmermann, Dirk and Wolf, Tobias and Wille-Hausmann, Bernhard},
  title = {WPsmart im Bestand: Felduntersuchung optimal abgestimmter W{\"a}rmepumpenheizungssysteme in Bestandsgeb{\"a}uden beim Betrieb im konventionellen sowie im intelligenten Stromnetz (Smart Grid). Abschlussbericht, Version 2.1},
  institution = {Fraunhofer ISE},
  year = {2020},
  url = {https://wp-monitoring.ise.fraunhofer.de/wpqs-im-bestand/download/Berichte/BMWi-03ET1272A-WPsmart_im_Bestand-Schlussbericht.pdf},
}
"""


def cr(doi):
    url = f"https://api.crossref.org/works/{doi}"; f = C / (hashlib.sha1(url.encode()).hexdigest() + ".json")
    if f.exists(): return json.loads(f.read_text(encoding="utf-8"))
    time.sleep(1.0); r = requests.get(url, headers=UA, timeout=60)
    js = {"_status": r.status_code, **(r.json() if r.status_code == 200 else {})}; f.write_text(json.dumps(js), encoding="utf-8"); return js


def tex(s): return re.sub(r"<[^>]+>", "", s).replace("&amp;", "\\&").replace("&", "\\&").replace("%", "\\%")


bib = (LIT / "refs.bib").read_text(encoding="utf-8"); have = set(re.findall(r"@\w+\{([^,]+),", bib)); add = []
for k, doi in DOIS.items():
    if k in have: continue
    js = cr(doi); assert js.get("_status") == 200, (k, doi); m = js["message"]
    au = " and ".join(f"{a.get('family', '')}, {a.get('given', '')}".strip(", ") for a in m.get("author", [])) or "{Anonymous}"
    y = (m.get("published-print") or m.get("published") or m.get("issued"))["date-parts"][0][0]
    e = (f"@article{{{k},\n  author = {{{tex(au)}}},\n  title = {{{tex(m['title'][0])}}},\n  journal = {{{tex((m.get('container-title') or [''])[0])}}},\n"
         f"  year = {{{y}}},\n" + (f"  volume = {{{m['volume']}}},\n" if m.get("volume") else "") +
         (f"  pages = {{{m['page'] if m.get('page') else m.get('article-number', '')}}},\n" if (m.get("page") or m.get("article-number")) else "") + f"  doi = {{{doi}}},\n}}")
    add.append(e); print(k, y, m["title"][0][:90])
for e in re.split(r"\n(?=@)", MISC.strip()):
    k = re.search(r"@\w+\{([^,]+),", e).group(1)
    if k not in have: add.append(e.strip())
if add:
    (LIT / "refs.bib").write_text(bib.rstrip() + "\n\n" + "\n\n".join(add) + "\n", encoding="utf-8")
print("entries", len(re.findall(r"^@", (LIT / "refs.bib").read_text(encoding="utf-8"), re.M)))

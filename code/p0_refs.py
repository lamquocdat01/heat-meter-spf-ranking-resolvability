"""P0 Việc 7: dựng lit/refs.bib. Mục có DOI: metadata từ OpenAlex (cache _data/N08/p0_openalex). Mục tiêu chuẩn/báo cáo: URL chính thức.
Chạy bằng D:/venvs/new60_frontier (frontier_common.oa_get; khoá đọc từ .env, không in). verify_refs.py kiểm độc lập qua Crossref/DataCite."""
import sys, json, hashlib, re
from pathlib import Path
sys.path.insert(0, r"D:\NEW60\_tools")
import frontier_common as fc
LIT = Path(__file__).resolve().parent.parent / "lit"; CACHE = Path(r"D:\NEW60\_data\N08\p0_openalex")
DOIS = ["10.1016/j.applthermaleng.2026.131727", "10.1016/j.enbuild.2013.07.064", "10.1080/01457630903263549", "10.3384/ecp20170212",
        "10.46855/energy-proceedings-4091", "10.35490/ec3.2023.208", "10.1016/j.measurement.2019.107152", "10.14279/depositonce-9628",
        "10.1088/1742-6596/2042/1/012085", "10.1038/s41467-025-58014-y", "10.1016/j.rser.2020.110275", "10.1016/j.enbuild.2021.111365",
        "10.1002/ente.202300379", "10.1017/dce.2024.44", "10.1016/j.apenergy.2017.07.026", "10.1016/j.enbuild.2021.110777",
        "10.1016/j.apenergy.2023.121734", "10.1016/j.jobe.2026.115382", "10.1007/s10973-023-12124-1", "10.1016/j.renene.2021.08.130",
        "10.5281/zenodo.23729326", "10.5281/zenodo.24485067", "10.3390/en19010155", "10.1016/j.energy.2026.142576",
        "10.1016/j.proeng.2017.09.878", "10.1109/apeie.2016.7802232"]
URLS = [
 ("oiml_r75_2002", "techreport", "Heat meters. Part 1: General requirements (OIML R 75-1)", "International Organization of Legal Metrology", 2002, "https://www.oiml.org/en/files/pdf_r/r075-1-e02.pdf"),
 ("jcgm100_2008", "techreport", "Evaluation of measurement data -- Guide to the expression of uncertainty in measurement (JCGM 100:2008)", "JCGM", 2008, "https://www.bipm.org/documents/20126/2071204/JCGM_100_2008_E.pdf"),
 ("jcgm101_2008", "techreport", "Evaluation of measurement data -- Supplement 1 to the GUM: Propagation of distributions using a Monte Carlo method (JCGM 101:2008)", "JCGM", 2008, "https://www.bipm.org/documents/20126/2071204/JCGM_101_2008_E.pdf"),
 ("mid_2014", "misc", "Directive 2014/32/EU on the harmonisation of the laws of the Member States relating to the making available on the market of measuring instruments (recast)", "European Parliament and Council", 2014, "https://eur-lex.europa.eu/eli/dir/2014/32/oj"),
 ("rhpp_bias_2016", "techreport", "RHPP heat pump monitoring: Note on bias errors (v9)", "Department of Energy and Climate Change", 2016, "https://assets.publishing.service.gov.uk/media/5a8204a3e5274a2e8ab57110/DECC_RHPP_160404_Note_on_bias_errors_v9.pdf"),
 ("rhpp_final_2016", "techreport", "Final report on analysis of heat pump data from the Renewable Heat Premium Payment (RHPP) scheme", "Department of Energy and Climate Change", 2016, "https://assets.publishing.service.gov.uk/media/5a82b8faed915d74e62374d8/DECC_RHPP_161214_Final_Report_v1-13.pdf"),
 ("rhpp_detailed_2016", "techreport", "Detailed analysis of data from heat pumps installed via the Renewable Heat Premium Payment Scheme (RHPP), v5.3", "Department of Energy and Climate Change", 2016, "https://assets.publishing.service.gov.uk/government/uploads/system/uploads/attachment_data/file/606778/DECC_RHPP_160112_Detailed_analysis_report_v5.3.pdf"),
 ("aecom_2016", "techreport", "An investigation into heat meter measurement errors: Final report", "AECOM for Department of Energy and Climate Change", 2016, "https://assets.publishing.service.gov.uk/media/5a7efbcee5274a2e87db31e9/An_Investigation_into_Heat_Meter_Measurement_Errors_Final_Report_AECOM.pdf"),
 ("iea_hpt_a52_2021", "techreport", "Guidelines for uncertainty calculation in field measurements of heat pump systems (IEA HPT Annex 52)", "IEA Heat Pumping Technologies", 2021, "https://heatpumpingtechnologies.org/content/uploads/sites/60/2021/11/uncertaintycalculationguidelines2021.pdf"),
 ("bre_2016", "techreport", "Heat meter accuracy testing: Final report (incl. Annex G)", "BRE for Department of Energy and Climate Change", 2016, "https://assets.publishing.service.gov.uk/media/5a8050cd40f0b62302692c81/Heat_Meter_Accuracy_Testing_Final_Report_16_Jun_incAnxG_for_publication.pdf"),
 ("hpmon_2026", "misc", "HeatpumpMonitor.org: open data on heat pump performance (CC BY 4.0)", "OpenEnergyMonitor", 2026, "https://heatpumpmonitor.org/about"),
]

def oa(doi):
    f = CACHE / ("doi_" + hashlib.sha1(doi.encode()).hexdigest() + ".json")
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    w = fc.oa_get(f"works/doi:{doi}")
    if w: f.write_text(json.dumps(w), encoding="utf-8")
    return w

def esc(s): return (s or "").replace("{", "").replace("}", "").replace("&", r"\&")
out = []
for d in DOIS:
    w = oa(d)
    if not w:
        print("MISSING", d); continue
    au = " and ".join(esc(a["author"]["display_name"]) for a in w.get("authorships", [])[:12]) or "Anonymous"
    first = re.sub(r"[^A-Za-z]", "", (w.get("authorships") or [{"author": {"display_name": "anon"}}])[0]["author"]["display_name"].split()[-1]) or "anon"
    key = f"{first.lower()}{w.get('publication_year')}"
    while any(key in o for o in out): key += "b"
    src = ((w.get("primary_location") or {}).get("source") or {}).get("display_name") or ""
    out.append(f"@article{{{key},\n  author = {{{au}}},\n  title = {{{esc(w.get('title'))}}},\n  journal = {{{esc(src)}}},\n  year = {{{w.get('publication_year')}}},\n  doi = {{{d}}}\n}}")
for k, typ, t, org, y, u in URLS:
    out.append(f"@{typ}{{{k},\n  author = {{{{{org}}}}},\n  title = {{{t}}},\n  year = {{{y}}},\n  url = {{{u}}}\n}}")
(LIT / "refs.bib").write_text("\n\n".join(out) + "\n", encoding="utf-8")
print(len(out), "entries;", len(DOIS), "doi")

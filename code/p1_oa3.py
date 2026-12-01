"""P1 ADDENDUM 1 §E: tìm bản OA hợp lệ (OpenAlex best_oa_location / locations) cho 3 bài. Không tải ở đây; in URL để p0_getpdf.py tải."""
import sys, json
sys.path.insert(0, r"D:\NEW60\_tools"); import frontier_common as fc
Q = [("Brudermueller 2025", {"search": "Estimation of energy efficiency of heat pumps in residential buildings using real operation data", "filter": "publication_year:2025"}),
     ("Ertesvag 2011", {"search": "Uncertainties in heat-pump coefficient of performance (COP) and exergy efficiency based on standardized testing", "filter": "publication_year:2011"}),
     ("Gunther 2020", {"search": "WPsmart im Bestand Wärmepumpen Feldmessung Fraunhofer ISE", "filter": "publication_year:2019-2021"})]
for lab, p in Q:
    js = fc.oa_get("works", {**p, "per-page": 3}) or {}
    for w in js.get("results", [])[:3]:
        locs = [(l.get("pdf_url"), l.get("landing_page_url"), l.get("version"), l.get("license")) for l in w.get("locations", []) if l.get("is_oa")]
        print(lab, "|", w.get("publication_year"), "|", (w.get("title") or "")[:100], "|", w.get("doi"), "| OA:", json.dumps(locs)[:400])

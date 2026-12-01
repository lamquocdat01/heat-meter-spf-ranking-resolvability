"""P3: lấy abstract (OpenAlex, cache _data/N08/p0_openalex) cho bài chưa đọc toàn văn được trích trong bản thảo. Ghi P3/abstracts_unread.json."""
import sys, json, hashlib
from pathlib import Path
sys.path.insert(0, r"D:\NEW60\_tools"); import frontier_common as fc
CACHE = Path(r"D:\NEW60\_data\N08\p0_openalex"); P3 = Path(__file__).resolve().parent.parent / "P3"
DOIS = {"gleeson2013": "10.1016/j.enbuild.2013.07.064", "carroll2020": "10.1016/j.rser.2020.110275", "ficco2019": "10.1016/j.measurement.2019.107152",
        "goszczyski2009": "10.1080/01457630903263549", "goldstein1996": "10.2307/2983325", "marshall1998": "10.1136/bmj.316.7146.1701",
        "hall2009": "10.1214/09-AOS699", "mogstad2024": "10.1093/restud/rdad006", "ate_inverter2026": "10.1016/j.applthermaleng.2026.130133",
        "ate_co2field2026": "10.1016/j.applthermaleng.2026.132684", "ate_gsdcal2026": "10.1016/j.applthermaleng.2026.133996",
        "ate_gshpfield2026": "10.1016/j.applthermaleng.2026.133362", "ate_fluegas2026": "10.1016/j.applthermaleng.2025.129670",
        "chesser2021": "10.1016/j.enbuild.2021.111365"}
out = {}
for k, d in DOIS.items():
    f = CACHE / ("abs_" + hashlib.sha1(d.encode()).hexdigest() + ".json")
    if f.exists(): w = json.loads(f.read_text(encoding="utf-8"))
    else: w = fc.oa_get(f"works/doi:{d}", {}); f.write_text(json.dumps(w), encoding="utf-8")
    inv = (w or {}).get("abstract_inverted_index") or {}
    pos = sorted((p, t) for t, ps in inv.items() for p in ps); out[k] = {"doi": d, "title": (w or {}).get("title"), "abstract": " ".join(t for _, t in pos)}
json.dump(out, open(P3 / "abstracts_unread.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
for k, v in out.items(): print("###", k, "|", v["title"]); print(v["abstract"][:1200] or "(no abstract)")

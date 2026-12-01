"""P0 Việc 6: đếm K-f qua OpenAlex cho 3 venue (ATE không có trong Frontier DB). Cache _data/N08/p0_openalex. 2024-01-01 trở đi."""
import sys, json, hashlib
from pathlib import Path
sys.path.insert(0, r"D:\NEW60\_tools"); import frontier_common as fc
CACHE = Path(r"D:\NEW60\_data\N08\p0_openalex"); P0 = Path(__file__).resolve().parent.parent / "P0"
def q(params):
    f = CACHE / ("v_" + hashlib.sha1(json.dumps(params, sort_keys=True).encode()).hexdigest() + ".json")
    if f.exists(): return json.loads(f.read_text(encoding="utf-8"))
    js = fc.oa_get("works", params); f.write_text(json.dumps(js), encoding="utf-8"); return js
V = {"Applied Thermal Engineering": "1359-4311", "Energy and Buildings": "0378-7788", "Energy": "0360-5442"}
out = {}
for name, issn in V.items():
    base = f"primary_location.source.issn:{issn},from_publication_date:2024-01-01,type:article"
    tot = q({"filter": base, "per-page": 1})["meta"]["count"]
    obj = q({"filter": base + ",title_and_abstract.search:heat pump", "per-page": 1})["meta"]["count"]
    both_js = q({"filter": base + ",title_and_abstract.search:heat pump,title_and_abstract.search:(field OR monitoring OR in-situ) AND (uncertainty OR \"measurement error\" OR bias OR \"heat meter\")", "per-page": 25, "sort": "relevance_score:desc"})
    out[name] = {"issn": issn, "n_works_2024+": tot, "n_object_heat_pump": obj, "n_both": both_js["meta"]["count"],
                 "top": [(w["publication_year"], w["title"], (w.get("doi") or "").replace("https://doi.org/", "")) for w in both_js["results"][:12]]}
json.dump(out, open(P0 / "venue_kf_openalex.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
for k, v in out.items():
    print("#####", k, v["n_works_2024+"], v["n_object_heat_pump"], v["n_both"])
    for t in v["top"]: print("  ", t[0], "|", t[1][:110], "|", t[2])
# 5 bài gần nhất (lỏng hơn): heat pump + field/monitoring/measured, 2024+
near = {}
for name, issn in V.items():
    js = q({"filter": f"primary_location.source.issn:{issn},from_publication_date:2024-01-01,type:article,title_and_abstract.search:heat pump,title_and_abstract.search:field measurement OR field monitoring OR monitored OR measured performance", "per-page": 10, "sort": "relevance_score:desc"})
    near[name] = {"n": js["meta"]["count"], "top": [(w["publication_year"], w["title"], (w.get("doi") or "").replace("https://doi.org/", "")) for w in js["results"][:6]]}
json.dump(near, open(P0 / "venue_near5_openalex.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
for k, v in near.items():
    print("=====", k, v["n"])
    for t in v["top"]: print("  ", t[0], "|", t[1][:110], "|", t[2])

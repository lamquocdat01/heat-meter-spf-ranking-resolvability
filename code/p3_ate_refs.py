"""P3 Việc 2: tìm bài ATE 2024–2026 liên quan (giám sát thực địa / SPF / bất định đo của heat pump) qua OpenAlex (cache _data/N08/p0_openalex).
Không email. Ghi P3/ate_candidates.json."""
import sys, json, hashlib
from pathlib import Path
sys.path.insert(0, r"D:\NEW60\_tools"); import frontier_common as fc
CACHE = Path(r"D:\NEW60\_data\N08\p0_openalex"); P3 = Path(__file__).resolve().parent.parent / "P3"


def q(params):
    f = CACHE / ("p3_" + hashlib.sha1(json.dumps(params, sort_keys=True).encode()).hexdigest() + ".json")
    if f.exists(): return json.loads(f.read_text(encoding="utf-8"))
    js = fc.oa_get("works", params); f.write_text(json.dumps(js), encoding="utf-8"); return js


base = "primary_location.source.issn:1359-4311,from_publication_date:2024-01-01,type:article,title_and_abstract.search:heat pump"
QS = ["seasonal performance factor field", "field monitoring measured performance", "in-situ performance evaluation", "measurement uncertainty",
      "heat meter", "long-term monitoring air source"]
out = {}
for s in QS:
    js = q({"filter": base + f",title_and_abstract.search:{s}", "per-page": 15, "sort": "relevance_score:desc"})
    out[s] = [{"year": w["publication_year"], "title": w["title"], "doi": (w.get("doi") or "").replace("https://doi.org/", ""),
               "authors": [a["author"]["display_name"] for a in w.get("authorships", [])[:3]],
               "vol": (w.get("biblio") or {}).get("volume"), "abstract_words": len(w.get("abstract_inverted_index") or {})} for w in js["results"]]
json.dump(out, open(P3 / "ate_candidates.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
seen = set()
for s, L in out.items():
    print("####", s)
    for w in L:
        if w["doi"] in seen: continue
        seen.add(w["doi"]); print(" ", w["year"], "|", (w["title"] or "")[:120], "|", w["doi"], "|", w["authors"][:2])

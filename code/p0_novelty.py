"""P0 Việc 1–2: novelty scan N08 qua OpenAlex (+ Frontier DB). Cache thô JSON ở _data/N08/p0_openalex/.
Chạy bằng D:/venvs/new60_frontier (dùng _tools/frontier_common.oa_get: khoá đọc từ .env, không in).
Đầu ra: lit/novelty_raw_N08.csv (mọi hit, có điểm khớp) — LLM chỉ đọc file này rồi gán nhãn ở lit/novelty_scan_N08.csv."""
import sys, json, hashlib, re
from pathlib import Path
sys.path.insert(0, r"D:\NEW60\_tools")
import frontier_common as fc
import pandas as pd

HERE = Path(__file__).resolve().parent; LIT = HERE.parent / "lit"
CACHE = Path(r"D:\NEW60\_data\N08\p0_openalex"); CACHE.mkdir(parents=True, exist_ok=True)
log = fc.get_logger("n08_p0")

QUERIES = [
    "heat pump field monitoring uncertainty", "heat pump field trial measurement error",
    "heat pump field trial bias", "seasonal performance factor uncertainty",
    "heat meter accuracy low temperature difference", "heat meter measurement error",
    "EN 1434 heat meter heat pump", "OIML R 75 heat meter", "heat meter temperature sensor pair error",
    "HeatpumpMonitor", "OpenEnergyMonitor heat pump", "in-situ COP measurement uncertainty",
    "heat pump performance gap measured declared SCOP", "air source heat pump monitoring measured SPF",
    "heat pump flow return temperature difference field data", "heat pump coefficient of performance measurement uncertainty field",
]
DOMONEY = "10.1016/j.applthermaleng.2026.131727"; GLEESON = "10.1016/j.enbuild.2013.07.064"


def cached(path, params):
    k = hashlib.sha1((path + json.dumps(params, sort_keys=True)).encode()).hexdigest()
    f = CACHE / f"{k}.json"
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    js = fc.oa_get(path, params, log=log)
    if js is not None:
        f.write_text(json.dumps(js), encoding="utf-8")
    return js


def row(w, src):
    loc = w.get("primary_location") or {}; so = (loc.get("source") or {}) or {}
    boa = w.get("best_oa_location") or {}
    return {"src": src, "openalex_id": w["id"].split("/")[-1], "doi": (w.get("doi") or "").replace("https://doi.org/", "").lower(),
            "year": w.get("publication_year"), "title": w.get("title") or "", "venue": so.get("display_name") or "",
            "type": w.get("type"), "cited_by": w.get("cited_by_count"), "is_oa": (w.get("open_access") or {}).get("is_oa"),
            "oa_url": boa.get("pdf_url") or boa.get("landing_page_url") or "", "oa_license": boa.get("license") or "",
            "abstract": fc.rebuild_abstract(w.get("abstract_inverted_index"))[:1500] if w.get("abstract_inverted_index") else ""}


rows = []
for q in QUERIES:
    js = cached("works", {"search": q, "filter": "publication_year:2015-2026", "per-page": 25, "sort": "relevance_score:desc"})
    for w in (js or {}).get("results", []):
        rows.append(row(w, "q:" + q))
meta = {}
for doi, lab, flt in [(DOMONEY, "cites:Domoney2026", ""), (GLEESON, "cites:GleesonLowe2013", ",publication_year:2020-2026")]:
    w = cached(f"works/doi:{doi}", {})
    if not w:
        continue
    meta[lab] = row(w, "seed"); meta[lab]["locations"] = [(l.get("landing_page_url"), l.get("pdf_url"), l.get("version"), l.get("license")) for l in w.get("locations", [])]
    for page in (1, 2, 3):
        js = cached("works", {"filter": f"cites:{w['id'].split('/')[-1]}{flt}", "per-page": 100, "page": page})
        res = (js or {}).get("results", [])
        rows += [row(x, lab) for x in res]
        if len(res) < 100:
            break
    rows.append(row(w, "seed"))
# fulltext mention of heatpumpmonitor
for q in ("heatpumpmonitor.org", "heatpumpmonitor"):
    js = cached("works", {"filter": f"fulltext.search:{q},publication_year:2015-2026", "per-page": 50})
    rows += [row(x, "fulltext:" + q) for x in (js or {}).get("results", [])]

D = pd.DataFrame(rows)
D = D.groupby("openalex_id", as_index=False).agg({**{c: "first" for c in D.columns if c not in ("openalex_id", "src")}, "src": lambda s: "|".join(sorted(set(s)))})
terms = {"heat pump": 1, "heat meter": 2, "uncertainty": 1, "measurement error": 1, "bias": 1, "field": 1, "monitor": 1,
         "temperature difference": 1, "seasonal performance factor": 1, "spf": 1, "scop": 1, "en 1434": 2, "heatpumpmonitor": 3}
txt = (D.title + " " + D.abstract).str.lower()
D["score"] = sum(txt.str.contains(re.escape(t)).astype(int) * v for t, v in terms.items())
D = D.sort_values(["score", "cited_by"], ascending=False)
D.to_csv(LIT / "novelty_raw_N08.csv", index=False, encoding="utf-8")
json.dump(meta, open(LIT / "novelty_seeds_N08.json", "w", encoding="utf-8"), indent=1, default=str)

# Frontier DB (2024+, 86 venue)
W = pd.read_parquet(r"D:\NEW60\_data\frontier\works.parquet")
t2 = (W.title.fillna("") + " " + W.abstract.fillna("")).str.lower()
m = t2.str.contains("heat pump") & t2.str.contains(r"uncertaint|measurement error|heat meter|bias|in-situ|field monitoring|field trial")
F = W[m].copy(); F.to_csv(LIT / "frontier_hits_N08.csv", index=False, encoding="utf-8")
print("openalex unique", len(D), "frontier", len(F), "| src counts:", D.src.str.split("|").explode().str.split(":").str[0].value_counts().to_dict())
print(json.dumps({k: {x: v[x] for x in ("title", "venue", "is_oa", "oa_url", "oa_license", "cited_by")} | {"locations": v["locations"]} for k, v in meta.items()}, indent=1, default=str))

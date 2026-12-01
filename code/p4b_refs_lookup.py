"""P4b Việc 4: tra volume/trang/article number theo DOI qua OpenAlex (oa_get của _tools/frontier_common, UA chung, không mailto),
và tìm các tài liệu reviewer gợi ý; chỉ ghi nhận khi khớp tác giả + tiêu đề. Ghi P4/refs_lookup_p4b.json. Không sửa refs.bib ở đây."""
import json, sys
from pathlib import Path
sys.path.insert(0, r"D:\NEW60\_tools")
from frontier_common import oa_get
ROOT = Path(__file__).resolve().parent.parent
DOIS = {"brudermueller2025": "10.1038/s41467-025-58014-y", "carroll2020": "10.1016/j.rser.2020.110275", "chesser2021": "10.1016/j.enbuild.2021.111365",
        "domoney2026": "10.1016/j.applthermaleng.2026.131727", "ficco2019": "10.1016/j.measurement.2019.107152", "gleeson2013": "10.1016/j.enbuild.2013.07.064",
        "goszczyski2009": "10.1080/01457630903263549", "lundstrm2020": "10.3384/ecp20170212", "schaffer2023": "10.35490/ec3.2023.208"}
out = {"by_doi": {}, "suggested": {}}
for k, d in DOIS.items():
    try:
        w = oa_get(f"works/https://doi.org/{d}")
        b = w.get("biblio", {}); src = ((w.get("primary_location") or {}).get("source") or {})
        out["by_doi"][k] = {"volume": b.get("volume"), "issue": b.get("issue"), "first_page": b.get("first_page"), "last_page": b.get("last_page"),
                            "year": w.get("publication_year"), "source": src.get("display_name"), "title": w.get("title")}
    except Exception as e:
        out["by_doi"][k] = {"error": str(e)[:200]}
Q = {"klein_joint_ranking": ("joint confidence region for rankings", "Klein"), "xie_rank_ci": ("confidence intervals for population ranks", "Xie"),
     "laird_louis_ranks": ("empirical Bayes ranking methods", "Laird"), "dunbabin_wickins": ("detailed analysis from the second phase of the Energy Saving Trust heat pump field trial", "Dunbabin"),
     "lowe_rhpp": ("heat pump field trial RHPP Lowe", "Lowe"), "sepemo_final": ("SEPEMO-Build final report seasonal performance factor", "")}
for k, (q, au) in Q.items():
    try:
        r = oa_get("works", {"search": q, "per-page": 5})
        hits = []
        for w in r.get("results", []):
            names = [a["author"]["display_name"] for a in w.get("authorships", [])]
            hits.append({"title": w.get("title"), "year": w.get("publication_year"), "doi": w.get("doi"), "authors": names[:5],
                         "author_match": bool(au) and any(au.lower() in n.lower() for n in names),
                         "biblio": w.get("biblio"), "source": ((w.get("primary_location") or {}).get("source") or {}).get("display_name")})
        out["suggested"][k] = {"query": q, "hits": hits}
    except Exception as e:
        out["suggested"][k] = {"query": q, "error": str(e)[:200]}
json.dump(out, open(ROOT / "P4" / "refs_lookup_p4b.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
sys.stdout.reconfigure(encoding="utf-8")
for k, v in out["by_doi"].items(): print(k, v)
for k, v in out["suggested"].items():
    print("==", k)
    for h in v.get("hits", []): print("  ", h["author_match"], h["year"], h["authors"][:3], (h["title"] or "")[:90], h["doi"], h["source"], h["biblio"])

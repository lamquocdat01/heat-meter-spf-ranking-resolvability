"""Kiểm lit/refs.bib: mỗi mục có DOI -> Crossref /works/{doi} (DataCite nếu Crossref 404); so tựa (chuẩn hoá, tỉ lệ khớp ≥ 0,9) và năm (±1 cho bản online-first).
Mục không DOI phải có url. Cache _data/N08/p0_crossref/. UA trung thực, không email. In tỉ lệ khớp; ghi lit/verify_refs_result.csv."""
import re, json, time, hashlib, difflib
from pathlib import Path
import requests, pandas as pd
LIT = Path(__file__).resolve().parent.parent / "lit"; C = Path(r"D:\NEW60\_data\N08\p0_crossref"); C.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "NEW60-research-fetch/0.1 (academic research)"}

def get(url):
    f = C / (hashlib.sha1(url.encode()).hexdigest() + ".json")
    if f.exists(): return json.loads(f.read_text(encoding="utf-8"))
    time.sleep(1.0); r = requests.get(url, headers=UA, timeout=60)
    js = {"_status": r.status_code, **(r.json() if r.status_code == 200 else {})}
    f.write_text(json.dumps(js), encoding="utf-8"); return js

def head(url):
    f = C / ("head_" + hashlib.sha1(url.encode()).hexdigest() + ".json")
    if f.exists(): return json.loads(f.read_text())["status"]
    time.sleep(1.0)
    try: st = requests.head(url, headers=UA, timeout=60, allow_redirects=True).status_code
    except Exception: st = None
    f.write_text(json.dumps({"status": st})); return st

def norm(s): return re.sub(r"[^a-z0-9 ]", "", re.sub(r"<[^>]+>", "", (s or "").lower())).split()
bib = (LIT / "refs.bib").read_text(encoding="utf-8")
rows = []
for e in re.split(r"\n(?=@)", bib.strip()):
    key = re.search(r"@\w+\{([^,]+),", e).group(1)
    t = re.search(r"title = \{(.*)\},", e).group(1); y = int(re.search(r"year = \{(\d+)\}", e).group(1))
    m = re.search(r"doi = \{([^}]+)\}", e)
    if not m:
        u = re.search(r"url = \{(https?://[^}]+)\}", e)
        st = head(u.group(1)) if u else None
        rows.append({"key": key, "doi": "", "ok": bool(u) and st is not None and 200 <= st < 300, "how": f"url-only HEAD {st}", "sim": None, "year_bib": y, "year_reg": None}); continue
    doi = m.group(1)
    js = get(f"https://api.crossref.org/works/{doi}"); how = "crossref"
    if js.get("_status") == 200:
        msg = js["message"]; rt = (msg.get("title") or [""])[0]
        dp = (msg.get("published") or msg.get("issued") or {}).get("date-parts", [[None]])[0][0]
    else:
        js = get(f"https://api.datacite.org/dois/{doi}"); how = "datacite"
        a = (js.get("data") or {}).get("attributes", {}); rt = ((a.get("titles") or [{}])[0]).get("title", ""); dp = a.get("publicationYear")
    sim = difflib.SequenceMatcher(None, " ".join(norm(t)), " ".join(norm(rt))).ratio() if rt else 0.0
    ok = sim >= 0.9 and dp is not None and abs(int(dp) - y) <= 1
    rows.append({"key": key, "doi": doi, "ok": ok, "how": how, "sim": round(sim, 3), "year_bib": y, "year_reg": dp, "title_reg": rt[:120]})
R = pd.DataFrame(rows); R.to_csv(LIT / "verify_refs_result.csv", index=False, encoding="utf-8")
d = R[R.doi != ""]
print(f"entries {len(R)} | with DOI {len(d)} | DOI matched title+year {int(d.ok.sum())}/{len(d)} = {d.ok.mean():.3f} | url-only ok {int(R[R.doi == ''].ok.sum())}/{int((R.doi == '').sum())}")
print(R[~R.ok].to_string())

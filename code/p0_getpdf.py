"""P0 (bản sao b1_getpdf, robots lỗi mạng = không tải). Tải PDF open-access hợp lệ, kiểm robots.txt, UA trung thực, >= 1 s; log -> _data/N08/pdf_log.tsv."""
import sys, time, urllib.robotparser as rp
from urllib.parse import urlparse
from pathlib import Path
import requests
UA = "NEW60-research-fetch/0.1 (academic research)"
OUT = Path(r"D:\NEW60\99 Ref\N08"); LOG = Path(r"D:\NEW60\_data\N08\pdf_log.tsv")
def robots_ok(url):
    u = urlparse(url); r = rp.RobotFileParser()
    try:
        t = requests.get(f"{u.scheme}://{u.netloc}/robots.txt", headers={"User-Agent": UA}, timeout=30)
        if t.status_code >= 400: return True, f"robots {t.status_code}"
        r.parse(t.text.splitlines()); return r.can_fetch(UA, url), "robots parsed"
    except Exception as e: return False, f"robots err {type(e).__name__} (strict)"
for line in sys.argv[1:]:
    name, url = line.split("|", 1); dest = OUT / name
    if dest.exists(): print(name, "exists"); continue
    ok, why = robots_ok(url); time.sleep(1.2)
    if not ok:
        st = "ROBOTS"
    else:
        r = requests.get(url, headers={"User-Agent": UA}, timeout=120); time.sleep(1.2)
        if r.status_code == 200 and r.content[:4] == b"%PDF":
            dest.write_bytes(r.content); st = f"OK {len(r.content)}"
        else: st = f"FAIL {r.status_code} {r.headers.get('content-type')}"
    LOG.open("a", encoding="utf-8").write(f"{time.strftime('%Y-%m-%dT%H:%M:%S')}\t{name}\t{url}\t{st}\t{why}\n")
    print(name, st, why)

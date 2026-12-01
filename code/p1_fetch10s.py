"""P1 Việc 2.1: tải 10 s cho mẫu 30 hệ × 4 tuần (DESIGN §1). Một tiến trình, ≥ 1,2 s (hpm_common), cache trước.
5xx -> nghỉ 300 s rồi thử lại (tối đa 3 lần/request). Chỉ id trong P1/p1_sample30.csv (tập S0), chỉ cửa sổ S0."""
import calendar, time
from pathlib import Path
import pandas as pd
from hpm_common import get_raw, DATA
FEEDS = "heatpump_flowT,heatpump_returnT,heatpump_heat,heatpump_elec,heatpump_flowrate,heatpump_dhw"
OUT = DATA / "ts_p1_10s"; OUT.mkdir(exist_ok=True)
WEEKS = [(2026, 1, 12), (2026, 4, 13), (2026, 7, 13), (2026, 10, 12)]
S0_START, S0_END = calendar.timegm((2025, 11, 30, 0, 0, 0)), calendar.timegm((2026, 11, 30, 0, 0, 0))
ids = pd.read_csv(Path(__file__).resolve().parent.parent / "P1" / "p1_sample30.csv").id.tolist()
n = 0
for sid in ids:
    for w in WEEKS:
        s = calendar.timegm(w + (0, 0, 0)); e = s + 7 * 86400
        assert S0_START <= s and e <= S0_END
        dest = OUT / f"{sid}_{w[0]}{w[1]:02d}{w[2]:02d}.json.gz"
        if dest.exists():
            print(sid, w, "cached", flush=True); continue
        for attempt in range(3):
            r = get_raw("/timeseries/data", {"id": sid, "feeds": FEEDS, "start": s, "end": e, "interval": 10, "average": 1, "timeformat": "unix"}, dest)
            n += 1
            if r.startswith("fail:5") or r.startswith("fail:Conn") or r.startswith("fail:Read") or r.startswith("fail:Chunked"):
                print(sid, w, r, "-> sleep 300", flush=True); time.sleep(300); continue
            break
        print(sid, w, r, flush=True)
print("requests", n)

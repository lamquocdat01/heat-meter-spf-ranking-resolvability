"""B2a: metadata toàn bộ hệ public + stats last365 -> _data/N08/systems.json, stats_last365.json."""
import json
from hpm_common import get_json, DATA
lst = get_json("/system/list/public.json")
json.dump(lst, open(DATA / "systems.json", "w", encoding="utf-8"))
st = get_json("/system/stats/last365")
json.dump(st, open(DATA / "stats_last365.json", "w", encoding="utf-8"))
print(type(lst), len(lst), type(st), len(st))

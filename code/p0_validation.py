"""P0 Việc 7: tập xác nhận. 1 request /system/stats?start=2024-12-01&end=2025-11-01 (bảng monthly, end +1 tháng theo mã nguồn
system_stats_model.php::get -> 12 tháng 12/2024–11/2025), cache qua hpm_common.get_json. Không tải chuỗi thời gian."""
import json, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent)); from hpm_common import get_json
P0 = Path(__file__).resolve().parent.parent / "P0"
js = get_json("/system/stats", {"start": "2024-12-01", "end": "2025-11-01"})
rows = js if isinstance(js, list) else (list(js.values()) if isinstance(js, dict) else [])
print(type(js), len(rows)); print(json.dumps(rows[0])[:800] if rows else js)

# ---- tổng hợp
meta = pd.DataFrame(json.load(open(r"D:\NEW60\_data\N08\systems.json", encoding="utf-8")))
base = meta[(meta.metering_boundary_code.astype(str).str.upper().isin(["4", "H4"])) & (meta.mid_metering.astype(str).isin(["1", "True", "true"]))]
prev = pd.DataFrame(rows); prev["days_prev"] = prev.combined_data_length / 86400
s365 = json.load(open(r"D:\NEW60\_data\N08\stats_last365.json", encoding="utf-8"))
cur = pd.DataFrame(list(s365.values()) if isinstance(s365, dict) else s365); cur["days_cur"] = cur.combined_data_length / 86400
s0ids = set(pd.read_csv(P0.parent / "s0" / "dt_energy_weighted_by_system.csv").id)
B = base[["id"]].merge(prev[["id", "days_prev"]], on="id", how="left").merge(cur[["id", "days_cur"]], on="id", how="left").fillna({"days_prev": 0, "days_cur": 0})
B["in_s0"] = B.id.isin(s0ids)
out = {
 "n_H4_MID_public_meta_30_11": len(B),
 "prev_window_2024-12_to_2025-11_ge330d": int((B.days_prev >= 330).sum()),
 "prev_ge330_and_in_S0": int(((B.days_prev >= 330) & B.in_s0).sum()),
 "prev_ge330_not_in_S0": int(((B.days_prev >= 330) & ~B.in_s0).sum()),
 "prev_ge300d": int((B.days_prev >= 300).sum()),
 "new_candidates_cur_240_to_330d (đủ 330 ngày trong ≤ 3 tháng nếu chạy liên tục)": int(((B.days_cur >= 240) & (B.days_cur < 330)).sum()),
 "S0_cohort_cur_ge330": int((B.days_cur >= 330).sum()),
 "n_requests": 1,
 "note": "Lọc H4/MID dùng metadata hiện tại (systems.json 30-11); hệ có thể đổi metadata giữa hai năm. Ngày dữ liệu = combined_data_length/86400 từ bảng monthly cộng dồn.",
}
json.dump(out, open(P0 / "validation_counts.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False))

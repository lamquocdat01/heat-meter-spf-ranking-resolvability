"""P4b Việc 1 — E14: mô tả theo tam phân vị ΔT trọng số năng lượng (POSTREVIEW_PLAN3 §E14). Chỉ đọc bảng đã có. Đầu ra P4/postreview_E14.json + .csv."""
import json
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parent.parent; P2, P3, P4 = ROOT / "P2", ROOT / "P3", ROOT / "P4"
E = pd.read_csv(P2 / "e1_v1_by_system.csv", comment="#"); E = E[E.status == "OK"][["id", "dT_w", "heat_kwh_run", "heat_kwh_lt3K"]]
A = pd.read_csv(P2 / "e2_v1_layerA.csv", comment="#"); A = A[A.elec == "MID2_lt5"][["id", "halfwidth95_layerA"]]
B = pd.read_csv(P2 / "e2_v1_layerB.csv", comment="#"); B = B[(B.variant == "pooled") & (B.elec == "MID2_lt5")][["id", "U95_B_halfwidth"]]
C = pd.read_csv(P3 / "postreview_E2_by_system.csv")[["id", "heat", "in_union"]]
D = E.merge(A, on="id").merge(B, on="id").merge(C, on="id"); D["tert"] = pd.qcut(D.dT_w, 3, labels=["low", "mid", "high"])
rows = []
for t, g in D.groupby("tert", observed=True):
    rows.append({"tercile": t, "n": len(g), "dT_w_min": g.dT_w.min(), "dT_w_max": g.dT_w.max(), "dT_w_median": g.dT_w.median(),
                 "layerA_hw_median": g.halfwidth95_layerA.median(), "layerB_hw_median": g.U95_B_halfwidth.median(),
                 "bench_covered_heat_frac": g.in_union.sum() / g.heat.sum(), "bench_covered_median_sys": (g.in_union / g.heat).median(),
                 "heat_lt3K_frac": g.heat_kwh_lt3K.sum() / g.heat_kwh_run.sum()})
T = pd.DataFrame(rows); T.to_csv(P4 / "postreview_E14.csv", index=False)
json.dump({"label": "post-review, exploratory", "terciles": T.to_dict("records"), "note": "descriptive; under layer B the 1/ΔT slope does not differ from zero"},
          open(P4 / "postreview_E14.json", "w", encoding="utf-8"), indent=1, default=float)
print(T.round(3).to_string())

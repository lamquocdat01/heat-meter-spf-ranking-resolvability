"""P2 Việc 6: ghép P2/sensitivity_v1.csv (PREREG §7) từ P2/e1_v1_summary.json (H1, H2) và P2/_sens_h3h4.csv (H3, H4). Không gọi mạng.
Thêm cột 'changes_conclusion' so với dòng chính cùng lớp."""
import json
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parent.parent; P2 = ROOT / "P2"
HDR = "# XÁC NHẬN P2 — độ nhạy ghi trước (PREREG §7); n/a = biến thể không tác động giả thuyết đó\n"
E = json.load(open(P2 / "e1_v1_summary.json", encoding="utf-8")); H = pd.read_csv(P2 / "_sens_h3h4.csv", comment="#")


def h12(d):
    return {"H1_est": d["H1"]["est"], "H1_ci_lo": d["H1"]["ci95"][0], "H1_pass": d["H1"]["pass"], "H1_n": d["H1"]["n"],
            "H2_est": d["H2"]["est"], "H2_ci_lo": d["H2"]["ci95"][0], "H2_pass": d["H2"]["pass"]}


rows = []
main12 = h12(E)
for r in H.itertuples():
    row = {"variant": r.variant, "layer_H3H4": r.layer}
    row.update(main12 if r.variant == "main" else {k: "n/a" for k in main12})
    row.update({"H3_est_fracN": r.H3_est, "H3_est_ranks": r.H3_est_ranks, "H3_ci_lo": r.H3_ci_lo, "H3_pass": r.H3_pass,
                "H4_est": r.H4_est, "H4_ci_lo": r.H4_ci_lo, "H4_pass": r.H4_pass,
                "median_hw95_layer": r.median_hw95, "min_resolvable_dSPF_median": r.min_resolvable_dSPF_median})
    rows.append(row)
for var, d in (("10s_correction", E["sens_10s_correction"]), ("not_in_S0_only", E["sens_not_in_S0"])):
    rows.append({"variant": var, "layer_H3H4": "n/a", **h12(d), **{k: "n/a" for k in ("H3_est_fracN", "H3_est_ranks", "H3_ci_lo", "H3_pass", "H4_est", "H4_ci_lo", "H4_pass",
                                                                               "median_hw95_layer", "min_resolvable_dSPF_median")}})
S = pd.DataFrame(rows)
base = {lay: S[(S.variant == "main") & (S.layer_H3H4 == lay)].iloc[0] for lay in ("A", "B_pooled")}
ch = []
for r in S.itertuples():
    c = []
    for h in ("H1", "H2"):
        v = getattr(r, f"{h}_pass")
        if v != "n/a" and bool(v) != bool(main12[f"{h}_pass"]): c.append(h)
    if r.layer_H3H4 in base:
        for h in ("H3", "H4"):
            if bool(getattr(r, f"{h}_pass")) != bool(base[r.layer_H3H4][f"{h}_pass"]): c.append(f"{h}({r.layer_H3H4})")
    ch.append(";".join(c) if c else "không")
S["changes_conclusion"] = ch
with open(P2 / "sensitivity_v1.csv", "w", encoding="utf-8", newline="") as f: f.write(HDR); S.to_csv(f, index=False)
print(S.to_string())

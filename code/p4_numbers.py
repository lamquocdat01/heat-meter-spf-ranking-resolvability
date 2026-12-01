"""P4: numbers cho bản v4. Nạp nguyên P3/numbers.json (mọi macro v3, không đổi) rồi thêm macro P4 (E12, bảng model meter, lớp A theo ΔT, nguồn kênh dữ liệu).
Ghi P4/numbers.json, P4/paper/numbers.tex, P4/NUMBER_TRACE.md. Không sửa file P3."""
import json, re
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parent.parent; P2, P3, P4 = ROOT / "P2", ROOT / "P3", ROOT / "P4"
J = lambda p: json.load(open(p, encoding="utf-8"))
NUM = J(P3 / "numbers.json"); OLD = set(NUM)
TRACE = [tuple(x.strip() for x in l.strip().strip("|").split("|")) for l in (P3 / "NUMBER_TRACE.md").read_text(encoding="utf-8").splitlines() if l.startswith("| `")]
TRACE = [(t[0].strip("`\\"), *t[1:]) for t in TRACE]


def put(name, val, nd, src, key, label, pct=False, text=None):
    assert re.fullmatch(r"[A-Za-z]+", name) and name not in NUM, name
    v = float(val) * (100 if pct else 1); s = text if text is not None else f"{v:,.{nd}f}"
    NUM[name] = {"value": float(val) if text is None else 0.0, "text": s, "src": src, "key": key, "label": label}; TRACE.append((name, s, key, src, label))


PR = "post-review, exploratory (P4)"; DP = "pre-specified descriptive"; DV = "descriptive (P4, from P2 tables)"
e12 = J(P4 / "postreview_E12.json"); C = pd.DataFrame(e12["curve"])
put("uFive", e12["thresholds"]["u_for_5pct"], 3, "P4/postreview_E12.json", "thresholds.u_for_5pct", PR)
put("uTen", e12["thresholds"]["u_for_10pct"], 3, "P4/postreview_E12.json", "thresholds.u_for_10pct", PR)
put("uTenRel", e12["thresholds"]["u_for_10pct"] / e12["spf_median"], 1, "P4/postreview_E12.json", "u_for_10pct / spf_median", PR, True)
put("uFiveRel", e12["thresholds"]["u_for_5pct"] / e12["spf_median"], 1, "P4/postreview_E12.json", "u_for_5pct / spf_median", PR, True)
for var, nm in (("rectangular", "Rect"), ("normal+brand0.05", "Brand")):
    g = C[C.variant == var].sort_values("u")
    put(f"uTen{nm}", float(np.interp(0.10, g.rank_width_frac, g.u)), 3, "P4/postreview_E12_curve.csv", f"interp u at 10% ({var})", PR)
put("eTwelveAtPool", e12["curve_at_pooled_halfwidth"], 1, "P4/postreview_E12.json", "curve_at_pooled_halfwidth", PR, True)
put("eTwelveCheck", abs(e12["check_diff_points"]), 1, "P4/postreview_E12.json", "|check_diff_points|", PR)
sp = e12["scenario_points"]
put("eTwelveAtBre", sp["BRE-only"]["curve_rank_frac_at_halfwidth"], 1, "P4/postreview_E12.json", "scenario_points.BRE-only.curve_rank_frac_at_halfwidth", PR, True)
put("eTwelveAtA", sp["Layer A"]["curve_rank_frac_at_halfwidth"], 1, "P4/postreview_E12.json", "scenario_points.Layer A.curve...", PR, True)
put("eTwelveDomLo", e12["curve_at_domoney"][0], 0, "P4/postreview_E12.json", "curve_at_domoney[0]", PR, True)
put("eTwelveDomHi", e12["curve_at_domoney"][1], 0, "P4/postreview_E12.json", "curve_at_domoney[1]", PR, True)
gN = C[C.variant == "normal"].set_index("u")
for u, nm in ((0.05, "Five"), (0.10, "Ten"), (0.15, "Fifteen"), (0.20, "Twenty")):
    put(f"eTwelveRank{nm}", gN.loc[u, "rank_width_frac"], 1, "P4/postreview_E12_curve.csv", f"normal u={u} rank_width_frac", PR, True)
    put(f"eTwelveUnres{nm}", gN.loc[u, "unresolvable"], 0, "P4/postreview_E12_curve.csv", f"normal u={u} unresolvable", PR, True)
# lớp A theo ΔT vận hành (mô tả, từ bảng P2)
E = pd.read_csv(P2 / "e1_v1_by_system.csv", comment="#"); E = E[E.status == "OK"]
A = pd.read_csv(P2 / "e2_v1_layerA.csv", comment="#"); A = A[A.elec == "MID2_lt5"].merge(E[["id", "dT_w"]], on="id")
A["bin"] = pd.cut(A.dT_w, [0, 3, 4, 5, 99], labels=["Lt", "Mid", "Hi", "Top"])
for b, g in A.groupby("bin", observed=True):
    put(f"hwAdt{b}", g.halfwidth95_layerA.median(), 2, "P2/e2_v1_layerA.csv + P2/e1_v1_by_system.csv", f"median layerA hw (MID) for dT_w bin {b}", DV)
    put(f"nAdt{b}", len(g), 0, "P2/e1_v1_by_system.csv", f"n systems dT_w bin {b}", DV)
put("fracAleTen", float((A.halfwidth95_layerA <= e12["thresholds"]["u_for_10pct"]).mean()), 0, "P2/e2_v1_layerA.csv + P4/postreview_E12.json", "share layer-A hw <= u10", DV, True)
Bv = pd.read_csv(P2 / "e2_v1_layerB.csv", comment="#"); Bv = Bv[(Bv.variant == "pooled") & (Bv.elec == "MID2_lt5")]
put("fracBleTen", float((Bv.U95_B_halfwidth <= e12["thresholds"]["u_for_10pct"]).mean()), 0, "P2/e2_v1_layerB.csv + P4/postreview_E12.json", "share layer-B hw <= u10", DV, True)
# model meter
el = pd.read_csv(P2 / "e2_v1_elec_bands.csv", comment="#").electric_meter.value_counts()
for k, nm in (("SDM120", "ElSdmOneTwenty"), ("SDM630", "ElSdmSixThirty"), ("SDM220", "ElSdmTwoTwenty")):
    put(f"n{nm}", int(el[[i for i in el.index if k in i]].sum()), 0, "P2/e2_v1_elec_bands.csv", f"count {k}", DV)
put("nElOther", int(el[[i for i in el.index if "Other" in i]].sum()), 0, "P2/e2_v1_elec_bands.csv", "count Other", DV)
put("cTenPctFleet", 10, 0, "P4/POSTREVIEW_PLAN2_N08.md", "threshold 10 % of fleet", PR)
put("cFivePctFleet", 5, 0, "P4/POSTREVIEW_PLAN2_N08.md", "threshold 5 % of fleet", PR)
put("cUfive", 0.05, 2, "P4/POSTREVIEW_PLAN2_N08.md", "grid u", PR); put("cUten", 0.10, 2, "P4/POSTREVIEW_PLAN2_N08.md", "grid u", PR)
put("cUtwenty", 0.20, 2, "P4/POSTREVIEW_PLAN2_N08.md", "grid u", PR)
put("cBrandHw", 0.05, 2, "P4/POSTREVIEW_PLAN2_N08.md", "shared brand component half-width", PR)
put("eTwelveDraws", 4000, 0, "P4/POSTREVIEW_PLAN2_N08.md", "draws", PR)
json.dump(NUM, open(P4 / "numbers.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
with open(P4 / "paper" / "numbers.tex", "w", encoding="utf-8") as f:
    f.write("% Sinh tự động bởi code/p4_numbers.py (nạp P3/numbers.json + macro P4) — không sửa tay\n")
    for k, v in NUM.items(): f.write(f"\\newcommand{{\\{k}}}{{{v['text']}}}\n")
with open(P4 / "NUMBER_TRACE.md", "w", encoding="utf-8") as f:
    f.write("# NUMBER TRACE v4 — macro ↔ khoá ↔ file nguồn ↔ nhãn (P3 + P4; sinh bởi code/p4_numbers.py)\n\n| Macro | Giá trị | Khoá | File | Nhãn |\n|---|---|---|---|---|\n")
    for r in TRACE: f.write("| `\\" + r[0] + "` | " + " | ".join(str(x) for x in r[1:]) + " |\n")
print(len(NUM), "macros;", len(NUM) - len(OLD), "new")

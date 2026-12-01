"""P4b: numbers cho v5 (thân bài + Supplementary). Nạp nguyên P4/numbers.json (macro v4, không đổi) rồi thêm macro P4b (E13, E14, chẩn đoán, các số ghép lại cho bảng kịch bản).
Ghi P4/numbers_v5.json, P4/paper/numbers.tex, P4/NUMBER_TRACE_v5.md. Không sửa file P2/P3."""
import json, re
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parent.parent; P2, P3, P4 = ROOT / "P2", ROOT / "P3", ROOT / "P4"
J = lambda p: json.load(open(p, encoding="utf-8"))
NUM = J(P4 / "numbers.json"); OLD = set(NUM)
TRACE = [tuple(x.strip() for x in l.strip().strip("|").split("|")) for l in (P4 / "NUMBER_TRACE.md").read_text(encoding="utf-8").splitlines() if l.startswith("| `")]
TRACE = [(t[0].strip("`\\"), *t[1:]) for t in TRACE]


def put(name, val, nd, src, key, label, pct=False, text=None):
    assert re.fullmatch(r"[A-Za-z]+", name) and name not in NUM, name
    v = float(val) * (100 if pct else 1); s = text if text is not None else f"{v:,.{nd}f}"
    NUM[name] = {"value": float(val) if text is None else 0.0, "text": s, "src": src, "key": key, "label": label}; TRACE.append((name, s, key, src, label))


PR = "post-review, exploratory (P4b) — in paper: exploratory (not pre-specified)"; DP = "pre-specified descriptive"
e13 = J(P4 / "postreview_E13.json"); f2, f1 = e13["fit"]["s2_invdensity"], e13["fit"]["s1_IQR"]
put("cTwo", f2["c"], 2, "P4/postreview_E13.json", "fit.s2_invdensity.c", PR); put("cOne", f1["c"], 2, "P4/postreview_E13.json", "fit.s1_IQR.c", PR)
put("sTwo", f2["s"], 2, "P4/postreview_E13.json", "fit.s2_invdensity.s", PR); put("sOne", f1["s"], 2, "P4/postreview_E13.json", "fit.s1_IQR.s", PR)
put("eThirteenRsq", f2["R2"], 2, "P4/postreview_E13.json", "fit.s2_invdensity.R2", PR)
put("eThirteenMaxErr", f2["max_rel_err_on_grid"], 0, "P4/postreview_E13.json", "fit.s2_invdensity.max_rel_err_on_grid", PR, True)
put("xTen", f2["x10"], 3, "P4/postreview_E13.json", "fit.s2_invdensity.x10", PR); put("xFive", f2["x5"], 3, "P4/postreview_E13.json", "fit.s2_invdensity.x5", PR)
put("xTenOne", f1["x10"], 2, "P4/postreview_E13.json", "fit.s1_IQR.x10", PR)
put("uTenFormula", f2["u10_this_fleet"], 3, "P4/postreview_E13.json", "fit.s2_invdensity.u10_this_fleet", PR)
put("uFiveFormula", f2["u5_this_fleet"], 3, "P4/postreview_E13.json", "fit.s2_invdensity.u5_this_fleet", PR)
ck = e13["checks"]
for grp, nm in (("exploratory355_seen", "Other"), ("sub50", "SubFifty"), ("sub150", "SubOneFifty"), ("fleet203", "Fleet")):
    put(f"errMed{nm}", ck[grp]["s2_invdensity"]["median"], 0, "P4/postreview_E13.json", f"checks.{grp}.s2.median", PR, True)
    put(f"errLo{nm}", ck[grp]["s2_invdensity"]["p5"], 0, "P4/postreview_E13.json", f"checks.{grp}.s2.p5", PR, True)
    put(f"errHi{nm}", ck[grp]["s2_invdensity"]["p95"], 0, "P4/postreview_E13.json", f"checks.{grp}.s2.p95", PR, True)
sc = e13["scenarios"]; re_ = [v["rel_err"] for v in sc.values()]
put("scenErrLo", min(re_), 0, "P4/postreview_E13.json", "min scenarios.rel_err", PR, True); put("scenErrHi", max(re_), 0, "P4/postreview_E13.json", "max scenarios.rel_err", PR, True)
put("sharedPool", sc["Pooled, electricity ±2 %"]["shared_share_of_u"], 0, "P4/postreview_E13.json", "scenarios.Pooled ±2.shared_share_of_u", PR, True)
put("sharedBre", sc["BRE-only"]["shared_share_of_u"], 0, "P4/postreview_E13.json", "scenarios.BRE-only.shared_share_of_u", PR, True)
put("unsPool", sc["Pooled, electricity ±2 %"]["u_ns"], 2, "P4/postreview_E13.json", "scenarios.Pooled ±2.u_ns", PR)
# in-service × 2 và T2 (độ nhạy ghi trước, P2)
S = pd.read_csv(P2 / "_sens_h3h4.csv", comment="#"); g = lambda v, l, c: float(S[(S.variant == v) & (S.layer == l)][c].iloc[0])
put("inServRank", g("inservice_x2", "A", "H3_est"), 1, "P2/_sens_h3h4.csv", "inservice_x2|A.H3_est", DP, True)
put("inServUnres", g("inservice_x2", "A", "H4_est"), 1, "P2/_sens_h3h4.csv", "inservice_x2|A.H4_est", DP, True)
put("inServHw", g("inservice_x2", "A", "median_hw95"), 2, "P2/_sens_h3h4.csv", "inservice_x2|A.median_hw95", DP)
put("tTwoRank", g("T2", "A", "H3_est"), 1, "P2/_sens_h3h4.csv", "T2|A.H3_est", DP, True)
put("iecPoolRank", g("elec_IEC1_lt5", "B_pooled", "H3_est"), 1, "P2/_sens_h3h4.csv", "elec_IEC1_lt5|B_pooled.H3_est", DP, True)
put("iecPoolUnres", g("elec_IEC1_lt5", "B_pooled", "H4_est"), 1, "P2/_sens_h3h4.csv", "elec_IEC1_lt5|B_pooled.H4_est", DP, True)
m1 = {s["layer"]: s for s in J(P2 / "m1_v1_resolvability.json")["layers"]}
put("aOneRank", m1["A_elec1pct_P1cmp"]["H3_est"], 1, "P2/m1_v1_resolvability.json", "A_elec1pct_P1cmp.H3_est", DP, True)
put("aOneUnres", m1["A_elec1pct_P1cmp"]["H4_est"], 1, "P2/m1_v1_resolvability.json", "A_elec1pct_P1cmp.H4_est", DP, True)
put("nSensVar", int(len(S) - 2), 0, "P2/_sens_h3h4.csv", "rows minus 2 main rows", DP)
# E14
e14 = pd.DataFrame(J(P4 / "postreview_E14.json")["terciles"]).set_index("tercile")
for t, nm in (("low", "Low"), ("high", "High"), ("mid", "Mid")):
    put(f"tAhw{nm}", e14.loc[t, "layerA_hw_median"], 2, "P4/postreview_E14.json", f"{t}.layerA_hw_median", PR)
    put(f"tCov{nm}", e14.loc[t, "bench_covered_heat_frac"], 0, "P4/postreview_E14.json", f"{t}.bench_covered_heat_frac", PR, True)
    put(f"tDtMax{nm}", e14.loc[t, "dT_w_max"], 1, "P4/postreview_E14.json", f"{t}.dT_w_max", PR)
    put(f"tLtThree{nm}", e14.loc[t, "heat_lt3K_frac"], 0, "P4/postreview_E14.json", f"{t}.heat_lt3K_frac", PR, True)
# chẩn đoán
dg = J(P4 / "diag_identical_rows.json")
put("diagWidth", dg["median_rank_width_recomputed"]["IEC1|A"], 0, "P4/diag_identical_rows.json", "median_rank_width_recomputed", PR)
# tổng bảng bench (gồm điểm Kamstrup không khớp mô hình) — đọc từ tab_bench.tex do P3 sinh
tb = [l for l in (P4 / "paper" / "tab_bench.tex").read_text(encoding="utf-8").splitlines() if "&" in l and "Source" not in l]
put("benchPointsAll", sum(int(l.split("&")[2]) for l in tb), 0, "P4/paper/tab_bench.tex", "sum Points column", "descriptive (bench table total)")
put("benchMetersAll", sum(int(re.search(r"\((\d+) meters?\)", l).group(1)) for l in tb), 0, "P4/paper/tab_bench.tex", "sum (n meters)", "descriptive (bench table total)")
# id ví dụ (hệ gần trung vị SPF, cùng cách chọn như p3_numbers; id công khai trên HeatpumpMonitor.org)
E1 = pd.read_csv(P2 / "e1_v1_by_system.csv", comment="#"); E1 = E1[E1.status == "OK"]
sid = int(E1.loc[(E1.spf_rep_v1 - E1.spf_rep_v1.median()).abs().idxmin(), "id"])
put("wkId", sid, 0, "P2/e1_v1_by_system.csv", "id closest to median spf_rep_v1", "worked example (public system id)", text=str(sid))
# mốc ngày tải
fl = pd.read_csv(Path(r"D:\NEW60\_data\N08\fetch_log.tsv"), sep="\t", header=None, names=["t", "code", "url", "bytes", "dur"], dtype=str)
s0 = fl[fl.url.str.contains("/timeseries/data") & fl.url.str.contains("interval=300") & ~fl.url.str.contains("start=1733011200|start=1748822400")]
import datetime as _dt
utc = lambda s: (_dt.datetime.fromisoformat(s) - _dt.timedelta(hours=7)).strftime("%H:%M")      # fetch_log ghi giờ máy UTC+7
put("dateExpl", 0, -1, "_data/N08/fetch_log.tsv", "exploratory-year 300 s downloads (local UTC+7 → UTC)", "procedure (log)",
    text="30 November 2026" if s0.t.min()[:10] == s0.t.max()[:10] == "2026-11-30" else "UNVERIFIED")
json.dump(NUM, open(P4 / "numbers_v5.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
with open(P4 / "paper" / "numbers.tex", "w", encoding="utf-8") as f:
    f.write("% Sinh tự động bởi code/p4b_numbers.py (nạp P4/numbers.json + macro P4b) — không sửa tay\n")
    for k, v in NUM.items(): f.write(f"\\newcommand{{\\{k}}}{{{v['text']}}}\n")
with open(P4 / "NUMBER_TRACE_v5.md", "w", encoding="utf-8") as f:
    f.write("# NUMBER TRACE v5 — macro ↔ khoá ↔ file nguồn ↔ nhãn (sinh bởi code/p4b_numbers.py)\n\n| Macro | Giá trị | Khoá | File | Nhãn |\n|---|---|---|---|---|\n")
    for r in TRACE: f.write("| `\\" + r[0] + "` | " + " | ".join(str(x) for x in r[1:]) + " |\n")
print(len(NUM), "macros;", len(NUM) - len(OLD), "new")

"""P4b: bảng v5 sinh từ file (không gõ tay số): bảng kịch bản (thân bài), E14 theo tam phân vị ΔT, kiểm công thức E13;
Supplementary: bảng độ nhạy có chú thích giá trị chưa làm tròn cho hai dòng trùng. Ghi P4/paper/tab_scen.tex, tab_e14.tex, tab_e13check.tex, tab_sensitivity_s.tex."""
import json
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parent.parent; P2, P3, P4 = ROOT / "P2", ROOT / "P3", ROOT / "P4"; OUT = P4 / "paper"
J = lambda p: json.load(open(p, encoding="utf-8"))
e13 = J(P4 / "postreview_E13.json"); sc = e13["scenarios"]; e5 = J(P3 / "postreview_E5.json"); e1 = J(P3 / "postreview_E1.json")
m1 = {s["layer"]: s for s in J(P2 / "m1_v1_resolvability.json")["layers"]}; S = pd.read_csv(P2 / "_sens_h3h4.csv", comment="#")
g = lambda v, l, c: float(S[(S.variant == v) & (S.layer == l)][c].iloc[0])
e2 = J(P2 / "e2_v1_summary.json")
rows = [  # nhãn, khoá E13 (hoặc None), u, khoảng hạng, cặp không phân giải, d95 cùng/khác hãng
    (r"Bench, BRE-only, electricity $\pm$2\,\%", "BRE-only", m1["B_bre"]["H4_est"], e5["B_bre"]["same_brand"]["d95_with_bias_median"], e5["B_bre"]["diff_brand"]["d95_with_bias_median"]),
    (r"Bench, OEM-only, electricity $\pm$2\,\%", "OEM-only", m1["B_oem"]["H4_est"], e5["B_oem"]["same_brand"]["d95_with_bias_median"], e5["B_oem"]["diff_brand"]["d95_with_bias_median"]),
    (r"Bench, pooled, electricity $\pm$2\,\%", "Pooled, electricity ±2 %", m1["B_pooled"]["H4_est"], e5["B_pooled"]["same_brand"]["d95_with_bias_median"], e5["B_pooled"]["diff_brand"]["d95_with_bias_median"]),
    (r"Bench, pooled, electricity $\pm$1\,\%", "Pooled, electricity ±1 %", g("elec_IEC1_lt5", "B_pooled", "H4_est"), None, None),
    (r"Bench, pooled, residual 50\,\% fixed", "Pooled, residual 50 % systematic", e1["f0.5"]["unresolvable"], None, None),
    (r"Bench, pooled, residual 100\,\% fixed", "Pooled, residual 100 % systematic", e1["f1.0"]["unresolvable"], None, None),
    (r"Legal limits, electricity $\pm$2\,\%", "Layer A", m1["A"]["H4_est"], e5["A"]["same_brand"]["d95_with_bias_median"], e5["A"]["diff_brand"]["d95_with_bias_median"]),
    ("Legal limits, electricity $\\pm$1\\,\\%", "Layer A, electricity ±1 %", m1["A_elec1pct_P1cmp"]["H4_est"], None, None),
    (r"Legal limits $\times$2 (in-service)", "Layer A, in-service x2", g("inservice_x2", "A", "H4_est"), None, None)]
# Layer A ±1 % điện: sai số độc lập giữa các hệ nên u_ns = u (không có phần chung); khoảng hạng từ mô hình đầy đủ P2 (A_elec1pct_P1cmp)
f2 = e13["fit"]["s2_invdensity"]; uA1 = e2["layerA_E1_1pct"]["median_hw"]; rA1 = m1["A_elec1pct_P1cmp"]["H3_est"]
sc["Layer A, electricity ±1 %"] = {"u_total": uA1, "u_ns": uA1, "full_model_rank_frac": rA1, "predicted_rank_frac": f2["c"] * uA1 / f2["s"]}
L = [r"\begin{tabular}{lrrrrrr}", r"\toprule",
     r" & & & \multicolumn{2}{c}{Rank interval (\% of fleet)} & Unresolvable & Pair $d_{95}$, same / \\", r"\cmidrule(lr){4-5}",
     r"Scenario & $u$ & $u_{ns}$ & full model & $c\,u_{ns}/s$ & pairs (\%) & different brand \\", r"\midrule"]
for lab, key, unres, ds, dd in rows:
    v = sc[key]; d = f"{ds:.2f} / {dd:.2f}" if ds is not None else "--"
    L.append(f"{lab} & {v['u_total']:.2f} & {v['u_ns']:.2f} & {100 * v['full_model_rank_frac']:.1f} & {100 * v['predicted_rank_frac']:.1f} & {100 * unres:.1f} & {d} \\\\")
e9 = J(P3 / "postreview_E9.json")
L.append(r"\midrule")
L.append(f"Data processing (not meter error) & \\multicolumn{{6}}{{l}}{{platform $-$ recomputed SPF: median {e9['median']:.2f}, SD {e9['sd']:.2f}, 5--95\\,\\% {e9['p5_p95'][0]:.2f} to {e9['p5_p95'][1]:.2f}}} \\\\")
L += [r"\bottomrule", r"\end{tabular}"]; (OUT / "tab_scen.tex").write_text("\n".join(L) + "\n", encoding="utf-8")
T = pd.DataFrame(J(P4 / "postreview_E14.json")["terciles"])
L = [r"\begin{tabular}{lrrrrr}", r"\toprule", r"$\Delta T_w$ tercile (K) & Systems & Heat below 3\,K (\%) & Heat in bench range (\%) & Legal-limit $u$ & Bench $u$ \\", r"\midrule"]
for r in T.itertuples():
    L.append(f"{r.tercile} ({r.dT_w_min:.1f}--{r.dT_w_max:.1f}) & {r.n} & {100 * r.heat_lt3K_frac:.0f} & {100 * r.bench_covered_heat_frac:.0f} & {r.layerA_hw_median:.2f} & {r.layerB_hw_median:.2f} \\\\")
L += [r"\bottomrule", r"\end{tabular}"]; (OUT / "tab_e14.tex").write_text("\n".join(L) + "\n", encoding="utf-8")
K = pd.read_csv(P4 / "postreview_E13_checks.csv")
L = [r"\begin{tabular}{lrrr}", r"\toprule", r"Fleet & Systems & Relative error, median (\%) & 5--95\,\% (\%) \\", r"\midrule"]
for st, nm in (("fleet203", "Analysis year"), ("exploratory355_seen", "Other year"), ("sub50", "Subsamples"), ("sub100", "Subsamples"), ("sub150", "Subsamples")):
    k = K[K.set == st]; L.append(f"{nm} & {int(k.n.iloc[0])} & {100 * k.relerr_s2_invdensity.median():.0f} & {100 * k.relerr_s2_invdensity.quantile(.05):.0f} to {100 * k.relerr_s2_invdensity.quantile(.95):.0f} \\\\")
L += [r"\bottomrule", r"\end{tabular}"]; (OUT / "tab_e13check.tex").write_text("\n".join(L) + "\n", encoding="utf-8")
# Supplementary: bản v5 của bảng cũ (đổi ký hiệu cho khớp danh pháp v5; số giữ nguyên từ file P3/P4)
src = lambda f: (P4 / "paper" / f).read_text(encoding="utf-8")
dg = J(P4 / "diag_identical_rows.json"); un = {r["variant"]: r for r in dg["table_rows_unrounded"]}
t = src("tab_sensitivity.tex").replace(r"\textbf{50\,\% day-to-day random (T2)}", r"\textbf{Half day-to-day (D)}")
t = t.replace(r"Electricity $\pm$1\,\% above $I_{\min}$ & A & 24.6 & 22.2 & 31.8 & 28.5",
              r"Electricity $\pm$1\,\% above $I_{\min}$$^{a}$ & A & 24.6 & " + " & ".join(f"{100 * un['elec_IEC1_lt5'][k]:.2f}" for k in ("H3_ci_lo", "H4_est", "H4_ci_lo")))
t = t.replace(r"Axioma $\Delta\Theta_{\min}=2$\,K (reference only) & A & 24.6 & 22.2 & 31.8 & 28.5",
              r"Axioma $\Delta\Theta_{\min}=2$\,K, electricity $\pm$2\,\%$^{a}$ & A & 24.6 & " + " & ".join(f"{100 * un['Axioma2K_ref_only'][k]:.2f}" for k in ("H3_ci_lo", "H4_est", "H4_ci_lo")))
t = t.replace("H3 (\\% of fleet) & H3 lower & H4 (\\%) & H4 lower", "Rank interval (\\% of fleet) & lower bound & Unresolvable pairs (\\%) & lower bound")
(OUT / "tab_sensitivity_s.tex").write_text(t, encoding="utf-8")
t = src("tab_layerB.tex").replace(r"$\sigma_\epsilon$ (test noise)", r"$\sigma_\eta$ (test residual)")
for a in ("[-3.15, 4.51]", "[-0.85, 6.74]", "[-79.74, 2.03]", "[0.00, 1.20]", "[0.00, 1.05]", "[-3.98, -1.51]"): t = t.replace(a, a + "$^{b}$")
(OUT / "tab_layerB_s.tex").write_text(t, encoding="utf-8")
t = src("tab_drift.tex").replace("A, T1", "Legal, F").replace("A, T2", "Legal, D").replace("& B &", "& Bench &").replace("Layer B", "Bench, pooled")
t = t.replace("$d=0.05$", "bound 0.05").replace("$d=0.10$", "bound 0.10").replace("$d=0.20$", "bound 0.20")
(OUT / "tab_drift_s.tex").write_text(t, encoding="utf-8")
t = src("tab_x.tex").replace("S1 min", "S1 (climate only)").replace("S2 full", "S2 (+ system covariates)").replace("S3 fe", "S3 (+ manufacturer)")
(OUT / "tab_x_s.tex").write_text(t, encoding="utf-8")
t = src("tab_bench.tex").replace("anonymised (8 types) (8 meters)", "anonymised (8 meters)")
(OUT / "tab_bench_s.tex").write_text(t, encoding="utf-8")
print("ok")

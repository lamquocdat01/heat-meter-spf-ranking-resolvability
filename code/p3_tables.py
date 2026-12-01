"""P3 Việc 3: bảng LaTeX sinh từ file (không gõ tay số): độ nhạy H3/H4 (P2/sensitivity_v1.csv), độ nhạy drift (P3/m2_drift_sensitivity.csv),
5 phút so với 10 s (P2/e1_v1_resolution_summary.json), X (P2/x_v1_meter_brand.csv). Ghi P3/paper/tab_*.tex."""
import json
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parent.parent; P2, P3 = ROOT / "P2", ROOT / "P3"; OUT = P3 / "paper"
NAME = {"main": "Main configuration", "tri": "Triangular error distribution", "T2": "50\\,\\% day-to-day random (T2)", "inservice_x2": "In-service MPE ($\\times$2)",
        "elec_IEC1_lt5": "Electricity $\\pm$1\\,\\% above $I_{\\min}$", "elec_MID25_lt5": "Electricity $\\pm$2.5\\,\\% above $I_{\\min}$",
        "elec_MID2_lt10": "Electricity $\\pm$10\\,\\% below $I_{\\min}$", "elec_MID2_miss": "Electricity unregistered below $I_{\\min}$",
        "on50W": "Compressor-on threshold 50\\,W", "on200W": "Compressor-on threshold 200\\,W", "floor0.1K": "$\\Delta T$ floor 0.1\\,K",
        "floor1.0K": "$\\Delta T$ floor 1.0\\,K", "Axioma2K_ref_only": "Axioma $\\Delta\\Theta_{\\min}=2$\\,K (reference only)"}
LAY = {"A": "A", "B_pooled": "B"}
S = pd.read_csv(P2 / "sensitivity_v1.csv", comment="#"); S = S[S.layer_H3H4.isin(["A", "B_pooled"])]
L = ["\\begin{tabular}{llrrrrl}", "\\toprule", "Variant & Layer & H3 (\\% of fleet) & H3 lower & H4 (\\%) & H4 lower & Changes \\\\", "\\midrule"]
for r in S.itertuples():
    f = lambda x: f"{100 * float(x):.1f}"
    ch = r.changes_conclusion != "không"; b = (lambda t: f"\\textbf{{{t}}}") if ch else (lambda t: t)
    L.append(" & ".join([b(NAME[r.variant]), LAY[r.layer_H3H4], f(r.H3_est_fracN), f(r.H3_ci_lo), f(r.H4_est), b(f(r.H4_ci_lo)),
                         b("H4 fails" if ch else "none")]) + " \\\\")
L += ["\\bottomrule", "\\end{tabular}"]; (OUT / "tab_sensitivity.tex").write_text("\n".join(L) + "\n", encoding="utf-8")
D = pd.read_csv(P3 / "m2_drift_sensitivity.csv", comment="#")
DN = {"D0_none": "No drift", "D1_dT_0.05K": "D1: $\\Delta T$ pair, $d=0.05$\\,K", "D1_dT_0.10K": "D1: $\\Delta T$ pair, $d=0.10$\\,K", "D1_dT_0.20K": "D1: $\\Delta T$ pair, $d=0.20$\\,K",
      "D2_flow_1pct": "D2: flow $\\pm$1\\,\\%", "D2_flow_2pct": "D2: flow $\\pm$2\\,\\%", "D3_elec_0.5pct": "D3: electricity $\\pm$0.5\\,\\%", "D3_elec_1pct": "D3: electricity $\\pm$1\\,\\%",
      "D4_replace_5pct": "D4: 5\\,\\% meters replaced", "D4_replace_10pct": "D4: 10\\,\\% meters replaced", "D4_replace_20pct": "D4: 20\\,\\% meters replaced",
      "D5_combined": "D5: combined"}
L = ["\\begin{tabular}{lrrrrr}", "\\toprule", "Scenario & \\multicolumn{3}{c}{Within/between ratio} & \\multicolumn{2}{c}{Layer B} \\\\",
     "\\cmidrule(lr){2-4}\\cmidrule(lr){5-6}", " & A, T1 & A, T2 & B & Changes resolvable (\\%) & Expected $\\rho_S$ \\\\", "\\midrule"]
for sc, nm in DN.items():
    g = D[D.scenario == sc].set_index("variant")
    L.append(" & ".join([nm] + [f"{g.loc[v, 'ratio_within_over_between']:.2f}" for v in ("A_T1", "A_T2", "B_pooled")] +
                        [f"{100 * g.loc['B_pooled', 'frac_sys_change_resolvable']:.0f}", f"{g.loc['B_pooled', 'spearman_expected_median']:.4f}"]) + " \\\\")
L += ["\\bottomrule", "\\end{tabular}"]; (OUT / "tab_drift.tex").write_text("\n".join(L) + "\n", encoding="utf-8")
R = json.load(open(P2 / "e1_v1_resolution_summary.json", encoding="utf-8"))
RN = {"dT_w": ("Energy-weighted $\\Delta T$ (K)", 1, 2), "frac_lt3K": ("Heat share at $\\Delta T<3$\\,K (\\%)", 100, 1), "mpe_w": ("Heat-weighted MPE (\\%)", 1, 2),
      "reg_frac_covered": ("Heat in bench-covered regime (\\%)", 100, 1), "elec_ltImin_pf0.8": ("Electricity below $I_{\\min}$ (\\%)", 100, 1)}
L = ["\\begin{tabular}{lrrrr}", "\\toprule", "Quantity & 10\\,s median & 5\\,min median & Median difference & 5--95\\,\\% of difference \\\\", "\\midrule"]
for k, (nm, sc, nd) in RN.items():
    d = R[k]; L.append(f"{nm} & {d['median_10s'] * sc:.{nd}f} & {d['median_5m'] * sc:.{nd}f} & {d['median_diff_5m_minus_10s'] * sc:.{nd}f} & {d['p5'] * sc:.{nd}f} to {d['p95'] * sc:.{nd}f} \\\\")
L += ["\\bottomrule", "\\end{tabular}"]; (OUT / "tab_resolution.tex").write_text("\n".join(L) + "\n", encoding="utf-8")
X = pd.read_csv(P2 / "x_v1_meter_brand.csv", comment="#")
L = ["\\begin{tabular}{llrrr}", "\\toprule", "Specification & Contrast & $n$ & Effect on SPF (\\%) & 95\\,\\% CI \\\\", "\\midrule"]
for r in X.itertuples():
    L.append(f"{r.spec.replace('_', ' ')} & {r.contrast.replace(' - ', ' vs ')} & {r.n} & {r.pct:.1f} & {r.ci95_lo_pct:.1f} to {r.ci95_hi_pct:.1f} \\\\")
L += ["\\bottomrule", "\\end{tabular}"]; (OUT / "tab_x.tex").write_text("\n".join(L) + "\n", encoding="utf-8")
print("tables ok")

# ================= P3b: bảng dữ liệu bàn thử, tham số lớp B đóng băng =================
P0, P1 = ROOT / "P0", ROOT / "P1"
Lb = pd.read_csv(P0 / "lab_errors_by_dt.csv"); Lb = Lb[Lb.quantity == "energy_error_pct"].copy()
Lb["brand"] = Lb.meter.str.extract(r"(Axioma|Sontex|Kamstrup)")[0].fillna("anonymised (8 types)")
REF = {"BRE/Butler 2016": r"digitised from figures, $\pm$0.2\,\%", "OpenEnergyMonitor bench 2024": r"electrical input (class~1) minus losses: U($\pm$1\,\%) + N(0, 0.3\,\%)"}
REF = {k: "" for k in REF}                       # P3c: bất định tham chiếu chuyển vào chú thích bảng (chữ to hơn)
L = [r"\begin{tabular}{llrrl}", r"\toprule", r"Source & Meters & Points & $\Delta T$ (K) & Flow (L/s) \\", r"\midrule"]
for (src, b), g in Lb.groupby(["source", "brand"]):
    fl = g.flow_ls.dropna(); fls = f"{fl.min():.2f}--{fl.max():.2f}" if len(fl) else "n/a"
    nm = g.meter.nunique() if src.startswith("BRE") else {"Axioma": 3, "Sontex": 2, "Kamstrup": 1}[b]
    L.append(f"{'BRE (2016)' if src.startswith('BRE') else 'OpenEnergyMonitor (2024)'} & {b} ({nm} meter{'s' if nm > 1 else ''}) & {len(g)} & {g.dT_ref_K.min():.1f}--{g.dT_ref_K.max():.1f} & {fls} \\\\")
L += [r"\bottomrule", r"\end{tabular}"]; (OUT / "tab_bench.tex").write_text("\n".join(L) + "\n", encoding="utf-8")
MOD = json.load(open(P1 / "e2_layerB_model.json", encoding="utf-8"))
L = [r"\begin{tabular}{lrrrr}", r"\toprule", r"Parameter & Pooled & OEM-only & BRE-only & Unit \\", r"\midrule"]
def cell(v, key):
    vv = MOD["variants"][v]; est = vv["estimate"]
    if key.startswith("mu_"):
        g = key[3:]
        if g not in est["mu"]: return "--"
        e = est["mu"][g]
    else: e = est[key]
    ci = vv["boot_ci95"].get(key)
    return f"{e:.2f} [{ci[0]:.2f}, {ci[1]:.2f}]" if ci else f"{e:.2f}"
for key, nm, unit in (("mu_Axioma", r"$\mu_{\text{Axioma}}$", r"\%"), ("mu_Sontex", r"$\mu_{\text{Sontex}}$", r"\%"), ("mu_BRE", r"$\mu_{\text{BRE}}$", r"\%"),
                      ("beta", r"$\beta$ (slope on $1/\Delta T - 1/4$)", r"\%\,K"), ("sigma_m", r"$\sigma_m$ (meter effect)", r"\%"), ("sigma_e", r"$\sigma_\epsilon$ (test noise)", r"\%")):
    L.append(" & ".join([nm] + [cell(v, key) for v in ("pooled", "oem", "bre")] + [unit]) + " \\\\")
L.append(" & ".join(["Points / meters"] + [f"{MOD['variants'][v]['n_points']} / {MOD['variants'][v]['n_meters']}" for v in ("pooled", "oem", "bre")] + ["--"]) + " \\\\")
L.append(" & ".join(["Bootstrap fits retained"] + [f"{MOD['variants'][v]['boot_n']}" for v in ("pooled", "oem", "bre")] + ["--"]) + " \\\\")
L += [r"\bottomrule", r"\end{tabular}"]; (OUT / "tab_layerB.tex").write_text("\n".join(L) + "\n", encoding="utf-8")
print("P3b tables ok")

"""P3 Việc 3: mọi con số trong bài -> P3/numbers.json + P3/paper/numbers.tex (macro) + P3/NUMBER_TRACE.md. Không gõ tay số nào.
Nguồn: P2/* (xác nhận), P3/m2_drift_* (độ nhạy drift), P1/* và s0/* (chỉ cột 'exploratory')."""
import json, re
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parent.parent; P1, P2, P3, S0 = ROOT / "P1", ROOT / "P2", ROOT / "P3", ROOT / "s0"
J = lambda p: json.load(open(p, encoding="utf-8"))
NUM, TRACE = {}, []


def put(name, val, nd, src, key, label, pct=False):
    assert re.fullmatch(r"[A-Za-z]+", name), name
    assert name not in NUM, f"macro trùng tên: {name}"
    v = float(val) * (100 if pct else 1)
    s = f"{v:,.{nd}f}" if nd >= 0 else str(val)
    NUM[name] = {"value": float(val), "text": s, "src": src, "key": key, "label": label}
    TRACE.append((name, s, key, src, label))


CF, PS, SE, EX, DP = "confirmatory (pre-specified, hashed)", "pre-specified secondary (uses previously seen window)", "pre-specified sensitivity (after main M2 result)", "exploratory", "pre-specified descriptive"
# ---------------- dữ liệu ----------------
e1 = J(P2 / "e1_v1_summary.json"); fs = J(P2 / "fetch_v1_summary.json")
put("nIds", 207, 0, "P2/v1_ids.csv", "rows", CF); put("nApiErr", e1["counts"]["API_ERROR"], 0, "P2/e1_v1_summary.json", "counts.API_ERROR", CF)
put("nMain", e1["counts"]["n_main"], 0, "P2/e1_v1_summary.json", "counts.n_main", CF)
put("nOverlap", e1["counts"]["n_main_in_S0_355"], 0, "P2/e1_v1_summary.json", "counts.n_main_in_S0_355", CF)
put("nNew", e1["counts"]["n_main_not_in_S0_355"], 0, "P2/e1_v1_summary.json", "counts.n_main_not_in_S0_355", CF)
put("nRequests", fs["requests_p2_log"], 0, "P2/fetch_v1_summary.json", "requests_p2_log", CF)
N = e1["counts"]["n_main"]; put("nPairs", N * (N - 1) // 2, 0, "P2/e1_v1_summary.json", "n_main*(n_main-1)/2", CF)
fu = e1["flow_unit_counts"]; put("nFlowLmin", fu["L/min"], 0, "P2/e1_v1_summary.json", "flow_unit_counts.L/min", DP)
put("nFlowMh", fu["m3/h"], 0, "P2/e1_v1_summary.json", "flow_unit_counts.m3/h", DP); put("nFlowUnknown", fu["unknown"], 0, "P2/e1_v1_summary.json", "flow_unit_counts.unknown", DP)
put("missMedian", fs["missing_frac_median_ok"], 2, "P2/fetch_v1_summary.json", "missing_frac_median_ok", DP, pct=True)
put("missPninety", fs["missing_frac_p90_ok"], 1, "P2/fetch_v1_summary.json", "missing_frac_p90_ok", DP, pct=True)
dc = e1["data_check_spf_platform_vs_series"]
put("spfCheckR", dc["pearson"], 3, "P2/e1_v1_summary.json", "data_check_spf_platform_vs_series.pearson", DP)
put("spfCheckDiff", dc["median_diff_platform_minus_series"], 2, "P2/e1_v1_summary.json", "data_check...median_diff", DP)
# ---------------- H1, H2 ----------------
for h, nm, nd, pct in (("H1", "Hone", 2, False), ("H2", "Htwo", 1, True)):
    d = e1[h]; put(f"{nm}Est", d["est"], nd, "P2/e1_v1_summary.json", f"{h}.est", CF, pct)
    put(f"{nm}Lo", d["ci95"][0], nd, "P2/e1_v1_summary.json", f"{h}.ci95[0]", CF, pct); put(f"{nm}Hi", d["ci95"][1], nd, "P2/e1_v1_summary.json", f"{h}.ci95[1]", CF, pct)
hd = e1["H1_descriptive"]
put("dTwMed", hd["median_dT_w"], 2, "P2/e1_v1_summary.json", "H1_descriptive.median_dT_w", DP)
put("dTtmMed", hd["median_dT_tm_platform"], 2, "P2/e1_v1_summary.json", "H1_descriptive.median_dT_tm_platform", DP)
put("dTrunMed", hd["median_dT_timemean_run_300s"], 2, "P2/e1_v1_summary.json", "H1_descriptive.median_dT_timemean_run_300s", DP)
put("dTwMinusRun", hd["median_diff_dT_w_minus_timemean_run"], 2, "P2/e1_v1_summary.json", "H1_descriptive.median_diff_dT_w_minus_timemean_run", DP)
put("fracSysTmLeThree", hd["frac_sys_dT_tm_platform_le3"], 0, "P2/e1_v1_summary.json", "H1_descriptive.frac_sys_dT_tm_platform_le3", DP, pct=True)
put("fracSysWLeThree", hd["frac_sys_dT_w_le3"], 0, "P2/e1_v1_summary.json", "H1_descriptive.frac_sys_dT_w_le3", DP, pct=True)
for b, nm in (("lt2", "binLtTwo"), ("2to3", "binTwoThree"), ("3to4", "binThreeFour"), ("ge4", "binGeFour")):
    put(nm, e1["heat_frac_bins_fleet"][b], 1, "P2/e1_v1_summary.json", f"heat_frac_bins_fleet.{b}", DP, pct=True)
put("dhwFrac", e1["dhw_space"]["fleet_heat_frac_dhw"], 1, "P2/e1_v1_summary.json", "dhw_space.fleet_heat_frac_dhw", DP, pct=True)
put("nDhw", e1["dhw_space"]["n"], 0, "P2/e1_v1_summary.json", "dhw_space.n", DP)
put("dTwSpace", e1["dhw_space"]["median_dT_w_space"], 2, "P2/e1_v1_summary.json", "dhw_space.median_dT_w_space", DP)
put("dTwDhw", e1["dhw_space"]["median_dT_w_dhw"], 2, "P2/e1_v1_summary.json", "dhw_space.median_dT_w_dhw", DP)
rg = e1["regimes"]
put("notCov", rg["not_covered_fleet_on100"], 1, "P2/e1_v1_summary.json", "regimes.not_covered_fleet_on100", DP, pct=True)
put("notCovLo", 1 - rg["frac_covered_on100"]["ci95"][1], 1, "P2/e1_v1_summary.json", "1-regimes.frac_covered_on100.ci95[1]", DP, pct=True)
put("notCovHi", 1 - rg["frac_covered_on100"]["ci95"][0], 1, "P2/e1_v1_summary.json", "1-regimes.frac_covered_on100.ci95[0]", DP, pct=True)
for k, nm in (("frac_a_first5min_on100", "regStart"), ("frac_c_dTlt1p4_on100", "regLowdT"), ("frac_dTgt10_on100", "regHighdT"), ("frac_d_flow_out_on100", "regFlow"),
              ("frac_b_dTle0_on100", "regNeg"), ("neg_heat_ratio_on100", "regDefrost")):
    put(nm, rg[k]["fleet"], 1, "P2/e1_v1_summary.json", f"regimes.{k}.fleet", DP, pct=True)
put("startsDay", rg["starts_per_runday_median_sys"], 0, "P2/e1_v1_summary.json", "regimes.starts_per_runday_median_sys", DP)
r10 = J(P2 / "e1_v1_resolution_summary.json")
put("resNweeks", r10["n_system_weeks"], 0, "P2/e1_v1_resolution_summary.json", "n_system_weeks", DP)
put("resdTw", r10["dT_w"]["median_diff_5m_minus_10s"], 2, "P2/e1_v1_resolution_summary.json", "dT_w.median_diff_5m_minus_10s", DP)
put("resFrac", r10["frac_lt3K"]["median_diff_5m_minus_10s"], 1, "P2/e1_v1_resolution_summary.json", "frac_lt3K.median_diff_5m_minus_10s", DP, pct=True)
put("resCov", r10["reg_frac_covered"]["median_diff_5m_minus_10s"], 1, "P2/e1_v1_resolution_summary.json", "reg_frac_covered.median_diff_5m_minus_10s", DP, pct=True)
c10 = e1["sens_10s_correction"]; n0 = e1["sens_not_in_S0"]
put("HoneCorr", c10["H1"]["est"], 2, "P2/e1_v1_summary.json", "sens_10s_correction.H1.est", CF); put("HtwoCorr", c10["H2"]["est"], 1, "P2/e1_v1_summary.json", "sens_10s_correction.H2.est", CF, True)
put("HtwoCorrLo", c10["H2"]["ci95"][0], 1, "P2/e1_v1_summary.json", "sens_10s_correction.H2.ci95[0]", CF, True)
put("HoneNew", n0["H1"]["est"], 2, "P2/e1_v1_summary.json", "sens_not_in_S0.H1.est", CF); put("HoneNewLo", n0["H1"]["ci95"][0], 2, "P2/e1_v1_summary.json", "sens_not_in_S0.H1.ci95[0]", CF)
put("HtwoNew", n0["H2"]["est"], 1, "P2/e1_v1_summary.json", "sens_not_in_S0.H2.est", CF, True); put("HtwoNewLo", n0["H2"]["ci95"][0], 1, "P2/e1_v1_summary.json", "sens_not_in_S0.H2.ci95[0]", CF, True)
# ---------------- E2 ----------------
e2 = J(P2 / "e2_v1_summary.json")
put("hwAmid", e2["layerA_MID2_lt5"]["median_hw"], 2, "P2/e2_v1_summary.json", "layerA_MID2_lt5.median_hw", DP)
put("hwAmidLo", e2["layerA_MID2_lt5"]["median_hw_ci95"][0], 3, "P2/e2_v1_summary.json", "layerA_MID2_lt5.median_hw_ci95[0]", DP)
put("hwAmidHi", e2["layerA_MID2_lt5"]["median_hw_ci95"][1], 3, "P2/e2_v1_summary.json", "layerA_MID2_lt5.median_hw_ci95[1]", DP)
put("hwAone", e2["layerA_E1_1pct"]["median_hw"], 2, "P2/e2_v1_summary.json", "layerA_E1_1pct.median_hw", DP)
put("fracAgeQ", e2["layerA_MID2_lt5"]["frac_ge025"], 1, "P2/e2_v1_summary.json", "layerA_MID2_lt5.frac_ge025", DP, True)
for v, nm in (("pooled", "Bpool"), ("oem", "Boem"), ("bre", "Bbre")):
    put(f"hw{nm}", e2[f"layerB_{v}_MID2_lt5"]["median_U95_B"], 2, "P2/e2_v1_summary.json", f"layerB_{v}_MID2_lt5.median_U95_B", DP)
    put(f"hw{nm}One", e2[f"layerB_{v}_E1_1pct"]["median_U95_B"], 2, "P2/e2_v1_summary.json", f"layerB_{v}_E1_1pct.median_U95_B", DP)
put("hwBpoolLo", e2["layerB_pooled_MID2_lt5"]["median_U95_B_ci95"][0], 3, "P2/e2_v1_summary.json", "layerB_pooled_MID2_lt5.median_U95_B_ci95[0]", DP)
put("hwBpoolHi", e2["layerB_pooled_MID2_lt5"]["median_U95_B_ci95"][1], 3, "P2/e2_v1_summary.json", "layerB_pooled_MID2_lt5.median_U95_B_ci95[1]", DP)
bb = e2["layerB_pooled_MID2_lt5"]
put("hwBAxioma", bb["median_U95_by_brand"]["Axioma"], 2, "P2/e2_v1_summary.json", "layerB_pooled_MID2_lt5.median_U95_by_brand.Axioma", DP)
put("hwBSontex", bb["median_U95_by_brand"]["Sontex"], 2, "P2/e2_v1_summary.json", "...Sontex", DP)
put("hwBKamstrup", bb["median_U95_by_brand"]["Kamstrup"], 2, "P2/e2_v1_summary.json", "...Kamstrup", DP)
put("biasAxioma", bb["median_bias_by_brand"]["Axioma"], 2, "P2/e2_v1_summary.json", "layerB_pooled_MID2_lt5.median_bias_by_brand.Axioma", DP)
put("biasSontex", bb["median_bias_by_brand"]["Sontex"], 2, "P2/e2_v1_summary.json", "...Sontex", DP)
put("biasBreAxioma", e2["layerB_bre_MID2_lt5"]["median_bias_by_brand"]["Axioma"], 2, "P2/e2_v1_summary.json", "layerB_bre_MID2_lt5.median_bias_by_brand.Axioma", DP)
sh = {(r["scenario"], r["layer"]): r for r in e2["elec_shares"]}
for sc, nm in (("MID2_lt5", "Mid"), ("MID25_lt5", "Midtf"), ("IEC1_lt5", "Iec")):
    put(f"elecShareA{nm}", sh[(sc, "A")]["elec_var_share_median"], 0, "P2/e2_v1_summary.json", f"elec_shares[{sc},A]", DP, True)
    put(f"elecShareB{nm}", sh[(sc, "B")]["elec_var_share_median"], 0, "P2/e2_v1_summary.json", f"elec_shares[{sc},B]", DP, True)
put("elecMissBias", sh[("MID2_miss", "B")]["elec_bias_median"], 1, "P2/e2_v1_summary.json", "elec_shares[MID2_miss,B].elec_bias_median", DP, True)
ll = e2["elec_lowload"]
put("lowImin", ll["pf0.8_ltImin"]["frac_sys_ge5pct"], 1, "P2/e2_v1_summary.json", "elec_lowload.pf0.8_ltImin.frac_sys_ge5pct", DP, True)
put("lowIminLo", ll["pf0.8_ltImin"]["ci95"][0], 1, "P2/e2_v1_summary.json", "...ci95[0]", DP, True); put("lowIminHi", ll["pf0.8_ltImin"]["ci95"][1], 1, "P2/e2_v1_summary.json", "...ci95[1]", DP, True)
put("lowItr", ll["pf0.8_ltItr"]["frac_sys_ge5pct"], 1, "P2/e2_v1_summary.json", "elec_lowload.pf0.8_ltItr.frac_sys_ge5pct", DP, True)
put("lowIminShare", ll["pf0.8_ltImin"]["median_share"], 1, "P2/e2_v1_summary.json", "elec_lowload.pf0.8_ltImin.median_share", DP, True)
put("standbyW", e2["standby_W_median"], 0, "P2/e2_v1_summary.json", "standby_W_median", DP)
dm = e2["domoney"]
put("domU", dm["U_dom_timemean"]["median"], 2, "P2/e2_v1_summary.json", "domoney.U_dom_timemean.median", DP)
put("domUw", dm["U_dom_energyw"]["median"], 2, "P2/e2_v1_summary.json", "domoney.U_dom_energyw.median", DP)
put("domA", dm["hw_layerA_MC_elec1pct"]["median"], 2, "P2/e2_v1_summary.json", "domoney.hw_layerA_MC_elec1pct.median", DP)
put("domRatio", dm["ratio_layerA_over_Udom_timemean_median"], 2, "P2/e2_v1_summary.json", "domoney.ratio_layerA_over_Udom_timemean_median", DP)
put("domEnv", dm["envelope_arith"]["median"], 2, "P2/e2_v1_summary.json", "domoney.envelope_arith.median", DP)
put("domEnvGeQ", dm["envelope_arith"]["frac_ge025"], 0, "P2/e2_v1_summary.json", "domoney.envelope_arith.frac_ge025", DP, True)
put("domdTop", dm["median_dT_op_timemean_run"], 2, "P2/e2_v1_summary.json", "domoney.median_dT_op_timemean_run", DP)
put("domWithinB", dm["U95_layerB_pooled_elec1pct"]["frac_within_0.10_0.15"], 0, "P2/e2_v1_summary.json", "domoney.U95_layerB_pooled_elec1pct.frac_within_0.10_0.15", DP, True)
# ---------------- M1, H3, H4 ----------------
m1 = J(P2 / "m1_v1_resolvability.json"); L = {s["layer"]: s for s in m1["layers"]}
for lay, nm in (("A", "A"), ("B_pooled", "Bpool"), ("B_oem", "Boem"), ("B_bre", "Bbre")):
    s = L[lay]
    put(f"HthreeRank{nm}", s["H3_est_ranks"], 0, "P2/m1_v1_resolvability.json", f"layers[{lay}].H3_est_ranks", CF)
    put(f"Hthree{nm}", s["H3_est"], 1, "P2/m1_v1_resolvability.json", f"layers[{lay}].H3_est", CF, True)
    put(f"Hthree{nm}Lo", s["H3_ci95"][0], 1, "P2/m1_v1_resolvability.json", f"layers[{lay}].H3_ci95[0]", CF, True)
    put(f"Hthree{nm}Hi", s["H3_ci95"][1], 1, "P2/m1_v1_resolvability.json", f"layers[{lay}].H3_ci95[1]", CF, True)
    put(f"Hfour{nm}", s["H4_est"], 1, "P2/m1_v1_resolvability.json", f"layers[{lay}].H4_est", CF, True)
    put(f"Hfour{nm}Lo", s["H4_ci95"][0], 1, "P2/m1_v1_resolvability.json", f"layers[{lay}].H4_ci95[0]", CF, True)
    put(f"Hfour{nm}Hi", s["H4_ci95"][1], 1, "P2/m1_v1_resolvability.json", f"layers[{lay}].H4_ci95[1]", CF, True)
    put(f"topStay{nm}", s["top10pct_stay_prob_mean"], 2, "P2/m1_v1_resolvability.json", f"layers[{lay}].top10pct_stay_prob_mean", DP)
sB = L["B_pooled"]; byB = pd.DataFrame(sB["min_resolvable_dSPF_median_by"])
put("rankIqrLo", sB["rank_width95_IQR"][0], 0, "P2/m1_v1_resolvability.json", "layers[B_pooled].rank_width95_IQR[0]", DP)
put("rankIqrHi", sB["rank_width95_IQR"][1], 0, "P2/m1_v1_resolvability.json", "layers[B_pooled].rank_width95_IQR[1]", DP)
put("topN", sB["top10pct_n"], 0, "P2/m1_v1_resolvability.json", "layers[B_pooled].top10pct_n", DP)
put("dSameLo", byB[byB.same_brand].d95.min(), 2, "P2/m1_v1_resolvability.json", "layers[B_pooled].min_resolvable_dSPF_median_by[same].min", DP)
put("dSameHi", byB[byB.same_brand].d95.max(), 2, "P2/m1_v1_resolvability.json", "...[same].max", DP)
put("dDiffLo", byB[~byB.same_brand].d95.min(), 2, "P2/m1_v1_resolvability.json", "...[diff].min", DP)
put("dDiffHi", byB[~byB.same_brand].d95.max(), 2, "P2/m1_v1_resolvability.json", "...[diff].max", DP)
put("resSame", sB["frac_resolvable_same_brand"], 0, "P2/m1_v1_resolvability.json", "layers[B_pooled].frac_resolvable_same_brand", DP, True)
put("resDiff", sB["frac_resolvable_diff_brand"], 0, "P2/m1_v1_resolvability.json", "layers[B_pooled].frac_resolvable_diff_brand", DP, True)
put("HthreeRankBpoolOne", L["B_pooled_elec1pct_P1cmp"]["H3_est_ranks"], 0, "P2/m1_v1_resolvability.json", "layers[B_pooled_elec1pct_P1cmp].H3_est_ranks", DP)
put("HfourBpoolOneLo", L["B_pooled_elec1pct_P1cmp"]["H4_ci95"][0], 1, "P2/m1_v1_resolvability.json", "layers[B_pooled_elec1pct_P1cmp].H4_ci95[0]", DP, True)
S = pd.read_csv(P2 / "sensitivity_v1.csv", comment="#"); S3 = S[S.layer_H3H4.isin(["A", "B_pooled"])].copy()
for c in ("H3_ci_lo", "H4_ci_lo", "H3_est_fracN"): S3[c] = S3[c].astype(float)
put("sensHthreeMinLo", S3.H3_ci_lo.min(), 1, "P2/sensitivity_v1.csv", "min(H3_ci_lo)", CF, True)
put("sensHthreeMaxLo", S3.H3_ci_lo.max(), 1, "P2/sensitivity_v1.csv", "max(H3_ci_lo)", CF, True)
g = lambda var, lay, c: float(S3[(S3.variant == var) & (S3.layer_H3H4 == lay)][c].iloc[0])
put("sensTtwoHfourLo", g("T2", "A", "H4_ci_lo"), 1, "P2/sensitivity_v1.csv", "T2|A.H4_ci_lo", CF, True)
put("sensIecHfourLo", g("elec_IEC1_lt5", "B_pooled", "H4_ci_lo"), 1, "P2/sensitivity_v1.csv", "elec_IEC1_lt5|B_pooled.H4_ci_lo", CF, True)
put("sensXtwoHthree", g("inservice_x2", "A", "H3_est_fracN"), 1, "P2/sensitivity_v1.csv", "inservice_x2|A.H3_est_fracN", CF, True)
put("nSensVariants", len(S3), 0, "P2/sensitivity_v1.csv", "rows with layer A/B_pooled", CF)
# ---------------- M2 + drift ----------------
m2 = J(P2 / "m2_summary.json")
put("mtwoN", m2["n_pairs"], 0, "P2/m2_summary.json", "n_pairs", PS)
put("mtwoAbsd", m2["median_abs_dSPF_observed"], 2, "P2/m2_summary.json", "median_abs_dSPF_observed", PS)
put("mtwoRhoObs", m2["B_pooled"]["spearman_observed"], 2, "P2/m2_summary.json", "B_pooled.spearman_observed", PS)
for v, nm in (("A_T1", "AT"), ("A_T2", "ATT"), ("B_pooled", "B")):
    put(f"mtwoWithin{nm}", m2[v]["median_d95_within"], 3, "P2/m2_summary.json", f"{v}.median_d95_within", PS)
    put(f"mtwoBetween{nm}", m2[v]["median_d95_between"], 2, "P2/m2_summary.json", f"{v}.median_d95_between", PS)
    put(f"mtwoRatio{nm}", m2[v]["ratio_within_over_between"], 2, "P2/m2_summary.json", f"{v}.ratio_within_over_between", PS)
    put(f"mtwoRes{nm}", m2[v]["frac_sys_change_resolvable"], 0, "P2/m2_summary.json", f"{v}.frac_sys_change_resolvable", PS, True)
put("mtwoRhoExp", m2["B_pooled"]["spearman_expected_measurement_only_median"], 4, "P2/m2_summary.json", "B_pooled.spearman_expected_measurement_only_median", PS)
ds = pd.read_csv(P3 / "m2_drift_sensitivity.csv", comment="#"); dj = J(P3 / "m2_drift_summary.json")
gd = lambda sc, v, c: float(ds[(ds.scenario == sc) & (ds.variant == v)][c].iloc[0])
for sc, nm in (("D1_dT_0.05K", "DoneA"), ("D1_dT_0.10K", "DoneB"), ("D1_dT_0.20K", "DoneC"), ("D2_flow_1pct", "DtwoA"), ("D2_flow_2pct", "DtwoB"),
               ("D3_elec_0.5pct", "DthreeA"), ("D3_elec_1pct", "DthreeB"), ("D4_replace_5pct", "DfourA"), ("D4_replace_10pct", "DfourB"),
               ("D4_replace_20pct", "DfourC"), ("D5_combined", "Dfive")):
    put(f"drift{nm}Ratio", gd(sc, "B_pooled", "ratio_within_over_between"), 2, "P3/m2_drift_sensitivity.csv", f"{sc}|B_pooled.ratio", SE)
    put(f"drift{nm}Within", gd(sc, "B_pooled", "median_d95_within"), 3, "P3/m2_drift_sensitivity.csv", f"{sc}|B_pooled.median_d95_within", SE)
    put(f"drift{nm}Res", gd(sc, "B_pooled", "frac_sys_change_resolvable"), 0, "P3/m2_drift_sensitivity.csv", f"{sc}|B_pooled.frac_sys_change_resolvable", SE, True)
    put(f"drift{nm}Rho", gd(sc, "B_pooled", "spearman_expected_median"), 3, "P3/m2_drift_sensitivity.csv", f"{sc}|B_pooled.spearman_expected_median", SE)
put("driftDfiveRatioAT", gd("D5_combined", "A_T1", "ratio_within_over_between"), 2, "P3/m2_drift_sensitivity.csv", "D5|A_T1.ratio", SE)
put("driftDfiveRatioATT", gd("D5_combined", "A_T2", "ratio_within_over_between"), 2, "P3/m2_drift_sensitivity.csv", "D5|A_T2.ratio", SE)
be = dj["breakeven"]
put("beObsB", be["B_pooled"]["d_K_within_eq_observed_abs_dSPF"], 2, "P3/m2_drift_summary.json", "breakeven.B_pooled.d_K_within_eq_observed_abs_dSPF", SE)
put("beBetB", be["B_pooled"]["d_K_within_eq_between"], 2, "P3/m2_drift_summary.json", "breakeven.B_pooled.d_K_within_eq_between", SE)
put("beObsAT", be["A_T1"]["d_K_within_eq_observed_abs_dSPF"], 2, "P3/m2_drift_summary.json", "breakeven.A_T1...observed", SE)
put("beBetAT", be["A_T1"]["d_K_within_eq_between"], 2, "P3/m2_drift_summary.json", "breakeven.A_T1...between", SE)
put("beObsATT", be["A_T2"]["d_K_within_eq_observed_abs_dSPF"], 2, "P3/m2_drift_summary.json", "breakeven.A_T2...observed", SE)
put("beBetATT", be["A_T2"]["d_K_within_eq_between"], 2, "P3/m2_drift_summary.json", "breakeven.A_T2...between", SE)
put("wbinMed", dj["WBIN_median_perK"], 2, "P3/m2_drift_summary.json", "WBIN_median_perK", SE)
d6 = dj["D6"]
put("dsixN", d6["n_both_years"], 0, "P3/m2_drift_summary.json", "D6.n_both_years", EX)
put("dsixMed", d6["median_abs_diff_K"], 3, "P3/m2_drift_summary.json", "D6.median_abs_diff_K", EX)
put("dsixPninety", d6["p90_abs_diff_K"], 2, "P3/m2_drift_summary.json", "D6.p90_abs_diff_K", EX)
put("dsixGtTen", d6["frac_gt_0.10K"], 0, "P3/m2_drift_summary.json", "D6.frac_gt_0.10K", EX, True)
put("dsixGtTwenty", d6["frac_gt_0.20K"], 0, "P3/m2_drift_summary.json", "D6.frac_gt_0.20K", EX, True)
# ---------------- X (phụ lục) ----------------
X = pd.read_csv(P2 / "x_v1_meter_brand.csv", comment="#"); xs = X[(X.spec == "S1_min") & (X.contrast == "Axioma - Sontex")].iloc[0]
put("xPct", xs.pct, 1, "P2/x_v1_meter_brand.csv", "S1_min|Axioma - Sontex.pct", DP); put("xLo", xs.ci95_lo_pct, 1, "P2/x_v1_meter_brand.csv", "...ci95_lo_pct", DP)
put("xHi", xs.ci95_hi_pct, 1, "P2/x_v1_meter_brand.csv", "...ci95_hi_pct", DP); put("xN", xs.n, 0, "P2/x_v1_meter_brand.csv", "...n", DP)
# ---------------- cột exploratory (P1 / S0) ----------------
p1m = {s["layer"]: s for s in J(P1 / "m1_resolvability.json")[:-1]}
put("exRankBmid", p1m["B_pooled+elecMID2_lt5"]["rank_width95_median"], 0, "P1/m1_resolvability.json", "B_pooled+elecMID2_lt5.rank_width95_median", EX)
put("exRankBmidFrac", p1m["B_pooled+elecMID2_lt5"]["rank_width95_median"] / 355, 1, "P1/m1_resolvability.json", "B_pooled+elecMID2_lt5.rank_width95_median/355", EX, True)
put("exUnresBmid", p1m["B_pooled+elecMID2_lt5"]["frac_pairs_unresolvable"], 1, "P1/m1_resolvability.json", "B_pooled+elecMID2_lt5.frac_pairs_unresolvable", EX, True)
put("exTopStay", p1m["B_pooled+elecMID2_lt5"]["top10pct_stay_prob_mean"], 2, "P1/m1_resolvability.json", "B_pooled+elecMID2_lt5.top10pct_stay_prob_mean", EX)
put("exN", 355, 0, "s0/s0_summary.json", "n_main", EX)
p1A = [x for x in J(P1 / "e2_layerA_summary.json")["summary"] if (x["dist"], x["time_corr"], x["mpe_mult"], x["dTmin"]) == ("rect", "T1", 1, "std")][0]
put("exHwA", p1A["median_hw"], 2, "P1/e2_layerA_summary.json", "summary[rect,T1,1,std].median_hw", EX)
p1B = J(P1 / "e2_layerB_G1.json")
put("exHwB", p1B["pooled"]["median_U95_B"], 2, "P1/e2_layerB_G1.json", "pooled.median_U95_B", EX)
put("exBiasAx", p1B["pooled"]["median_bias_by_brand"]["Axioma"], 2, "P1/e2_layerB_G1.json", "pooled.median_bias_by_brand.Axioma", EX)
p1E = {(r["scenario"], r["layer"]): r for r in J(P1 / "e2_elec_summary.json")["shares"]}
put("exElecB", p1E[("MID2_lt5", "B")]["elec_var_share_median"], 0, "P1/e2_elec_summary.json", "shares[MID2_lt5,B]", EX, True)
put("exHwBmid", p1E[("MID2_lt5", "B")]["hw_median"], 2, "P1/e2_elec_summary.json", "shares[MID2_lt5,B].hw_median", EX)
s0s = J(S0 / "s0_summary.json")
put("exdTw", s0s["dT_compare_median"]["heatweighted_300s"], 2, "s0/s0_summary.json", "dT_compare_median.heatweighted_300s", EX)
put("exdTtm", s0s["dT_compare_median"]["timemean_site_28_11"], 2, "s0/s0_summary.json", "dT_compare_median.timemean_site_28_11", EX)
put("exLtThree", s0s["heat_frac_below_3K_fleet"], 1, "s0/s0_summary.json", "heat_frac_below_3K_fleet", EX, True)
R0 = pd.read_csv(S0 / "dt_energy_weighted_by_system.csv"); R0 = R0[R0.status == "OK"]
put("exHone", float((R0.dT_w_mean - R0.dT_timemean_site_28_11).median()), 2, "s0/dt_energy_weighted_by_system.csv", "median(dT_w_mean - dT_timemean_site_28_11)", EX)
p1g = J(P1 / "e1_regimes_summary.json"); put("exNotCov", 1 - p1g["frac_covered_on100"]["fleet"], 1, "P1/e1_regimes_summary.json", "1-frac_covered_on100.fleet", EX, True)
p1d = J(P1 / "domoney_point_vs_distribution.json"); put("exDomRatio", p1d["ratio_layerA_over_Udom_timemean_median"], 2, "P1/domoney_point_vs_distribution.json", "ratio_layerA_over_Udom_timemean_median", EX)
byP1 = pd.DataFrame(p1m["B_pooled+elecMID2_lt5"]["min_resolvable_dSPF_median_by"])
put("exdSameLo", byP1[byP1.same_brand].d95.min(), 2, "P1/m1_resolvability.json", "B+MID.[same].min", EX); put("exdSameHi", byP1[byP1.same_brand].d95.max(), 2, "P1/m1_resolvability.json", "B+MID.[same].max", EX)
put("exdDiffLo", byP1[~byP1.same_brand].d95.min(), 2, "P1/m1_resolvability.json", "B+MID.[diff].min", EX); put("exdDiffHi", byP1[~byP1.same_brand].d95.max(), 2, "P1/m1_resolvability.json", "B+MID.[diff].max", EX)
p1x = pd.read_csv(P1 / "x_meter_brand.csv", comment="#"); p1xs = p1x[(p1x.spec == "S1_min") & (p1x.contrast == "Axioma - Sontex")].iloc[0]
put("exXPct", p1xs.pct, 1, "P1/x_meter_brand.csv", "S1_min|Axioma - Sontex.pct", EX)
# ---------------- tham số mô hình lớp B (P1 đóng băng) ----------------
mod = J(P1 / "e2_layerB_model.json"); c = mod["counts"]
put("benchPoints", mod["variants"]["pooled"]["n_points"], 0, "P1/e2_layerB_model.json", "variants.pooled.n_points", DP)
put("benchMeters", mod["variants"]["pooled"]["n_meters"], 0, "P1/e2_layerB_model.json", "variants.pooled.n_meters", DP)
put("benchOemN", mod["variants"]["oem"]["n_points"], 0, "P1/e2_layerB_model.json", "variants.oem.n_points", DP)
put("benchBreM", mod["variants"]["bre"]["n_meters"], 0, "P1/e2_layerB_model.json", "variants.bre.n_meters", DP)
put("benchOemM", mod["variants"]["oem"]["n_meters"], 0, "P1/e2_layerB_model.json", "variants.oem.n_meters", DP)
put("benchBreN", [x for x in c if x["g"] == "BRE"][0]["n_points"], 0, "P1/e2_layerB_model.json", "counts[BRE].n_points", DP)
put("muAxSo", mod["variants"]["pooled"]["mu_Axioma_minus_Sontex"]["est"], 1, "P1/e2_layerB_model.json", "variants.pooled.mu_Axioma_minus_Sontex.est", DP)
put("muAxSoLo", mod["variants"]["pooled"]["mu_Axioma_minus_Sontex"]["ci95"][0], 1, "P1/e2_layerB_model.json", "...ci95[0]", DP)
put("muAxSoHi", mod["variants"]["pooled"]["mu_Axioma_minus_Sontex"]["ci95"][1], 1, "P1/e2_layerB_model.json", "...ci95[1]", DP)
put("bootN", mod["variants"]["pooled"]["boot_n"], 0, "P1/e2_layerB_model.json", "variants.pooled.boot_n", DP)

# ---------------- ngưỡng ghi trước ----------------
PR = "P2/PREREG_P2_N08.md §4"
put("thrHone", 1.0, 1, PR, "H1 threshold (K)", CF); put("thrHtwo", 30, 0, PR, "H2 threshold (%)", CF)
put("thrHthree", 8.5, 1, PR, "H3 threshold (% of fleet)", CF); put("thrHfour", 20, 0, PR, "H4 threshold (%)", CF)
put("thrPlace", 0.5, 1, "P3/PREREG_M2_DRIFT_N08.md §5", "placement threshold", SE)
put("nBoot", 2000, 0, PR, "bootstrap resamples", CF); put("nDraws", 4000, 0, "P2/PREREG_P2_N08.md §3", "joint Monte Carlo draws", CF)
put("nDrawsA", 20000, 0, "P2/PREREG_P2_N08.md §3", "layer A draws per system", CF)

# ---------------- hằng số thiết kế (PREREG P2 §2–§7, P1 DESIGN) ----------------
DC = "design constant (pre-specified)"
for nm, v, nd, key in (("cThreeK", 3, 0, "ΔT bin edge 3 K = ΔΘmin (H2)"), ("cLowDT", 1.4, 1, "bench coverage lower ΔT (K)"), ("cHighDT", 10, 0, "bench coverage upper ΔT (K)"),
                       ("cStartMin", 5, 0, "first minutes after start (not covered)"), ("cFiveMin", 5, 0, "5-minute resolution"), ("cTenSec", 10, 0, "10-second resolution"),
                       ("cElecIec", 1, 0, "electricity ±1 % scenario"), ("cElecMidtf", 2.5, 1, "electricity ±2.5 % scenario"), ("cElecLowMain", 5, 0, "±5 % below Imin (main)"),
                       ("cLowShare", 5, 0, "≥5 % of electricity below Imin"), ("cTtwo", 50, 0, "T2 day-to-day share (%)"), ("cDriftD", 0.10, 2, "D1 drift bound (K)"),
                       ("cIdleMin", 30, 0, "D6 idle minutes"), ("cMinDays", 330, 0, "minimum days"), ("cMissMax", 10, 0, "max missing steps (%)"),
                       ("cFourK", 4, 0, "ΔT bin edge 4 K"), ("cDTfloor", 0.5, 1, "ΔT floor (K)"), ("cQp", 1.5, 1, "qp (m3/h)"), ("cDtminAlt", 2, 0, "ΔΘmin other brands (K)"),
                       ("cVolt", 230, 0, "voltage (V)"), ("cPF", 0.8, 1, "power factor")):
    put(nm, v, nd, "P2/PREREG_P2_N08.md; P1/DESIGN_P1_N08.md; P3/PREREG_M2_DRIFT_N08.md", key, DC)

# ---------------- văn liệu (đã đọc toàn văn; nguồn ghi chú đọc) ----------------
LT = "literature (read in full)"
for nm, v, nd, key in (("litDomHomes", 7, 0, "Domoney 2026 abstract: seven residential heat pumps"), ("litDomLo", 0.10, 2, "Domoney 2026 Table 7 IM bound min"),
                       ("litDomHi", 0.15, 2, "Domoney 2026 Table 7 IM bound max"), ("litDomElec", 1, 0, "Domoney 2026 electricity MPE ±1 %"),
                       ("litGunJaz", 4.2, 1, "Günther 2020 Tabelle 3-4 JAZ"), ("litGunU", 0.19, 2, "Günther 2020 Tabelle 3-4 max error"),
                       ("litGunHomes", 56, 0, "Günther 2020: 56 houses"), ("litBrudN", 1023, 0, "Brudermueller 2025: 1 023 heat pumps"),
                       ("litOemDtLo", 1.4, 1, "OEM bench 2024 ΔT min"), ("litOemDtHi", 5.8, 1, "OEM bench 2024 ΔT max"),
                       ("litMidB", 2, 0, "MID Annex V Table 2 class B (EUR-Lex text)"), ("litImin", 0.25, 2, "SDM120 datasheet Imin"), ("litItr", 0.5, 1, "Itr assumed (UNVERIFIED)")):
    put(nm, v, nd, "lit/READ_Domoney_2026.md; lit/READ_N08.md; P1/MID_CHECK_N08.md", key, LT if not nm.startswith(("litMid", "litImin", "litItr")) else "regulatory/datasheet text")

# ================= P3b bổ sung =================
import pickle
NEWD = "descriptive (P3b, from P2 tables)"; PH = "post hoc, not pre-specified (P3b)"
E1d = pd.read_csv(P2 / "e1_v1_by_system.csv", comment="#"); OKd = E1d[E1d.status == "OK"].copy()
spf = OKd.spf_rep_v1.to_numpy(); med = float(np.median(spf)); q1, q3 = np.percentile(spf, [25, 75])
put("spfMed", med, 2, "P2/e1_v1_by_system.csv", "median(spf_rep_v1|OK)", NEWD); put("spfQone", q1, 2, "P2/e1_v1_by_system.csv", "p25", NEWD)
put("spfQthree", q3, 2, "P2/e1_v1_by_system.csv", "p75", NEWD); put("spfIqr", q3 - q1, 2, "P2/e1_v1_by_system.csv", "p75-p25", NEWD)
put("spfMin", spf.min(), 2, "P2/e1_v1_by_system.csv", "min", NEWD); put("spfMax", spf.max(), 2, "P2/e1_v1_by_system.csv", "max", NEWD)
hwB = NUM["hwBpool"]["value"]
put("spfNnear", int(np.sum(np.abs(spf - med) <= hwB)), 0, "P2/e1_v1_by_system.csv + P2/e2_v1_summary.json", "count |spf-median| <= median U95_B (MID)", NEWD)
put("spfFracNear", float(np.mean(np.abs(spf - med) <= hwB)), 0, "P2/e1_v1_by_system.csv", "share |spf-median| <= median U95_B", NEWD, True)
edges = med + np.arange(-0.55, 0.551, 0.1); cnt, _ = np.histogram(spf, bins=edges)
pd.DataFrame({"bin_lo": edges[:-1], "bin_hi": edges[1:], "n_systems": cnt}).to_csv(P3 / "spf_distribution.csv", index=False)
put("spfBinCentral", int(cnt[len(cnt) // 2]), 0, "P3/spf_distribution.csv", "n in central 0.1 bin (median ± 0.05)", NEWD)
put("spfBinMax", int(cnt.max()), 0, "P3/spf_distribution.csv", "max n per 0.1 bin within median ± 0.55", NEWD)
put("spfBinPerHund", float(np.mean(cnt[3:8])), 0, "P3/spf_distribution.csv", "mean n per 0.1 bin within median ± 0.25", NEWD)
bc = OKd.brand.value_counts()
for b in ("Axioma", "Sontex", "Kamstrup"): put(f"nBrand{b}", int(bc.get(b, 0)), 0, "P2/e1_v1_by_system.csv", f"brand count {b}", DP)
put("nBrandOther", int(bc.get("Danfoss", 0) + bc.get("Sharky", 0)), 0, "P2/e1_v1_by_system.csv", "brand count Danfoss+Sharky", DP)
put("nUntested", int(len(OKd) - bc.get("Axioma", 0) - bc.get("Sontex", 0)), 0, "P2/e1_v1_by_system.csv", "systems without bench-tested brand", DP)
put("domUthree", dm["U_dom_timemean"]["median"], 3, "P2/e2_v1_summary.json", "domoney.U_dom_timemean.median", DP)
put("domAthree", dm["hw_layerA_MC_elec1pct"]["median"], 3, "P2/e2_v1_summary.json", "domoney.hw_layerA_MC_elec1pct.median", DP)
put("domRatioThree", dm["ratio_layerA_over_Udom_timemean_median"], 3, "P2/e2_v1_summary.json", "domoney.ratio_layerA_over_Udom_timemean_median (median of per-system ratios)", DP)
put("HfourBbreR", NUM["HfourBbre"]["value"], -1, "P2/m1_v1_resolvability.json", "round(H4 BRE-only, 5 %)", CF); NUM["HfourBbreR"]["text"] = str(int(5 * round(100 * NUM["HfourBbre"]["value"] / 5)))
put("HfourBpoolR", NUM["HfourBpool"]["value"], -1, "P2/m1_v1_resolvability.json", "round(H4 pooled, 5 %)", CF); NUM["HfourBpoolR"]["text"] = str(int(5 * round(100 * NUM["HfourBpool"]["value"] / 5)))
for k in ("HfourBbreR", "HfourBpoolR"): TRACE[[t[0] for t in TRACE].index(k)] = (k, NUM[k]["text"], NUM[k]["key"], NUM[k]["src"], NUM[k]["label"])
# hậu nghiệm 163 hệ
ph = J(P3 / "posthoc_tested_brands.json")
put("phN", ph["n_systems"], 0, "P3/posthoc_tested_brands.json", "n_systems", PH); put("phRank", ph["rank_width95_median"], 0, "P3/posthoc_tested_brands.json", "rank_width95_median", PH)
put("phFrac", ph["rank_width95_median_frac_N"], 1, "P3/posthoc_tested_brands.json", "rank_width95_median_frac_N", PH, True)
put("phFracLo", ph["H3_ci95"][0], 1, "P3/posthoc_tested_brands.json", "H3_ci95[0]", PH, True); put("phFracHi", ph["H3_ci95"][1], 1, "P3/posthoc_tested_brands.json", "H3_ci95[1]", PH, True)
put("phUnres", ph["frac_pairs_unresolvable"], 1, "P3/posthoc_tested_brands.json", "frac_pairs_unresolvable", PH, True)
# tham số lớp B đóng băng (P1) — cho bảng
for v, nmv in (("pooled", "Pool"), ("oem", "Oem"), ("bre", "Bre")):
    vv = mod["variants"][v]
    put(f"nPts{nmv}", vv["n_points"], 0, "P1/e2_layerB_model.json", f"variants.{v}.n_points", DP); put(f"nMet{nmv}", vv["n_meters"], 0, "P1/e2_layerB_model.json", f"variants.{v}.n_meters", DP)
# ví dụ làm việc: hệ có SPF gần trung vị nhất (id ẩn)
A2 = pickle.load(open(r"D:\NEW60\_data\N08\p2_agg.pkl", "rb"))
OKd["dist"] = (OKd.spf_rep_v1 - med).abs(); ex = OKd.sort_values(["dist", "id"]).iloc[0]; sid = int(ex.id)
LA = pd.read_csv(P2 / "e2_v1_layerA.csv", comment="#"); LA = LA[(LA.id == sid) & (LA.elec == "MID2_lt5")].iloc[0]
LB = pd.read_csv(P2 / "e2_v1_layerB.csv", comment="#"); LB = LB[(LB.id == sid) & (LB.variant == "pooled") & (LB.elec == "MID2_lt5")].iloc[0]
RI = pd.read_csv(P2 / "m1_v1_rank_intervals.csv", comment="#"); RI = RI[(RI.id == sid) & (RI.layer == "B_pooled")].iloc[0]
Ab = A2[sid]["A"]["std"]["Abar"]; WX = "worked example (system closest to median SPF; id withheld)"
for nm, v, nd, src, key in (("wkSpf", ex.spf_rep_v1, 2, "P2/e1_v1_by_system.csv", "spf_rep_v1"), ("wkdTw", ex.dT_w, 2, "P2/e1_v1_by_system.csv", "dT_w"),
                            ("wkdTtm", ex.dT_tm_platform, 2, "P2/e1_v1_by_system.csv", "dT_tm_platform"), ("wkLtThree", 100 * ex.frac_lt3K, 1, "P2/e1_v1_by_system.csv", "frac_lt3K*100"),
                            ("wkAc", Ab[0], 2, "_data/N08/p2_agg.pkl", "A.std.Abar[c]"), ("wkAt", Ab[1], 2, "_data/N08/p2_agg.pkl", "A.std.Abar[t]"),
                            ("wkAf", Ab[2], 2, "_data/N08/p2_agg.pkl", "A.std.Abar[f]"), ("wkAsum", Ab.sum(), 2, "_data/N08/p2_agg.pkl", "sum Abar"),
                            ("wkW", A2[sid]["W_cov"], 3, "_data/N08/p2_agg.pkl", "W_cov (1/K)"), ("wkHwA", LA.halfwidth95_layerA, 2, "P2/e2_v1_layerA.csv", "halfwidth95_layerA (MID)"),
                            ("wkHwB", LB.U95_B_halfwidth, 2, "P2/e2_v1_layerB.csv", "U95_B_halfwidth (pooled, MID)"), ("wkBias", LB.bias_expected, 2, "P2/e2_v1_layerB.csv", "bias_expected"),
                            ("wkRank", RI.rank_nominal, 0, "P2/m1_v1_rank_intervals.csv", "rank_nominal"), ("wkRankLo", RI.rank_lo95, 0, "P2/m1_v1_rank_intervals.csv", "rank_lo95"),
                            ("wkRankHi", RI.rank_hi95, 0, "P2/m1_v1_rank_intervals.csv", "rank_hi95")):
    put(nm, v, nd, src, key + f" [id {sid}]", WX)
put("wkBrand", 0, -1, "P2/e1_v1_by_system.csv", f"brand [id {sid}]", WX); NUM["wkBrand"]["text"] = str(ex.brand); TRACE[-1] = ("wkBrand", str(ex.brand), f"brand [id {sid}]", "P2/e1_v1_by_system.csv", WX)
put("wkAsumLegal", 0, -1, "_data/N08/p2_agg.pkl", "SPF*sum(Abar)/100", WX); NUM["wkAsumLegal"]["text"] = f"{ex.spf_rep_v1 * Ab.sum() / 100:.2f}"
TRACE[-1] = ("wkAsumLegal", NUM["wkAsumLegal"]["text"], "SPF*sum(Abar)/100", "_data/N08/p2_agg.pkl", WX)
PRC = "procedure (log)"
pre2 = (P2 / "PREREG_P2_N08.sha256").read_text(encoding="utf-8").split(); pre3 = (P3 / "PREREG_M2_DRIFT_N08.sha256").read_text(encoding="utf-8").split()
for nm, txt, src, key in (("preTime", pre2[2][11:19], "P2/PREREG_P2_N08.sha256", "hash time (UTC+7)"), ("preDate", "1 December 2026", "P2/PREREG_P2_N08.sha256", "hash date"),
                          ("preHash", pre2[0][:12], "P2/PREREG_P2_N08.sha256", "sha256 prefix"),
                          ("firstReq", fs["first_request_after_prereg"][11:19], "P2/fetch_v1_summary.json", "first_request_after_prereg (UTC+7)"),
                          ("driftTime", pre3[2][11:19], "P3/PREREG_M2_DRIFT_N08.sha256", "hash time (UTC+7)"), ("driftHash", pre3[0][:12], "P3/PREREG_M2_DRIFT_N08.sha256", "sha256 prefix")):
    put(nm, 0, -1, src, key, PRC); NUM[nm]["text"] = txt; TRACE[-1] = (nm, txt, key, src, PRC)
put("cQuarter", 0.25, 2, "P1/DESIGN_P1_N08.md §4 (G1 threshold)", "SPF half-width threshold", DC)
put("cSpfBin", 0.1, 1, "P3/spf_distribution.csv", "SPF bin width", NEWD)
put("lowItrLo", ll["pf0.8_ltItr"]["ci95"][0], 1, "P2/e2_v1_summary.json", "elec_lowload.pf0.8_ltItr.ci95[0]", DP, True)
put("lowItrHi", ll["pf0.8_ltItr"]["ci95"][1], 1, "P2/e2_v1_summary.json", "elec_lowload.pf0.8_ltItr.ci95[1]", DP, True)
put("covResAbs", abs(r10["reg_frac_covered"]["median_diff_5m_minus_10s"]), 1, "P2/e1_v1_resolution_summary.json", "|reg_frac_covered.median_diff|", DP, True)
put("resdTwAbs",abs(r10["dT_w"]["median_diff_5m_minus_10s"]), 2, "P2/e1_v1_resolution_summary.json", "|dT_w.median_diff_5m_minus_10s|", DP)
put("nTestRun", 12,0, "P2/P2_REPORT_N08.md §5", "systems in post-hash code test run", PRC)
put("dTwMinusRunLo", hd["median_diff_ci95_running"][0], 2, "P2/e1_v1_summary.json", "H1_descriptive.median_diff_ci95_running[0]", DP)
put("dTwMinusRunHi", hd["median_diff_ci95_running"][1], 2, "P2/e1_v1_summary.json", "H1_descriptive.median_diff_ci95_running[1]", DP)
put("mtwoRhoExpThree",m2["B_pooled"]["spearman_expected_measurement_only_median"], 4, "P2/m2_summary.json", "B_pooled.spearman_expected_measurement_only_median", PS)

# ================= P3c: phép kiểm sau phản biện (post-review, exploratory) =================
PR_ = "post-review, exploratory (P3c)"
def RJ(n): return J(P3 / f"postreview_{n}.json")
e1r, e2r, e3r, e4r, e5r, e6r, e7r, e8r, e9r, e10r = (RJ(f"E{i}") for i in range(1, 11))
for k, nm in (("f0.0", "Zero"), ("f0.5", "Half"), ("f1.0", "Full")):
    put(f"eOneHw{nm}", e1r[k]["median_halfwidth"], 2, "P3/postreview_E1.json", f"{k}.median_halfwidth", PR_)
    put(f"eOneRank{nm}", e1r[k]["rank_width_median"], 0, "P3/postreview_E1.json", f"{k}.rank_width_median", PR_)
    put(f"eOneFrac{nm}", e1r[k]["rank_width_frac"], 1, "P3/postreview_E1.json", f"{k}.rank_width_frac", PR_, True)
    put(f"eOneUnres{nm}", e1r[k]["unresolvable"], 1, "P3/postreview_E1.json", f"{k}.unresolvable", PR_, True)
put("eOneChange", e1r["halfwidth_change_f1_vs_f0_pct"], 0, "P3/postreview_E1.json", "halfwidth_change_f1_vs_f0_pct", PR_)
put("sigmaE", e1r["sigma_e_pooled_point"], 2, "P1/e2_layerB_model.json", "variants.pooled.estimate.sigma_e", DP)
for k, nm in (("frac_heat_in_union", "eTwoUnion"), ("frac_heat_in_OEM_box", "eTwoOem"), ("frac_heat_in_BRE_box", "eTwoBre"), ("frac_heat_flow_unknown", "eTwoUnknown"),
              ("frac_lt3K_heat_in_OEM_box", "eTwoLtThreeOem"), ("old_definition_covered_fleet", "eTwoOld")):
    put(nm, e2r[k], 1, "P3/postreview_E2.json", k, PR_, True)
put("eTwoOutside", 1 - e2r["frac_heat_in_union"], 0, "P3/postreview_E2.json", "1-frac_heat_in_union", PR_, True)
for lay, nm in (("B_pooled", "B"), ("A", "A")):
    x = e3r[lay]
    put(f"eThreeFleet{nm}", x["in_fleet_rank_width_median_new_frac"], 1, "P3/postreview_E3.json", f"{lay}.in_fleet_rank_width_median_new_frac", PR_, True)
    put(f"eThreeFleetUnres{nm}", x["in_fleet_unresolvable_pairs_with_new"], 1, "P3/postreview_E3.json", f"{lay}.in_fleet_unresolvable_pairs_with_new", PR_, True)
    put(f"eThreeWithin{nm}", x["within31_rank_width_frac"], 1, "P3/postreview_E3.json", f"{lay}.within31_rank_width_frac", PR_, True)
    put(f"eThreeWithinUnres{nm}", x["within31_unresolvable"], 1, "P3/postreview_E3.json", f"{lay}.within31_unresolvable", PR_, True)
for lay, nm in (("B_pooled", "B"), ("A", "A")):
    for k, kn in (("n5_same", "SameFive"), ("n20_same", "SameTwenty"), ("n40_same", "SameForty"), ("n5_diff", "DiffFive"), ("n20_diff", "DiffTwenty"), ("n50_diff", "DiffFifty")):
        put(f"eFour{nm}{kn}", e4r[lay][k], 2, "P3/postreview_E4.json", f"{lay}.{k}", PR_)
for lay, nm in (("B_pooled", "B"), ("B_oem", "Oem"), ("B_bre", "Bre"), ("A", "A")):
    for k, kn in (("same_brand", "Same"), ("diff_brand", "Diff"), ("Axioma_Sontex_pair", "AxSo"), ("pair_with_untested", "Untested")):
        put(f"eFive{nm}{kn}", e5r[lay][k]["h95_no_bias_median"], 2, "P3/postreview_E5.json", f"{lay}.{k}.h95_no_bias_median", PR_)
        put(f"eFive{nm}{kn}Bias", e5r[lay][k]["d95_with_bias_median"], 2, "P3/postreview_E5.json", f"{lay}.{k}.d95_with_bias_median", PR_)
for lay, nm in (("B_pooled", "B"), ("B_oem", "Oem"), ("B_bre", "Bre"), ("A", "A")):
    put(f"eSix{nm}", e6r[lay], 0, "P3/postreview_E6.json", lay, PR_, True)
put("eSevenOne", e7r["B_pooled_direct"]["1000"], 0, "P3/postreview_E7.json", "B_pooled_direct.1000", PR_)
put("eSevenTwo", e7r["B_pooled_direct"]["2000"], 0, "P3/postreview_E7.json", "B_pooled_direct.2000", PR_)
put("eSevenEight", e7r["B_pooled_direct"]["8000"], 0, "P3/postreview_E7.json", "B_pooled_direct.8000", PR_)
put("eEightB", e8r["B_pooled_elec_50pct_common"]["rank_width_median"], 0, "P3/postreview_E8.json", "B_pooled_elec_50pct_common.rank_width_median", PR_)
put("eEightBFrac", e8r["B_pooled_elec_50pct_common"]["rank_width_frac"], 1, "P3/postreview_E8.json", "...rank_width_frac", PR_, True)
put("eEightA", e8r["A_50pct_common_within_brand"]["rank_width_median"], 0, "P3/postreview_E8.json", "A_50pct_common_within_brand.rank_width_median", PR_)
put("eEightAFrac", e8r["A_50pct_common_within_brand"]["rank_width_frac"], 1, "P3/postreview_E8.json", "...rank_width_frac", PR_, True)
put("eNineMed", e9r["median"], 2, "P3/postreview_E9.json", "median", PR_); put("eNineQone", e9r["q25_q75"][0], 2, "P3/postreview_E9.json", "q25", PR_)
put("eNineQthree", e9r["q25_q75"][1], 2, "P3/postreview_E9.json", "q75", PR_); put("eNinePfive", e9r["p5_p95"][0], 2, "P3/postreview_E9.json", "p5", PR_)
put("eNinePninetyfive", e9r["p5_p95"][1], 2, "P3/postreview_E9.json", "p95", PR_); put("eNineSd", e9r["sd"], 2, "P3/postreview_E9.json", "sd", PR_)
put("eNineGt", e9r["frac_abs_gt_0.10"], 0, "P3/postreview_E9.json", "frac_abs_gt_0.10", PR_, True)
put("eNineRhoDefrost", e9r["spearman_with"]["neg_heat_ratio_on100"], 2, "P3/postreview_E9.json", "spearman_with.neg_heat_ratio_on100", PR_)
put("eNineRank", e9r["rank_width_median_series"], 0, "P3/postreview_E9.json", "rank_width_median_series", PR_)
put("eNineRankRho", e9r["spearman_rank_platform_vs_series"], 2, "P3/postreview_E9.json", "spearman_rank_platform_vs_series", PR_)
rg10 = e10r["range"]
for k, nm in (("median_halfwidth_point", "Hw"), ("beta", "Beta"), ("mu_Axioma", "MuAx"), ("mu_Sontex", "MuSo"), ("sigma_m", "Sm")):
    put(f"eTen{nm}Lo", rg10[k][0], 2, "P3/postreview_E10.json", f"range.{k}[0]", PR_); put(f"eTen{nm}Hi", rg10[k][1], 2, "P3/postreview_E10.json", f"range.{k}[1]", PR_)
put("eTenHwFull", e10r["full_point"]["median_halfwidth_point"], 2, "P3/postreview_E10.json", "full_point.median_halfwidth_point", PR_)
# phép dẫn lệch Axioma (ý 19)
Bt = np.load(r"D:\NEW60\_data\N08\p1_layerB_boot.npz")["pooled"]
put("muAxBootMean", Bt[:, 0].mean(), 2, "_data/N08/p1_layerB_boot.npz", "mean(pooled[:,0])", DP)
LBa = pd.read_csv(P2 / "e2_v1_layerB.csv", comment="#"); LBa = LBa[(LBa.variant == "pooled") & (LBa.elec == "MID2_lt5") & (LBa.brand == "Axioma")]
Wax, Sax = LBa.W.median(), LBa.spf_rep.median(); est = mod["variants"]["pooled"]["estimate"]; eqp = (est["mu"]["Axioma"] + est["beta"] * (Wax - .25)) / 100
put("axW", Wax, 2, "P2/e2_v1_layerB.csv", "median W (Axioma)", DP); put("axSpf", Sax, 2, "P2/e2_v1_layerB.csv", "median spf (Axioma)", DP)
put("axBiasPoint", Sax / (1 + eqp) - Sax, 2, "P1/e2_layerB_model.json + P2/e2_v1_layerB.csv", "SPF/(1+e_Q,point)-SPF at median W, SPF", DP)
put("axEqPoint", -100 * eqp, 1, "P1/e2_layerB_model.json", "-(mu_Ax + beta(W-1/4)) %", DP)
put("hwBpoolThree", NUM["hwBpool"]["value"], 3, "P2/e2_v1_summary.json", "layerB_pooled_MID2_lt5.median_U95_B (3 d.p.)", DP)
mt = pd.read_csv(P2 / "e2_v1_elec_bands.csv", comment="#"); put("nSdm", int(mt.electric_meter.astype(str).str.contains("SDM120").sum()), 0, "P2/e2_v1_elec_bands.csv", "count electric_meter contains SDM120", DP)
put("nNotSdm", int((~mt.electric_meter.astype(str).str.contains("SDM120")).sum()), 0, "P2/e2_v1_elec_bands.csv", "count other meters", DP)
put("dSameA", L["A"]["min_resolvable_dSPF_median_same_brand"], 2, "P2/m1_v1_resolvability.json", "layers[A].min_resolvable_dSPF_median_same_brand", DP)
put("dDiffA", L["A"]["min_resolvable_dSPF_median_diff_brand"], 2, "P2/m1_v1_resolvability.json", "layers[A].min_resolvable_dSPF_median_diff_brand", DP)
put("dSameBre", L["B_bre"]["min_resolvable_dSPF_median_same_brand"], 2, "P2/m1_v1_resolvability.json", "layers[B_bre].min_resolvable_dSPF_median_same_brand", DP)
put("dDiffBre", L["B_bre"]["min_resolvable_dSPF_median_diff_brand"], 2, "P2/m1_v1_resolvability.json", "layers[B_bre].min_resolvable_dSPF_median_diff_brand", DP)
for nm, v in (("cNear", 10), ("cDrawsLo", 1000), ("cDrawsHi", 8000), ("cHalfPct", 50), ("cFullPct", 100), ("cGfive", 5), ("cGtwenty", 20), ("cGfifty", 50)):
    put(nm, v, 0, "P3/POSTREVIEW_PLAN_N08.md", "design constant (post-review plan)", PR_)
for nm, txt in (("wExp", "December 2025 to November 2026"), ("wAna", "December 2024 to November 2025")):
    put(nm, 0, -1, "P2/PREREG_P2_N08.md §1", "data window", DC); NUM[nm]["text"] = txt; TRACE[-1] = (nm, txt, "data window", "P2/PREREG_P2_N08.md §1", DC)
put("nResWeeks", 120,0,"P2/PREREG_P2_N08.md §7", "planned system-weeks (30 × 4)", DP)

json.dump(NUM, open(P3 / "numbers.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
with open(P3 / "paper" / "numbers.tex", "w", encoding="utf-8") as f:
    f.write("% Sinh tự động bởi code/p3_numbers.py — không sửa tay\n")
    for k, v in NUM.items(): f.write(f"\\newcommand{{\\{k}}}{{{v['text']}}}\n")
with open(P3 / "NUMBER_TRACE.md", "w", encoding="utf-8") as f:
    f.write("# NUMBER TRACE — macro ↔ khoá ↔ file nguồn ↔ nhãn (sinh bởi code/p3_numbers.py)\n\n| Macro | Giá trị | Khoá | File | Nhãn |\n|---|---|---|---|---|\n")
    for r in TRACE: f.write("| `\\" + r[0] + "` | " + " | ".join(str(x) for x in r[1:]) + " |\n")
print(len(NUM), "macros")

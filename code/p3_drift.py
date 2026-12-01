"""P3 Việc 1: độ nhạy drift cho M2 theo P3/PREREG_M2_DRIFT_N08.md (băm 09:37:40). Không gọi mạng.
Tái lập draws của code/p2_mc.py::run_M2 (luồng gốc default_rng(20261130+300)); biến drift rút từ luồng riêng default_rng(20261201+k).
Đầu ra: P3/m2_drift_sensitivity.csv, P3/m2_drift_breakeven.csv, P3/m2_drift_summary.json, P3/m2_d6_zero_load.csv, P3/figs/fig7_drift.pdf (+csv)."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import spearmanr
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0, str(Path(__file__).resolve().parent))
import p2_mc as M                     # nạp đội hệ V1 + hàm P1 (không ghi file khi import)
from p2_agg import load_v1
from b3_compute import load as load_s0, BINS
P = M.P
ROOT = Path(__file__).resolve().parent.parent; P2 = ROOT / "P2"; P3 = ROOT / "P3"; FIG = P3 / "figs"
HDR = "# P3 — độ nhạy drift cho M2 (pre-specified sensitivity, ghi sau khi biết kết quả M2 chính); PREREG_M2_DRIFT_N08.md\n"
M2REF = json.load(open(P2 / "m2_summary.json", encoding="utf-8"))
OBS_ABS = M2REF["median_abs_dSPF_observed"]; VARIANTS = ("A_T1", "A_T2", "B_pooled")
BETWEEN = {v: M2REF[v]["median_d95_between"] for v in VARIANTS}

# ---- dữ liệu cặp (y như run_M2) ----
IDS2, AGG2, AGG_S0, EL_S0, EL2, SPF, BRAND = M.IDS2, M.AGG2, M.AGG_S0, M.EL_S0, M.EL2, M.SPF, M.BRAND
pairs = [s for s in IDS2 if s in AGG_S0]; jj = np.array([IDS2.index(s) for s in pairs]); n_p = len(pairs)
S0spf = np.array([AGG_S0[s]["spf"] for s in pairs]); V1spf = SPF[jj]
Ab = {y: np.array([(AGG_S0 if y == "S0" else AGG2)[s]["A"]["std"]["Abar"] for s in pairs]) for y in ("S0", "V1")}
sdd = {y: np.sqrt((0.25 * ((np.array([(AGG_S0 if y == "S0" else AGG2)[s]["A"]["std"]["w_day"] for s in pairs]) ** 2).sum(2)) * P.var_u("rect")).sum(1))
       for y in ("S0", "V1")}
Wy = {"S0": np.array([AGG_S0[s]["W_cov"] if np.isfinite(AGG_S0[s]["W_cov"]) else AGG_S0[s]["W_all"] for s in pairs]), "V1": P.W[jj]}
sh = {"S0": EL_S0.loc[pairs, [f"pf0.8_energy_{b}" for b in ("ltImin", "Imin_Itr", "geItr")]].to_numpy(),
      "V1": EL2.loc[pairs, [f"pf0.8_energy_{b}" for b in ("ltImin", "Imin_Itr", "geItr")]].to_numpy()}
aE = np.array(P.ESCEN["MID2_lt5"][:3], dtype=float); br = BRAND[jj]
dSPF = S0spf - V1spf; tmid = (S0spf + V1spf) / 2


def wbin(sid):
    """W_s^bin = Σ_b (E_b/E)/max(c_b, 0,5) trên bước chạy V1 (PREREG drift §2, D1)."""
    df, _ = load_v1(int(sid)); heat, elec = df.heatpump_heat.to_numpy(), df.heatpump_elec.to_numpy()
    dT = (df.heatpump_flowT - df.heatpump_returnT).to_numpy()
    valid = np.isfinite(df[["heatpump_flowT", "heatpump_returnT", "heatpump_heat"]].to_numpy()).all(1)
    run = valid & (heat > 0) & np.isfinite(elec) & (elec > 0); E = heat[run] * 300 / 3.6e6
    h, _ = np.histogram(np.clip(dT[run], BINS[0], BINS[-1] - 1e-9), bins=BINS, weights=E)
    c = (BINS[:-1] + BINS[1:]) / 2
    return float(np.sum(h / h.sum() / np.maximum(c, 0.5)))


WBIN = np.array([wbin(s) for s in pairs])


def draws(rng, rd, variant, n, dr):
    """= p2_mc.run_M2.draws (cùng thứ tự gọi rng) + drift năm V1 từ rd. dr: dict d (K), q (%), e (%), p (phân số thay meter)."""
    eps = P.u(rng, "rect", (n, n_p, 3))
    eE = {y: (eps * (sh[y] * aE)[None]).sum(2) / 100 for y in ("S0", "V1")}
    if variant in ("A_T1", "A_T2"):
        uk = P.u(rng, "rect", (n, n_p, 3)); f = 1.0 if variant == "A_T1" else 0.5
        eQ = {y: f * (uk * Ab[y][None]).sum(2) / 100 for y in ("S0", "V1")}
        if variant == "A_T2":
            for y in ("S0", "V1"): eQ[y] = eQ[y] + rng.standard_normal((n, n_p)) * sdd[y][None] / 100
        if dr.get("p", 0) > 0:                                            # D4: u_k mới cho năm V1
            rep = rd.random((n, n_p)) < dr["p"]; un = P.u(rd, "rect", (n, n_p, 3))
            eQ["V1"] = eQ["V1"] + rep * f * ((un - uk) * Ab["V1"][None]).sum(2) / 100
    else:
        mu, beta, sm, pm, ps = P.theta_draws(rng, "pooled", n); MU = np.empty((n, n_p))
        pooled = {b: pm + ps * rng.standard_normal(n) for b in ("Kamstrup", "Danfoss", "Sharky", "Other")}
        for k, b in enumerate(br): MU[:, k] = mu[b] if b in mu else pooled[b]
        m = sm[:, None] * rng.standard_normal((n, n_p))
        eQ = {y: (MU + beta[:, None] * (Wy[y][None] - .25) + m) / 100 for y in ("S0", "V1")}
        if dr.get("p", 0) > 0:                                            # D4: m_s mới
            rep = rd.random((n, n_p)) < dr["p"]; mn = sm[:, None] * rd.standard_normal((n, n_p))
            eQ["V1"] = eQ["V1"] + rep * (mn - m) / 100
    if dr.get("d", 0) > 0: eQ["V1"] = eQ["V1"] + rd.uniform(-dr["d"], dr["d"], (n, n_p)) * WBIN[None]
    if dr.get("q", 0) > 0: eQ["V1"] = eQ["V1"] + rd.uniform(-dr["q"], dr["q"], (n, n_p)) / 100
    if dr.get("e", 0) > 0: eE["V1"] = eE["V1"] + rd.uniform(-dr["e"], dr["e"], (n, n_p)) / 100
    return eQ, eE


def run_scenario(k, dr, spearman=True):
    rng = np.random.default_rng(20261130 + 300); rd = np.random.default_rng(20261201 + k); out = {}
    for v in VARIANTS:
        eQ, eE = draws(rng, rd, v, 4000, dr)
        err = (S0spf * (1 + eE["S0"]) / (1 + eQ["S0"]) - S0spf) - (V1spf * (1 + eE["V1"]) / (1 + eQ["V1"]) - V1spf)
        lo, med, hi = np.percentile(err, [2.5, 50, 97.5], axis=0); d95w = (hi - lo) / 2 + np.abs(med)
        resolv = ((dSPF + lo) > 0) | ((dSPF + hi) < 0)
        eQ2, eE2 = draws(rng, rd, v, 1000, dr)
        r = {"median_d95_within": float(np.median(d95w)), "median_d95_between": BETWEEN[v], "ratio_within_over_between": float(np.median(d95w) / BETWEEN[v]),
             "frac_sys_change_resolvable": float(resolv.mean())}
        if spearman:
            rho = np.array([spearmanr(tmid * (1 + eQ2["S0"][i]) / (1 + eE2["S0"][i]), tmid * (1 + eQ2["V1"][i]) / (1 + eE2["V1"][i])).statistic for i in range(1000)])
            r["spearman_expected_median"] = float(np.median(rho)); r["spearman_expected_ci95"] = np.percentile(rho, [2.5, 97.5]).tolist()
        out[v] = r
    return out


SCEN = [("D0_none", {}), ("D1_dT_0.05K", {"d": .05}), ("D1_dT_0.10K", {"d": .10}), ("D1_dT_0.20K", {"d": .20}),
        ("D2_flow_1pct", {"q": 1}), ("D2_flow_2pct", {"q": 2}), ("D3_elec_0.5pct", {"e": .5}), ("D3_elec_1pct", {"e": 1}),
        ("D4_replace_5pct", {"p": .05}), ("D4_replace_10pct", {"p": .10}), ("D4_replace_20pct", {"p": .20}),
        ("D5_combined", {"d": .10, "q": 1, "e": .5, "p": .10})]


def d6():
    rows = []
    for s in pairs:
        r = {"id": s}
        for y, ld in (("S0", lambda i: load_s0(int(i))), ("V1", lambda i: load_v1(int(i))[0])):
            df = ld(s); el = df.heatpump_elec.to_numpy(); q = df.heatpump_flowrate.to_numpy()
            dT = (df.heatpump_flowT - df.heatpump_returnT).to_numpy()
            low = np.isfinite(el) & (el < 100)
            prior = pd.Series(low.astype(int)).rolling(7, min_periods=7).sum().to_numpy() == 7   # bước hiện tại + 6 bước trước
            m = prior & np.isfinite(q) & (q > 0) & np.isfinite(dT)
            r[f"n_{y}"] = int(m.sum()); r[f"dT0_{y}"] = float(np.median(dT[m])) if m.sum() >= 50 else np.nan
        r["diff_S0_minus_V1"] = r["dT0_S0"] - r["dT0_V1"]; rows.append(r)
    D = pd.DataFrame(rows)
    with open(P3 / "m2_d6_zero_load.csv", "w", encoding="utf-8", newline="") as f:
        f.write("# P3 D6 — KHÁM PHÁ: ΔT trung vị ở tải không (bơm chạy, elec < 100 W, sau ≥ 30 phút nghỉ); cận trên thô của trôi cảm biến, không phải drift thuần\n"); D.to_csv(f, index=False)
    a = D.diff_S0_minus_V1.abs().dropna()
    return {"n_both_years": int(len(a)), "median_abs_diff_K": float(a.median()), "p90_abs_diff_K": float(a.quantile(.9)),
            "frac_gt_0.05K": float((a > .05).mean()), "frac_gt_0.10K": float((a > .10).mean()), "frac_gt_0.20K": float((a > .20).mean()),
            "median_dT0_S0": float(D.dT0_S0.median()), "median_dT0_V1": float(D.dT0_V1.median()), "label": "exploratory; crude upper bound, not pure drift"}


if __name__ == "__main__":
    rows, summ = [], {"n_pairs": n_p, "observed_median_abs_dSPF": OBS_ABS, "WBIN_median_perK": float(np.median(WBIN))}
    for k, (name, dr) in enumerate(SCEN):
        o = run_scenario(k, dr)
        for v, r in o.items(): rows.append({"scenario": name, "variant": v, **{kk: vv for kk, vv in r.items() if kk != "spearman_expected_ci95"},
                                            "spearman_ci_lo": r["spearman_expected_ci95"][0], "spearman_ci_hi": r["spearman_expected_ci95"][1]})
        print(name, {v: round(o[v]["ratio_within_over_between"], 3) for v in o}, flush=True)
        if name == "D0_none":
            chk = {v: {kk: abs(o[v][kk] - M2REF[v][kk2]) for kk, kk2 in (("median_d95_within", "median_d95_within"), ("frac_sys_change_resolvable", "frac_sys_change_resolvable"),
                                                                        ("spearman_expected_median", "spearman_expected_measurement_only_median"))} for v in VARIANTS}
            summ["D0_reproduces_P2"] = {"max_abs_diff": max(x for d in chk.values() for x in d.values()), "detail": chk}
    S = pd.DataFrame(rows)
    with open(P3 / "m2_drift_sensitivity.csv", "w", encoding="utf-8", newline="") as f: f.write(HDR); S.to_csv(f, index=False)
    grid = np.round(np.arange(0, 0.501, 0.01), 2); G = []
    for i, d in enumerate(grid):
        o = run_scenario(1000 + i, {"d": d}, spearman=False)
        for v in VARIANTS: G.append({"d_K": d, "variant": v, "median_d95_within": o[v]["median_d95_within"]})
    G = pd.DataFrame(G)
    with open(P3 / "m2_drift_breakeven.csv", "w", encoding="utf-8", newline="") as f: f.write(HDR); G.to_csv(f, index=False)
    be = {}
    for v in VARIANTS:
        g = G[G.variant == v].sort_values("d_K")
        f1 = g[g.median_d95_within >= OBS_ABS]; f2 = g[g.median_d95_within >= BETWEEN[v]]
        be[v] = {"d_K_within_eq_observed_abs_dSPF": float(f1.d_K.iloc[0]) if len(f1) else "> 0.50",
                 "d_K_within_eq_between": float(f2.d_K.iloc[0]) if len(f2) else "> 0.50"}
    summ["breakeven"] = be
    r5 = S[(S.scenario == "D5_combined") & (S.variant == "B_pooled")].iloc[0]
    summ["placement_rule"] = {"ratio_D5_B_pooled": float(r5.ratio_within_over_between), "threshold": 0.5,
                              "decision": "M2 ở §4.4, nhắc trong abstract ở dạng điều kiện" if r5.ratio_within_over_between < 0.5 else "M2 xuống Discussion, không vào abstract/highlights"}
    summ["D6"] = d6()
    json.dump(summ, open(P3 / "m2_drift_summary.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False, default=str)
    # hình 7
    G.to_csv(FIG / "fig7_drift.csv", index=False)
    fig, ax = plt.subplots(figsize=(5.6, 3.6)); col = {"A_T1": "#1f5fa8", "A_T2": "#7f7f7f", "B_pooled": "#2e8b57"}
    for v in VARIANTS:
        g = G[G.variant == v]; ax.plot(g.d_K, g.median_d95_within, color=col[v], lw=1.3, label=f"within system, layer {v.replace('_', ' ')}")
        ax.axhline(BETWEEN[v], color=col[v], lw=.7, ls=":")
    ax.axhline(OBS_ABS, color="k", lw=.9, ls="--", label=f"median |observed ΔSPF| = {OBS_ABS:.3f}")
    ax.set_xlabel("Temperature-pair drift bound d (K), δ ~ U(−d, d)"); ax.set_ylabel("Median d95 of ΔSPF measurement error")
    ax.text(0.01, BETWEEN["B_pooled"] + .004, "between systems (dotted)", fontsize=7)
    ax.legend(fontsize=7, loc="upper left"); fig.tight_layout(); fig.savefig(FIG / "fig7_drift.pdf"); fig.savefig(FIG / "fig7_drift.png", dpi=160); plt.close(fig)
    print(json.dumps(summ, indent=1, ensure_ascii=False, default=str))

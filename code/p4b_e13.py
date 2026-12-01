"""P4b Việc 1 — E13: quan hệ khoảng hạng ≈ c·u_ns/s, theo P4/POSTREVIEW_PLAN3_N08.md (băm 13:19:45). Nhãn: post-review, exploratory.
Không gọi mạng. Đầu ra P4/postreview_E13.json, P4/postreview_E13_checks.csv, P4/figs/fig_e13_normalised.pdf (+csv)."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import gaussian_kde
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0, str(Path(__file__).resolve().parent))
import p2_mc as M
P = M.P; ROOT = Path(__file__).resolve().parent.parent; P1, P2, P3, P4, S0 = ROOT / "P1", ROOT / "P2", ROOT / "P3", ROOT / "P4", ROOT / "s0"
SPF, BRAND, N = M.SPF, M.BRAND, M.N


def s1(x): q1, q3 = np.percentile(x, [25, 75]); return (q3 - q1) / 1.349
def s2(x): return 1 / float(gaussian_kde(x)(np.median(x))[0])


def rankfrac(spf, u, Z):
    sig = u / (1.96 * np.median(spf)); X = spf * (1 + sig * Z)
    r = (-X).argsort(1).argsort(1) + 1; lo, hi = np.percentile(r, [2.5, 97.5], axis=0); return float(np.median(hi - lo)) / len(spf)


# (a) ước lượng c từ đường E12
C = pd.read_csv(P4 / "postreview_E12_curve.csv"); g = C[C.variant == "normal"].sort_values("u")
fit = {}
for nm, sf in (("s1_IQR", s1), ("s2_invdensity", s2)):
    s = sf(SPF); x = g.u.to_numpy() / s; y = g.rank_width_frac.to_numpy(); c = float((x * y).sum() / (x * x).sum())
    pred = c * x; r2 = 1 - ((y - pred) ** 2).sum() / ((y - y.mean()) ** 2).sum()
    fit[nm] = {"s": s, "c": c, "R2": float(r2), "max_rel_err_on_grid": float(np.max(np.abs(pred - y) / y)),
               "x5": 0.05 / c, "x10": 0.10 / c, "u5_this_fleet": 0.05 / c * s, "u10_this_fleet": 0.10 / c * s}
print(json.dumps(fit, indent=1), flush=True)
# (b) kiểm Monte Carlo
rng = np.random.default_rng(20261201 + 13); rows = []
R0 = pd.read_csv(S0 / "dt_energy_weighted_by_system.csv"); spf355 = R0[R0.status == "OK"].spf_site_H4.dropna().to_numpy()
sets = [("fleet203", SPF)] + [("exploratory355_seen", spf355)]
for n in (50, 100, 150):
    for k in range(200): sets.append((f"sub{n}", SPF[rng.choice(N, n, replace=False)]))
for name, spf in sets:
    Z = rng.standard_normal((1000, len(spf)))
    for u in (0.05, 0.10, 0.20):
        mc = rankfrac(spf, u, Z); row = {"set": name, "n": len(spf), "u": u, "mc_rank_frac": mc}
        for nm, sf in (("s1_IQR", s1), ("s2_invdensity", s2)):
            pr = fit[nm]["c"] * u / sf(spf); row[f"pred_{nm}"] = pr; row[f"relerr_{nm}"] = (pr - mc) / mc
        rows.append(row)
K = pd.DataFrame(rows); K.to_csv(P4 / "postreview_E13_checks.csv", index=False)
K["group"] = K.set.str.replace(r"\d+$", "", regex=True).where(~K.set.str.startswith("sub"), K.set)
chk = {}
for grp, gg in K.groupby("set" if False else K.set.where(~K.set.str.startswith("sub"), K.set)):
    pass
for grp in ["fleet203", "exploratory355_seen", "sub50", "sub100", "sub150"]:
    gg = K[K.set == grp]; chk[grp] = {nm: {"median": float(gg[f"relerr_{nm}"].median()), "p5": float(gg[f"relerr_{nm}"].quantile(.05)),
                                         "p95": float(gg[f"relerr_{nm}"].quantile(.95))} for nm in ("s1_IQR", "s2_invdensity")}
    chk[grp]["s1"] = float(s1(spf355) if grp.startswith("expl") else (s1(SPF) if grp == "fleet203" else np.nan))
print(json.dumps(chk, indent=1), flush=True)
# (c) tách kịch bản: u_ns với θ cố định ở ước lượng điểm, tham chiếu chung = 0
MOD = P.MOD; e1 = json.load(open(P3 / "postreview_E1.json", encoding="utf-8"))
m1 = {s["layer"]: s for s in json.load(open(P2 / "m1_v1_resolvability.json", encoding="utf-8"))["layers"]}
sens = pd.read_csv(P2 / "_sens_h3h4.csv", comment="#"); e2s = json.load(open(P2 / "e2_v1_summary.json", encoding="utf-8"))


def u_ns_B(variant, elec="MID2_lt5", f=0.0):
    r = np.random.default_rng(20261201 + 14); est = MOD["variants"][variant]["estimate"]; mu = est["mu"]; n = 4000
    vals = np.array(list(mu.values())); pm = vals.mean()
    MU = np.array([mu["BRE"] if variant == "bre" else (mu[b] if b in mu else pm) for b in BRAND])
    eq = (MU[None] + est["beta"] * (P.W[None] - .25) + est["sigma_m"] * r.standard_normal((n, N))) / 100
    if f > 0: eq = eq + np.sqrt(f) * MOD["variants"]["pooled"]["estimate"]["sigma_e"] * r.standard_normal((n, N)) / 100
    ee = P.elec_err(r, elec, "rect", n); X = SPF[None] * (1 + ee) / (1 + eq); q = np.percentile(X, [2.5, 97.5], axis=0)
    return float(np.median((q[1] - q[0]) / 2)), float(np.median(np.abs(np.median(X, 0) - SPF)))


g_s = lambda var, lay, col: float(sens[(sens.variant == var) & (sens.layer == lay)][col].iloc[0])
scen = {}
for name, (uns, full_hw, full_rank) in {
        "BRE-only": (u_ns_B("bre")[0], e2s["layerB_bre_MID2_lt5"]["median_U95_B"], m1["B_bre"]["H3_est"]),
        "OEM-only": (u_ns_B("oem")[0], e2s["layerB_oem_MID2_lt5"]["median_U95_B"], m1["B_oem"]["H3_est"]),
        "Pooled, electricity ±2 %": (u_ns_B("pooled")[0], e2s["layerB_pooled_MID2_lt5"]["median_U95_B"], m1["B_pooled"]["H3_est"]),
        "Pooled, electricity ±1 %": (u_ns_B("pooled", "IEC1_lt5")[0], e2s["layerB_pooled_E1_1pct"]["median_U95_B"], g_s("elec_IEC1_lt5", "B_pooled", "H3_est")),
        "Pooled, residual 50 % systematic": (u_ns_B("pooled", f=0.5)[0], e1["f0.5"]["median_halfwidth"], e1["f0.5"]["rank_width_frac"]),
        "Pooled, residual 100 % systematic": (u_ns_B("pooled", f=1.0)[0], e1["f1.0"]["median_halfwidth"], e1["f1.0"]["rank_width_frac"]),
        "Layer A": (e2s["layerA_MID2_lt5"]["median_hw"], e2s["layerA_MID2_lt5"]["median_hw"], m1["A"]["H3_est"]),
        "Layer A, in-service x2": (g_s("inservice_x2", "A", "median_hw95"), g_s("inservice_x2", "A", "median_hw95"), g_s("inservice_x2", "A", "H3_est"))}.items():
    pr = fit["s2_invdensity"]["c"] * uns / fit["s2_invdensity"]["s"]
    scen[name] = {"u_total": full_hw, "u_ns": uns, "shared_share_of_u": 1 - uns / full_hw, "full_model_rank_frac": full_rank,
                  "predicted_rank_frac": pr, "rel_err": (pr - full_rank) / full_rank}
print(json.dumps(scen, indent=1), flush=True)
out = {"label": "post-review, exploratory", "fit": fit, "checks": chk, "scenarios": scen,
       "note": "u_ns: θ fixed at point estimates, common reference shifts 0; layer A errors are independent between systems so u_ns = total"}
json.dump(out, open(P4 / "postreview_E13.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
# hình: trục chuẩn hoá u_ns/s2
s2v = fit["s2_invdensity"]["s"]; c2 = fit["s2_invdensity"]["c"]
fig, ax = plt.subplots(figsize=(6.4, 4.0)); xx = np.linspace(0, 0.45, 50)
ax.plot(xx, 100 * c2 * xx, "k-", lw=1, label=f"approximation, c = {c2:.2f}")
ax.plot(g.u / s2v, 100 * g.rank_width_frac, "o", ms=4, color="#1f5fa8", label="Monte Carlo, 203 systems")
s355 = s2(spf355); kk = K[K.set == "exploratory355_seen"]; ax.plot(kk.u / s355, 100 * kk.mc_rank_frac, "s", ms=4, color="#7f7f7f", label="Monte Carlo, 355 systems (other year)")
for n, mk in ((50, "^"), (150, "v")):
    kk = K[K.set == f"sub{n}"].groupby("u").mc_rank_frac.median(); ax.plot(kk.index / s2v, 100 * kk.values, mk, ms=4, color="#2e8b57", label=f"subsamples n = {n} (median)")
mk = {"BRE-only": "v", "OEM-only": "^", "Pooled, electricity ±2 %": "o", "Pooled, electricity ±1 %": "o", "Pooled, residual 50 % systematic": "D",
      "Pooled, residual 100 % systematic": "P", "Layer A": "s", "Layer A, in-service x2": "X"}
for k, v in scen.items():
    ax.errorbar(v["u_ns"] / s2v, 100 * v["full_model_rank_frac"], xerr=[[0], [(v["u_total"] - v["u_ns"]) / s2v]], fmt=mk[k], color="#c0504d", ms=6, capsize=2, lw=.8,
                mfc="none" if "±1" in k else "#c0504d")
    ax.annotate(k, (v["u_ns"] / s2v, 100 * v["full_model_rank_frac"]), fontsize=6.2, xytext=(4, -9), textcoords="offset points")
for p in (5, 10): ax.axhline(p, color="k", lw=.5, ls="-.")
ax.set_xlabel("Non-shared per-system error / SPF spread  (u_ns / s)", fontsize=9); ax.set_ylabel("Median 95 % rank interval (% of fleet)", fontsize=9)
ax.legend(fontsize=6.8, loc="upper left"); ax.set_xlim(0, None); ax.set_ylim(0, None); fig.tight_layout()
fig.savefig(P4 / "figs" / "fig_e13_normalised.pdf"); fig.savefig(P4 / "figs" / "fig_e13_normalised.png", dpi=150); plt.close(fig)
pd.DataFrame([{"scenario": k, **v} for k, v in scen.items()]).to_csv(P4 / "figs" / "fig_e13_normalised.csv", index=False)

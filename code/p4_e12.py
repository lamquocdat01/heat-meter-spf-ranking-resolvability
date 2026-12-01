"""P4 Việc 1 — E12: đường "sai số mỗi hệ → khoảng hạng" theo P4/POSTREVIEW_PLAN2_N08.md (băm 11:33:18). Nhãn: post-review, exploratory.
Không gọi mạng. Đầu ra P4/postreview_E12.json, P4/postreview_E12_curve.csv, P4/figs/fig8_error_to_rank.pdf (+csv)."""
import json
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
ROOT = Path(__file__).resolve().parent.parent; P2, P3, P4 = ROOT / "P2", ROOT / "P3", ROOT / "P4"; FIG = P4 / "figs"; FIG.mkdir(exist_ok=True)
E = pd.read_csv(P2 / "e1_v1_by_system.csv", comment="#"); E = E[E.status == "OK"].sort_values("id").reset_index(drop=True)
SPF = E.spf_rep_v1.to_numpy(); N = len(SPF); MED = float(np.median(SPF)); BR = E.brand.to_numpy()
US = [0.02, 0.05, 0.075, 0.10, 0.125, 0.15, 0.20, 0.25, 0.30, 0.40]; ND = 4000
Z = np.random.default_rng(20261201).standard_normal((ND, N))
V = np.random.default_rng(20261201 + 1).uniform(-1, 1, (ND, N))
Cb = np.random.default_rng(20261201 + 2).standard_normal((ND, len(np.unique(BR))))
bidx = np.searchsorted(np.unique(BR), BR); C = Cb[:, bidx]
NN = np.argsort(np.abs(SPF[:, None] - SPF[None, :]), axis=1)[:, 1:11]


def metrics(X):
    r = (-X).argsort(1).argsort(1) + 1; lo, hi = np.percentile(r, [2.5, 97.5], axis=0); w = float(np.median(hi - lo))
    U = np.zeros((N, N), bool)
    for i in range(N - 1):
        D = X[:, i:i + 1] - X[:, i + 1:]; a, b = np.percentile(D, [2.5, 97.5], axis=0); un = ~((a > 0) | (b < 0))
        U[i, i + 1:] = un; U[i + 1:, i] = un
    iu = np.triu_indices(N, 1)
    return {"rank_width_median": w, "rank_width_frac": w / N, "unresolvable": float(U[iu].mean()),
            "unresolvable_nn10": float(np.mean([U[i, j] for i in range(N) for j in NN[i]]))}


rows = []
for u in US:
    s = u / (1.96 * MED); a = u / (0.95 * MED); sb = 0.05 / (1.96 * MED)
    for var, X in (("normal", SPF * (1 + s * Z)), ("rectangular", SPF * (1 + a * V)), ("normal+brand0.05", SPF * (1 + s * Z + sb * C))):
        m = metrics(X); rows.append({"u": u, "variant": var, **m}); print(u, var, round(m["rank_width_frac"], 4), round(m["unresolvable"], 4), flush=True)
Cv = pd.DataFrame(rows); Cv.to_csv(P4 / "postreview_E12_curve.csv", index=False)
g = Cv[Cv.variant == "normal"].sort_values("u")
thr = {f"u_for_{int(p * 100)}pct": float(np.interp(p, g.rank_width_frac, g.u)) for p in (0.05, 0.10)}
# điểm kịch bản (từ file đã có)
e2 = json.load(open(P2 / "e2_v1_summary.json", encoding="utf-8")); m1 = {s["layer"]: s for s in json.load(open(P2 / "m1_v1_resolvability.json", encoding="utf-8"))["layers"]}
e1 = json.load(open(P3 / "postreview_E1.json", encoding="utf-8"))
pts = {"BRE-only": (e2["layerB_bre_MID2_lt5"]["median_U95_B"], m1["B_bre"]["rank_width95_median_frac_N"]),
       "OEM-only": (e2["layerB_oem_MID2_lt5"]["median_U95_B"], m1["B_oem"]["rank_width95_median_frac_N"]),
       "Pooled (layer B)": (e2["layerB_pooled_MID2_lt5"]["median_U95_B"], m1["B_pooled"]["rank_width95_median_frac_N"]),
       "Layer A": (e2["layerA_MID2_lt5"]["median_hw"], m1["A"]["rank_width95_median_frac_N"]),
       "Residual 50 % systematic": (e1["f0.5"]["median_halfwidth"], e1["f0.5"]["rank_width_frac"]),
       "Residual 100 % systematic": (e1["f1.0"]["median_halfwidth"], e1["f1.0"]["rank_width_frac"])}
check_u = pts["Pooled (layer B)"][0]; curve_at = float(np.interp(check_u, g.u, g.rank_width_frac))
out = {"label": "post-review, exploratory", "N": N, "spf_median": MED, "thresholds": thr,
       "curve_at_pooled_halfwidth": curve_at, "pooled_scenario_frac": pts["Pooled (layer B)"][1],
       "check_diff_points": 100 * (curve_at - pts["Pooled (layer B)"][1]),
       "scenario_points": {k: {"halfwidth": v[0], "rank_frac": v[1], "curve_rank_frac_at_halfwidth": float(np.interp(v[0], g.u, g.rank_width_frac))} for k, v in pts.items()},
       "domoney_band": [0.10, 0.15], "curve_at_domoney": [float(np.interp(x, g.u, g.rank_width_frac)) for x in (0.10, 0.15)],
       "curve": Cv.to_dict("records")}
json.dump(out, open(P4 / "postreview_E12.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
# hình
fig, ax = plt.subplots(figsize=(6.4, 4.0))
for var, ls in (("normal", "-"), ("rectangular", "--"), ("normal+brand0.05", ":")):
    gg = Cv[Cv.variant == var].sort_values("u"); ax.plot(gg.u, 100 * gg.rank_width_frac, ls, color="#1f5fa8", lw=1.3,
                                                         label={"normal": "independent errors (normal)", "rectangular": "independent errors (rectangular)", "normal+brand0.05": "plus shared brand component ±0.05"}[var])
ax.axvspan(0.10, 0.15, color="#bbbbbb", alpha=.35, label="single-site range (Domoney et al.)")
mk = {"BRE-only": "v", "OEM-only": "^", "Pooled (layer B)": "o", "Layer A": "s", "Residual 50 % systematic": "D", "Residual 100 % systematic": "P"}
for k, (x, y) in pts.items(): ax.plot(x, 100 * y, mk[k], color="#c0504d", ms=6, label=k)
for p in (5, 10): ax.axhline(p, color="k", lw=.6, ls="-."); ax.text(0.405, p + .4, f"{p} % of fleet", fontsize=7.5, ha="right")
ax.set_xlabel("Per-system SPF error: 95 % half-width at the median system", fontsize=9); ax.set_ylabel("Median 95 % rank interval (% of fleet)", fontsize=9)
ax.set_xlim(0, 0.41); ax.set_ylim(0, None); ax.legend(fontsize=6.8, loc="upper left"); fig.tight_layout()
fig.savefig(FIG / "fig8_error_to_rank.pdf"); fig.savefig(FIG / "fig8_error_to_rank.png", dpi=150); plt.close(fig)
Cv.to_csv(FIG / "fig8_error_to_rank.csv", index=False)
print(json.dumps({k: v for k, v in out.items() if k != "curve"}, indent=1, ensure_ascii=False))

"""P5b Việc 1 — E15 (q_p) và E16 (hệ số công suất) theo P5/PLAN4_N08.md (băm 14:38:49). Nhãn: exploratory (not pre-specified).
Chỉ đọc cache (_data/N08/ts_v1_npz, p2_agg.pkl); 0 request mạng. Ghi P5/postreview_E15_E16.json. Lệch tái lập → dừng (exit 2)."""
import json, sys, copy
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import p2_mc as M
import p2_agg as G
from p1_agg import flow_unit, dtmin_of, V, IMIN, ITR
P = M.P; ROOT = Path(__file__).resolve().parent.parent; P2, P5 = ROOT / "P2", ROOT / "P5"
IDS = M.IDS2; N = M.N; SEED = M.SEED; QPS = (0.6, 1.5, 2.5); PFS = (0.7, 0.8, 0.9, 1.0)
out = {"label": "exploratory (not pre-specified)", "plan": "P5/PLAN4_N08.md", "checks": {}}


def comps_qp(dT, q, dtmin, floor, qp):
    d = np.maximum(dT, floor); ac = 0.5 + dtmin / d; at = 0.5 + 3 * dtmin / d
    af = np.where(np.isfinite(q) & (q > 0), np.minimum(2 + 0.02 * qp / np.where(q > 0, q, 1), 5.0), 2.0)
    return np.vstack([ac, at, af])


# 1. dữ liệu theo hệ từ cache
ABAR = {qp: {} for qp in QPS}; BANDS = {pf: {} for pf in PFS}
for sid in IDS:
    df, st = G.load_v1(int(sid)); assert st == "OK", sid
    heat, elec = df.heatpump_heat.to_numpy(), df.heatpump_elec.to_numpy()
    dT = (df.heatpump_flowT - df.heatpump_returnT).to_numpy(); q0 = df.heatpump_flowrate.to_numpy()
    valid = np.isfinite(df[["heatpump_flowT", "heatpump_returnT", "heatpump_heat"]].to_numpy()).all(1)
    fu, _ = flow_unit(heat, dT, q0); q = q0 * fu
    run = valid & (heat > 0) & np.isfinite(elec) & (elec > 0)
    E = np.where(run, heat, 0.0) * G.STEP / 3.6e6; Es = E.sum(); dTr, Er, qr = dT[run], E[run], q[run]
    dtm = dtmin_of(M.AGG2[sid]["hm"])
    for qp in QPS: ABAR[qp][sid] = (comps_qp(dTr, qr, dtm, 0.5, qp) * (Er / Es)).sum(1)
    ev = np.isfinite(elec) & (elec > 0); Pw = elec[ev]; Eel = Pw * G.STEP / 3.6e6
    for pf in PFS:
        I = Pw / (V * pf)
        BANDS[pf][sid] = {lab: float(Eel[m].sum() / Eel.sum()) for lab, m in (("ltImin", I < IMIN), ("Imin_Itr", (I >= IMIN) & (I < ITR)), ("geItr", I >= ITR))}
# 2. kiểm tái lập dữ liệu
dA = max(float(np.abs(ABAR[1.5][s] - M.AGG2[s]["A"]["std"]["Abar"]).max()) for s in IDS)
dE = max(abs(BANDS[0.8][s][b] - M.EL2.loc[s, f"pf0.8_energy_{b}"]) for s in IDS for b in ("ltImin", "Imin_Itr", "geItr"))
out["checks"]["abar_qp1.5_max_abs_diff"] = dA; out["checks"]["bands_pf0.8_max_abs_diff"] = dE
if dA > 1e-9 or dE > 1e-9:
    json.dump(out, open(P5 / "postreview_E15_E16.json", "w", encoding="utf-8"), indent=1); print("STOP: data reproduction failed", dA, dE); sys.exit(2)
S = pd.read_csv(P2 / "_sens_h3h4.csv", comment="#"); main = S[S.variant == "main"].set_index("layer")


def metr(X, lab):
    s, _, U, _ = M.m1(X.astype(np.float64), lab)
    return {"hw_median": float(np.median(M.hw_cols(X))), "rank_width_places": float(s["rank_width95_median"]),
            "rank_width_frac": float(s["rank_width95_median"]) / N, "unresolvable": float(s["frac_pairs_unresolvable"])}


AGG0 = copy.deepcopy(M.AGG2)
# 3. E15
e15 = {}
for qp in QPS:
    for s in IDS: M.AGG2[s]["A"]["std"]["Abar"] = ABAR[qp][s]
    rng = np.random.default_rng(SEED + 200); X = M.XA(rng, 4000); r = metr(X, f"qp{qp}|A")
    fs = np.array([ABAR[qp][s][2] ** 2 / (ABAR[qp][s] ** 2).sum() for s in IDS])
    r.update({"flow_var_share_median": float(np.median(fs)), "Af_median_pct": float(np.median([ABAR[qp][s][2] for s in IDS]))}); e15[str(qp)] = r
    print("E15", qp, r, flush=True)
for s in IDS: M.AGG2[s]["A"]["std"]["Abar"] = AGG0[s]["A"]["std"]["Abar"]
# 4. E16
e16 = {}
for pf in PFS:
    P.SH = {b: np.array([BANDS[pf][s][b] for s in IDS]) for b in ("ltImin", "Imin_Itr", "geItr")}
    rng = np.random.default_rng(SEED + 200); XA_ = M.XA(rng, 4000); XB = P.layerB_joint(rng, "pooled", 4000, elec="MID2_lt5")[0]
    tot = {b: float(np.median(P.SH[b])) for b in ("ltImin", "Imin_Itr")}
    fl = np.array([1.0] * N)
    e16[str(pf)] = {"energy_ltImin_median": tot["ltImin"], "energy_Imin_Itr_median": tot["Imin_Itr"],
                    "energy_ltImin_fleet": float(np.mean(P.SH["ltImin"])), "energy_Imin_Itr_fleet": float(np.mean(P.SH["Imin_Itr"])),
                    "A": metr(XA_, f"pf{pf}|A"), "B_pooled": metr(XB, f"pf{pf}|B")}
    print("E16", pf, e16[str(pf)], flush=True)
M.set_fleet()
# 5. kiểm tái lập kết quả với dòng chính
def same(r, lay):
    m = main.loc[lay]
    return {"hw": abs(r["hw_median"] - m.median_hw95), "rank_frac": abs(r["rank_width_frac"] - m.H3_est), "unres": abs(r["unresolvable"] - m.H4_est)}
out["checks"]["qp1.5_vs_main_A"] = same(e15["1.5"], "A"); out["checks"]["pf0.8_vs_main_A"] = same(e16["0.8"]["A"], "A")
out["checks"]["pf0.8_vs_main_B"] = same(e16["0.8"]["B_pooled"], "B_pooled")
ok = all(v < 1e-9 for k in ("qp1.5_vs_main_A", "pf0.8_vs_main_A", "pf0.8_vs_main_B") for v in out["checks"][k].values())
out["checks"]["reproduces_main"] = ok; out["E15_qp"] = e15; out["E16_pf"] = e16
out["note"] = "E15 legal-limit scenario only; E16 shares are medians over systems and fleet means of per-system shares (energy fraction of each system's electricity)"
json.dump(out, open(P5 / "postreview_E15_E16.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False, default=float)
print(json.dumps(out["checks"], indent=1, default=float))
if not ok: print("STOP: main rows not reproduced"); sys.exit(2)

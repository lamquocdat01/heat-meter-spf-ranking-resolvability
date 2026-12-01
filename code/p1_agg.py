"""P1: tổng hợp theo hệ từ cache 5 phút (_data/N08/ts_npz) cho Việc 2.2, 3, 4, 5, 6 (DESIGN §0–5).
Không gọi mạng. Ghi _data/N08/p1_agg.pkl (dẫn xuất) và P1/e1_regimes.csv (+ e1_regimes_summary.json), P1/e2_elec_lowload.csv (phần dải dòng)."""
import sys, json, pickle
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
from b3_compute import load, START, STEP          # chỉ import, không sửa mã cũ
ROOT = Path(__file__).resolve().parent.parent; S0 = ROOT / "s0"; P1 = ROOT / "P1"
HDR = "# KHÁM PHÁ — tập khám phá 355 hệ S0, không phải kết quả của bài\n"
R = pd.read_csv(S0 / "dt_energy_weighted_by_system.csv"); R = R[R.status == "OK"]
meta = pd.DataFrame(json.load(open(r"D:\NEW60\_data\N08\systems.json", encoding="utf-8"))).set_index("id")
QP, FLOOR = 1.5, 0.5
QLO, QHI, DTLO, DTHI = 0.18, 7.2, 1.4, 10.0
V = 230.0; IMIN, ITR = 0.25, 0.5


def flow_unit(heat, dT, q):
    """Nhận diện đơn vị feed flowrate theo cân bằng nhiệt P = q·ρcp·ΔT (lệch thiết kế: feed trộn m³/h và L/min giữa các hệ).
    Trả (hệ số đổi sang m³/h, nhãn)."""
    m = np.isfinite(heat) & np.isfinite(dT) & np.isfinite(q) & (heat > 500) & (dT > 2) & (q > 0)
    if m.sum() < 100: return np.nan, "unknown"
    r_lmin = np.median(heat[m] / (q[m] / 60 * 4186 * dT[m])); r_m3h = np.median(heat[m] / (q[m] / 3.6 * 4186 * dT[m]))
    if 0.5 < r_lmin < 2: return 0.06, f"L/min (ratio {r_lmin:.2f})"
    if 0.5 < r_m3h < 2: return 1.0, f"m3/h (ratio {r_m3h:.2f})"
    return np.nan, f"unknown (r_lmin {r_lmin:.2f}, r_m3h {r_m3h:.2f})"


def dtmin_of(hm, axioma2=False):
    if any(b in hm for b in ("Sontex", "Kamstrup", "Danfoss")): return 3.0
    if "Axioma" in hm: return 2.0 if axioma2 else 3.0
    return 2.0


def comps(dT, q, dtmin):
    d = np.maximum(dT, FLOOR)
    ac = 0.5 + dtmin / d; at = 0.5 + 3 * dtmin / d
    af = np.where(np.isfinite(q) & (q > 0), np.minimum(2 + 0.02 * QP / np.where(q > 0, q, 1), 5.0), 2.0)
    return np.vstack([ac, at, af])


def regimes(heat, elec, dT, q, step, on_thr):
    """heat, elec [W] cùng lưới bước 'step' giây; trả phần nhiệt theo chế độ (DESIGN §2)."""
    hp = np.where(np.isfinite(heat) & (heat > 0), heat, 0.0); Hpos = hp.sum()
    hn = np.where(np.isfinite(heat) & (heat < 0), -heat, 0.0)
    on = np.isfinite(elec) & (elec > on_thr) & (hp > 0)
    off = ~on
    gap = int(round(300 / step))                      # ≥ 5 phút off
    cs = np.cumsum(off); base = np.maximum.accumulate(np.where(on, cs, 0))
    offrun = np.r_[0, (cs - base)[:-1]]                # độ dài chuỗi off liền trước bước i
    starts = np.where(on & np.r_[False, off[:-1]] & (offrun >= gap))[0]
    first = np.zeros(len(on), bool); k = max(1, int(round(300 / step)))
    for s in starts: first[s:s + k] = True
    first &= on
    dTv = np.where(np.isfinite(dT), dT, np.nan)
    with np.errstate(invalid="ignore"):
        a = hp[first].sum(); b = hp[dTv <= 0].sum(); c_ = hp[(dTv > 0) & (dTv < DTLO)].sum(); hi = hp[dTv > DTHI].sum()
        qok = np.isfinite(q) & (q > 0)
        d = hp[qok & ((q < QLO) | (q > QHI))].sum()
        cov = (hp > 0) & ~first & (dTv >= DTLO) & (dTv <= DTHI) & ~(qok & ((q < QLO) | (q > QHI)))
    days = (np.arange(len(on)) * step) // 86400
    st_day = pd.Series(np.isin(np.arange(len(on)), starts).astype(int)).groupby(days).sum()
    runday = pd.Series(on.astype(int)).groupby(days).sum() > 0
    return {"frac_a_first5min": a / Hpos, "frac_b_dTle0": b / Hpos, "neg_heat_ratio": hn.sum() / Hpos,
            "frac_c_dTlt1p4": c_ / Hpos, "frac_dTgt10": hi / Hpos, "frac_d_flow_out": d / Hpos,
            "frac_covered": hp[cov].sum() / Hpos, "starts_per_runday_median": float(st_day[runday].median()) if runday.any() else 0.0,
            "n_starts": int(len(starts))}, cov


def main():
    agg, reg_rows, el_rows = {}, [], []
    for n, sid in enumerate(R.id):
        df = load(int(sid)); hm = meta.loc[sid].heat_meter; em = meta.loc[sid].electric_meter
        heat, elec = df.heatpump_heat.to_numpy(), df.heatpump_elec.to_numpy()
        dT = (df.heatpump_flowT - df.heatpump_returnT).to_numpy(); q = df.heatpump_flowrate.to_numpy()
        fu, fu_lab = flow_unit(heat, dT, q); q = q * fu                       # m³/h; NaN nếu không rõ đơn vị
        valid = np.isfinite(df[["heatpump_flowT", "heatpump_returnT", "heatpump_heat"]].to_numpy()).all(1)
        run = valid & (heat > 0) & (elec > 0)
        E = np.where(run, heat, 0.0) * STEP / 3.6e6; Es = E.sum()
        day = ((df.index.to_numpy() - START) // 86400).astype(int)
        A = {}
        for lab, ax2 in (("std", False), ("ax2", True)):
            C = comps(dT[run], q[run], dtmin_of(hm, ax2)) * (E[run] / Es)        # 3 × n_run, đã chia ΣE
            dsum = np.zeros((3, 366))
            for k in range(3): dsum[k] = np.bincount(day[run], weights=C[k], minlength=366)[:366]
            A[lab] = {"Abar": C.sum(1), "w_day": dsum}
        rg = {}
        for thr in (50, 200, 100):
            r_, cov = regimes(heat, elec, dT, q, STEP, thr); rg[thr] = r_      # cov cuối = ngưỡng chính 100 W
        # W_s trên bước được phủ (ngưỡng on chính 100 W), trọng số E của bước chạy
        m = cov & run
        W_cov = float(np.sum(E[m] / dT[m]) / E[m].sum()) if E[m].sum() > 0 else np.nan
        W_all = float(np.sum(E[run] / np.maximum(dT[run], FLOOR)) / Es)
        # điện theo dải dòng
        ev = np.isfinite(elec) & (elec > 0); P = elec[ev]; Eel = P * STEP / 3.6e6
        offst = ev & ~((heat > 0) & np.isfinite(heat)) ; stby = float(np.median(elec[offst])) if offst.any() else np.nan
        er = {"id": sid, "electric_meter": em, "meter_not_SDM120": "SDM120" not in str(em), "elec_kwh": Eel.sum(), "standby_median_W": stby}
        for pf in (0.5, 0.8, 1.0):
            I = P / (V * pf)
            for lab, msk in (("ltImin", I < IMIN), ("Imin_Itr", (I >= IMIN) & (I < ITR)), ("geItr", I >= ITR)):
                er[f"pf{pf}_energy_{lab}"] = float(Eel[msk].sum() / Eel.sum()); er[f"pf{pf}_time_{lab}"] = float(msk.mean())
            er[f"pf{pf}_energy_ltItr"] = er[f"pf{pf}_energy_ltImin"] + er[f"pf{pf}_energy_Imin_Itr"]
        el_rows.append(er)
        reg_rows.append({"id": sid, "heat_meter": hm, **{f"{k}_on{t}": v for t, d in rg.items() for k, v in d.items()},
                         "W_cov_invdT": W_cov, "W_all_invdT": W_all, "flow_unit": fu_lab})
        agg[int(sid)] = {"hm": hm, "em": em, "spf": float(R.set_index("id").loc[sid].spf_site_H4), "A": A, "W_cov": W_cov,
                         "W_all": W_all, "frac_cov": rg[100]["frac_covered"], "el": er}
        if n % 50 == 0: print(n, sid, flush=True)
    pickle.dump(agg, open(r"D:\NEW60\_data\N08\p1_agg.pkl", "wb"))
    RG = pd.DataFrame(reg_rows); EL = pd.DataFrame(el_rows)
    with open(P1 / "e1_regimes.csv", "w", encoding="utf-8", newline="") as f: f.write(HDR); RG.to_csv(f, index=False)
    with open(P1 / "e2_elec_lowload_bands.csv", "w", encoding="utf-8", newline="") as f: f.write(HDR); EL.to_csv(f, index=False)
    # tóm tắt đội hệ: tổng có trọng số nhiệt (nhiệt năm của hệ), CI bootstrap theo hệ
    H = R.set_index("id").loc[RG.id, "heat_kwh_all"].to_numpy()
    rng = np.random.default_rng(20261130); idx = rng.integers(0, len(RG), size=(2000, len(RG)))
    summ = {}
    for col in ["frac_a_first5min", "frac_b_dTle0", "neg_heat_ratio", "frac_c_dTlt1p4", "frac_dTgt10", "frac_d_flow_out", "frac_covered"]:
        for t in (50, 100, 200):
            v = RG[f"{col}_on{t}"].to_numpy()
            if t != 100 and col not in ("frac_a_first5min", "frac_covered"): continue
            fl = lambda ii: float(np.nansum(v[ii] * H[ii]) / np.nansum(H[ii]))
            bs = [fl(i) for i in idx]
            summ[f"{col}_on{t}"] = {"fleet": fl(np.arange(len(v))), "ci95": np.percentile(bs, [2.5, 97.5]).tolist(), "median_sys": float(np.nanmedian(v))}
    summ["starts_per_runday_median_sys"] = float(RG.starts_per_runday_median_on100.median())
    summ["n"] = len(RG)
    json.dump(summ, open(P1 / "e1_regimes_summary.json", "w", encoding="utf-8"), indent=1)
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()

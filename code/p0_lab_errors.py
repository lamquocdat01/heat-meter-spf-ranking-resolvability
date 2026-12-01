"""P0 Việc 3: điểm sai số đo được trong phòng lab theo ΔT -> P0/lab_errors_by_dt.csv.
Nguồn (text trích bằng PyMuPDF ở _data/N08/txt/):
 - AECOM 2016, Table 14 (PDF tr. 90): lỗi ΔT của cặp Pt500 (Sontex) theo kiểu lắp, ΔT 2,7–28,7 K -> parse bằng regex.
 - BRE/Butler 2016, Table 15–16 (PDF tr. 65): lỗi ΔT (K) của 14 meter (trung bình 8 / 6 lần thử) -> parse bằng regex.
 - BRE/Butler 2016, Fig. 13–15 (PDF tr. 54–55): sai số năng lượng (%) DN25 ở ΔT 3/5/10 K. Hình là ảnh raster,
   không có số trong text -> SỐ HOÁ BẰNG MẮT từ ảnh trang (độ phân giải ±0,2 %); cột method ghi rõ.
MPE so sánh: OIML R 75-1 class 2, ΔΘmin = 3 K (giả định; meter thử không ghi ΔΘmin trong text), qp DN25 = 3,5 m³/h (BRE Table 11)."""
import re
from pathlib import Path
import pandas as pd
TXT = Path(r"D:\NEW60\_data\N08\txt"); P0 = Path(__file__).resolve().parent.parent / "P0"
rows = []

# AECOM Table 14
a = (TXT / "AECOM_2016_Heat_meter_measurement_errors_final.txt").read_text(encoding="utf-8")
seg = a[a.index("Table 14: Installation of Temperature Probes"):]
seg = seg[:seg.index("TEMPERATURE DIFFERENCE")]
num = re.findall(r"^([\d.]+) ([\d.]+) ([\d.]+) ([\d.]+) ([\d.]+) ([\d.]+) (-?\d+)% ([\d.]+)\s*$", seg, flags=re.M)
assert len(num) == 17, len(num)
grp = ["pocket_group1 (grease/no-grease: nhãn cột không tách được trong text)"] * 7 + ["surface_mounted (strapped)"] * 5 + ["pocket_group2 (grease/no-grease: nhãn cột không tách được trong text)"] * 5
for (r1, r2, rd, m1, m2, md, e, amb), g in zip(num, grp):
    rd, md = float(rd), float(md)
    rows.append({"source": "AECOM 2016", "page_pdf": 90, "table_fig": "Table 14", "meter": "Sontex (Pt500 2-wire)", "installation": g,
                 "dT_ref_K": rd, "flow_ls": 0.5, "quantity": "dT_error_pct", "error_reported": float(e),
                 "error_K": round(md - rd, 2), "method": "regex parse of PDF text"})

# BRE Table 15–16 (ΔT error in K; tests at 3/5/10 K mixed -> dT_ref NaN)
b = (TXT / "Butler_2016_BRE_heat_meter_accuracy_testing_final.txt").read_text(encoding="utf-8")
for tab, lab in [("Table 15", "new DN25 (mean of 8 tests)"), ("Table 16", "old DN20 vortex (mean of 6 tests)")]:
    i = b.index(tab + ":  Temperature sensor errors"); seg = b[max(0, i - 400):i]
    m = re.findall(r"dT error ([-\d. ]+)", seg)[-1].split()
    for k, v in enumerate(m):
        rows.append({"source": "BRE/Butler 2016", "page_pdf": 65, "table_fig": tab, "meter": f"{lab} meter {k+1}", "installation": "water bath (lab)",
                     "dT_ref_K": None, "flow_ls": None, "quantity": "dT_error_K", "error_reported": float(v), "error_K": float(v),
                     "method": "regex parse of PDF text"})

# BRE Fig 13–15: energy error %, DN25, visual digitisation
fig = {3: {1.0: {"UltrasonicB": 2.5, "VortexA": 6.8, "VortexB": 5.4, "UltrasonicC": 3.3, "UltrasonicD": 3.8, "RotaryA": -0.4, "RotaryB": 1.1}},
       5: {0.05: {"VortexB": 3.5, "VortexA": 1.9, "UltrasonicC": -2.1, "UltrasonicB": -5.4, "RotaryB": -10.0},
           0.5: {"VortexB": 4.1, "UltrasonicA": 3.6, "UltrasonicB": 3.1, "UltrasonicD": 3.1, "RotaryA": 1.8, "UltrasonicC": 0.1},
           1.0: {"UltrasonicD": 3.9, "UltrasonicB": 3.1, "VortexB": 2.8, "UltrasonicC": 2.7, "VortexA": 1.5, "RotaryB": 0.5},
           1.5: {"RotaryA": 3.3, "UltrasonicD": 1.9, "UltrasonicB": 1.0, "UltrasonicC": 0.1, "VortexB": -0.8, "VortexA": -1.3},
           2.0: {"UltrasonicC": 3.2, "UltrasonicA": 2.8, "UltrasonicB": 2.1, "UltrasonicD": 1.7, "RotaryB": -1.0, "RotaryA": -1.2, "VortexB": -2.0, "VortexA": -3.4}},
       10: {1.0: {"UltrasonicC": 4.2, "UltrasonicD": 3.3, "VortexA": 2.6, "UltrasonicB": 2.0, "UltrasonicA": 1.8}}}
pages = {3: (54, "Fig. 13"), 5: (55, "Fig. 14"), 10: (55, "Fig. 15")}
for dT, byf in fig.items():
    for fl, pts in byf.items():
        for mt, v in pts.items():
            rows.append({"source": "BRE/Butler 2016", "page_pdf": pages[dT][0], "table_fig": pages[dT][1], "meter": f"new DN25 {mt}",
                         "installation": "lab rig", "dT_ref_K": dT, "flow_ls": fl, "quantity": "energy_error_pct", "error_reported": v,
                         "error_K": None, "method": "VISUAL digitisation of raster figure (±0.2 %); overlapping markers may be missing"})

# OpenEnergyMonitor test bench (forum t/27306 post #4, heat_meter_accuracy_testing.ods, Sheet1).
# Quy ước trong file: sai số = (tham chiếu điện − heat loss − meter)/tham chiếu (dương = đọc thiếu). Ở đây đổi dấu: error = meter − ref (dương = đọc thừa).
# Tham chiếu: SDM630 (cột 14/16). ΔT cột 27 (Axioma) / 28 (Sontex); lưu lượng cột 30/31 (L/min, theo post #15 "~6-7L/min").
O = pd.read_excel(r"D:\NEW60\_data\N08\oem_forum\heat_meter_accuracy_testing.ods", engine="odf", header=None)
for i in range(4, 19):
    r = O.iloc[i]; desc = str(r[0]) if pd.notna(r[0]) else f"test row {i}"
    m1 = "Kamstrup" if "Kamstrup" in desc else "Axioma Qalcosonic"
    for meter, ecol, dcol, fcol in [(m1, 14, 27, 30), ("Sontex 789", 16, 28, 31)]:
        rows.append({"source": "OpenEnergyMonitor bench 2024", "page_pdf": None, "table_fig": f"forum t/27306 #4, ods row {i+1}", "meter": meter,
                     "installation": desc[:60], "dT_ref_K": float(r[dcol]), "flow_ls": float(r[fcol]) / 60, "quantity": "energy_error_pct",
                     "error_reported": round(-100 * float(r[ecol]), 3), "error_K": None,
                     "method": "read from .ods (ref = SDM630 elec input − est. heat loss)"})

D = pd.DataFrame(rows)
qp, dtmin = 3.5, 3.0
QP_OEM = {"Axioma Qalcosonic": 2.5, "Sontex 789": 1.5, "Kamstrup": 1.5}  # Axioma qp 2,5 theo forum #2; Sontex/Kamstrup qp UNVERIFIED
def mpe_energy(dT, fl, qp=qp):
    q = fl * 3.6
    return 0.5 + dtmin / dT + 0.5 + 3 * dtmin / dT + min(2 + 0.02 * qp / q, 5)
def mpe_temp(dT):
    return 0.5 + 3 * dtmin / dT
D["mpe_class2_pct_dTmin3"] = [mpe_energy(r.dT_ref_K, r.flow_ls, QP_OEM.get(r.meter, qp)) if r.quantity == "energy_error_pct" else (mpe_temp(r.dT_ref_K) if r.quantity == "dT_error_pct" else None) for r in D.itertuples()]
D["ratio_abs_err_to_mpe"] = (D.error_reported.abs() / D.mpe_class2_pct_dTmin3).round(3)
D.to_csv(P0 / "lab_errors_by_dt.csv", index=False, encoding="utf-8")
e = D[D.quantity == "energy_error_pct"]
print(len(D), D.quantity.value_counts().to_dict())
e = e.assign(dT_bin=pd.cut(e.dT_ref_K, [0, 2.5, 3.5, 6, 11]))
print(e.groupby(["source", "dT_bin"], observed=True).agg(n=("error_reported", "size"), mean=("error_reported", "mean"), mean_abs=("error_reported", lambda s: s.abs().mean()),
                                  mpe=("mpe_class2_pct_dTmin3", "median"), ratio_med=("ratio_abs_err_to_mpe", "median"), frac_over=("ratio_abs_err_to_mpe", lambda s: (s > 1).mean())))
print(D[D.quantity == "dT_error_K"].error_K.abs().describe())

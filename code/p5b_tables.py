"""P5b: thêm dòng E15 (q_p) và E16 (PF) vào bảng độ nhạy Supplementary (Table S7). Đọc bản v5 trong P5/_archive_v5, ghi P5/paper/tab_sensitivity_s.tex."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; P5 = ROOT / "P5"
T = (P5 / "_archive_v5" / "paper" / "tab_sensitivity_s.tex").read_text(encoding="utf-8")
E = json.load(open(P5 / "postreview_E15_E16.json", encoding="utf-8"))
rows = [r"\midrule", r"\multicolumn{7}{l}{\textit{Exploratory (not pre-specified), same draws as the main configuration; no bootstrap}} \\"]
for qp in ("0.6", "1.5", "2.5"):
    v = E["E15_qp"][qp]; tag = " (main)" if qp == "1.5" else ""
    rows.append(f"$q_p = {qp}$\\,m$^3$/h{tag}$^{{c}}$ & A & {100 * v['rank_width_frac']:.1f} & -- & {100 * v['unresolvable']:.1f} & -- & -- \\\\")
for pf in ("0.7", "0.8", "0.9", "1.0"):
    tag = " (main)" if pf == "0.8" else ""
    for lay, L in (("A", "A"), ("B_pooled", "B")):
        v = E["E16_pf"][pf][lay]
        rows.append(f"Power factor {pf}{tag}$^{{c}}$ & {L} & {100 * v['rank_width_frac']:.1f} & -- & {100 * v['unresolvable']:.1f} & -- & -- \\\\")
i = T.rindex(r"\bottomrule"); T = T[:i] + "\n".join(rows) + "\n" + T[i:]
(P5 / "paper" / "tab_sensitivity_s.tex").write_text(T, encoding="utf-8"); print(T[-1500:])

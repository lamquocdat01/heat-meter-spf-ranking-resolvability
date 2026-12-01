"""P4: bảng E12 (P4/paper/tab_e12.tex) sinh từ P4/postreview_E12_curve.csv; chép các bảng P3 sang P4/paper bằng p3_tables đã có sẵn (đã nằm trong P4/paper do chép v3)."""
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parent.parent; P4 = ROOT / "P4"
C = pd.read_csv(P4 / "postreview_E12_curve.csv")
P = C.pivot(index="u", columns="variant", values="rank_width_frac"); U = C[C.variant == "normal"].set_index("u")
L = [r"\begin{tabular}{rrrrrr}", r"\toprule",
     r"$u$ (SPF) & Rank interval (\% of fleet) & Unresolvable pairs (\%) & Among 10 nearest (\%) & Rectangular (\%) & With shared brand term (\%) \\", r"\midrule"]
for u in P.index:
    L.append(f"{u:.3f} & {100 * U.loc[u, 'rank_width_frac']:.1f} & {100 * U.loc[u, 'unresolvable']:.0f} & {100 * U.loc[u, 'unresolvable_nn10']:.0f} & "
             f"{100 * P.loc[u, 'rectangular']:.1f} & {100 * P.loc[u, 'normal+brand0.05']:.1f} \\\\")
L += [r"\bottomrule", r"\end{tabular}"]; (P4 / "paper" / "tab_e12.tex").write_text("\n".join(L) + "\n", encoding="utf-8")
print("ok")

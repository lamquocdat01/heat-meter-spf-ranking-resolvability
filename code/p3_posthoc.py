"""P3b Việc 4 — kiểm tra hậu nghiệm DUY NHẤT (post hoc, not pre-specified): khoảng hạng 95 % và tỉ lệ cặp không phân giải trong các hệ
Axioma + Sontex (hãng có dữ liệu bàn thử), lớp B gộp + điện MID2_lt5. Cùng mã (code/p2_mc.py: layerB_joint, m1, h3h4), cùng seed gốc
(rng = default_rng(20261130 + 200); bootstrap seed 20261130 + 211 như lớp B_pooled ở P2), cùng 4 000 rút, 2 000 bootstrap.
Khác P2 duy nhất ở tập hệ. Ghi P3/posthoc_tested_brands.json. Không gọi mạng."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import p2_mc as M
P = M.P; P3 = Path(__file__).resolve().parent.parent / "P3"
sub = [s for s in M.IDS2 if M.brand_of(M.AGG2[s]["hm"]) in ("Axioma", "Sontex")]
M.IDS2 = sub; M.EL2 = M.EL2.loc[sub]; M.set_fleet()
M.N, M.SPF, M.BRAND = P.N, P.SPF, P.BRAND; M.NTOP = int(round(0.1 * M.N))
rng = np.random.default_rng(20261130 + 200)
X = P.layerB_joint(rng, "pooled", 4000, elec="MID2_lt5")[0].astype(np.float64)
s, rr, U, Pp = M.m1(X, "posthoc_Axioma_Sontex_B_pooled")
h = M.h3h4(X, U, 20261130 + 211)
out = {"label": "post hoc, not pre-specified", "n_systems": M.N, "n_axioma": int((M.BRAND == "Axioma").sum()), "n_sontex": int((M.BRAND == "Sontex").sum()),
       "rank_width95_median": s["rank_width95_median"], "rank_width95_median_frac_N": s["rank_width95_median_frac_N"], "H3_ci95": h["H3_ci95"],
       "frac_pairs_unresolvable": s["frac_pairs_unresolvable"], "H4_ci95": h["H4_ci95"],
       "min_resolvable_dSPF_median_same_brand": s["min_resolvable_dSPF_median_same_brand"], "min_resolvable_dSPF_median_diff_brand": s["min_resolvable_dSPF_median_diff_brand"],
       "note": "rng stream starts at the same seed as P2 run_M1 but draws B_pooled directly (in P2 layer A was drawn first), so draws are not identical to P2"}
json.dump(out, open(P3 / "posthoc_tested_brands.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False, default=float)
print(json.dumps(out, indent=1, ensure_ascii=False, default=float))

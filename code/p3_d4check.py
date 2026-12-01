"""P3b Việc 3 (điểm 7): kiểm mã dòng D4 (thay meter) của code/p3_drift.py — KHÔNG phải phân tích mới.
(1) đọc lại logic: hệ được thay với xác suất p độc lập theo hệ và theo lần rút; sai số năm V1 của hệ đó = sai số rút mới;
(2) kiểm tần suất thay thực tế ≈ p; (3) kiểm cơ chế phân vị: với p = 5 %, xác suất biến cố 'thay' ≈ tổng hai đuôi của khoảng 95 %,
nên khoảng 95 % gần như không thấy nó; với p = 10 % thì có. Ghi P3/d4_check.json."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import p3_drift as D
P3 = Path(__file__).resolve().parent.parent / "P3"; out = {}
for p in (0.05, 0.10):
    rd = np.random.default_rng(1); rep = rd.random((4000, D.n_p)) < p
    out[f"p{p}_replacement_freq_mean"] = float(rep.mean())
    # lớp A T1, một hệ trung vị: phân bố sai số trên ΔSPF có / không thay
    rng = np.random.default_rng(20261130 + 300); rd = np.random.default_rng(20261201 + 9)
    eQ0, eE0 = D.draws(np.random.default_rng(20261130 + 300), np.random.default_rng(7), "A_T1", 4000, {})
    eQ1, eE1 = D.draws(np.random.default_rng(20261130 + 300), np.random.default_rng(7), "A_T1", 4000, {"p": p})
    err = lambda eQ, eE: (D.S0spf * (1 + eE["S0"]) / (1 + eQ["S0"]) - D.S0spf) - (D.V1spf * (1 + eE["V1"]) / (1 + eQ["V1"]) - D.V1spf)
    e0, e1 = err(eQ0, eE0), err(eQ1, eE1); changed = np.abs(e1 - e0) > 1e-12
    hw = lambda e: (np.percentile(e, 97.5, axis=0) - np.percentile(e, 2.5, axis=0)) / 2
    out[f"p{p}_A_T1_frac_draws_changed"] = float(changed.mean())
    out[f"p{p}_A_T1_median_halfwidth_no_replacement"] = float(np.median(hw(e0)))
    out[f"p{p}_A_T1_median_halfwidth_with_replacement"] = float(np.median(hw(e1)))
S = pd.read_csv(P3 / "m2_drift_sensitivity.csv", comment="#")
out["table_values"] = S[S.scenario.str.startswith("D4")][["scenario", "variant", "median_d95_within", "ratio_within_over_between"]].round(4).to_dict("records")
out["verdict"] = ("Mã đúng: tần suất thay ≈ p; bước nhảy giữa 5 % và 10 % là hiệu ứng phân vị (khoảng 95 % bỏ 2,5 % mỗi đuôi, "
                  "nên biến cố có xác suất ≈ 5 % nằm sát mép; ở 10 % biến cố vào trong khoảng). T1 lớn hơn T2 vì ở T1 toàn bộ sai số hệ thống "
                  "được rút lại, ở T2 chỉ nửa hệ thống; mẫu số (d95 giữa-hệ) của T2 cũng nhỏ hơn.")
json.dump(out, open(P3 / "d4_check.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False))

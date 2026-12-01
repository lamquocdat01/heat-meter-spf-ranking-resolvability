"""P1 Việc 2.1: chọn mẫu phân tầng 30 hệ (hãng meter Axioma/Sontex/Kamstrup × tam phân vị ΔT trọng số), seed 20261130.
Chỉ đọc s0/dt_energy_weighted_by_system.csv. Mỗi ô 3 hệ (27) + 1 hệ Axioma thêm ở mỗi tam phân vị (3) = 30. Ghi P1/p1_sample30.csv."""
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parent.parent
R = pd.read_csv(ROOT / "s0" / "dt_energy_weighted_by_system.csv"); R = R[R.status == "OK"].copy()
R["brand"] = R.heat_meter.str.extract(r"^(Axioma|Sontex|Kamstrup)")[0]
R["tert"] = pd.qcut(R.dT_w_mean, 3, labels=["T1", "T2", "T3"])
rng = np.random.default_rng(20261130); out = []
for b in ["Axioma", "Sontex", "Kamstrup"]:
    for t in ["T1", "T2", "T3"]:
        c = R[(R.brand == b) & (R.tert == t)].sort_values("id")
        k = 4 if b == "Axioma" else 3
        out.append(c.iloc[rng.choice(len(c), size=min(k, len(c)), replace=False)])
S = pd.concat(out)[["id", "brand", "tert", "dT_w_mean"]].sort_values(["brand", "tert", "id"])
S.to_csv(ROOT / "P1" / "p1_sample30.csv", index=False)
print(len(S)); print(S.to_string(index=False)); print(pd.qcut(R.dT_w_mean, 3).cat.categories)

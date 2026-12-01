"""P2 Việc 1 (trước PREREG, không gọi mạng): sinh danh sách id V1 và mẫu 10 s từ cache.
Nguồn: _data/N08/systems.json (metadata 30-11-2026), bảng monthly V1 đã cache (P0: /system/stats?start=2024-12-01&end=2025-11-01,
đọc thẳng file cache, không qua hàm tải), s0/dt_energy_weighted_by_system.csv (ΔT_w S0 để phân tầng mẫu 10 s).
Đầu ra: P2/v1_ids.csv, P2/v1_sample10s.csv. Seed 20261130."""
import gzip, hashlib, json
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parent.parent; P2 = ROOT / "P2"; DATA = Path(r"D:\NEW60\_data\N08")
key = "/system/stats?" + "&".join(f"{k}={v}" for k, v in sorted({"start": "2024-12-01", "end": "2025-11-01"}.items()))
f = DATA / "cache" / (hashlib.sha1(key.encode()).hexdigest() + ".json.gz")
js = json.load(gzip.open(f, "rt", encoding="utf-8")); rows = js if isinstance(js, list) else list(js.values())
T = pd.DataFrame(rows); T["id"] = T.id.astype(int)
M = pd.DataFrame(json.load(open(DATA / "systems.json", encoding="utf-8")))
base = M[(M.metering_boundary_code.astype(str).str.upper().isin(["4", "H4"])) & (M.mid_metering.astype(str).isin(["1", "True", "true"]))]
B = base[["id", "heat_meter", "electric_meter", "hp_manufacturer"]].merge(T, on="id", how="left")
B["days_v1"] = B.combined_data_length.fillna(0).astype(float) / 86400
V = B[B.days_v1 >= 330].copy()
S0 = pd.read_csv(ROOT / "s0" / "dt_energy_weighted_by_system.csv"); S0ok = S0[S0.status == "OK"].set_index("id")
V["in_S0_cohort"] = V.id.isin(S0.id); V["in_S0_main355"] = V.id.isin(S0ok.index)
V["brand"] = V.heat_meter.str.extract(r"^(Axioma|Sontex|Kamstrup|Danfoss|Sharky)")[0].fillna("Other")
V["dT_w_S0"] = V.id.map(S0ok.dT_w_mean)
V["spf_rep_v1"] = V.combined_cop.astype(float)
V["dT_timemean_platform_v1"] = V.combined_flowT_mean.astype(float) - V.combined_returnT_mean.astype(float)
out = V[["id", "brand", "heat_meter", "electric_meter", "days_v1", "spf_rep_v1", "dT_timemean_platform_v1", "in_S0_cohort", "in_S0_main355", "dT_w_S0"]].sort_values("id")
out.to_csv(P2 / "v1_ids.csv", index=False)
# mẫu 10 s: phân tầng như P1 (hãng Axioma/Sontex/Kamstrup × tam phân vị ΔT_w với cận P1 3,213 / 4,064 K), dùng ΔT_w S0 của hệ trùng
C = out[out.in_S0_main355 & out.brand.isin(["Axioma", "Sontex", "Kamstrup"])].copy()
C["tert"] = pd.cut(C.dT_w_S0, [-np.inf, 3.213, 4.064, np.inf], labels=["T1", "T2", "T3"])
rng = np.random.default_rng(20261130); pick = []
for b in ["Axioma", "Sontex", "Kamstrup"]:
    for t in ["T1", "T2", "T3"]:
        c = C[(C.brand == b) & (C.tert == t)].sort_values("id"); k = 4 if b == "Axioma" else 3
        pick.append(c.iloc[rng.choice(len(c), size=min(k, len(c)), replace=False)])
S = pd.concat(pick)[["id", "brand", "tert", "dT_w_S0"]].sort_values(["brand", "tert", "id"])
S.to_csv(P2 / "v1_sample10s.csv", index=False)
print(len(out), "in_S0_main355", int(out.in_S0_main355.sum()), "in_S0_cohort", int(out.in_S0_cohort.sum()), "spf NaN", int(out.spf_rep_v1.isna().sum()))
print(out.brand.value_counts().to_dict()); print(len(S)); print(S.groupby(["brand", "tert"], observed=True).id.apply(list).to_string())

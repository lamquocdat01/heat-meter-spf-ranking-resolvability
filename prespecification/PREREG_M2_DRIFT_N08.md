# PREREG — Độ nhạy drift cho M2, N08 (01-12-2026; viết trước khi chạy mã drift)
> Băm và giờ: `P3/PREREG_M2_DRIFT_N08.sha256`. Tham số chép nguyên từ `CP2_DECISION_N08_20261201.md` (điều chỉnh 2) và `PROMPT_N08_P3_20261201.md` (Việc 1). Nhãn bằng chứng trong bài: *pre-specified sensitivity, specified after the main M2 result was known*.
> Mã: `code/p3_drift.py`, seed 20261201 cho phép rút drift. Không gọi mạng; chỉ dùng cache `_data/N08/`.

## 0. Đã biết trước khi viết (toàn bộ `P2/m2_summary.json`)
- n_pairs = 172; |ΔSPF| quan sát, trung vị: 0,1469; Spearman(SPF_S0, SPF_V1) quan sát: 0,8428.
- **A_T1:**
  - d95 trong-hệ 0,01270; d95 giữa-hệ 0,29016; tỉ số 0,0438;
  - hệ có thay đổi phân giải được: 95,9 %;
  - Spearman kỳ vọng (chỉ sai số đo) 0,99968 [0,99942; 0,99981].
- **A_T2:**
  - d95 trong-hệ 0,01212; d95 giữa-hệ 0,17916; tỉ số 0,0677;
  - hệ có thay đổi phân giải được: 95,3 %;
  - Spearman kỳ vọng 0,99976 [0,99960; 0,99985].
- **B_pooled:**
  - d95 trong-hệ 0,01128; d95 giữa-hệ 0,27652; tỉ số 0,0408;
  - hệ có thay đổi phân giải được: 98,3 %;
  - Spearman kỳ vọng 0,99992 [0,99963; 0,99999].
- Chưa chạy bất kỳ phép tính drift nào.

## 1. Tập và mô hình gốc
- **Tập:** như M2 của `P2/PREREG_P2_N08.md` §6: 172 hệ thuộc N_main V1 và thuộc 355 hệ S0. Biến thể A_T1, A_T2, B_pooled; điện `MID2_lt5`; 4 000 rút.
- **Mã gốc:** tái lập đúng hàm `draws` trong `code/p2_mc.py::run_M2`, cùng luồng số ngẫu nhiên: `default_rng(20261130 + 300)`, thứ tự A_T1 (4 000 rồi 1 000) → A_T2 → B_pooled.
- **Biến ngẫu nhiên của drift** rút từ luồng riêng `default_rng(20261201 + k)`, với k là số thứ tự kịch bản. Nhờ vậy, mọi kịch bản dùng chung số ngẫu nhiên gốc.
- **Kiểm:** kịch bản D0 (không drift) phải tái lập `P2/m2_summary.json`, sai khác 0 tới 1e-12.
- **d95 giữa-hệ:** giữ nguyên số của P2 (theo lớp). Drift chỉ tác động phép so trong-hệ.

## 2. Drift — cộng vào sai số của năm sau (V1), độc lập theo hệ
- **D1 — cặp cảm biến nhiệt độ:** δ_s ~ U(−d, +d) K, với d ∈ {0,05; 0,10; 0,20}.
  - ΔT đo được = ΔT thật + δ_s, nên sai số tương đối của nhiệt năm là e_Q,δ = δ_s·W_s^bin.
  - W_s^bin = Σ_b (E_s,b/E_s)/max(c_b; 0,5 K), với E_s,b là nhiệt V1 của hệ s trong bin ΔT b. Bin rộng 0,5 K, từ −2 tới 20 K (cùng bin `BINS` của `code/b3_compute.py`); c_b là tâm bin; sàn 0,5 K như P1/P2.
  - Bin tính từ cache 5 phút V1 (`_data/N08/ts_v1_npz`), trên bước chạy theo định nghĩa P2.
  - Dùng xấp xỉ bậc một δ/ΔT, ghi rõ.
- **D2 — lưu lượng:** e_Q,q ~ U(±1 %) và U(±2 %).
- **D3 — công tơ điện:** e_E,drift ~ U(±0,5 %) và U(±1 %). Cộng vào e_E của năm V1.
- **D4 — thay meter:** trong mỗi lần rút, chọn ngẫu nhiên p ∈ {5; 10; 20} % số hệ. Với các hệ đó, sai số hệ thống nhiệt của năm V1 rút lại độc lập:
  - lớp A: u_k mới (T1: toàn bộ; T2: nửa hệ thống);
  - lớp B: m_s mới. μ theo hãng và β giữ chung (thay bằng meter cùng hãng).
  - Điện không đổi.
- **D5 — kết hợp:** D1 d = 0,10 K + D2 ±1 % + D3 ±0,5 % + D4 10 %.
- **Công thức chung:**
  - e_Q,V1 = e_Q,V1(gốc, hoặc rút lại theo D4) + δ_s·W_s^bin + e_Q,q.
  - e_E,V1 = e_E,V1(gốc) + e_E,drift.
  - Sai số trên ΔSPF và d95 tính như P2.

## 3. Điểm hoà
- Chỉ D1. Lưới d = 0,00; 0,01; …; 0,50 K.
- Với mỗi biến thể, tìm d nhỏ nhất trên lưới thoả:
  - (i) trung vị d95 trong-hệ ≥ 0,147, tức trung vị |ΔSPF| quan sát (0,1469);
  - (ii) trung vị d95 trong-hệ ≥ trung vị d95 giữa-hệ của biến thể.
- Không đạt trong lưới → báo "> 0,50 K".

## 4. Đầu ra
- **`P3/m2_drift_sensitivity.csv`:** mỗi dòng một kịch bản × biến thể. Cột: trung vị d95 trong-hệ; tỉ số trong-hệ/giữa-hệ; tỉ lệ hệ có |ΔSPF| quan sát vượt khoảng trong-hệ (khoảng 95 % của ΔSPF_true không chứa 0); Spearman kỳ vọng (1 000 rút; trung vị và khoảng 95 %).
- **`P3/m2_drift_summary.json`:** kiểm D0, điểm hoà, luật vị trí.
- **`P3/figs/fig7_drift.pdf`** + CSV.

## 5. Luật vị trí (cố định)
- Tỉ số trung vị trong-hệ / giữa-hệ ở **D5, biến thể B_pooled**:
  - **< 0,5** → M2 ở §4.4 và được nhắc trong abstract ở dạng điều kiện;
  - **≥ 0,5** → M2 xuống một mục trong Discussion, không vào abstract và highlights.
- Kết quả nào cũng báo nguyên văn.

## 6. D6 — lệch ΔT ở tải không (khám phá, có nhãn)
- **Bước "tải không"** (5 phút): `heatpump_flowrate` > 0 (đơn vị không quan trọng); `heatpump_elec` < 100 W; flowT và returnT hợp lệ. Trước đó phải có ≥ 30 phút (6 bước liên tiếp) có elec < 100 W.
- **Theo hệ, mỗi năm:** trung vị ΔT = flowT − returnT trên các bước đó; cần ≥ 50 bước, không đủ thì bỏ năm đó.
- **Hai năm:** cửa sổ S0 từ `_data/N08/ts_npz`, cửa sổ V1 từ `_data/N08/ts_v1_npz`, cho 172 hệ. Hiệu = ΔT0_S0 − ΔT0_V1.
- **Báo:** n, trung vị |hiệu|, p90 |hiệu|, phần hệ có |hiệu| > 0,05 / 0,10 / 0,20 K.
- **Vì sao số này không phải drift thuần:**
  - ở tải không, ΔT gồm tổn thất nhiệt trên ống và trong nhà máy;
  - bước DHW hoặc van chuyển hướng;
  - bơm chạy chống đóng băng hoặc tuần hoàn khi xả băng;
  - quán tính nhiệt sau khi máy dừng;
  - độ phân giải cảm biến và lấy trung bình 5 phút;
  - thời tiết khác nhau giữa hai năm.
  - Vì vậy hiệu ở đây là **cận trên thô** của trôi lệch cặp cảm biến, không phải ước lượng.
- **Đầu ra:** `P3/m2_d6_zero_load.csv`.

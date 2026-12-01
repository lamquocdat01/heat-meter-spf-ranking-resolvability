# PREREG P2 — N08: xác nhận trên tập V1 (viết 01-12-2026, trước request V1 đầu tiên)
> Băm sha256 và giờ: `P2/PREREG_P2_N08.sha256`. Không sửa file này sau khi băm. Mọi thay đổi bắt buộc ghi vào mục "Lệch prereg" của `P2_REPORT_N08.md`, kèm kết quả theo prereg nguyên bản nếu tính được.
> Căn cứ: `CP1_DECISION_N08_20261130.md`, `PLAN_N08_v2_20261130.md`, `P1/DESIGN_P1_N08.md` + `ADDENDUM_1` (định nghĩa dùng lại nguyên). Mã: `code/p2_*.py`, seed 20261130 (`numpy.random.default_rng`).

## 0. Việc 0 — nguồn mới
`99 Ref\N08\` không có PDF MID bản EUR-Lex và không có dữ liệu thô giàn OEM mới, kiểm lúc 01-12-2026. Hai file mới nhất (Brudermueller 2025, Günther 2020) do máy tải trong P1.
→ Lớp B dùng **nguyên** `P1/e2_layerB_model.json` (sha256 `4dd2dd48574d24e6e6ed51aa8046563c150d927f05282c5959127384b0dab4ab`) và bootstrap tham số `_data/N08/p1_layerB_boot.npz` (sha256 `bcc6e462fb62f63d96975bfbc95008bfd0ad74f423a3a72f324a96798b657a14`). Không khớp lại.
Không có `MID_CHECK_P2.md`.

## 1. Tập V1
- **Lọc:** hệ public trong `systems.json` (metadata 30-11-2026), biên đo H4, `mid_metering` = 1, và ≥ 330 ngày dữ liệu (`combined_data_length`) trong bảng monthly 12/2024–11/2025 đã cache ở P0. Không có request mới khi lọc.
- **Danh sách:** `P2/v1_ids.csv`, sinh bởi `code/p2_ids.py` (sha256 `d759925386d350a4938f4db81c8420220f9fa740db6126cfb6ec7958c7adb3a2`).
  - **207 hệ:** 174 thuộc cohort S0 (357), 173 thuộc 355 hệ phân tích của S0, 34 hệ ngoài 355.
  - Theo hãng heat meter: Axioma 84, Sontex 81, Kamstrup 39, Sharky 2, Danfoss 1.
- **Cửa sổ:** [2024-12-01 00:00 UTC; 2025-12-01 00:00 UTC), 365 ngày.
  - 5 phút (`interval=300`, `average=1`, cùng 6 feed như S0) cho toàn bộ 207 hệ.
  - Mỗi hệ 2 request: [start; start + 183 ngày) và [start + 183 ngày; end). Cache thô ở `_data/N08/ts_v1/`.
- **Loại khỏi phân tích chính:**
  - (i) Hệ thiếu > 10 % bước. Bước hợp lệ là bước có flowT, returnT và heat đều có giá trị (định nghĩa S0).
  - (ii) Hệ mà API lỗi sau 3 lần thử (5xx → nghỉ 300 s rồi thử lại), hoặc trả `success:false`.
  - Báo số hệ loại theo từng lý do. N_main = số hệ còn lại; cỡ đội hệ của H3 là N_main.
- **SPF báo cáo (SPF_rep):** `combined_cop` của bảng monthly V1, tức giá trị nền tảng dùng để xếp hạng.
  - Kiểm dữ liệu (không phải độ nhạy): Σheat⁺/Σelec⁺ từ chuỗi 5 phút. Báo tương quan và chênh trung vị.

## 2. Định nghĩa (nguyên P1)
- **Bước chạy:** flowT, returnT và heat hợp lệ, `heat > 0` và `elec > 0`. E = heat·300 s. ΔT = flowT − returnT.
- **ΔT_w:** trung bình ΔT trọng số E trên bước chạy.
- **Phần nhiệt < 3 K:** ΣE(ΔT < 3)/ΣE trên bước chạy.
- **Sàn ΔT khi tính MPE:** 0,5 K.
- **ΔΘmin:** 3 K cho Axioma, Sontex, Kamstrup, Danfoss; 2 K cho Sharky và Other (`p1_agg.dtmin_of`). qp = 1,5 m³/h.
- **Chế độ (`p1_agg.regimes`):**
  - "on" = elec > 100 W và heat > 0. Khởi động = sau ≥ 5 phút off.
  - Phủ bàn thử: ΔT ∈ [1,4; 10] K, q ∈ [0,18; 7,2] m³/h, và không phải bước on đầu tiên sau khởi động.
- **Luật đơn vị lưu lượng** (`p1_agg.flow_unit`, chép nguyên):
  - Chỉ xét bước có heat > 500 W, ΔT > 2 K, q > 0. Cần ≥ 100 bước như vậy; ít hơn → "không rõ".
  - Tính r_L/min = median(heat / (q/60 · 4186 · ΔT)) và r_m³/h = median(heat / (q/3,6 · 4186 · ΔT)).
  - Nếu 0,5 < r_L/min < 2 → L/min (hệ số đổi sang m³/h = 0,06).
  - Nếu không, và 0,5 < r_m³/h < 2 → m³/h (hệ số 1).
  - Còn lại → không rõ: Ef = 2 % và q coi như không có.
- **Điện theo dải dòng:**
  - Chỉ xét bước có elec > 0. I = P/(230 V · PF), PF chính 0,8 (độ nhạy 0,5 và 1,0).
  - Dải: < Imin = 0,25 A; Imin–Itr, với Itr = 0,5 A (UNVERIFIED); ≥ Itr.
  - Mỗi hệ: phần điện năng năm ở mỗi dải.

## 3. Cấu hình chính
- **Lớp A** (không gọi là U95):
  - Monte Carlo theo `p1_mc.layerA_draws`: phân bố chữ nhật, sai số cố định cả năm (T1), ×1, ΔΘmin chuẩn, 20 000 rút mỗi hệ.
  - Thành phần MPE trọng số E Ā_k (k = c, t, f) tính trên bước chạy.
- **Lớp B:**
  - Theo `p1_mc.theta_draws` / `layerB_joint`, biến thể gộp, tham số đóng băng như §0.
  - W_s = trung bình trọng số E của 1/ΔT trên bước phủ (on 100 W). Không có bước phủ → dùng W trên mọi bước chạy (sàn 0,5 K).
  - Bất định tham chiếu OEM và BRE như P1.
- **Điện chính `MID2_lt5`:** ±2 % ở mọi dải ≥ Imin; ±5 % dưới Imin. Chữ nhật, hệ thống theo dải, PF 0,8.
  - Áp chung cho lớp A và lớp B: SPF_true = SPF_rep·(1 + e_E)/(1 + e_Q).
- **M1:**
  - 4 000 lần rút chung cho N_main hệ. Lớp B: θ (μ theo hãng, β, σ_m) rút một lần cho mọi hệ trong mỗi lần rút; m_s riêng từng hệ. Lớp A: ε riêng từng hệ.
  - Hàm `p1_mc.m1_from`: cặp phân giải được, độ rộng khoảng hạng 95 % (phân vị 2,5–97,5 của hạng), top 10 % = round(0,1·N_main) hệ có SPF_rep cao nhất, chênh nhỏ nhất phân giải được d95 (= nửa độ rộng 95 % của hiệu + |trung vị hiệu − hiệu báo cáo|).
  - **Các lớp M1:**
    - **A** = lớp A + `MID2_lt5`;
    - **B_pooled** = lớp B gộp + `MID2_lt5` (**chính**);
    - **B_oem**, **B_bre** = lớp B chỉ-OEM / chỉ-BRE + `MID2_lt5`.
    - Để so với P1 (không dùng cho kết luận): A + ±1 % (`E1_1pct`) và B_pooled + ±1 %.
- **Bootstrap theo hệ:** 2 000 lần (seed 20261130).

## 4. Giả thuyết xác nhận
ĐẠT khi cận dưới CI 95 % bootstrap theo hệ vượt (≥) ngưỡng. Luôn báo ước lượng điểm.

| # | Thống kê | Ngưỡng | CI |
|---|---|---|---|
| H1 | Trung vị theo hệ của (ΔT_w − ΔT_tm). ΔT_tm = `combined_flowT_mean − combined_returnT_mean` của bảng monthly V1, tức trung bình thời gian nền tảng báo (đúng cách so 3,63 so với 2,30 K của S0) | ≥ 1,0 K | Bootstrap trung vị |
| H2 | Phần nhiệt toàn tập ở ΔT < 3 K = Σ_s ΣE(ΔT < 3)/Σ_s ΣE | ≥ 0,30 | Bootstrap tỉ số tổng |
| **H3 (chính)** | Độ rộng khoảng hạng 95 % trung vị / N_main, lớp **B_pooled** | ≥ 0,085 | Mỗi lần bootstrap: lấy lại N_main hệ có hoàn lại, xếp hạng lại trong mẫu trên 1 000 lần rút đầu, tính trung vị độ rộng / N_main |
| H4 | Tỉ lệ cặp hệ không phân giải được, lớp **B_pooled** | ≥ 0,20 | Phân giải từng cặp tính trên 4 000 rút. Bootstrap theo hệ bằng trọng số đếm; bỏ cặp một hệ với chính bản sao của nó |

- **Thêm cho H3 và H4:** báo dưới lớp A, B_oem, B_bre.
- **"Đứng vững":** H3 chỉ được gọi là đứng vững khi ĐẠT ở **cả** lớp A lẫn B_pooled.
- **Ghi thêm:** H1 báo cả ΔT trung bình thời gian trên bước chạy (5 phút), chỉ để mô tả.

## 5. Mô tả (không có ngưỡng)
- **Nửa độ rộng 95 % SPF:**
  - lớp A và lớp B (gộp, OEM, BRE) theo hệ và theo hãng meter;
  - mỗi lớp báo với điện chính và với ±1 %.
- **Lệch kỳ vọng theo hãng.**
- **Phần của điện trong phương sai** log SPF: lớp A và lớp B, cho mọi kịch bản điện của ADDENDUM 1.
- **Từ M1, lớp B_pooled:** chênh SPF nhỏ nhất phân giải được (cùng / khác hãng meter × tam phân vị SPF) và xác suất ở lại top 10 %.
- **Bảng Domoney** (`p1_domoney.U_dom`):
  - ΔT_op = trung bình thời gian ΔT trên bước chạy; q_op = trung vị q trên bước chạy (đã đổi đơn vị); độ nhạy: ΔT trọng số năng lượng, chỉ sưởi.
  - So với lớp A (chữ nhật, T1, ×1, điện ±1 % để cùng giả định), lớp B_pooled (±1 %), và đường bao cộng số học (SPF·MPE_w/100 với ΔΘmin chuẩn, qp 1,5).
- **Chế độ bàn thử không phủ** (a)–(d) theo P1, on 50/100/200 W, tổng đội hệ trọng số nhiệt năm, CI bootstrap.
- **Điện năng dưới Imin và dưới Itr:** tỉ lệ hệ có ≥ 5 % điện năng, ở PF 0,5/0,8/1,0.
- **E1:** phần nhiệt theo bin ΔT (< 2, 2–3, 3–4, ≥ 4 K); tách sưởi/DHW (`heatpump_dhw` ≥ 0,5).

## 6. M2 — theo cặp năm (phụ, ghi trước)
- **Tập:** hệ thuộc N_main của V1 **và** thuộc 355 hệ S0 (tối đa 173).
- **Phía S0:**
  - Ā_k, phân bổ theo ngày và W_cov lấy từ `_data/N08/p1_agg.pkl`;
  - phần điện năng theo dải lấy từ `P1/e2_elec_lowload_bands.csv`;
  - SPF lấy từ `spf_site_H4` của S0.
  - **Cửa sổ S0 là dữ liệu đã nhìn.**
- **Định nghĩa:** ΔSPF_rep = SPF_S0 − SPF_V1. Sai số đo trên ΔSPF = ΔSPF_true − ΔSPF_rep, với SPF_true,y = SPF_rep,y·(1 + e_E,y)/(1 + e_Q,y). Cùng một meter cho cả hai năm.
- **Ba biến thể:**
  - **(a) Lớp A, T1:** e_Q,y = Σ_k Ā_k,y·ε_k, cùng ε_k cho hai năm.
  - **(b) Lớp A, T2:** e_Q,y = 0,5·Σ_k Ā_k,y·u_k (u_k chung cho hai năm) + phần theo ngày, xấp xỉ chuẩn như P1, độc lập giữa hai năm.
  - **(c) Lớp B_pooled:** e_Q,y = μ + β(W_y − ¼) + m_s, cùng θ và m_s cho hai năm. Chỉ còn β(W_S0 − W_V1).
  - **Điện trong cả ba:** `MID2_lt5`, ε theo dải chung cho hai năm; e_E,y = Σ_b sh_y,b·a_b·ε_b.
  - 4 000 rút.
- **Trong-hệ:** d95_within(s) = nửa độ rộng 95 % của sai số đo trên ΔSPF + |trung vị|.
- **Giữa-hệ:** d95 của cặp hệ (M1, năm V1, cùng lớp). Với (b), M1 tính lại bằng lớp A T2.
- **Báo:**
  - trung vị d95_within so với trung vị d95_between, và tỉ số giữa hai số;
  - tỉ lệ hệ có khoảng 95 % của ΔSPF_true (ΔSPF_rep − sai số) không chứa 0, tức thay đổi theo năm phân giải được;
  - Spearman(SPF_S0, SPF_V1) quan sát, so với giá trị kỳ vọng nếu chỉ có sai số đo. Kỳ vọng: SPF thật = trung bình hai năm, không đổi; SPF đo năm y = SPF_thật·(1 + e_Q,y)/(1 + e_E,y) với sai số theo (a)/(b)/(c); trung vị và khoảng 95 % qua 1 000 rút.

## 7. Độ nhạy ghi trước (`P2/sensitivity_v1.csv`, mỗi dòng một biến thể)
- **Mỗi dòng báo:**
  - H1, H2, H3, H4: ước lượng, cận dưới CI, ĐẠT/TRƯỢT. "n/a" nếu biến thể không tác động.
  - Ba số mô tả: nửa độ rộng trung vị lớp A, nửa độ rộng trung vị lớp B_pooled (+ điện của biến thể), chênh SPF nhỏ nhất phân giải được trung vị (lớp của biến thể).
  - Biến thể chỉ tác động lớp A thì báo H3, H4 dưới lớp A.

| Biến thể | Tác động |
|---|---|
| Hiệu chỉnh 10 s | H1: ΔT_w + trung vị (ΔT_w,10s − ΔT_w,5m). H2: phần < 3 K − trung vị (phần 5 phút − phần 10 s). Trung vị lấy trên hệ-tuần của mẫu 10 s V1; hệ-tuần < 1 kWh nhiệt bị loại |
| Phân bố tam giác | Lớp A và điện (cả A lẫn B_pooled) |
| T2 (50 % theo ngày) | Lớp A |
| In-service ×2 | Lớp A, gồm cả điện ×2 như P1 |
| Điện ±1 % (`IEC1_lt5`), ±2,5 % (`MID25_lt5`), dưới Imin ±10 % (`MID2_lt10`), dưới Imin bỏ sót (`MID2_miss`) | A và B_pooled |
| On 50 W / 200 W | W_cov, nên lớp B_pooled |
| Sàn ΔT 0,1 / 1,0 K | Lớp A |
| Axioma 2 K | Lớp A. Chỉ để tham khảo: MID không cho phép 2 K |
| Chỉ hệ không thuộc 355 hệ S0 (≈ 34) | H1, H2 |

**Mẫu 10 s (`P2/v1_sample10s.csv`, sha256 `5695a277c9b426eadc8585ccf63876f9028704beb8a2a0de468f769f7f8e0e9a`):**
- 30 hệ, phân tầng hãng × tam phân vị ΔT_w với cận P1 (3,213 / 4,064 K), theo ΔT_w của S0 (chỉ hệ trùng 355). Axioma 4 hệ mỗi ô; Sontex và Kamstrup 3.
- Danh sách id:
  - Axioma: 347 356 448 475 | 280 431 499 518 | 409 441 462 715
  - Kamstrup: 10 109 297 | 118 372 574 | 61 66 241
  - Sontex: 264 363 373 | 53 231 301 | 116 240 276
- **Tuần (UTC, 7 ngày, `interval=10`):** 2025-01-13, 2025-04-14, 2025-07-14, 2025-10-13. 120 request.
- Hệ trong mẫu bị loại khỏi phân tích chính thì vẫn tải, nhưng không dùng.

## 8. X (phụ lục)
- Ba đặc tả S1/S2/S3 như P1 §7. Biến phụ thuộc log(SPF_rep V1); `heat_frac_dhw` từ chuỗi V1.
- Chỉ chạy nếu n ≥ 100 ở S1. Báo (exp(b_Axioma − b_Sontex) − 1)·100 % kèm CI 95 % HC3.

## 9. Tải
- Một tiến trình, ≥ 1,2 s giữa hai request (`hpm_common`), UA như S0, ghi `_data/N08/fetch_log.tsv`.
- Tối đa 900 request mới (dự kiến 414 + 120 = 534).
- Hình kiểm 5 hệ ngẫu nhiên (seed 20261130): `P2/figs/selfcheck_v1_5systems.png`.

## 10. Những gì đã biết trước khi viết PREREG
- **S0** (355 hệ, cửa sổ 30-11-2025 → 30-11-2026):
  - ΔT_w trung vị 3,63 K so với 2,30 K của nền tảng. Trung vị theo hệ của hiệu là 1,30 K; với trung bình trên bước chạy là 0,50 K.
  - Nhiệt < 3 K: 37,2 %; nhiệt ≥ 4 K: 39,5 %.
- **P0:** U95 thăm dò ±0,32 (MPE cộng số học, k = 2); bàn thử: Axioma −1,6 %, Sontex +0,6 %.
- **P1** (khám phá):
  - Lớp A ±0,19; lớp B ±0,14 (±0,16 với `MID2_lt5`).
  - Khoảng hạng 95 % trung vị 55 bậc (lớp B) và 63 bậc (lớp B + `MID2_lt5`) trên 355, tức 15,5 % và 17,7 % cỡ đội hệ. Lớp A + ±1 %: 80 bậc.
  - Cặp không phân giải được: 19,7 % (lớp B) và 22,7 % (lớp B + `MID2_lt5`).
  - 5 phút làm ΔT_w thấp hơn 10 s 0,19 K; nhiệt không phủ 6,3 %.
  - G3: < Imin 2,5 % hệ, < Itr 7,3 % hệ.
- **V1, chỉ từ cache:**
  - Đã thấy số hệ (207), số trùng S0 (174/173) và phân bố hãng meter.
  - `v1_ids.csv` có cột SPF_rep V1 và ΔT_tm nền tảng (đọc từ bảng monthly đã cache, đúng phạm vi được phép), nhưng **chưa tính hay xem thống kê nào** trên hai cột này.
  - Chưa có request chuỗi thời gian V1 nào.
- **Rủi ro biết trước:** 173 hệ trùng S0 nên V1 chủ yếu kiểm tính ổn định theo năm, không phải tập chưa nhìn. Metadata (H4, MID, hãng meter) là của 30-11-2026.

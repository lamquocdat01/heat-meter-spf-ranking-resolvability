# POSTREVIEW PLAN — N08: mười phép kiểm sau phản biện R2 (viết 01-12-2026, trước khi chạy mã)
> Băm và giờ: `P3/POSTREVIEW_PLAN_N08.sha256`. Danh sách E1–E10 chép nguyên từ `PROMPT_N08_P3c_20261201.md` (Việc 1); phần "Cách làm" là chi tiết thực thi, viết trước khi chạy.
> **Nhãn mọi số: "post-review, exploratory".** Không thay số chính (H1–H4 và bảng mô tả đã ghi trước). Mã: `code/p3_postreview.py`. Chỉ dùng cache. Đầu ra: `P3/postreview_E*.json|csv`.
> **Seed chung:** luồng gốc như M1 của P2: `default_rng(20261130 + 200)`, thứ tự rút A → B_pooled → B_oem → B_bre, 4 000 lần rút, điện `MID2_lt5`. Như vậy tái lập đúng ma trận rút của P2. Phép nào cần biến ngẫu nhiên thêm thì rút từ `default_rng(20261201 + 100 + số phép)`.

## Danh sách (chép nguyên)
- **E1 (ý 2):** phần dư σ_ε của lớp B không tự triệt tiêu: 0 % (hiện tại), 50 %, 100 % phương sai σ_ε² coi là sai số hệ thống theo hệ. Báo nửa độ rộng SPF, khoảng hạng, tỉ lệ cặp không phân giải.
- **E2 (ý 3a):** vùng phủ hai chiều ΔT × lưu lượng theo từng nguồn: hộp OEM và hộp BRE riêng, lấy hợp của hai hộp. Báo phần nhiệt nằm trong; riêng phần nhiệt ở ΔT < 3 K nằm trong hộp OEM.
- **E3 (ý 4):** khoảng hạng và tỉ lệ cặp không phân giải của 31 hệ mới, tính trong cả đội hệ và tính riêng giữa 31 hệ.
- **E4 (ý 5):** chênh SPF trung bình nhỏ nhất phân giải được giữa hai **nhóm** n = 5, 20, 50 hệ rút ngẫu nhiên, cùng hãng meter và khác hãng, lớp B gộp và lớp A (500 lần rút nhóm).
- **E5 (ý 6):** chênh nhỏ nhất phân giải được không cộng số hạng lệch kỳ vọng (coi lệch theo hãng là đã hiệu chỉnh), theo bốn mô hình; tách cặp Axioma–Sontex khỏi cặp có hãng chưa thử.
- **E6 (ý 7f):** tỉ lệ cặp không phân giải giữa mỗi hệ và 10 hệ gần nhất theo SPF.
- **E7 (ý 7g):** hội tụ Monte Carlo: trung vị khoảng hạng với 1.000 / 2.000 / 4.000 / 8.000 lần rút.
- **E8 (ý 7d, 8):** sai số chung: 50 % phương sai sai số điện dùng chung cho mọi hệ; 50 % phương sai lớp A dùng chung trong hãng heat meter. Báo khoảng hạng.
- **E9 (ý 10):** phân bố hiệu SPF nền tảng − SPF tính lại (trung vị, tứ phân vị, 5–95 %), nguyên nhân nhận diện được; khoảng hạng khi xếp theo SPF tính lại.
- **E10 (ý 1):** leave-one-meter-out cho lớp B: dải của μ, β và của nửa độ rộng SPF trung vị. Mô hình đóng băng không đổi.
- **Kiểm thêm (không phải phân tích mới):** hai dòng trùng số trong Table A.10 (ý 17) — tìm nguyên nhân.

## Cách làm (cố định trước khi chạy)
- **E1:**
  - Lớp B gộp, như `p1_mc.layerB_joint`, thêm một số hạng √f·σ_ε·Z_s cho mỗi hệ trong mỗi lần rút (Z_s ~ N(0, 1), độc lập theo hệ), với f ∈ {0; 0,5; 1}. σ_ε lấy theo bộ θ bootstrap của lần rút đó.
  - Luồng: `default_rng(20261130 + 200)` rút thẳng lớp B (không rút A trước); Z từ `default_rng(20261201 + 101)`. Mọi f dùng chung số ngẫu nhiên.
  - Báo: trung vị nửa độ rộng, H3 (trung vị khoảng hạng / N), H4. Chỉ ước lượng điểm, không bootstrap.
- **E2:**
  - Hộp OEM: ΔT 1,43–5,84 K, q 0,09–0,16 L/s (0,324–0,576 m³/h). Hộp BRE: ΔT 3,0–10,0 K, q 0,05–2,00 L/s (0,18–7,2 m³/h). Dải lấy từ `P0/lab_errors_by_dt.csv`.
  - Tính trên bước chạy V1 (định nghĩa P2), q đổi đơn vị theo luật của P2. Hệ không rõ đơn vị: bước của nó tính là "không xác định", báo riêng.
  - Báo cho đội hệ (theo trọng số nhiệt): phần nhiệt trong hộp OEM, trong hộp BRE, trong hợp hai hộp; phần nhiệt ở ΔT < 3 K nằm trong hộp OEM, tính theo nhiệt < 3 K.
- **E3:**
  - Ma trận rút B_pooled tái lập của P2.
  - (i) Trong cả đội hệ: trung vị độ rộng khoảng hạng của 31 hệ mới; tỉ lệ không phân giải của mọi cặp có ít nhất một hệ mới.
  - (ii) Riêng 31 hệ: xếp hạng lại trong 31 hệ; trung vị độ rộng / 31; tỉ lệ không phân giải của 465 cặp.
  - Làm cho lớp A và B_pooled.
- **E4:**
  - Mỗi lần rút nhóm (500 lần): hai nhóm rời nhau n hệ. "Cùng hãng" = cả hai nhóm cùng một hãng (Axioma hoặc Sontex, chọn ngẫu nhiên). "Khác hãng" = một nhóm Axioma, một nhóm Sontex.
  - D = trung bình X nhóm 1 − trung bình X nhóm 2. d95 nhóm = nửa độ rộng 95 % + |trung vị D − D báo cáo|; báo trung vị qua 500 lần.
  - n = 50 cùng hãng không khả thi (82 Axioma, 81 Sontex), nên thay bằng n = 40 và ghi rõ. Lớp A và B_pooled.
  - Luồng nhóm: `default_rng(20261201 + 104)`.
- **E5:**
  - Với bốn mô hình (A, B_pooled, B_oem, B_bre; ma trận rút tái lập P2): h95 = nửa độ rộng 95 % của D_ij, không cộng |trung vị − hiệu báo cáo|.
  - Báo trung vị theo: cùng hãng, khác hãng, cặp Axioma–Sontex, cặp có hãng chưa thử (Kamstrup, Danfoss, Sharky). Báo kèm d95 (có số hạng lệch) cùng nhóm.
- **E6:** với mỗi hệ, 10 hệ gần nhất theo SPF báo cáo (|ΔSPF| nhỏ nhất). Tỉ lệ cặp không phân giải trong các cặp đó, cho bốn mô hình.
- **E7:**
  - B_pooled, rút thẳng 8 000 lần từ `default_rng(20261130 + 200)`.
  - Trung vị độ rộng khoảng hạng trên 1 000 / 2 000 / 4 000 / 8 000 lần rút đầu.
  - Báo kèm ma trận P2 (4 000).
- **E8:**
  - (a) B_pooled: e_E = Σ_b s_b·a_b·(√0,5·ε_b,chung + √0,5·ε_b,hệ). ε_b,chung giống nhau cho mọi hệ trong một lần rút. Hai thành phần U(−1, 1).
  - (b) Lớp A: u_k = √0,5·u_k,hãng + √0,5·u_k,hệ. u_k,hãng chung cho mọi hệ cùng hãng heat meter trong một lần rút; điện như P2.
  - Báo H3, H4 (ước lượng điểm). Luồng `default_rng(20261201 + 108)`.
- **E9:**
  - Hiệu = `spf_rep_v1` − `spf_series` (P2/e1_v1_by_system.csv): trung vị, tứ phân vị, 5–95 %.
  - Nguyên nhân: Spearman với `neg_heat_ratio_on100` (xả băng: chuỗi đã cắt nhiệt âm bằng clip ≥ 0, nền tảng thì không rõ), `missing_frac`, `heat_frac_dhw`.
  - Khoảng hạng B_pooled khi thay SPF báo cáo bằng `spf_series`: cùng luồng `default_rng(20261130 + 200)`, rút thẳng.
- **E10:**
  - Bỏ lần lượt từng meter trong 13 meter của mô hình gộp, khớp lại bằng đúng hàm khớp P1 (OLS dự phòng như P1 khi MixedLM không hội tụ; mã chép từ `p1_layerB_fit.fit`, không import vì module đó ghi file).
  - Báo dải μ_Axioma, μ_Sontex, μ_BRE, β, σ_m.
  - Với mỗi bộ, lan truyền lớp B ở **ước lượng điểm** (không bootstrap tham số; vẫn có m_s, tham chiếu, điện MID2_lt5), 2 000 rút, luồng `default_rng(20261201 + 110)`. Báo trung vị nửa độ rộng SPF. Kèm một lần chạy cùng cách với mô hình đủ 13 meter để so.
  - Mô hình đóng băng không đổi.
- **Table A.10:** so sánh số đủ chữ số của hai dòng trong `P2/_sens_h3h4.csv`; đọc mã biến thể. Không chạy lại.

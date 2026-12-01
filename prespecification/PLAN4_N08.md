# PLAN4 — N08: độ nhạy với hai tham số giả định (E15 q_p, E16 hệ số công suất) · ghi trước khi chạy · 01-12-2026

Nhãn mọi số: **exploratory (not pre-specified)**. Mô hình đóng băng, macro H1–H4, E1–E14 không đổi. Chỉ dùng cache (`_data/N08/ts_v1_npz`, `p2_agg.pkl`), 0 request mạng. Mã: `code/p5b_e15_e16.py`. Đầu ra: `P5/postreview_E15_E16.json`.

## Danh sách (chép nguyên từ PROMPT_N08_P5b)
- **E15 — q_p.** Kịch bản giới hạn pháp định (lớp A, cấu hình chính, điện ± 2 %) với q_p = 0,6; 1,5 (hiện tại); 2,5 m³/h áp cho mọi hệ. Báo: nửa độ rộng SPF trung vị, khoảng hạng (bậc và % đội hệ), tỉ lệ cặp không phân giải, phần sai số lưu lượng trong ngân sách. Cùng ma trận rút và seed như dòng chính của bảng độ nhạy.
- **E16 — hệ số công suất.** Phân dải dòng điện với PF = 0,7; 0,8 (hiện tại); 0,9; 1,0. Báo: phần điện năng dưới I_min và giữa I_min–I_tr, nửa độ rộng SPF trung vị và khoảng hạng dưới kịch bản bàn thử gộp và kịch bản pháp định.
- Kiểm: dòng q_p = 1,5 và PF = 0,8 phải tái lập đúng số hiện có; lệch thì dừng và báo.

## Cách tính (cố định trước)
1. Với mỗi hệ OK của V1 (203): đọc npz qua `p2_agg.load_v1`, dựng `run`, `dTr`, `qr`, `Er` đúng như `p2_agg.main`. E15: `A_std` với công thức `comps_f` (ΔΘmin theo `dtmin_of`, sàn 0,5 K) nhưng `af = min(2 + 0,02·q_p/q, 5)` với q_p ∈ {0,6; 1,5; 2,5}; q không xác định → 2 %. E16: phần điện năng theo dải với I = P/(230·PF), PF ∈ {0,7; 0,8; 0,9; 1,0}, I_min 0,25 A, I_tr 0,5 A (như `p1_agg`).
2. Kiểm tái lập dữ liệu: `Abar` q_p = 1,5 trùng `p2_agg.pkl[...]["A"]["std"]["Abar"]` (sai khác tuyệt đối < 1e-9); dải PF = 0,8 trùng `P2/e2_v1_elec_bands.csv` (< 1e-9). Lệch → dừng.
3. Monte Carlo: `rng = default_rng(20261130 + 200)` (seed của `run_M1`); lớp A = `XA(rng, 4000)` (điện MID2_lt5, chữ nhật, F), bench gộp = `layerB_joint(rng, "pooled", 4000, elec="MID2_lt5")` gọi ngay sau, đúng thứ tự `run_M1`. E15: chỉ lớp A, thay `Abar` theo q_p, cùng seed → cùng ma trận rút chuẩn hoá. E16: thay `P.SH` theo PF, chạy A rồi B trên cùng luồng.
4. Thước đo: nửa độ rộng 95 % trung vị (`hw_cols`), khoảng hạng 95 % trung vị (bậc; ÷ 203), tỉ lệ cặp không phân giải (như `m1`), không bootstrap. Phần lưu lượng trong ngân sách = trung vị theo hệ của Ā_f² / ΣĀ_k² (phương sai, sai số chữ nhật độc lập); kèm trung vị Ā_f (%).
5. Kiểm tái lập kết quả: q_p = 1,5 và PF = 0,8 phải cho đúng khoảng hạng (54 bậc A; 40 bậc bench gộp), tỉ lệ cặp không phân giải và nửa độ rộng của `P2/m1_v1_resolvability.json` / `P2/e2_v1_summary.json` (sai khác < 1e-9). Lệch → dừng, báo, không sửa bài.
6. Đưa vào bài: các dòng thêm vào bảng độ nhạy Supplementary (Table S7) và một câu trong §4.2 hoặc §4.3. Nếu khoảng hạng của bất kỳ q_p nào ra ngoài 11,3–31,5 % thì sửa câu nêu dải và ghi trong báo cáo.

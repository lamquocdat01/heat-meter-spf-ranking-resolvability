# POSTREVIEW PLAN 2 — N08: E12 và E11 (viết 01-12-2026, trước khi chạy mã)
> Băm và giờ: `P4/POSTREVIEW_PLAN2_N08.sha256`. Hai mục chép nguyên từ `PROMPT_N08_P4_20261201.md` (Việc 1); phần "Cách làm" là chi tiết thực thi, viết trước khi chạy.
> Nhãn mọi số: **post-review, exploratory.** Không thay số chính (H1–H4, bảng mô tả ghi trước, E1–E10). Mã: `code/p4_e12.py`, `code/p4_e11.py` (nếu có dữ liệu). Chỉ dùng cache; không gửi request tới HeatpumpMonitor.org.

## Hai mục (chép nguyên)
- **E12 — đường sai số mỗi hệ → khoảng hạng.** Dùng SPF nền tảng của 203 hệ. Mỗi hệ nhận sai số tương đối độc lập, phân bố chuẩn, sao cho nửa độ rộng 95 % của SPF ở hệ trung vị bằng u, với u = 0,02; 0,05; 0,075; 0,10; 0,125; 0,15; 0,20; 0,25; 0,30; 0,40. 4.000 lần rút, seed 20261201. Báo theo u: khoảng hạng 95 % trung vị (bậc và % đội hệ), tỉ lệ cặp không phân giải, tỉ lệ cặp không phân giải trong 10 hệ gần nhất. Nội suy tuyến tính ra u làm khoảng hạng bằng 5 % và 10 % đội hệ. Độ nhạy: phân bố chữ nhật; thêm một thành phần chung theo hãng có nửa độ rộng 0,05. Đặt lên đường này các điểm đã có: chỉ-BRE, chỉ-OEM, gộp, lớp A, E1 ở 50 % và 100 %, và dải ± 0,10–0,15 của Domoney. Kiểm: điểm trên đường ở u bằng nửa độ rộng của lớp B gộp phải gần 19,7 %; nếu lệch quá 3 điểm % thì giải thích bằng cấu trúc tương quan, không chỉnh.
- **E11 — tìm dữ liệu bàn thử công khai ở ΔT thấp.** Tìm báo cáo, luận án, bài có bảng hoặc hình số hoá được về sai số heat meter (siêu âm, class 2) ở ΔT < 3 K hoặc lưu lượng 0,6–1,5 m³/h: viện đo lường quốc gia, cơ quan nhà nước, dự án thử nghiệm, và danh mục tham khảo của BRE 2016, AECOM 2016. Tối đa 25 truy vấn và 15 trang mở. Ghi `P4\E11_SEARCH_LOG.md` (truy vấn, nguồn, có dữ liệu hay không, lý do loại). Nếu có ≥ 1 nguồn dùng được: số hoá vào `P4\bench_extra.csv` kèm trang và bảng gốc; chạy **độ nhạy** bằng cách khớp lại đúng dạng mô hình lớp B với dữ liệu gộp, báo nửa độ rộng SPF, khoảng hạng, vùng phủ hai chiều mới. Mô hình đóng băng và số chính không đổi. Không có nguồn nào: ghi rõ, không suy diễn.

## Cách làm (cố định trước khi chạy)
### E12
- **SPF:** `spf_rep_v1` của 203 hệ (`P2/e1_v1_by_system.csv`, status OK). SPF_med là trung vị.
- **Sai số chuẩn (chính):** X_s = SPF_s·(1 + σ·Z_s), Z_s ~ N(0, 1) độc lập theo hệ, với σ = u / (1,96·SPF_med). Nửa độ rộng 95 % ở hệ trung vị đúng bằng u; các hệ khác tỉ lệ theo SPF của mình.
- **Số ngẫu nhiên:** Z (4 000 × 203) rút một lần từ `default_rng(20261201)` và dùng chung cho mọi u (đường trơn).
- **Độ nhạy chữ nhật:** X_s = SPF_s·(1 + a·V_s), V_s ~ U(−1, 1), với a = u / (0,95·SPF_med), vì nửa độ rộng 95 % của U(−a, a) là 0,95a. V rút từ `default_rng(20261201 + 1)`.
- **Độ nhạy thành phần chung theo hãng:** thêm σ_b·C_g(s), với C_g ~ N(0, 1) chung cho mọi hệ cùng hãng heat meter trong một lần rút và σ_b = 0,05 / (1,96·SPF_med). Phần độc lập giữ σ theo u. C rút từ `default_rng(20261201 + 2)`.
- **Chỉ số theo u (mỗi biến thể):**
  - trung vị độ rộng khoảng hạng 95 % (phân vị 2,5–97,5 của hạng; bậc và / 203);
  - tỉ lệ cặp không phân giải (khoảng 95 % của hiệu chứa 0) trên mọi cặp;
  - tỉ lệ đó trong 10 hệ gần nhất theo SPF báo cáo (như E6).
- **Ngưỡng:** nội suy tuyến tính trên lưới u (biến thể chính) để ra u5 và u10, nơi trung vị khoảng hạng bằng 5 % và 10 % của 203.
- **Điểm kịch bản đặt lên đường:** (nửa độ rộng trung vị, khoảng hạng % đội hệ) lấy từ file đã có, không tính lại:
  - chỉ-BRE, chỉ-OEM, gộp, lớp A (điện MID): `P2/e2_v1_summary.json` và `P2/m1_v1_resolvability.json`;
  - E1 ở 50 % và 100 %: `P3/postreview_E1.json`;
  - dải Domoney ±0,10–0,15: vạch dọc.
- **Kiểm:** giá trị của đường chính tại u = nửa độ rộng trung vị lớp B gộp (0,155; nội suy) so với 19,7 %. Lệch > 3 điểm % thì giải thích bằng cấu trúc tương quan (θ chung trong lớp B, lệch theo hãng, SPF-tỉ lệ), không chỉnh.
- **Đầu ra:** `P4/postreview_E12.json`, `P4/postreview_E12_curve.csv`, `P4/figs/fig8_error_to_rank.pdf` (+ csv).

### E11
- WebSearch (standard) và tải trang bằng `requests` với UA trung thực, có kiểm robots.txt, không cookie. ≤ 25 truy vấn, ≤ 15 trang mở; đếm và ghi từng cái vào `P4/E11_SEARCH_LOG.md`.
- **Tiêu chí dùng được:** bảng hoặc hình có sai số năng lượng (hoặc sai số ΔT cùng lưu lượng) của heat meter class 2 (siêu âm ưu tiên), ở ΔT < 3 K hoặc lưu lượng 0,6–1,5 m³/h, có điều kiện thử và tham chiếu rõ, tài liệu công khai hợp lệ.
- **Nếu có:**
  - số hoá vào `P4/bench_extra.csv` (nguồn, trang, bảng hoặc hình, meter, ΔT, q, sai số %, cách số hoá);
  - khớp lại đúng dạng e = μ_g + β(1/ΔT − 1/4) + m_j + ε với dữ liệu gộp (nhóm mới = "extra");
  - lan truyền như lớp B (ước lượng điểm, như E10, 2 000 rút, `default_rng(20261201 + 11)`);
  - báo nửa độ rộng SPF, khoảng hạng, vùng phủ hai chiều với hộp mới.
  - Nhãn: sensitivity.
- **Nếu không:** ghi rõ là không có, không suy diễn.

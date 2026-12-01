# POSTREVIEW PLAN 3 — N08: E13, E14 và chẩn đoán hai dòng trùng (viết 01-12-2026, trước khi chạy mã)
> Băm và giờ: `P4/POSTREVIEW_PLAN3_N08.sha256`. Hai mục chép nguyên từ `PROMPT_N08_P4b_20261201.md` (Việc 1); phần "Cách làm" viết trước khi chạy.
> Nhãn nội bộ: post-review, exploratory. Trong bài dùng nhãn "exploratory (not pre-specified)". Không thay số chính (H1–H4, bảng mô tả, E1–E12). Mã: `code/p4b_e13.py`, `code/p4b_e14.py`, `code/p4b_diag.py`. Chỉ dùng cache.

## Hai mục (chép nguyên)
- **E13 — quan hệ giải tích chuyển giao được (ý 1, 2).**
  - (a) Công thức xấp xỉ: khoảng hạng 95 % trung vị, tính theo phần đội hệ, bằng c·u_ns/s, với u_ns là nửa độ rộng 95 % của phần sai số **không dùng chung** giữa các hệ và s là một thước đo độ phân tán SPF (thử hai lựa chọn ghi trước: IQR/1,349 và nghịch đảo mật độ tại trung vị); ước lượng c từ đường E12.
  - (b) Kiểm bằng Monte Carlo trên: 203 hệ; 355 hệ của năm còn lại (SPF nền tảng trong `s0\`, ghi rõ là dữ liệu đã nhìn); mẫu con ngẫu nhiên n = 50, 100, 150 (200 mẫu mỗi cỡ). Báo sai lệch tương đối của công thức.
  - (c) Tách mỗi kịch bản của bài (chỉ-BRE, chỉ-OEM, gộp, lớp A, E1 50 % và 100 %, in-service × 2) thành phần dùng chung và phần không dùng chung; đặt lên đường theo u_ns; báo sai lệch so với mô hình đầy đủ.
  - (d) Ngưỡng 5 % và 10 % báo dưới dạng u_ns/s, kèm giá trị cho đội hệ này.
- **E14 — mô tả theo ΔT vận hành (ý 9, RQ1).** Từ bảng theo hệ đã có: nửa độ rộng lớp A và phần nhiệt trong vùng có điểm bàn thử, theo tam phân vị ΔT trọng số năng lượng của hệ. Chỉ mô tả; nói rõ dưới lớp B hệ số theo ΔT không khác 0.

## Cách làm (cố định trước khi chạy)
### E13
- **s₁** = IQR(SPF)/1,349.
- **s₂** = 1/f̂(trung vị), với f̂ là mật độ KDE Gauss (băng thông Scott, `scipy.stats.gaussian_kde`) của SPF báo cáo, đánh giá tại trung vị.
- **Ước lượng c:** từ đường E12 biến thể chuẩn (`P4/postreview_E12_curve.csv`), mọi u trên lưới: c = Σ(y·x)/Σ(x²), với x = u/s và y = khoảng hạng theo phần đội hệ (hồi quy qua gốc). Làm cho từng s; báo c, R² và sai lệch tương đối lớn nhất trên lưới. Tham chiếu lý thuyết: với s₂, c ≈ 2.
- **Kiểm Monte Carlo (sai số chuẩn độc lập như E12; u ∈ {0,05; 0,10; 0,20}; 1 000 rút; `default_rng(20261201 + 13)`):**
  - (i) 203 hệ (đường E12 đã có, 4 000 rút);
  - (ii) 355 hệ của năm khám phá: `spf_site_H4`, status OK trong `s0/dt_energy_weighted_by_system.csv`; dữ liệu đã nhìn;
  - (iii) mẫu con không hoàn lại từ 203 hệ, n = 50, 100, 150, 200 mẫu mỗi cỡ.
  - Với mỗi tập: dự báo = c·u/s của chính tập đó (s tính trên tập). Báo sai lệch tương đối (dự báo − Monte Carlo)/Monte Carlo: trung vị và khoảng 5–95 % trên các mẫu.
- **Tách kịch bản:**
  - Phần dùng chung = thành phần rút chung cho mọi hệ (hoặc mọi hệ cùng hãng) trong một lần rút: bộ θ lớp B (μ theo nhóm, β, σ_m), lệch tham chiếu chung OEM/BRE, phân bố μ của hãng chưa thử.
  - Phần không dùng chung = m_s, sai số điện theo dải của từng hệ, mọi sai số lớp A (độc lập theo hệ), và phần σ_ε cố định theo hệ (E1).
  - **u_ns** = trung vị qua hệ của nửa độ rộng 95 % SPF khi θ cố định ở ước lượng điểm của mô hình (`P1/e2_layerB_model.json`, estimate) và tham chiếu chung = 0, còn mọi phần không dùng chung được rút. 4 000 rút, `default_rng(20261201 + 14)`.
  - **Kịch bản:**
    - chỉ-BRE, chỉ-OEM, gộp (điện MID2_lt5), gộp với điện ±1 % (IEC1_lt5);
    - E1 50 % và 100 % (σ_ε ở ước lượng điểm của gộp);
    - lớp A (MID2_lt5);
    - lớp A in-service × 2 (MPE và điện × 2, như P2).
  - **Khoảng hạng mô hình đầy đủ** lấy từ file đã có: P2 `m1_v1_resolvability.json`, `_sens_h3h4.csv` (inservice_x2 | A, elec_IEC1_lt5 | B_pooled); `P3/postreview_E1.json`. Báo dự báo c·u_ns/s₂ và sai lệch.
- **Ngưỡng:** x₅ = 0,05/c, x₁₀ = 0,10/c (với từng s); giá trị cho đội hệ này: u = x·s.
- **Đầu ra:** `P4/postreview_E13.json`, `P4/postreview_E13_checks.csv`, `P4/figs/fig_e13_normalised.pdf` (+ csv).

### E14
- Tam phân vị ΔT_w của 203 hệ (`P2/e1_v1_by_system.csv`, `pd.qcut(…, 3)`). Theo tam phân vị:
  - trung vị nửa độ rộng lớp A (MID2_lt5, `P2/e2_v1_layerA.csv`);
  - phần nhiệt trong hợp hai hộp bàn thử (theo hệ, `P3/postreview_E2_by_system.csv`: in_union/heat) và tổng nhiệt có trọng số;
  - phần nhiệt < 3 K;
  - trung vị nửa độ rộng lớp B gộp (MID2_lt5).
- Kèm câu: dưới lớp B, β không khác 0. Đầu ra `P4/postreview_E14.json` + csv.

### Chẩn đoán hai dòng trùng (Việc 4)
- Tái lập đúng luồng rút của `p2_mc.run_sens` (`default_rng(20261130 + 400)`, cùng thứ tự gọi), lấy ma trận rút của hai biến thể `elec_IEC1_lt5 | A` và `Axioma2K_ref_only | A`.
- **Báo:**
  - cấu hình điện thực dùng (đọc từ mã);
  - ma trận có khác nhau không (max |ΔX|, tương quan);
  - giá trị chưa làm tròn của bốn cột (H3, H3 cận dưới, H4, H4 cận dưới) từ `_sens_h3h4.csv`;
  - trung vị độ rộng khoảng hạng tính lại.
- Đầu ra `P4/diag_identical_rows.json`.

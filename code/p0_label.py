"""P0 Việc 2: gán nhãn TRÙNG / GẦN / NGOẠI VI cho các hit đã lọc (nhãn do LLM đọc tựa + abstract trong lit/novelty_raw_N08.csv).
Đầu ra lit/novelty_scan_N08.csv. Định nghĩa: TRÙNG = ngân sách U(SPF) theo ΔT cho hàng trăm hệ thực địa;
GẦN = sai số đo / bất định của SPF heat pump hoặc của heat meter trong vận hành; NGOẠI VI = dùng cùng dữ liệu/chủ đề nhưng không xét sai số đo."""
import pandas as pd
from pathlib import Path
LIT = Path(__file__).resolve().parent.parent / "lit"
L = [
 ("10.1016/j.applthermaleng.2026.131727", "GẦN", "SPF phụ thuộc hệ đo, GUM, bias +0,25 SPF chủ yếu từ điện; chỉ 7 nhà, không phân giải theo ΔT, không quy ra đội hệ (theo abstract; toàn văn chưa đọc)"),
 ("W2602416315", "GẦN", "RHPP detailed analysis (UCL/DECC): sai số cảm biến và bias trên ~700 site nhưng không có ngân sách U(SPF) theo ΔT (đã đọc tr. 90–93 ở S0)"),
 ("10.3384/ecp20170212", "GẦN", "Bất định số đọc giờ của 266 heat meter district heating (lượng tử hoá); không phải heat pump, không theo ΔT"),
 ("10.46855/energy-proceedings-4091", "GẦN", "Cùng nhóm/chủ đề với bài Linköping: bất định số đọc giờ heat meter DH; không phải heat pump"),
 ("10.1016/j.measurement.2019.107152", "GẦN", "Kiểm định heat meter tại hiện trường bằng clamp-on master meter; sai số meter đang dùng, không phải SPF heat pump"),
 ("10.14279/depositonce-9628", "GẦN", "PTB/VDDW: sai số heat meter với glycol (một nguồn bias đã nêu trong RHPP); không phải ΔT thấp"),
 ("10.1088/1742-6596/2042/1/012085", "GẦN", "So heat meter với bơm đo nhiệt, lượng hoá lỗi lắp cảm biến nhiệt độ trong một toà công nghiệp; 1 site"),
 ("10.1007/s10973-023-12124-1", "GẦN", "Phân tích bất định heat meter bằng hiệu chuẩn tích phân (lab); không thực địa heat pump"),
 ("10.31472/ttpe.1.2022.11", "GẦN", "Kiểm soát đặc tính đo lường heat meter trong vận hành; không phải heat pump"),
 ("10.1109/apeie.2016.7802232", "GẦN", "Sai số cảm biến lưu lượng heat meter sau vận hành dài; tương ứng flow decay trong RHPP; không theo ΔT"),
 ("10.35490/ec3.2023.208", "GẦN", "Sai số dữ liệu smart heat meter độ phân giải thấp; DH, không phải SPF heat pump"),
 ("10.1016/j.jobe.2026.115382", "GẦN", "Performance gap định mức vs thực địa của ASHP; có thể bàn sai số đo (bản đóng, chưa đọc)"),
 ("W3193677498", "GẦN", "Thực địa heat pump Thụy Sĩ Part II: kết quả và phân tích; chương trình FHNW có nêu độ không đảm bảo đo (chưa đọc toàn văn)"),
 ("W3193843502", "GẦN", "Part I: công nghệ, phương pháp đo của chương trình thực địa Thụy Sĩ; có thể có đặc tả đo (chưa đọc)"),
 ("W2585683794", "GẦN", "IEA HPT: ví dụ tốt về đo đạc thực địa heat pump; đặc tả đo, không lượng hoá theo ΔT trên đội hệ (chưa đọc)"),
 ("10.1038/s41467-025-58014-y", "NGOẠI VI", "1023 heat pump, ước hiệu suất từ dữ liệu vận hành; không có ngân sách sai số heat meter"),
 ("10.21203/rs.3.rs-11529036/v1", "NGOẠI VI", "Hiệu suất kỳ vọng theo điều kiện vận hành; không xét sai số đo"),
 ("10.5281/zenodo.24485067", "NGOẠI VI", "Dùng dữ liệu HeatpumpMonitor.org (113 nhà) cho digital twin/linh hoạt; không xét sai số meter"),
 ("10.5281/zenodo.23729326", "NGOẠI VI", "Dùng 206 hệ HeatpumpMonitor.org cho break-point nhu cầu; không xét sai số meter"),
 ("10.5593/sgem2025v/4.2/s16.05", "NGOẠI VI", "Phát hiện bất thường heat pump (có nhắc HeatpumpMonitor trong toàn văn); không xét sai số đo"),
 ("10.1088/1742-6596/3258/1/012025", "NGOẠI VI", "Mô hình đơn giản đánh giá hiệu suất air-to-water; nhắc HeatpumpMonitor; không xét sai số đo"),
 ("10.1016/j.enbuild.2026.118448", "NGOẠI VI", "Đường cong sưởi thích nghi; dùng dữ liệu HeatpumpMonitor; không xét sai số đo"),
 ("10.1016/j.epsr.2026.113520", "NGOẠI VI", "Mô hình ASHP đóng băng/demand response; nhắc HeatpumpMonitor"),
 ("10.1016/j.enbuild.2021.111365", "NGOẠI VI", "SPF thực địa ASHP ở Ireland so với lab; không lượng hoá sai số meter"),
 ("10.1016/j.rser.2020.110275", "NGOẠI VI", "Tổng quan nghiên cứu thực địa ASHP; nêu thiếu dữ liệu công khai, không có ngân sách sai số"),
 ("10.1002/ente.202300379", "NGOẠI VI", "Meta-analysis > 50 heat pump nhà nhiều hộ, nhiệt độ và SPF; không xét sai số meter"),
 ("10.3390/en19010155", "NGOẠI VI", "COP đo vs định mức của 1 ASHP; không ngân sách sai số heat meter"),
 ("10.1017/dce.2024.44", "NGOẠI VI", "Ước SPF từ smart meter không ghép cặp; SPF 'khó đo chính xác' nhưng không xét heat meter"),
 ("10.1016/j.apenergy.2023.121734", "NGOẠI VI", "Chu kỳ bật/tắt heat pump từ smart meter quy mô lớn"),
 ("10.1016/j.apenergy.2017.07.026", "NGOẠI VI", "Hồ sơ phụ tải điện heat pump từ thử nghiệm RHPP"),
 ("10.1016/j.enbuild.2021.110777", "NGOẠI VI", "Nhu cầu nhiệt nửa giờ quốc gia từ dữ liệu thực địa GB"),
 ("10.1016/j.renene.2021.08.130", "NGOẠI VI", "Dự báo hiệu suất mùa từ giám sát động ngắn hạn"),
 ("10.1016/j.energy.2026.142576", "NGOẠI VI", "Giám sát dài hạn ASHP rét đậm, vùng vận hành xác suất; không sai số meter (theo tựa)"),
 ("10.1016/j.egyr.2026.109955", "NGOẠI VI", "GSHP 5 năm giám sát; không ngân sách sai số heat meter (theo tựa)"),
 ("10.2172/2503488", "NGOẠI VI", "DOE cold-climate heat pump field validation"),
 ("10.1016/j.proeng.2017.09.878", "NGOẠI VI", "Sai số heat meter siêu âm do suy giảm âm (lab, không heat pump)"),
 ("10.1016/s1001-6058(15)60466-8", "NGOẠI VI", "Sai số heat meter siêu âm do tạp chất (lab)"),
 ("10.1051/metrology/201708004", "NGOẠI VI", "Giàn mô phỏng thuỷ nhiệt cho bộ phân bổ chi phí nhiệt"),
 ("10.22488/okstate.22.000012", "NGOẠI VI", "Đo hiệu suất GSHP dài hạn Mỹ/châu Âu (trích Gleeson & Lowe)"),
 ("10.1016/j.mex.2026.104120", "NGOẠI VI", "Quy SCOP công bố thành COP theo giờ (trích Gleeson & Lowe)"),
 ("10.7488/era/976", "NGOẠI VI", "Tổng quan bằng chứng sử dụng heat pump (Scotland)"),
 ("10.1016/j.enbuild.2013.07.064", "NGOẠI VI", "Gleeson & Lowe 2013: meta-analysis hiệu suất thực địa; có bàn khác biệt phương pháp đo (seed; chưa đọc toàn văn)"),
]
D = pd.read_csv(LIT / "novelty_raw_N08.csv").fillna("")
D["key"] = D.doi.where(D.doi != "", D.openalex_id)
lab = pd.DataFrame(L, columns=["key", "label", "reason"])
out = lab.merge(D[["key", "doi", "openalex_id", "year", "title", "venue", "is_oa", "oa_url", "src"]], on="key", how="left")
out["doi_or_url"] = out.apply(lambda r: f"https://doi.org/{r.doi}" if r.doi else f"https://openalex.org/{r.key}", axis=1)
miss = out[out.title.isna()].key.tolist()
out = out[["label", "year", "title", "venue", "doi_or_url", "is_oa", "oa_url", "reason", "src"]]
out.to_csv(LIT / "novelty_scan_N08.csv", index=False, encoding="utf-8")
print(len(out), out.label.value_counts().to_dict(), "missing:", miss)

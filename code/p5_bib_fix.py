"""P5 Việc 2: hoàn thiện link tham khảo trong lit/refs.bib (sao lưu lit/refs_p4b.bib trước).
- sepemo2011: ?p=52312 → permalink chính thức (redirect 200, heatpumpingtechnologies.org, 01-12-2026).
- oem_bench_2024: thêm bản lưu Wayback có ngày (archive.org/wayback/available, snapshot 20250901195335).
- en1434_2022: URL trang tiêu chuẩn của EVS (Estonian Centre for Standardisation and Accreditation, cơ quan tiêu chuẩn quốc gia), HTTP 200 ngày 01-12-2026.
IEA HPT Annex 52 đã có URL PDF chính thức trên heatpumpingtechnologies.org (verify_refs PASS) — không đổi."""
import shutil
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; LIT = ROOT / "lit" / "refs.bib"
if not (ROOT / "lit" / "refs_p4b.bib").exists(): shutil.copy(LIT, ROOT / "lit" / "refs_p4b.bib")
B = LIT.read_text(encoding="utf-8")
R = [("  url = {https://heatpumpingtechnologies.org/?p=52312},", "  url = {https://heatpumpingtechnologies.org/publications/system-boundaries-for-spf-calculation/},"),
     ("  url = {https://community.openenergymonitor.org/t/heat-meter-accuracy-testing/27306},\n}",
      "  url = {https://community.openenergymonitor.org/t/heat-meter-accuracy-testing/27306},\n"
      "  note = {Accessed 30 November 2026. Archived copy of 1 September 2025: \\url{https://web.archive.org/web/20250901195335/https://community.openenergymonitor.org/t/heat-meter-accuracy-testing/27306}},\n}"),
     ("  year = {2022},\n  address = {Brussels},\n}", "  year = {2022},\n  address = {Brussels},\n  url = {https://evs.ee/en/evs-en-1434-1-2022},\n}")]
for a, b in R:
    if b in B: continue
    assert B.count(a) == 1, a[:60]; B = B.replace(a, b)
LIT.write_text(B, encoding="utf-8"); print("ok")

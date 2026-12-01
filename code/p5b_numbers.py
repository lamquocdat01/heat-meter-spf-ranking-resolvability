"""P5b: nạp P5/numbers_v5.json (macro v5, không đổi) + macro E15/E16 (exploratory). Ghi P5/numbers_v5b.json, P5/paper/numbers.tex, P5/NUMBER_TRACE_v5b.md."""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; P5 = ROOT / "P5"
NUM = json.load(open(P5 / "numbers_v5.json", encoding="utf-8"))
TRACE = [tuple(x.strip() for x in l.strip().strip("|").split("|")) for l in (P5 / "NUMBER_TRACE_v5.md").read_text(encoding="utf-8").splitlines() if l.startswith("| `")]
TRACE = [(t[0].strip("`\\"), *t[1:]) for t in TRACE]
LAB = "exploratory (not pre-specified), P5b"; SRC = "P5/postreview_E15_E16.json"


def put(name, val, nd, key, pct=False, label=LAB, src=SRC):
    assert re.fullmatch(r"[A-Za-z]+", name) and name not in NUM, name
    v = float(val) * (100 if pct else 1); s = f"{v:,.{nd}f}"
    NUM[name] = {"value": float(val), "text": s, "src": src, "key": key, "label": label}; TRACE.append((name, s, key, src, label))


E = json.load(open(P5 / "postreview_E15_E16.json", encoding="utf-8")); q, f = E["E15_qp"], E["E16_pf"]
put("cQpLo", 0.6, 1, "design constant q_p low", label="design constant (PLAN4)", src="P5/PLAN4_N08.md")
put("cQpHi", 2.5, 1, "design constant q_p high", label="design constant (PLAN4)", src="P5/PLAN4_N08.md")
put("cPfLo", 0.7, 1, "design constant PF low", label="design constant (PLAN4)", src="P5/PLAN4_N08.md")
put("cPfHi", 1.0, 1, "design constant PF high", label="design constant (PLAN4)", src="P5/PLAN4_N08.md")
put("qpAfLo", q["0.6"]["Af_median_pct"], 2, "E15_qp.0.6.Af_median_pct"); put("qpAfHi", q["2.5"]["Af_median_pct"], 2, "E15_qp.2.5.Af_median_pct")
put("qpRank", q["0.6"]["rank_width_frac"], 1, "E15_qp.*.rank_width_frac (identical for 0.6, 1.5, 2.5)", True)
assert q["0.6"]["rank_width_frac"] == q["2.5"]["rank_width_frac"] == q["1.5"]["rank_width_frac"]
put("qpUnresLo", min(v["unresolvable"] for v in q.values()), 1, "min E15_qp.*.unresolvable", True)
put("qpUnresHi", max(v["unresolvable"] for v in q.values()), 1, "max E15_qp.*.unresolvable", True)
put("qpHwLo", min(v["hw_median"] for v in q.values()), 3, "min E15_qp.*.hw_median"); put("qpHwHi", max(v["hw_median"] for v in q.values()), 3, "max E15_qp.*.hw_median")
put("qpFlowShare", q["1.5"]["flow_var_share_median"], 0, "E15_qp.1.5.flow_var_share_median", True)
put("pfLtIminLo", min(v["energy_ltImin_median"] for v in f.values()), 1, "min E16_pf.*.energy_ltImin_median", True)
put("pfLtIminHi", max(v["energy_ltImin_median"] for v in f.values()), 1, "max E16_pf.*.energy_ltImin_median", True)
put("pfMidLo", min(v["energy_Imin_Itr_median"] for v in f.values()), 2, "min E16_pf.*.energy_Imin_Itr_median", True)
put("pfMidHi", max(v["energy_Imin_Itr_median"] for v in f.values()), 2, "max E16_pf.*.energy_Imin_Itr_median", True)
for lay, nm in (("A", "A"), ("B_pooled", "B")):
    r = [v[lay]["rank_width_frac"] for v in f.values()]; assert len(set(r)) == 1, lay
    put(f"pfRank{nm}", r[0], 1, f"E16_pf.*.{lay}.rank_width_frac (identical for all PF)", True)
    put(f"pfHw{nm}Lo", min(v[lay]["hw_median"] for v in f.values()), 3, f"min E16_pf.*.{lay}.hw_median")
    put(f"pfHw{nm}Hi", max(v[lay]["hw_median"] for v in f.values()), 3, f"max E16_pf.*.{lay}.hw_median")
json.dump(NUM, open(P5 / "numbers_v5b.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
with open(P5 / "paper" / "numbers.tex", "w", encoding="utf-8") as fh:
    fh.write("% Sinh tự động bởi code/p5b_numbers.py (P5/numbers_v5.json + macro E15/E16) — không sửa tay\n")
    for k, v in NUM.items(): fh.write(f"\\newcommand{{\\{k}}}{{{v['text']}}}\n")
with open(P5 / "NUMBER_TRACE_v5b.md", "w", encoding="utf-8") as fh:
    fh.write("# NUMBER TRACE v5b — macro ↔ khoá ↔ file nguồn ↔ nhãn (sinh bởi code/p5b_numbers.py)\n\n| Macro | Giá trị | Khoá | File | Nhãn |\n|---|---|---|---|---|\n")
    for r in TRACE: fh.write("| `\\" + r[0] + "` | " + " | ".join(str(x) for x in r[1:]) + " |\n")
print(len(NUM), {k: NUM[k]["text"] for k in list(NUM)[-23:]})

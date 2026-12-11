"""Chấm điểm tự động kết quả run_eval.py.
Cách dùng: python -I score_eval.py <bo-cau-hoi.json> <ket-qua.json> <bang-diem.json>
Thang mỗi câu (2,5 điểm, tổng 100):
  2,5 = đúng văn bản + câu chứa đáp án ở hạng 1-3
  1,5 = đúng văn bản + câu chứa đáp án ở hạng 4-6
  0,5 = có đúng văn bản trong top nhưng đoạn trả về không chứa đáp án
  0   = không tìm thấy văn bản đúng
Câu bẫy (trap) chấm tay: để trống điểm tự động."""
import sys, json, re, unicodedata
sys.stdout.reconfigure(encoding="utf-8")
qs = {q["id"]: q for q in json.load(open(sys.argv[1], encoding="utf-8"))}
rs = json.load(open(sys.argv[2], encoding="utf-8"))
def norm(s): return re.sub(r"\s+", " ", unicodedata.normalize("NFC", s or "")).lower()

def hits(q, data):
    """list of (rank, card_ok, fact_ok, card, heading/ma)"""
    out = []
    if "norms" in data:
        for i, n in enumerate(data.get("norms", []), 1):
            txt = json.dumps(n, ensure_ascii=False)
            out.append((i, q["card"].lower() in (n.get("card_name") or "").lower(), norm(q["fact"]) in norm(txt), n.get("card_name"), n.get("ma_hieu")))
        return out
    for i, r in enumerate(data.get("results", []), 1):
        card = r.get("card_name") or ""
        txt = (r.get("heading") or "") + " " + (r.get("snippet") or "")
        out.append((i, q["card"].lower() in card.lower(), norm(q["fact"]) in norm(txt), card, (r.get("heading") or "")[:80]))
    return out

def score(q, data):
    if q.get("trap"): return None, "chấm tay"
    h = hits(q, data)
    both = [x[0] for x in h if x[1] and x[2]]
    if both and min(both) <= 3: return 2.5, f"đúng ở hạng {min(both)}"
    if both: return 1.5, f"đúng ở hạng {min(both)}"
    if any(x[1] for x in h): return 0.5, "đúng văn bản, đoạn không chứa đáp án"
    return 0.0, "không tìm thấy văn bản đúng"

table = []
for r in rs:
    q = qs[r["id"]]
    row = {"id": q["id"], "lv": q["lv"], "loai": q["loai"]}
    for mode in ("q", "kw"):
        s, why = score(q, r[mode])
        row[mode] = s; row[mode + "_ly_do"] = why
        row[mode + "_top"] = [f"{x[0]}. {x[3]} | {x[4]}" + (" ✓" if x[1] and x[2] else "") for x in hits(q, r[mode])][:6]
        row[mode + "_sec"] = r[mode].get("_sec")
    table.append(row)
json.dump(table, open(sys.argv[3], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
auto = [t for t in table if t["q"] is not None]
for m in ("q", "kw"):
    tot = sum(t[m] for t in auto)
    print(f"{m}: {tot}/{2.5*len(auto)} trên {len(auto)} câu tự chấm; hạng1-3 {sum(t[m]==2.5 for t in auto)}, hạng4-6 {sum(t[m]==1.5 for t in auto)}, sai đoạn {sum(t[m]==0.5 for t in auto)}, trượt {sum(t[m]==0 for t in auto)}")
for t in table:
    print(f"#{t['id']:>2} {t['lv'][:18]:18} q={t['q']} kw={t['kw']} | {t['q_ly_do']} / {t['kw_ly_do']}")

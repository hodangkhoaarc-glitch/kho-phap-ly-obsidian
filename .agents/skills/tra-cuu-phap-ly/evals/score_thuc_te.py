"""Điểm thực tế: đọc TRỌN đoạn tìm được trong chỉ mục (không chỉ đoạn trích 1.150 ký tự).
Cách dùng: python -I score_thuc_te.py <bo-cau-hoi.json> <ket-qua.json>
2,5 = đúng văn bản + đoạn chứa đáp án (và đúng mã khối nếu có) ở hạng 1-3; 1,5 = hạng 4-6; 0 = trượt.
Câu bẫy (39, 40) chấm tay, cộng thêm ở báo cáo."""
import sqlite3, os, sys, json, re, unicodedata
sys.stdout.reconfigure(encoding="utf-8")
db = os.path.join(os.path.expandvars(r"%LOCALAPPDATA%"), "obsidian_legal_cache", "legal_fts_v2.sqlite")
c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
Q = {q["id"]: q for q in json.load(open(sys.argv[1], encoding="utf-8"))}
R = {r["id"]: r for r in json.load(open(sys.argv[2], encoding="utf-8"))}
n = lambda s: re.sub(r"\s+", " ", unicodedata.normalize("NFC", s or "")).lower()
ALT = {33: ("ND-339-2026", "Thời hiệu", "02 năm")}   # nguồn thay thế hợp lệ
out = {}
for i, q in Q.items():
    if q.get("trap"):
        continue
    for m in ("q", "kw"):
        d = R[i][m]; best = None
        if "norms" in d:
            for rank, x in enumerate(d["norms"], 1):
                if q["card"].lower() in (x.get("card_name") or "").lower() and n(q["fact"]) in n(json.dumps(x, ensure_ascii=False)):
                    best = rank; break
        else:
            for rank, r in enumerate(d.get("results", []), 1):
                st = int(str(r.get("lines", "0-0")).split("-")[0] or 0)
                row = c.execute("select content, block_ids from docs where card_name=? and heading=? and start_line=?",
                                (r["card_name"], r["heading"], st)).fetchone()
                full = (row[0] if row else r.get("snippet", "")) + " " + r["heading"]
                bids = (row[1] if row else "") or ""
                ok = (q["card"].lower() in r["card_name"].lower() and n(q["fact"]) in n(full)
                      and (not q["block"] or q["block"] in bids or q["block"] in json.dumps(r.get("block_ids", []))))
                if i in ALT:
                    a = ALT[i]
                    ok = ok or (a[0].lower() in r["card_name"].lower() and a[1] in r["heading"] and n(a[2]) in n(full))
                if ok:
                    best = rank; break
        out[f"{i}-{m}"] = 2.5 if best and best <= 3 else (1.5 if best else 0)
# Câu bẫy: 2,5 nếu công cụ báo khong_tim_thay; nếu không, dùng điểm chấm tay (10/12/2026)
HAND = {(39, "q"): 2.5, (39, "kw"): 2.5, (40, "q"): 1.25, (40, "kw"): 1.25}
trap = {}
for i, q in Q.items():
    if q.get("trap"):
        for m in ("q", "kw"):
            trap[f"{i}-{m}"] = 2.5 if R[i][m].get("khong_tim_thay") else HAND.get((i, m), 0)
print("bẫy:", trap, "| tổng /100: q =", sum(v for k, v in {**out, **trap}.items() if k.endswith("-q")),
      "kw =", sum(v for k, v in {**out, **trap}.items() if k.endswith("-kw")))
for m in ("q", "kw"):
    v = {k: s for k, s in out.items() if k.endswith("-" + m)}
    print(f"{m}: {sum(v.values()):g}/{2.5*len(v):g} | top3 {sum(1 for s in v.values() if s == 2.5)} | 4-6 {sum(1 for s in v.values() if s == 1.5)} | trượt {[k.split('-')[0] for k, s in v.items() if s == 0]}")
print(json.dumps(out))

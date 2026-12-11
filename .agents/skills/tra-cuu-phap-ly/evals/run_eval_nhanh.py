"""Chạy bộ 40 câu trong cùng tiến trình, KHÔNG ghi chỉ mục (ensure_fresh_index bị vô hiệu) – để thử nhanh khi sửa code."""
import sys, os, json, io, time, importlib.util, contextlib
sys.stdout.reconfigure(encoding="utf-8")
V = "H:/My Drive/2. Obsidian Vault/.agents/skills/tra-cuu-phap-ly/"
spec = importlib.util.spec_from_file_location("ols", V + "scripts/obsidian_legal_search.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
m.ensure_fresh_index = lambda *a, **k: None
qs, out = sys.argv[1], sys.argv[2]
res = []
for q in json.load(open(qs, encoding="utf-8")):
    item = {"id": q["id"]}
    for mode in ("q", "kw"):
        buf = io.StringIO(); t = time.time()
        with contextlib.redirect_stdout(buf):
            if q.get("mode") == "norm":
                m.search_norms(q[mode], top=6, as_json=True)
            else:
                m.search_legal(m.DEFAULT_VAULT, q[mode], top=6, as_json=True)
        d = json.loads(buf.getvalue()); d["_sec"] = round(time.time() - t, 3); item[mode] = d
    res.append(item)
json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("xong", out)

"""Chạy bộ câu hỏi kiểm thử qua obsidian_legal_search.py và ghi kết quả JSON.
Cách dùng: python -I run_eval.py <bo-cau-hoi.json> <ket-qua.json> [--top 6]
Mỗi câu chạy 2 kiểu truy vấn: 'q' (câu hỏi nguyên văn) và 'kw' (từ khóa do người tra soạn)."""
import sys, os, json, subprocess, time
sys.stdout.reconfigure(encoding="utf-8")
here = os.path.dirname(os.path.abspath(__file__))
SEARCH = os.path.join(here, "..", "scripts", "obsidian_legal_search.py")
qs_path, out_path = sys.argv[1], sys.argv[2]
top = int(sys.argv[sys.argv.index("--top") + 1]) if "--top" in sys.argv else 6
env = dict(os.environ, PYTHONIOENCODING="utf-8")

def run(args):
    t = time.time()
    p = subprocess.run([sys.executable, "-I", SEARCH] + args + ["--json", "--top", str(top)],
                       capture_output=True, text=True, encoding="utf-8", env=env)
    try:
        data = json.loads(p.stdout)
    except Exception:
        data = {"error": (p.stdout + p.stderr)[-1500:]}
    data["_sec"] = round(time.time() - t, 2)
    return data

res = []
for q in json.load(open(qs_path, encoding="utf-8")):
    item = {"id": q["id"]}
    for mode in ("q", "kw"):
        text = q[mode]
        args = ["--get-norm", text] if q.get("mode") == "norm" else [text]
        item[mode] = run(args)
    res.append(item)
    print(f"#{q['id']:>2} xong", flush=True)
json.dump(res, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("GHI:", out_path)

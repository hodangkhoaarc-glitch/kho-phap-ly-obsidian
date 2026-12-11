#!/usr/bin/env python3
"""
Nạp dữ liệu định mức sửa đổi, bổ sung của Thông tư 85/2026/TT-BXD (hiệu lực 2027-01-15)
từ data/tt85_norms.json vào CSDL norms.sqlite (cả bản cache cục bộ lẫn bản đóng gói trong Vault).
Chạy lại nhiều lần hoàn toàn idempotent.
"""
import json
import os
import shutil
import sqlite3
import sys
import unicodedata
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

HERE = Path(__file__).resolve()
VAULT_DIR = HERE.parents[4] if (HERE.parents[4] / "00_Home.md").is_file() else Path(r"H:\My Drive\2. Obsidian Vault")
DATA_DIR = VAULT_DIR / ".agents" / "skills" / "tra-cuu-phap-ly" / "data"
TT85_JSON = DATA_DIR / "tt85_norms.json"
BUNDLE_DB = DATA_DIR / "norms.sqlite"
_cache_base = Path(os.environ.get("LOCALAPPDATA") or os.environ.get("XDG_CACHE_HOME") or (Path.home() / ".cache"))
CACHE_DB = _cache_base / "obsidian_legal_cache" / "norms.sqlite"


def strip_accents(s: str) -> str:
    s = unicodedata.normalize("NFC", str(s)).replace("đ", "d").replace("Đ", "D")
    nfd = unicodedata.normalize("NFD", s)
    return "".join(c for c in nfd if not unicodedata.combining(c)).lower()


def merge_tt85_into_db(db_path: Path, json_path: Path = TT85_JSON):
    if not db_path.exists():
        raise FileNotFoundError(f"Không tìm thấy {db_path}")
    if not json_path.exists():
        raise FileNotFoundError(f"Không tìm thấy {json_path}")

    tt85_records = json.loads(json_path.read_text(encoding="utf-8"))
    conn = sqlite3.connect(str(db_path))
    cur = conn.cursor()

    cols = {r[1] for r in cur.execute("PRAGMA table_info(norms)").fetchall()}
    if "van_ban" not in cols:
        cur.execute("ALTER TABLE norms ADD COLUMN van_ban TEXT DEFAULT '38/2026/TT-BXD'")
    if "ngay_hieu_luc" not in cols:
        cur.execute("ALTER TABLE norms ADD COLUMN ngay_hieu_luc TEXT DEFAULT '2026-07-01'")
    if "loai_dieu_chinh" not in cols:
        cur.execute("ALTER TABLE norms ADD COLUMN loai_dieu_chinh TEXT DEFAULT ''")

    # Đảm bảo toàn bộ bản ghi TT 38 gốc có đủ metadata hiệu lực
    cur.execute(
        "UPDATE norms SET van_ban = '38/2026/TT-BXD', ngay_hieu_luc = '2026-07-01', loai_dieu_chinh = '' "
        "WHERE van_ban IS NULL OR van_ban = '' OR card_name LIKE 'TT-38-%'"
    )

    # Xóa bản ghi TT 85 cũ (idempotent) khỏi norms và norms_fts
    old_ids = [
        r[0]
        for r in cur.execute(
            "SELECT id FROM norms WHERE van_ban = '85/2026/TT-BXD' OR card_name LIKE 'TT-85-%'"
        ).fetchall()
    ]
    for oid in old_ids:
        cur.execute("DELETE FROM norms_fts WHERE rowid = ?", (oid,))
    if old_ids:
        cur.execute("DELETE FROM norms WHERE van_ban = '85/2026/TT-BXD' OR card_name LIKE 'TT-85-%'")

    # Danh sách mã đã có trong TT 38 để phân loại Sửa đổi, bổ sung vs Bổ sung mới
    tt38_codes = {
        r[0]
        for r in cur.execute("SELECT DISTINCT ma_hieu FROM norms WHERE van_ban = '38/2026/TT-BXD'").fetchall()
    }

    amended_cnt = 0
    added_cnt = 0
    for r in tt85_records:
        ma = r["ma_hieu"].upper()
        nodot = ma.replace(".", "")
        loai_dc = "Sửa đổi, bổ sung" if ma in tt38_codes else "Bổ sung mới"
        if loai_dc == "Sửa đổi, bổ sung":
            amended_cnt += 1
        else:
            added_cnt += 1

        hp_lines = [f"[{c['nhom']}] {c['ten']}: {c['dinh_muc']} {c['don_vi']}".strip() for c in r["hao_phi"]]
        hp_txt = "\n".join(hp_lines)
        hp_json = json.dumps(r["hao_phi"], ensure_ascii=False)

        cur.execute(
            """INSERT INTO norms (ma_hieu, ma_hieu_nodot, ma_goc, card_name, page, nhom_cong_tac,
               ten_cong_tac, dieu_kien, don_vi_tinh, hao_phi_json, hao_phi_text,
               van_ban, ngay_hieu_luc, loai_dieu_chinh)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                ma,
                nodot,
                r["ma_goc"].upper(),
                r["card_name"],
                r["page"],
                r["nhom_cong_tac"],
                r["ten_cong_tac"],
                r["dieu_kien"],
                r["don_vi_tinh"],
                hp_json,
                hp_txt,
                r.get("van_ban", "85/2026/TT-BXD"),
                r.get("ngay_hieu_luc", "2027-01-15"),
                loai_dc,
            ),
        )
        rid = cur.lastrowid
        asc = strip_accents(
            f"{ma} {nodot} {r['ten_cong_tac']} {r['dieu_kien']} {r['nhom_cong_tac']} {hp_txt} tt85 85/2026"
        )
        cur.execute(
            "INSERT INTO norms_fts (rowid, ma_hieu, ten_cong_tac, dieu_kien, nhom_cong_tac, hao_phi_text, ascii_blob) VALUES (?,?,?,?,?,?,?)",
            (rid, ma, r["ten_cong_tac"], r["dieu_kien"], r["nhom_cong_tac"], hp_txt, asc),
        )

    cur.execute("CREATE INDEX IF NOT EXISTS idx_norms_vb ON norms(van_ban)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_norms_hl ON norms(ngay_hieu_luc)")
    conn.commit()

    tot = cur.execute("SELECT COUNT(*), COUNT(DISTINCT ma_hieu) FROM norms").fetchone()
    by_vb = cur.execute("SELECT van_ban, ngay_hieu_luc, COUNT(*) FROM norms GROUP BY van_ban, ngay_hieu_luc").fetchall()
    conn.close()
    return {
        "db_path": str(db_path),
        "tt85_amended": amended_cnt,
        "tt85_added": added_cnt,
        "total_rows": tot[0],
        "distinct_codes": tot[1],
        "by_van_ban": [list(x) for x in by_vb],
    }


def main():
    CACHE_DB.parent.mkdir(parents=True, exist_ok=True)
    if not CACHE_DB.exists() and BUNDLE_DB.exists():
        shutil.copy2(BUNDLE_DB, CACHE_DB)
    rep = merge_tt85_into_db(CACHE_DB)
    # Đồng bộ ngược lại bản đóng gói trong Vault data/
    shutil.copy2(CACHE_DB, BUNDLE_DB)
    rep["synced_bundle"] = str(BUNDLE_DB)
    print(json.dumps(rep, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

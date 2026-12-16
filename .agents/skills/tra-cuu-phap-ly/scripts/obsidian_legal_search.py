#!/usr/bin/env python3
"""
Obsidian Legal Search Engine v2.0
(SQLite FTS5/BM25 + Incremental Sync + Exact Block Resolver + Synonym/Residual Engine + NĐ30 Citation + TT38 5-Digit Norms)

Nguồn tra cứu pháp lý chính thức duy nhất cho toàn bộ hệ sinh thái Ban QLDA ĐTXD xã Tân An Hội
(thay thế hoàn toàn NotebookLM MCP trên cả 2 workspace: 2. Obsidian Vault & 01.QLDA_TAN_AN_HOI).

Ví dụ sử dụng:
  python obsidian_legal_search.py "Điều 3 Luật Xây dựng" --linh-vuc "Xây dựng"
  python obsidian_legal_search.py "dự án nhóm C" --linh-vuc "Đầu tư công"
  python obsidian_legal_search.py "thời hạn bảo hành công trình cấp III" --linh-vuc "Xây dựng" --follow-links
  python obsidian_legal_search.py "nghiệm thu phòng cháy chữa cháy trường mầm non" --linh-vuc "PCCC" --follow-links
  python obsidian_legal_search.py "hạn mức chỉ định thầu" --as-of 2026-12-15 --follow-links
  python obsidian_legal_search.py --get-article "ND-207-2026" "32"
  python obsidian_legal_search.py --get-block "36-2026-VBHN-BTC-Lua-chon-nha-thau" "d78-k4"
  python obsidian_legal_search.py --format-citation "ND-210-2026"
  python obsidian_legal_search.py --get-norm "AB.51311"
  python obsidian_legal_search.py --get-norm "tháo dỡ khuôn cửa gỗ"
  python obsidian_legal_search.py --rebuild
"""
import argparse
import datetime
import glob
import json
import os
import re
import sqlite3
import sys
import time
import unicodedata

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass


def resolve_default_vault() -> str:
    env_v = os.environ.get("OBSIDIAN_LEGAL_VAULT")
    if env_v and os.path.isdir(env_v):
        return env_v
    # Nếu script nằm bên trong <Vault>/.agents/skills/.../scripts/
    here = os.path.abspath(__file__)
    cand_parent = os.path.abspath(os.path.join(os.path.dirname(here), "..", "..", "..", ".."))
    if os.path.isfile(os.path.join(cand_parent, "00_Home.md")):
        return cand_parent
    for p in (r"H:\My Drive\2. Obsidian Vault", r"D:\Google Drive\2. Obsidian Vault"):
        if os.path.isdir(p):
            return p
    return r"H:\My Drive\2. Obsidian Vault"


def resolve_cache_dir() -> str:
    env_c = os.environ.get("OBSIDIAN_LEGAL_CACHE")
    if env_c:
        return env_c
    if os.name == "nt":
        base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
    else:
        base = os.environ.get("XDG_CACHE_HOME") or os.path.join(os.path.expanduser("~"), ".cache")
    return os.path.join(base, "obsidian_legal_cache")


def resolve_norms_db(vault_path: str, cache_dir: str) -> str:
    import shutil
    cached = os.path.join(cache_dir, "norms.sqlite")
    bundled = os.path.join(vault_path, ".agents", "skills", "tra-cuu-phap-ly", "data", "norms.sqlite")
    if os.path.isfile(bundled):
        if (not os.path.isfile(cached)) or (
            os.path.getsize(bundled) != os.path.getsize(cached)
            and os.path.getmtime(bundled) > os.path.getmtime(cached)
        ):
            try:
                os.makedirs(cache_dir, exist_ok=True)
                shutil.copy2(bundled, cached)
            except Exception:
                return bundled
        return cached
    if os.path.isfile(cached):
        return cached
    return cached


DEFAULT_VAULT = resolve_default_vault()
CACHE_DIR = resolve_cache_dir()
DEFAULT_DB_PATH = os.path.join(CACHE_DIR, "legal_fts_v2.sqlite")
DEFAULT_NORMS_DB = resolve_norms_db(DEFAULT_VAULT, CACHE_DIR)

RE_NORM_QUERY = re.compile(r"^\s*([A-ZĐ]{2}\.?\d{2,5}|\d{2}\.\d{3,5}|[A-Z]\d{3,4})\s*$", re.I)
RE_DIEU_QUERY = re.compile(r"\bđiều\s+(\d+[a-z]?)\b", re.I)

# Ánh xạ tên lĩnh vực sang mã 01..11 chuẩn để không bị chồng lấn chuỗi "Đầu tư công"
LINH_VUC_MAP = {
    "01": ("01",),
    "xay dung": ("01",),
    "qlda": ("01",),
    "02": ("02",),
    "dau thau": ("02",),
    "03": ("03",),
    "quy hoach": ("03",),
    "dat dai": ("03",),
    "04": ("04",),
    "dau tu cong": ("04",),
    "ngan sach": ("04",),
    "chi thuong xuyen": ("04",),
    "ke toan": ("04",),
    "05": ("05",),
    "tai san cong": ("05",),
    "ban giao": ("05",),
    "06": ("06",),
    "pccc": ("06",),
    "chua chay": ("06",),
    "cuu nan": ("06",),
    "07": ("07",),
    "moi truong": ("07",),
    "08": ("08",),
    "giao thong": ("08",),
    "duong bo": ("08",),
    "duong thuy": ("08",),
    "09": ("09",),
    "ha tang": ("09",),
    "ha tang ky thuat": ("09",),
    "cap nuoc": ("09",),
    "thoat nuoc": ("09",),
    "chieu sang": ("09",),
    "ngam": ("09",),
    "dien luc": ("09",),
    "luoi dien": ("09",),
    "10": ("10",),
    "thuy loi": ("10",),
    "de dieu": ("10",),
    "thien tai": ("10",),
    "tai nguyen nuoc": ("10",),
    "dap ho chua": ("10",),
    "11": ("11",),
    "quan ly nha nuoc": ("11",),
    "chinh quyen": ("11",),
    "cong vu": ("11",),
    "can bo": ("11",),
    "cong chuc": ("11",),
    "vien chuc": ("11",),
    "dvsncl": ("11",),
    "van thu": ("11",),
    "luu tru": ("11",),
    "thanh tra": ("11",),
    "kiem toan": ("11",),
    "chong lang phi": ("11",),
    "tham nhung": ("11",),
    "khieu nai": ("11",),
    "to cao": ("11",),
    "tiep cong dan": ("11",),
    "xu phat": ("11",),
    "vphc": ("11",),
    "dac thu": ("11",),
}

# Các thẻ giao thoa đa lĩnh vực: lưu vật lý ở 1 thư mục nhưng phải luôn được tìm thấy khi lọc lĩnh vực liên quan
CROSS_DOMAIN_CARDS = {
    "01": (
        "ND-339-2026-ND-CP-Xu-phat-VPHC-xay-dung",
        "QD-821-2026-QD-KTNN-Kiem-toan-du-an-DTXD",
    ),
    "02": (
        "ND-122-2021-ND-CP-Xu-phat-VPHC-ke-hoach-dau-tu",
        "ND-288-2026-ND-CP-Sua-doi-ND-122-2021",
    ),
    "04": (
        "03-VBHN-VPQH-Luat-Dau-tu-cong",
        "ND-85-2025-Huong-dan-Luat-Dau-tu-cong",
        "ND-275-2025-Sua-doi-ND-85",
        "ND-254-2025-Thanh-toan-von-phan-con-ap-dung",
        "ND-193-2026-Quyet-toan-von",
        "TT-73-2026-Mau-bieu-quyet-toan",
    ),
    "05": (
        "TT-141-2025-TT-BTC-Tai-san-co-dinh-hao-mon-khau-hao",
        "TT-65-2021-TT-BTC-Bao-duong-sua-chua-tai-san-cong",
        "TT-151-2026-TT-BTC-Tai-san-ket-cau-ha-tang",
        "ND-44-2024-ND-CP-Tai-san-ket-cau-ha-tang-duong-bo",
        "ND-43-2022-ND-CP-Tai-san-ket-cau-ha-tang-cap-nuoc-sach",
        "ND-74-2026-ND-CP-Tai-san-ket-cau-ha-tang-thuy-loi",
    ),
    "06": (
        "92-2026-VBHN-BXD-QCVN-06-2022-An-toan-chay",
    ),
    "09": (
        "81-2026-VBHN-BXD-QCVN-07-2023-Ha-tang-ky-thuat",
        "QCVN-07-2023-Ha-tang-ky-thuat-Tap-1",
        "QCVN-07-2023-Ha-tang-ky-thuat-Tap-2",
        "QCVN-07-2023-Sua-doi-1-2025",
    ),
}

# Từ điển đồng nghĩa & viết tắt hai chiều trong nghiệp vụ QLDA ĐTXD
SYNONYM_GROUPS = [
    (["pccc"], ["phong chay", "chua chay"]),
    (["cnch"], ["cuu nan", "cuu ho"]),
    (["bcktkt"], ["bao cao kinh te", "kinh te ky thuat"]),
    (["bcnckt"], ["nghien cuu kha thi"]),
    (["tkbvtc"], ["ban ve thi cong"]),
    (["tkcs"], ["thiet ke co so"]),
    (["lcnt"], ["lua chon nha thau"]),
    (["kqlcnt"], ["ket qua lua chon nha thau"]),
    (["khlcnt"], ["ke hoach lua chon nha thau"]),
    (["ehsmt", "e-hsmt", "hsmt"], ["ho so moi thau", "e-hsmt"]),
    (["ehsdt", "e-hsdt", "hsdt"], ["ho so du thau", "e-hsdt"]),
    (["hsyc"], ["ho so yeu cau"]),
    (["dtc"], ["dau tu cong"]),
    (["kbnn"], ["kho bac"]),
    (["gpxd"], ["giay phep xay dung"]),
    (["tmdt"], ["tong muc dau tu"]),
    (["vlxd"], ["vat lieu xay dung"]),
    (["dtm"], ["danh gia tac dong moi truong"]),
    (["truong hoc"], ["giao duc"]),
    (["dap lon"], ["dap ho chua nuoc lon"]),
]

STOPWORDS_VN = {
    "cua", "va", "cac", "cho", "trong", "theo", "voi", "khi", "duoc",
    "tai", "ve", "la", "co", "khong", "nay", "do", "tu", "den", "hay", "hoac",
    "bao", "nhieu", "nao", "nhu", "the", "gi", "sao", "nhung", "phai", "can"
}


def strip_accents(s: str) -> str:
    s = unicodedata.normalize("NFC", str(s)).replace("đ", "d").replace("Đ", "D")
    nfd = unicodedata.normalize("NFD", s)
    return "".join(c for c in nfd if not unicodedata.combining(c)).lower()


def parse_frontmatter(text: str):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return {}, text, 0
    fm_raw, body = m.group(1), text[m.end():]
    fm_line_count = text[:m.end()].count("\n")
    meta = {}
    cur_key = None
    for line in fm_raw.split("\n"):
        km = re.match(r"^([a-zA-Z0-9_]+):\s*(.*)$", line)
        if km:
            cur_key = km.group(1)
            val = km.group(2).strip().strip('"')
            meta[cur_key] = val if val != "" else ""
        elif line.startswith("  - ") and cur_key:
            if not isinstance(meta.get(cur_key), list):
                meta[cur_key] = []
            meta[cur_key].append(line[4:].strip().strip('"'))
    return meta, body, fm_line_count


def infer_ma_linh_vuc(rel_path: str, meta: dict) -> str:
    if meta.get("ma_linh_vuc"):
        return str(meta["ma_linh_vuc"]).zfill(2)
    m = re.search(r"/(0[1-9]|1[0-1])_", "/" + rel_path)
    if m:
        return m.group(1)
    lv_asc = strip_accents(str(meta.get("linh_vuc") or ""))
    for k, codes in LINH_VUC_MAP.items():
        if len(k) > 2 and k in lv_asc:
            return codes[0]
    return ""


RE_TOC_LINE = re.compile(r"^\s*(?:[-*+]\s*)?\[\[#")


def is_toc_line(line: str) -> bool:
    """Dòng thuộc vùng mục lục: liên kết nội bộ, bảng liên kết, dòng trống, gạch ngang, ghi chú ẩn."""
    s = line.strip()
    if not s or s == "---" or s.startswith(("%%", "<!--")):
        return True
    if RE_TOC_LINE.match(s):
        return True
    if s.startswith("|") and ("[[#" in s or re.fullmatch(r"\|[\s:\-|]+\|", s)):
        return True
    return False


def split_legal_sections_v2(body: str, fm_offset: int = 0):
    """Tách văn bản theo dòng chính xác, bảo toàn dòng tiêu đề bảng Markdown khi cắt đoạn dài."""
    lines = body.split("\n")
    chunks = []
    cur_heading = "Phần mở đầu / Thông tin chung"
    cur_kind = "intro"
    cur_lines = []
    cur_start = 1 + fm_offset

    heading_re = re.compile(r"^(#{2,4})\s+(.+)$")

    def flush(end_lineno):
        if not cur_lines:
            return
        full_txt = "\n".join(x[1] for x in cur_lines).strip()
        if len(full_txt) < 25:
            return
        if len(full_txt) <= 4200:
            chunks.append((cur_heading, cur_kind, cur_lines[0][0], cur_lines[-1][0], full_txt))
            return

        # Chia theo ranh giới dòng (~3200 ký tự/phần), lặp lại tiêu đề bảng nếu đang ở trong bảng Markdown
        part_idx = 1
        buf = []
        buf_chars = 0
        active_tbl_header = None

        for lno, ltxt in cur_lines:
            s = ltxt.strip()
            if s.startswith("|") and s.endswith("|"):
                if active_tbl_header is None:
                    active_tbl_header = [ltxt]
                elif len(active_tbl_header) == 1 and re.match(r"^\|\s*[:\-]+", s):
                    active_tbl_header.append(ltxt)
            elif s != "":
                active_tbl_header = None

            buf.append((lno, ltxt))
            buf_chars += len(ltxt) + 1
            if buf_chars >= 3200:
                ptxt = "\n".join(x[1] for x in buf).strip()
                chunks.append((f"{cur_heading} [Phần {part_idx}]", cur_kind, buf[0][0], buf[-1][0], ptxt))
                part_idx += 1
                # Giữ 3 dòng gối đầu hoặc dòng header bảng để không đứt ngữ cảnh
                if active_tbl_header and len(active_tbl_header) == 2:
                    buf = [(lno, active_tbl_header[0]), (lno, active_tbl_header[1])]
                    buf_chars = sum(len(x[1]) for x in buf)
                else:
                    buf = buf[-2:]
                    buf_chars = sum(len(x[1]) for x in buf)

        if buf and sum(len(x[1].strip()) for x in buf) >= 20:
            ptxt = "\n".join(x[1] for x in buf).strip()
            chunks.append((f"{cur_heading} [Phần {part_idx}]", cur_kind, buf[0][0], buf[-1][0], ptxt))

    for idx, line in enumerate(lines, 1):
        real_lno = idx + fm_offset
        hm = heading_re.match(line)
        # Vùng mục lục chỉ gồm dòng liên kết [[#...]], bảng liên kết, dòng trống, '---', ghi chú %%/<!-- -->.
        # Gặp dòng văn bản thật đầu tiên thì kết thúc vùng mục lục: phần sau (quốc hiệu, "Căn cứ...",
        # nội dung không có đề mục) được đưa vào chỉ mục thay vì bị bỏ cùng mục lục (sửa 10/12/2026).
        if not hm and cur_kind == "toc" and not is_toc_line(line):
            flush(real_lno - 1)
            cur_heading = "Phần mở đầu / Nội dung chính"
            cur_kind = "intro"
            cur_lines = [(real_lno, line)]
            cur_start = real_lno
            continue
        if hm:
            h_text = hm.group(2).strip()
            flush(real_lno - 1)
            cur_heading = h_text
            if h_text.startswith(("Mục lục", "Danh mục Phụ lục & Mẫu biểu", "Văn bản cấp dưới")):
                cur_kind = "toc"
            elif re.match(r"^Điều\s+\d+", h_text):
                cur_kind = "dieu"
            elif re.match(r"^(?:Mẫu|Biểu|Phụ biểu)", h_text, re.I) or re.search(r"\b(?:biểu\s*mẫu|mẫu\s*(?:số|pc\d+|0?\d+[a-z]?))\b", h_text, re.I):
                cur_kind = "mau"
            elif re.match(r"^Phụ lục", h_text, re.I):
                cur_kind = "phuluc"
            elif re.match(r"^Chương\s+", h_text, re.I):
                cur_kind = "chuong"
            else:
                cur_kind = "muc"
            cur_lines = [(real_lno, line)]
            cur_start = real_lno
        else:
            cur_lines.append((real_lno, line))
    flush(len(lines) + fm_offset)
    return chunks


def extract_defined_blocks(body: str, fm_offset: int = 0):
    """
    Trích xuất toàn bộ định nghĩa Block ID thực sự ở cuối dòng (bỏ qua callout '>' và code '`...`').
    Với block cấp Khoản (^d16-k2), tự động gom trọn vẹn cả các Điểm a), b), c) trực thuộc Khoản đó.
    """
    lines = body.split("\n")
    re_bid_end = re.compile(r"(?:^|\s)\^([a-zA-Z0-9][a-zA-Z0-9\-]*)\s*$")
    re_heading = re.compile(r"^(#{2,4})\s+(.+)$")
    re_khoan_bid = re.compile(r"^d([0-9a-z]+)-k(\d+)$", re.I)
    re_next_khoan = re.compile(r"^\d+\.[\u2070-\u209f\u00b2\u00b3\u00b9\(\)\d]*\s+\S")

    cur_heading = "Phần mở đầu"
    raw_hits = []
    for idx, line in enumerate(lines):
        s = line.strip()
        if s.startswith(">"):
            continue
        hm = re_heading.match(s)
        if hm:
            cur_heading = hm.group(2).strip()
        m = re_bid_end.search(line)
        if m:
            # Đảm bảo không nằm trong cặp backtick ví dụ
            if "`" in line and re.search(r"`[^`]*\^" + re.escape(m.group(1)) + r"[^`]*`", line):
                continue
            raw_hits.append((idx, m.group(1), cur_heading))

    blocks_out = []
    seen = set()
    for idx, bid, heading in raw_hits:
        if bid in seen:
            continue
        seen.add(bid)
        start_idx = idx
        # Mã khối đứng riêng một dòng sau bảng (cú pháp Obsidian) -> khối là cả bảng phía trên
        if lines[idx].strip() == "^" + bid:
            k = idx - 1
            while k >= 0 and not lines[k].strip():
                k -= 1
            if k >= 0 and lines[k].strip().startswith("|"):
                while k - 1 >= 0 and lines[k - 1].strip().startswith("|"):
                    k -= 1
                start_idx = k
        start_lno = start_idx + 1 + fm_offset
        end_idx = idx
        km = re_khoan_bid.match(bid)
        if km:
            # Gom tiếp các dòng điểm con a), b), c) thuộc khoản này cho đến khoản kế tiếp hoặc Điều/Chương mới
            j = idx + 1
            while j < len(lines):
                sj = lines[j].strip()
                if sj.startswith(("## ", "### ", "#### ")):
                    break
                if re_next_khoan.match(sj):
                    break
                # Bỏ qua dòng cước chú VBHN "(12) Khoản này được sửa đổi..." nếu hết khoản
                end_idx = j
                j += 1
        snippet_lines = [ln for ln in lines[start_idx : end_idx + 1] if not ln.strip().startswith("%%")]
        full_txt = "\n".join(snippet_lines).strip()
        blocks_out.append((bid, heading, start_lno, end_idx + 1 + fm_offset, full_txt))
    return blocks_out


def extract_chunk_block_ids(text: str):
    out = []
    for ln in text.split("\n"):
        if ln.strip().startswith(">"):
            continue
        m = re.search(r"(?:^|\s)\^([a-zA-Z0-9][a-zA-Z0-9\-]*)\s*$", ln)
        if m and m.group(1) not in out:
            out.append(m.group(1))
    return out


def extract_wikilinks(text: str):
    nocode = re.sub(r"`[^`\n]+`", "", text)
    raw = re.findall(r"\[\[([^\]|#\\]+)\\?(?:#[^\]|]+)?(?:\|[^\]]+)?\]\]", nocode)
    return list(dict.fromkeys(r.strip() for r in raw if r.strip()))


def collect_target_files(vault_path: str):
    targets = [
        ("legal_card", os.path.join(vault_path, "00_Obsidian", "02_Van_ban_phap_ly")),
        ("tai_lieu_lam_sach", os.path.join(vault_path, "00_Obsidian", "03_Tai_lieu_lam_sach")),
        ("wiki_crosslink", os.path.join(vault_path, "wiki", "cross-links")),
        ("wiki_topic", os.path.join(vault_path, "wiki", "topics")),
        ("wiki_index", os.path.join(vault_path, "wiki", "indexes")),
        ("cam_nang", os.path.join(vault_path, "00_Obsidian", "01_Cam_nang_va_Danh_muc")),
    ]
    found = {}
    for group_name, root_dir in targets:
        if not os.path.isdir(root_dir):
            continue
        for md_path in sorted(glob.glob(os.path.join(root_dir, "**", "*.md"), recursive=True)):
            rel = os.path.relpath(md_path, vault_path).replace("\\", "/")
            st = os.stat(md_path)
            found[rel] = (group_name, md_path, round(st.st_mtime, 2), st.st_size)
    return found


def init_db_schema(cur):
    cur.execute("""
        CREATE TABLE IF NOT EXISTS file_manifest (
            rel_path TEXT PRIMARY KEY,
            card_name TEXT,
            mtime REAL,
            size INTEGER
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS cards_meta (
            card_name TEXT PRIMARY KEY,
            rel_path TEXT,
            source_group TEXT,
            title TEXT,
            so_hieu TEXT,
            loai_van_ban TEXT,
            co_quan_ban_hanh TEXT,
            ngay_ban_hanh TEXT,
            trich_yeu_nguyen_van TEXT,
            cap_bac TEXT,
            ma_linh_vuc TEXT,
            linh_vuc TEXT,
            trang_thai TEXT,
            ngay_hieu_luc TEXT,
            dieu_chuyen_tiep TEXT,
            thay_the TEXT,
            bi_sua_doi_boi TEXT,
            do_tin_cay TEXT,
            is_ocr INTEGER,
            pdf_link TEXT
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS docs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            rel_path TEXT,
            card_name TEXT,
            source_group TEXT,
            title TEXT,
            so_hieu TEXT,
            cap_bac TEXT,
            ma_linh_vuc TEXT,
            linh_vuc TEXT,
            trang_thai TEXT,
            ngay_hieu_luc TEXT,
            dieu_chuyen_tiep TEXT,
            bi_sua_doi_boi TEXT,
            is_ocr INTEGER,
            heading TEXT,
            chunk_kind TEXT,
            start_line INTEGER,
            end_line INTEGER,
            block_ids TEXT,
            outlinks TEXT,
            pdf_link TEXT,
            content TEXT
        )
    """)
    cur.execute("CREATE INDEX IF NOT EXISTS idx_docs_rel ON docs(rel_path)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_docs_card ON docs(card_name)")
    cur.execute("""
        CREATE VIRTUAL TABLE IF NOT EXISTS docs_fts USING fts5(
            card_name,
            title,
            so_hieu,
            heading,
            content,
            content_ascii,
            tokenize='unicode61'
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS blocks (
            card_name TEXT,
            rel_path TEXT,
            block_id TEXT,
            so_hieu TEXT,
            heading TEXT,
            start_line INTEGER,
            end_line INTEGER,
            full_text TEXT,
            PRIMARY KEY (card_name, block_id)
        )
    """)
    cur.execute("CREATE INDEX IF NOT EXISTS idx_blocks_bid ON blocks(block_id)")


def index_single_file(cur, vault_path: str, rel: str, group_name: str, md_path: str, mtime: float, size: int):
    card = os.path.splitext(os.path.basename(md_path))[0]
    raw = open(md_path, encoding="utf-8", errors="ignore").read().replace("\r\n", "\n")
    meta, body, fm_offset = parse_frontmatter(raw)
    pdf_m = re.search(r"\[[^\]]+\.pdf\]\((file:///[^)]+)\)", body[:2500])
    pdf_link = pdf_m.group(1) if pdf_m else ""

    tags = meta.get("tags", [])
    if isinstance(tags, str):
        tags = [tags]
    is_ocr = 1 if ("can-doi-chieu" in tags or any("ocr" in str(t) for t in tags)) else 0

    title = str(meta.get("title") or card)
    so_hieu = str(meta.get("so_hieu") or "")
    loai_vb = str(meta.get("loai_van_ban") or meta.get("loai_tai_lieu") or "")
    co_quan = str(meta.get("co_quan_ban_hanh") or "")
    ngay_bh = str(meta.get("ngay_ban_hanh") or "")
    trich_yeu = str(meta.get("trich_yeu_nguyen_van") or "")
    default_cap = (
        "0 - Wiki/Cross-Link" if group_name.startswith("wiki")
        else ("3 - Tài liệu làm sạch (/lamsach)" if group_name == "tai_lieu_lam_sach" else "0 - Cẩm nang")
    )
    cap_bac = str(meta.get("cap_bac") or default_cap)
    ma_lv = infer_ma_linh_vuc(rel, meta)
    linh_vuc = str(meta.get("linh_vuc") or "")
    trang_thai = str(meta.get("trang_thai") or "Đang áp dụng")
    ngay_hl = str(meta.get("ngay_hieu_luc") or "")
    dieu_ct = str(meta.get("dieu_chuyen_tiep") or "")
    thay_the = str(meta.get("thay_the") or "")
    sua_doi = str(meta.get("bi_sua_doi_boi") or "")
    do_tin_cay = str(meta.get("do_tin_cay") or "")

    cur.execute(
        """INSERT OR REPLACE INTO cards_meta VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (card, rel, group_name, title, so_hieu, loai_vb, co_quan, ngay_bh, trich_yeu,
         cap_bac, ma_lv, linh_vuc, trang_thai, ngay_hl, dieu_ct, thay_the, sua_doi, do_tin_cay, is_ocr, pdf_link),
    )

    defined_blocks = extract_defined_blocks(body, fm_offset)
    block_text_map = {bid.lower(): btxt for bid, _, _, _, btxt in defined_blocks}
    re_self_bref = re.compile(r"\[\[#\^([a-zA-Z0-9][a-zA-Z0-9\-]*)(?:\|[^\]]*)?\]\]")

    chunks = split_legal_sections_v2(body, fm_offset)
    chunk_cnt = 0
    for heading, ckind, sline, eline, content in chunks:
        if ckind == "toc":
            continue
        bids = ",".join(extract_chunk_block_ids(content))
        links = ",".join(extract_wikilinks(content)[:20])
        cur.execute(
            """INSERT INTO docs (rel_path, card_name, source_group, title, so_hieu, cap_bac, ma_linh_vuc, linh_vuc,
               trang_thai, ngay_hieu_luc, dieu_chuyen_tiep, bi_sua_doi_boi, is_ocr, heading, chunk_kind,
               start_line, end_line, block_ids, outlinks, pdf_link, content)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (rel, card, group_name, title, so_hieu, cap_bac, ma_lv, linh_vuc, trang_thai,
             ngay_hl, dieu_ct, sua_doi, is_ocr, heading, ckind, sline, eline, bids, links, pdf_link, content),
        )
        rowid = cur.lastrowid
        # Mở rộng tham chiếu nội bộ cùng văn bản [[#^d9-k5|khoản 5 Điều 9]] vào cột FTS không dấu (bỏ con số để không lẫn ngưỡng của Điều được dẫn chiếu)
        ref_bids = list(dict.fromkeys(m.group(1).lower() for m in re_self_bref.finditer(content)))
        ref_words = ""
        if ref_bids:
            raw_ref = " ".join(block_text_map.get(rb, "")[:800] for rb in ref_bids if rb in block_text_map)
            ref_words = re.sub(r"\d+", " ", raw_ref)
        ascii_blob = strip_accents(f"{title} {so_hieu} {heading} {content} {ref_words}")
        cur.execute(
            "INSERT INTO docs_fts (rowid, card_name, title, so_hieu, heading, content, content_ascii) VALUES (?,?,?,?,?,?,?)",
            (rowid, card, title, so_hieu, heading, content, ascii_blob),
        )
        chunk_cnt += 1

    for bid, b_heading, bsline, beline, btxt in defined_blocks:
        cur.execute(
            """INSERT OR REPLACE INTO blocks (card_name, rel_path, block_id, so_hieu, heading, start_line, end_line, full_text)
               VALUES (?,?,?,?,?,?,?,?)""",
            (card, rel, bid, so_hieu, b_heading, bsline, beline, btxt),
        )

    cur.execute(
        "INSERT OR REPLACE INTO file_manifest (rel_path, card_name, mtime, size) VALUES (?,?,?,?)",
        (rel, card, mtime, size),
    )
    return chunk_cnt, len(defined_blocks)


def remove_indexed_file(cur, rel: str):
    old_ids = [r[0] for r in cur.execute("SELECT id FROM docs WHERE rel_path = ?", (rel,)).fetchall()]
    for oid in old_ids:
        cur.execute("DELETE FROM docs_fts WHERE rowid = ?", (oid,))
    cur.execute("DELETE FROM docs WHERE rel_path = ?", (rel,))
    cur.execute("DELETE FROM blocks WHERE rel_path = ?", (rel,))
    cur.execute("DELETE FROM cards_meta WHERE rel_path = ?", (rel,))
    cur.execute("DELETE FROM file_manifest WHERE rel_path = ?", (rel,))


def rebuild_index(vault_path: str, db_path: str = DEFAULT_DB_PATH, full: bool = True):
    t0 = time.time()
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    if full and os.path.exists(db_path):
        os.remove(db_path)

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    init_db_schema(cur)

    current_files = collect_target_files(vault_path)
    existing = {
        r[0]: (r[1], r[2])
        for r in cur.execute("SELECT rel_path, mtime, size FROM file_manifest").fetchall()
    }

    removed = set(existing.keys()) - set(current_files.keys())
    for rel in removed:
        remove_indexed_file(cur, rel)

    updated_files = 0
    added_chunks = 0
    added_blocks = 0
    for rel, (group_name, md_path, mtime, size) in current_files.items():
        if not full and rel in existing and existing[rel] == (mtime, size):
            continue
        if rel in existing:
            remove_indexed_file(cur, rel)
        c_cnt, b_cnt = index_single_file(cur, vault_path, rel, group_name, md_path, mtime, size)
        updated_files += 1
        added_chunks += c_cnt
        added_blocks += b_cnt

    conn.commit()
    tot_files = cur.execute("SELECT COUNT(*) FROM file_manifest").fetchone()[0]
    tot_chunks = cur.execute("SELECT COUNT(*) FROM docs").fetchone()[0]
    tot_blocks = cur.execute("SELECT COUNT(*) FROM blocks").fetchone()[0]
    conn.close()

    elapsed = round(time.time() - t0, 2)
    size_mb = round(os.path.getsize(db_path) / (1024 * 1024), 2)
    return {
        "status": "ok",
        "mode": "full" if full else "incremental",
        "db_path": db_path,
        "db_size_mb": size_mb,
        "updated_files": updated_files,
        "removed_files": len(removed),
        "total_files": tot_files,
        "total_chunks": tot_chunks,
        "total_blocks": tot_blocks,
        "elapsed_sec": elapsed,
    }


def ensure_fresh_index(vault_path: str, db_path: str = DEFAULT_DB_PATH):
    if not os.path.exists(db_path):
        rebuild_index(vault_path, db_path, full=True)
        return
    # Kiểm tra nhanh mtime/size để tự động cập nhật file vừa chỉnh sửa
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    try:
        existing = {
            r[0]: (r[1], r[2])
            for r in cur.execute("SELECT rel_path, mtime, size FROM file_manifest").fetchall()
        }
    except sqlite3.OperationalError:
        conn.close()
        rebuild_index(vault_path, db_path, full=True)
        return
    conn.close()

    current = collect_target_files(vault_path)
    need_sync = (len(current) != len(existing)) or any(
        rel not in existing or existing[rel] != (mt, sz)
        for rel, (_, _, mt, sz) in current.items()
    )
    if need_sync:
        rebuild_index(vault_path, db_path, full=False)


# ---- Tiền xử lý câu hỏi tự nhiên (sửa 10/12/2026, P2 của bộ kiểm thử 40 câu) ----
# Từ dừng so khớp CÓ DẤU: tránh bỏ nhầm "bảo" (bảo hành) vì trùng "bao" (bao nhiêu), "tư" (đầu tư) vì trùng "từ"...
STOPWORDS_ACC = {
    "của", "và", "các", "cho", "trong", "theo", "với", "khi", "được", "tại", "về", "là", "có", "không",
    "này", "đó", "do", "từ", "đến", "hay", "hoặc", "bao", "nhiêu", "nào", "như", "thế", "gì", "sao",
    "những", "phải", "cần", "thì", "mà", "ai", "đã", "chưa", "để", "bị", "nên", "vậy", "ra", "lâu",
    "dùng", "mấy", "xin", "hỏi", "ạ", "nhé", "hả",
}
# (mẫu câu hỏi, cụm gợi ý ý định – không bắt buộc khớp, chỉ dùng để cộng điểm xếp hạng / chọn đoạn trích)
QUESTION_PATTERNS = [
    (r"\b(?:là\s+)?bao\s+lâu\b|\bkéo\s+dài\b|\b(?:bao\s+nhiêu|mấy)\s+(?:ngày|tháng|năm)\b",
     ["thoi han", "thoi gian", "khong qua"]),
    (r"\btối\s+đa\b", ["khong qua", "toi da"]),
    (r"\btối\s+thiểu\b", ["toi thieu", "khong duoi", "khong it hon"]),
    (r"\b(?:được\s+)?(?:hiểu|định\s+nghĩa)\s+(?:là\s+)?(?:gì|thế\s+nào|như\s+thế\s+nào)\b|\blà\s+gì\b",
     ["giai thich tu ngu"]),
    (r"\bai\b", ["tham quyen", "quyet dinh"]),
    (r"\b(?:là\s+)?(?:bao\s+nhiêu\s+)?phần\s+trăm\b", []),
    (r"\b(?:là\s+)?bao\s+nhiêu\b", []),
    (r"\b(?:phải|đúng|hay|được|có)\s+không\b|\bcó\s+phải\b|\bhay\s+chưa\b|\bchưa\s*\?", []),
    (r"\b(?:như\s+)?thế\s+nào\b|\bra\s+sao\b", []),
    (r"\b(?:được\s+)?(?:xếp|coi|xem)\s+là\b", []),
    (r"\bnào\b", []),
]
RE_AMOUNT = re.compile(r"\b\d+(?:[.,]\d+)*\s*(?:tỷ|triệu|nghìn|ngàn)(?:\s*đồng)?\b|\b\d+(?:[.,]\d+)*\s*%", re.I)
RE_DATE_Q = re.compile(r"\b\d{1,2}/\d{1,2}/\d{4}\b|\bngày\s+\d{1,2}\s+tháng\s+\d{1,2}\s+năm\s+\d{4}\b", re.I)


def analyze_query(q: str, keep_numbers: bool = False):
    """Tách câu hỏi thành: phần lõi (đưa vào FTS bắt buộc khớp) + cụm mềm (chỉ cộng điểm).
    - Bỏ từ để hỏi ('bao nhiêu', 'bao lâu', 'phải không', 'là gì', 'đã… chưa'...), ghi nhận ý định.
    - Số tiền (15 tỷ, 1,5%) và ngày tháng (15/6/2026) không bắt buộc khớp (văn bản ghi ngưỡng '20 tỷ', không ghi '15 tỷ')
      nhưng vẫn cộng điểm khi đoạn văn chứa đúng cụm đó."""
    q_nfc = unicodedata.normalize("NFC", q.strip())
    core = q_nfc
    soft = []
    intents = set()
    for pat, hints in QUESTION_PATTERNS:
        if re.search(pat, core, re.I):
            soft.extend(hints)
            if hints:
                intents.add(hints[0])
            core = re.sub(pat, " ", core, flags=re.I)
    if re.search(r"\bđã\b", core, re.I) and re.search(r"\bchưa\b", q_nfc, re.I):
        core = re.sub(r"\bđã\b|\bchưa\b", " ", core, flags=re.I)
    nums = []
    for rx in (RE_AMOUNT, RE_DATE_Q):
        for m in rx.finditer(core):
            nums.append(re.sub(r"\s+", " ", strip_accents(m.group(0))))
        if not keep_numbers:
            core = rx.sub(" ", core)
    core = re.sub(r"[?!]", " ", core)
    core = re.sub(r"\s+", " ", core).strip(" ,.;:")
    return {"core": core or q_nfc, "soft": list(dict.fromkeys(s for s in soft if s.strip())),
            "nums": list(dict.fromkeys(nums)), "intents": intents}


def core_terms(core: str):
    """Từ khóa có nghĩa (không dấu) của phần lõi – dùng tính độ phủ và chọn đoạn trích."""
    out = []
    for t in re.findall(r"\w+", core):
        tl = t.lower()
        if tl in STOPWORDS_ACC:
            continue
        a = strip_accents(t)
        if len(a) >= 2 or a.isdigit():
            out.append(a)
    return list(dict.fromkeys(out))


def build_fts_query_v2(q: str, mode: str = "and", keep_numbers: bool = False):
    """
    Xây dựng truy vấn FTS5 thông minh:
    - Bỏ từ để hỏi / số tiền / ngày tháng khỏi phần bắt buộc (analyze_query).
    - Giữ đầy đủ token 1 ký tự quan trọng (số Điều '3', nhóm 'A/B/C', cấp 'I/V', điểm 'a..đ').
    - Mở rộng từ đồng nghĩa & từ viết tắt hai chiều (PCCC <-> phòng cháy chữa cháy, BCKTKT, LCNT...).
    - Nới lỏng điều khoản loại trừ ('cấp II/III/IV' -> khớp cả 'còn lại').
    - mode='or': nối các mệnh đề bằng OR (bước thử lại khi AND quá chặt).
    """
    q_nfc = analyze_query(q, keep_numbers=keep_numbers)["core"]
    q_asc = strip_accents(q_nfc)

    # 2. Tách tất cả token (GIỮ CẢ TOKEN 1 KÝ TỰ như 3, C, I, a)
    raw_tokens = re.findall(r"[\w\.\-/]+", q_nfc)
    tok_asc = [strip_accents(t.strip(".-/")) for t in raw_tokens]

    # 1. Phát hiện cụm từ viết tắt / đồng nghĩa; chỉ "tiêu thụ" đúng các token ở vị trí khớp
    synonym_clauses = []
    consumed_idx = set()
    for abbrs, phrases in SYNONYM_GROUPS:
        matched = False
        for cand in abbrs + phrases:
            ct = cand.split()
            n = len(ct)
            for i in range(len(tok_asc) - n + 1):
                if tok_asc[i:i + n] == ct:
                    matched = True
                    consumed_idx.update(range(i, i + n))
        if matched:
            alts = [f'"{ab}"' for ab in abbrs] + [f'"{ph}"' for ph in phrases]
            synonym_clauses.append("(" + " OR ".join(dict.fromkeys(alts)) + ")")

    token_clauses = []
    for idx, t in enumerate(raw_tokens):
        safe = t.replace('"', "").strip(".-/")
        if not safe:
            continue
        asc = strip_accents(safe)
        if idx in consumed_idx:
            continue
        if len(asc) == 1 and not (asc.isdigit() or asc in ("a", "b", "c", "d", "e", "g", "h", "i", "k", "v", "x")):
            continue
        if safe.lower() in STOPWORDS_ACC and (len(raw_tokens) >= 5 or safe.lower() in ("bao", "nhiêu", "lâu", "gì", "nào")):
            continue
        if mode == "or" and len(asc) < 2 and not asc.isdigit():
            continue

        # Điều khoản loại trừ cho cấp công trình (cấp II, III, IV thường nằm trong "các công trình còn lại")
        prev_asc = strip_accents(raw_tokens[idx - 1]) if idx > 0 else ""
        if prev_asc == "cap" and asc in ("ii", "iii", "iv", "2", "3", "4"):
            token_clauses.append(f'("{safe}" OR "{asc}" OR "con lai")')
        elif asc != safe.lower():
            token_clauses.append(f'("{safe}" OR "{asc}")')
        else:
            token_clauses.append(f'"{safe}"')

    all_clauses = synonym_clauses + token_clauses
    if not all_clauses:
        return f'"{q_nfc.replace(chr(34), "")}"'
    return (" OR " if mode == "or" else " AND ").join(dict.fromkeys(all_clauses))


def best_snippet(content: str, terms, phrases, limit: int = 1150):
    """Chọn cửa sổ dòng liên tiếp (≤ limit ký tự) chứa nhiều từ khóa/cụm ý định nhất, giữ dòng đề mục ở đầu.
    Thay cho content[:limit] – đáp án nằm ở khoản sau của một Điều dài không còn bị cắt mất."""
    if len(content) <= limit:
        return content
    lines = content.split("\n")
    la = [strip_accents(l) for l in lines]
    term_res = [re.compile(r"(?<![a-z0-9])" + re.escape(t) + r"(?![a-z0-9])") for t in terms]

    def lscore(i):
        s = sum(1 for rx in term_res if rx.search(la[i]))
        s += sum(2.5 for p in phrases if p and p in la[i])
        return s

    sc = [lscore(i) for i in range(len(lines))]
    head = lines[0] if lines and lines[0].lstrip().startswith("#") else ""
    budget = limit - (len(head) + 3 if head else 0)
    best = (-1.0, 0, 0)
    for i in range(len(lines)):
        tot, length, j = 0.0, 0, i
        while j < len(lines) and length + len(lines[j]) + 1 <= budget:
            length += len(lines[j]) + 1
            tot += sc[j]
            j += 1
        if j == i:
            tot, j = sc[i], i + 1
        if tot > best[0]:
            best = (tot, i, j)
    _, i, j = best
    if i == 0 or (head and i == 1):
        win = "\n".join(lines[0:j])
        if len(win) > limit:
            win = win[:limit]
        return win + ("\n…" if j < len(lines) else "")
    win = "\n".join(lines[i:j])
    if len(win) > budget:  # một dòng quá dài: cắt quanh vị trí khớp đầu tiên
        wa = strip_accents(win)
        pos = min([m.start() for rx in term_res for m in [rx.search(wa)] if m] or [0])
        st = max(0, pos - 250)
        win = ("…" if st else "") + win[st:st + budget]
    return (head + "\n…\n" if head else "…\n") + win + ("\n…" if j < len(lines) else "")


PROVINCES_ASC = [
    "ha noi", "hue", "quang ninh", "cao bang", "lang son", "lai chau", "dien bien", "son la", "thanh hoa",
    "nghe an", "ha tinh", "tuyen quang", "lao cai", "thai nguyen", "phu tho", "bac ninh", "hung yen",
    "hai phong", "ninh binh", "quang tri", "da nang", "quang ngai", "gia lai", "khanh hoa", "lam dong",
    "dak lak", "dong nai", "tay ninh", "can tho", "vinh long", "dong thap", "ca mau", "an giang",
    "binh duong", "ba ria", "vung tau", "long an", "ben tre", "tien giang", "tra vinh", "soc trang",
    "bac lieu", "hau giang", "kien giang", "binh phuoc", "binh thuan", "ninh thuan", "phu yen",
    "binh dinh", "quang nam", "kon tum", "dak nong", "quang binh", "thai binh", "nam dinh", "ha nam",
    "hai duong", "vinh phuc", "bac giang", "yen bai", "ha giang", "bac kan", "hoa binh",
]
LAW_NAME_STOP = {"thì", "quy", "có", "về", "đối", "được", "là", "cho", "khi", "của", "theo", "năm", "số",
                 "hiện", "hành", "mới", "sửa", "và", "hoặc", "thế", "nào", "gì", "này", "đó", "như", "ra"}


def detect_out_of_scope(cur, query: str, rows_full):
    """Tín hiệu 'không tìm thấy': câu hỏi nêu tên Luật / tỉnh mà vault không có văn bản tương ứng."""
    reasons = []
    q = unicodedata.normalize("NFC", query)
    titles = None
    for m in re.finditer(r"\bLuật\s+", q):
        toks = []
        for t in re.findall(r"[^\s,.;:?!()]+", q[m.end():])[:8]:
            if t.lower() in LAW_NAME_STOP or re.match(r"^\d", t):
                break
            toks.append(t)
        if len(toks) < 1 or len(" ".join(toks)) < 4:
            continue
        if titles is None:
            titles = [strip_accents(f"{r[0]} {r[1]} {r[2]}".replace("-", " ").replace("_", " "))
                      for r in cur.execute("SELECT card_name, title, trich_yeu_nguyen_van FROM cards_meta WHERE source_group IN ('legal_card', 'tai_lieu_lam_sach')")]
        found = False
        for k in range(len(toks), 0, -1):
            name = "luat " + strip_accents(" ".join(toks[:k]))
            if k < len(toks) and k < 2:
                break
            if any(name in t for t in titles):
                found = True
                break
        if not found:
            reasons.append(f"Vault không có văn bản 'Luật {' '.join(toks)}'.")
    q_asc = strip_accents(q)
    if not re.search(r"ho chi minh|tp\.?\s*hcm|thanh pho hcm|sai gon", q_asc):
        blob = " ".join(strip_accents(f"{r['card_name']} {r['title']} {r['content']}") for r in rows_full)
        for p in PROVINCES_ASC:
            if re.search(r"(?<![a-z])" + p + r"(?![a-z])", q_asc) and not re.search(r"(?<![a-z])" + p + r"(?![a-z])", blob):
                reasons.append(f"Không có kết quả nào nhắc tới '{p.title()}' – vault chưa có văn bản riêng của địa phương này.")
    return reasons


def resolve_linh_vuc_sql(linh_vuc: str):
    if not linh_vuc:
        return "", []
    lv_asc = strip_accents(linh_vuc.strip())
    matched_codes = []
    for key, codes in LINH_VUC_MAP.items():
        if key == lv_asc or (len(key) > 2 and key in lv_asc):
            for c in codes:
                if c not in matched_codes:
                    matched_codes.append(c)
    if matched_codes:
        placeholders = ",".join("?" for _ in matched_codes)
        extra_cards = []
        for mc in matched_codes:
            for cname in CROSS_DOMAIN_CARDS.get(mc, ()):
                if cname not in extra_cards:
                    extra_cards.append(cname)
        if extra_cards:
            c_ph = ",".join("?" for _ in extra_cards)
            return f"(d.ma_linh_vuc IN ({placeholders}) OR d.card_name IN ({c_ph}))", matched_codes + extra_cards
        return f"d.ma_linh_vuc IN ({placeholders})", matched_codes
    return "d.linh_vuc LIKE ?", [f"%{linh_vuc}%"]


def evaluate_as_of_warnings(item: dict, as_of: str):
    warnings = []
    eff_date = as_of or datetime.date.today().isoformat()
    nhl = item.get("ngay_hieu_luc") or ""
    has_iso_nhl = bool(nhl and re.match(r"^\d{4}-\d{2}-\d{2}$", nhl))
    is_future_effective = has_iso_nhl and (eff_date < nhl)

    if item.get("is_ocr"):
        warnings.append("🟠 NGUỒN OCR (can-doi-chieu): Bắt buộc mở PDF gốc đối chiếu con số/điều khoản trước khi chốt.")
    tt = item.get("trang_thai", "")
    if tt and tt != "Đang áp dụng":
        if tt == "Sắp có hiệu lực" and has_iso_nhl and not is_future_effective:
            # Đã đến / vượt ngày hiệu lực: tự động áp dụng, không cảnh báo "Sắp có hiệu lực" nữa
            pass
        elif tt == "Sắp có hiệu lực" and is_future_effective:
            # Sẽ hiển thị cảnh báo CHƯA CÓ HIỆU LỰC rõ ràng ở khối dưới
            pass
        else:
            warnings.append(f"⚠️ Trạng thái hiệu lực: {tt}.")
    if item.get("bi_sua_doi_boi"):
        warnings.append(f"⚠️ Đã có lớp sửa đổi/bổ sung: {item['bi_sua_doi_boi']} (kiểm tra ghép đúng điều khoản sửa đổi).")

    if is_future_effective:
        warnings.append(f"🛑 CHƯA CÓ HIỆU LỰC tại ngày {eff_date} (văn bản có hiệu lực từ {nhl})! Không được áp dụng ngược.")

    if eff_date >= "2027-01-15" and item.get("card_name") in (
        "TT-38-2026-Dinh-muc-xay-dung",
        "TT-38-2026-PL-2-Xay-dung",
        "TT-38-2026-PL-4-Lap-dat-thiet-bi",
        "TT-38-2026-PL-6-Sua-chua",
        "TT-38-2026-PL-7-Vat-lieu",
    ):
        warnings.append("🛑 MỐC 15/01/2027: Thông tư 85/2026/TT-BXD đã có hiệu lực — áp dụng các định mức sửa đổi, bổ sung tại TT 85/2026/TT-BXD và quy định chuyển tiếp Điều 3.")

    if not as_of:
        return warnings

    if as_of >= "2027-01-01" and item.get("card_name") == "QCVN-01-2021-Quy-hoach-xay-dung":
        warnings.append("🛑 MỐC 01/01/2027: Kiểm tra TT 46/2026/TT-BXD ban hành QCVN 01:2026/BXD và điều khoản chuyển tiếp.")
    if as_of >= "2027-03-01" and item.get("ma_linh_vuc") == "02":
        warnings.append("🛑 MỐC 01/03/2027: Luật Đấu thầu sửa đổi (thông qua 21/11/2026) đã đến mốc hiệu lực chung 01/03/2027 — bắt buộc kiểm tra Nghị định/Thông tư hướng dẫn mới.")
    return warnings


def _resolve_norms_by_effective_date(norm_rows, eff_date: str, top: int, is_exact_code: bool):
    """
    Hợp nhất các phiên bản của cùng 1 mã hiệu (TT 38/2026 hiệu lực 2026-07-01 vs TT 85/2026 hiệu lực 2027-01-15)
    theo đúng ngày áp dụng eff_date:
    - Nếu eff_date < 2027-01-15: bản TT 38 đứng chính, đính kèm thông tin sắp sửa đổi TT 85; mã chỉ có ở TT 85 gắn nhãn CHƯA CÓ HIỆU LỰC.
    - Nếu eff_date >= 2027-01-15: bản TT 85 tự động đứng chính (thay thế bản cũ TT 38 cùng mã hiệu).
    """
    from collections import OrderedDict

    def _row_meta(r):
        keys = r.keys()
        vb = (r["van_ban"] if "van_ban" in keys else None) or "38/2026/TT-BXD"
        nhl = (r["ngay_hieu_luc"] if "ngay_hieu_luc" in keys else None) or "2026-07-01"
        ldc = (r["loai_dieu_chinh"] if "loai_dieu_chinh" in keys else None) or ""
        return vb, nhl, ldc

    groups = OrderedDict()
    for r in norm_rows:
        ma = r["ma_hieu"]
        groups.setdefault(ma, []).append(r)

    resolved = []
    for ma, rows in groups.items():
        active = []
        upcoming = []
        for r in rows:
            vb, nhl, ldc = _row_meta(r)
            if nhl <= eff_date:
                active.append((nhl, vb, ldc, r))
            else:
                upcoming.append((nhl, vb, ldc, r))
        active.sort(key=lambda x: x[0], reverse=True)
        upcoming.sort(key=lambda x: x[0])

        if active:
            nhl, vb, ldc, chosen = active[0]
            replaced_from = [f"{ovb} (HL {onhl})" for onhl, ovb, _, _ in active[1:]]
            item = {
                "ma_hieu": chosen["ma_hieu"],
                "ma_goc": chosen["ma_goc"],
                "card_name": chosen["card_name"],
                "page": chosen["page"],
                "van_ban": vb,
                "ngay_hieu_luc": nhl,
                "loai_dieu_chinh": ldc,
                "trang_thai_ap_dung": "Đang áp dụng",
                "nhom_cong_tac": chosen["nhom_cong_tac"],
                "ten_cong_tac": chosen["ten_cong_tac"],
                "dieu_kien": chosen["dieu_kien"],
                "don_vi_tinh": chosen["don_vi_tinh"],
                "hao_phi": json.loads(chosen["hao_phi_json"]),
                "warnings": [],
            }
            if replaced_from:
                item["thay_the_phien_ban"] = replaced_from
            if upcoming:
                u_nhl, u_vb, u_ldc, u_row = upcoming[0]
                item["warnings"].append(
                    f"⏳ Sắp được sửa đổi, bổ sung từ ngày {u_nhl} theo {u_vb} (hiện tại ngày {eff_date} vẫn áp dụng {vb})."
                )
                item["phien_ban_sap_ap_dung"] = {
                    "van_ban": u_vb,
                    "ngay_hieu_luc": u_nhl,
                    "card_name": u_row["card_name"],
                    "page": u_row["page"],
                    "loai_dieu_chinh": u_ldc,
                    "hao_phi": json.loads(u_row["hao_phi_json"]),
                }
            resolved.append((0, item))
        elif upcoming:
            u_nhl, u_vb, u_ldc, chosen = upcoming[0]
            item = {
                "ma_hieu": chosen["ma_hieu"],
                "ma_goc": chosen["ma_goc"],
                "card_name": chosen["card_name"],
                "page": chosen["page"],
                "van_ban": u_vb,
                "ngay_hieu_luc": u_nhl,
                "loai_dieu_chinh": u_ldc or "Bổ sung mới",
                "trang_thai_ap_dung": f"Chưa có hiệu lực (áp dụng từ {u_nhl})",
                "nhom_cong_tac": chosen["nhom_cong_tac"],
                "ten_cong_tac": chosen["ten_cong_tac"],
                "dieu_kien": chosen["dieu_kien"],
                "don_vi_tinh": chosen["don_vi_tinh"],
                "hao_phi": json.loads(chosen["hao_phi_json"]),
                "warnings": [
                    f"🛑 CHƯA CÓ HIỆU LỰC tại ngày {eff_date} ({u_vb} có hiệu lực kể từ ngày {u_nhl})! Không áp dụng cho hồ sơ phê duyệt trước ngày này."
                ],
            }
            # Khi tìm theo từ khóa tự nhiên trước ngày hiệu lực, xếp bản đang hiệu lực lên trước bản chưa hiệu lực
            resolved.append((0 if is_exact_code else 1, item))

    if not is_exact_code:
        resolved.sort(key=lambda x: x[0])
    return [it for _, it in resolved[:top]]


def search_norms(query_or_code: str, top: int = 6, as_json: bool = False, as_of: str = None, norms_db: str = DEFAULT_NORMS_DB):
    if not os.path.exists(norms_db):
        msg = f"Chưa tìm thấy CSDL định mức tại {norms_db}. Chạy build_norms_db.py trước."
        if as_json:
            print(json.dumps({"error": msg}, ensure_ascii=False))
        else:
            print(msg)
        return

    t0 = time.time()
    eff_date = as_of or datetime.date.today().isoformat()
    conn = sqlite3.connect(norms_db)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    q_clean = query_or_code.strip()
    m_code = RE_NORM_QUERY.match(q_clean)
    norm_rows = []
    rate_rows = []

    if m_code:
        raw_c = m_code.group(1).upper()
        nodot = raw_c.replace(".", "")
        norm_rows = cur.execute(
            """SELECT * FROM norms
               WHERE ma_hieu = ? OR ma_hieu_nodot = ? OR ma_goc = ? OR ma_hieu LIKE ?
               ORDER BY ma_hieu, id LIMIT ?""",
            (raw_c, nodot, raw_c, f"{raw_c}%", max(top * 3, 40)),
        ).fetchall()
        if not norm_rows and len(nodot) >= 5 and "." in raw_c:
            pref4 = nodot[:2] + "." + nodot[2:5]
            norm_rows = cur.execute(
                "SELECT * FROM norms WHERE ma_hieu LIKE ? OR ma_goc LIKE ? ORDER BY ma_hieu, id LIMIT ?",
                (f"{pref4}%", f"{pref4}%", max(top * 3, 24)),
            ).fetchall()
    else:
        raw_toks = [strip_accents(t) for t in re.findall(r"[\w\.\-]+", q_clean)]
        _rt = " ".join(raw_toks)
        _rt = re.sub(r"\b(?:dinh muc(?: du toan)?|ma hieu|hao phi|tra cuu)\b", " ", _rt)
        raw_toks = _rt.split() or raw_toks
        toks = []
        for t in raw_toks:
            if len(t) >= 2 and t not in STOPWORDS_VN and t not in toks:
                toks.append(t)
        if toks:
            def _tok_coverage(text_blob: str, q_toks):
                b = strip_accents(text_blob)
                hits = sum(1 for tk in q_toks if re.search(r"(?<![a-z0-9])" + re.escape(tk) + r"(?![a-z0-9])", b))
                return hits / max(len(q_toks), 1), hits

            fts_and = " AND ".join(f'"{t}"' for t in toks[:10])
            norm_rows = cur.execute(
                """SELECT n.*, bm25(norms_fts, 8.0, 5.0, 3.0, 3.0, 2.0, 1.0) AS score
                   FROM norms_fts JOIN norms n ON norms_fts.rowid = n.id
                   WHERE norms_fts MATCH ?
                   ORDER BY score LIMIT ?""",
                (fts_and, 120),
            ).fetchall()
            q_phrase = " ".join(raw_toks)
            want_repair = bool(re.search(r"sua chua|bao duong|pha do|thao do|cao ri|va ", q_phrase))
            want_survey = "khao sat" in q_phrase

            def _rank(r):
                sc = float(r["score"])
                ten = strip_accents(r["ten_cong_tac"] or "")
                if q_phrase and q_phrase in ten:
                    sc *= 1.6
                    if ten.startswith(q_phrase):
                        sc *= 1.15
                    if ten.strip() == q_phrase:
                        sc *= 1.3
                card = r["card_name"] or ""
                if (card.endswith("PL-6-Sua-chua") or "PL-3-Sua-doi-Sua-chua" in card) and not want_repair:
                    sc *= 0.55
                if card.endswith("PL-1-Khao-sat") and not want_survey:
                    sc *= 0.75
                return sc
            norm_rows = sorted(norm_rows, key=_rank)
            # Bổ sung đầy đủ các phiên bản khác (TT 38 <-> TT 85) của những mã hiệu đã trúng để hợp nhất đúng mốc hiệu lực
            if norm_rows:
                hit_codes = list(dict.fromkeys(r["ma_hieu"] for r in norm_rows[: max(top * 3, 20)]))
                ph = ",".join("?" for _ in hit_codes)
                all_vers = cur.execute(f"SELECT * FROM norms WHERE ma_hieu IN ({ph})", hit_codes).fetchall()
                by_code = {}
                for vr in all_vers:
                    by_code.setdefault(vr["ma_hieu"], []).append(vr)
                norm_rows = [vr for hc in hit_codes for vr in by_code.get(hc, [])]

            rate_rows = cur.execute(
                """SELECT rt.*, bm25(rate_tables_fts, 2.0, 8.0, 3.0, 1.5) AS score
                   FROM rate_tables_fts JOIN rate_tables rt ON rate_tables_fts.rowid = rt.id
                   WHERE rate_tables_fts MATCH ?
                   ORDER BY score LIMIT 4""",
                (fts_and,),
            ).fetchall()

            min_cov = 0.65
            min_hits = 2 if len(toks) >= 3 else 1

            if not rate_rows and len(toks) > 1:
                fts_or = " OR ".join(f'"{t}"' for t in toks[:10])
                cand_rates = cur.execute(
                    """SELECT rt.*, bm25(rate_tables_fts, 2.0, 8.0, 3.0, 1.5) AS score
                       FROM rate_tables_fts JOIN rate_tables rt ON rate_tables_fts.rowid = rt.id
                       WHERE rate_tables_fts MATCH ?
                       ORDER BY score LIMIT 20""",
                    (fts_or,),
                ).fetchall()
                rate_rows = [
                    r for r in cand_rates
                    if (lambda c: c[0] >= min_cov and c[1] >= min_hits)(
                        _tok_coverage(f"{r['card_name']} {r['context_heading']}", toks)
                    )
                ][:4]

            if not norm_rows and len(toks) > 1 and not rate_rows:
                fts_or = " OR ".join(f'"{t}"' for t in toks[:10])
                cand_norms = cur.execute(
                    """SELECT n.*, bm25(norms_fts, 8.0, 5.0, 3.0, 3.0, 2.0, 1.0) AS score
                       FROM norms_fts JOIN norms n ON norms_fts.rowid = n.id
                       WHERE norms_fts MATCH ?
                       ORDER BY score LIMIT 35""",
                    (fts_or,),
                ).fetchall()
                norm_rows = [
                    r for r in cand_norms
                    if (lambda c: c[0] >= 0.65 and c[1] >= min_hits)(
                        _tok_coverage(f"{r['ma_hieu']} {r['ten_cong_tac']} {r['dieu_kien']} {r['nhom_cong_tac']}", toks)
                    )
                ]

    conn.close()
    elapsed = round(time.time() - t0, 3)

    items = _resolve_norms_by_effective_date(norm_rows, eff_date, top=max(top, 10) if m_code else top, is_exact_code=bool(m_code))
    tables = [
        {
            "card_name": r["card_name"],
            "page": r["page"],
            "context_heading": r["context_heading"],
            "markdown_table": r["markdown_table"],
        }
        for r in rate_rows
    ]

    if as_json:
        print(json.dumps({"elapsed_sec": elapsed, "as_of": eff_date, "query": q_clean, "norms": items, "rate_tables": tables}, ensure_ascii=False, indent=2))
        return

    print(f"=== TRA CỨU ĐỊNH MỨC TT 38/2026 & TT 85/2026/TT-BXD | Ngày áp dụng: {eff_date} | {len(items)} mã định mức, {len(tables)} bảng tỷ lệ | {elapsed}s ===")
    for idx, it in enumerate(items, 1):
        vb_tag = f"{it['van_ban']} (HL {it['ngay_hieu_luc']})"
        if it.get("thay_the_phien_ban"):
            vb_tag += f" [thay thế {', '.join(it['thay_the_phien_ban'])}]"
        print(f"\n[{idx}] Mã hiệu: {it['ma_hieu']} (Gốc bảng: {it['ma_goc']}) | Văn bản: {vb_tag} | Trạng thái: {it['trang_thai_ap_dung']}")
        print(f"    Nguồn: [[{it['card_name']}]] (trang {it['page']})")
        for w in it.get("warnings", []):
            print(f"    {w}")
        print(f"    Công tác: {it['ten_cong_tac']}")
        if it["dieu_kien"]:
            print(f"    Điều kiện / Quy cách cột: {it['dieu_kien']}")
        print(f"    Đơn vị tính: {it['don_vi_tinh'] or '(xem thuyết minh chương)'} | Nhóm: {it['nhom_cong_tac']}")
        for c in it["hao_phi"]:
            dv = f" {c['don_vi']}" if c["don_vi"] else ""
            print(f"      - [{c['nhom']}] {c['ten']}: {c['dinh_muc']}{dv}")
        if it.get("phien_ban_sap_ap_dung"):
            up = it["phien_ban_sap_ap_dung"]
            print(f"    --- Tham khảo bản sửa đổi {up['van_ban']} (áp dụng từ {up['ngay_hieu_luc']}, [[{up['card_name']}]] trang {up['page']}) ---")
            for c in up["hao_phi"]:
                dv = f" {c['don_vi']}" if c["don_vi"] else ""
                print(f"      * [{c['nhom']}] {c['ten']}: {c['dinh_muc']}{dv}")
    for idx, tb in enumerate(tables, 1):
        print(f"\n[Bảng {idx}] [[{tb['card_name']}]] (trang {tb['page']}) | {tb['context_heading']}")
        print(tb["markdown_table"][:1500])


def build_van_ban_sql(van_ban: str, alias: str = "") -> tuple[str, list[str]]:
    """Tạo điều kiện SQL so khớp văn bản theo ranh giới số hiệu (tránh '38/2026' khớp nhầm '138/2026')."""
    col_card = f"{alias}card_name"
    col_sh = f"{alias}so_hieu"
    vb = (van_ban or "").strip()
    if vb and vb[0].isdigit():
        v_slash = re.sub(r"^(\d+)-(\d{4})", r"\1/\2", vb)
        v_dash = vb.replace("/", "-")
        conds = [
            f"{col_sh} = ?",
            f"{col_sh} LIKE ?",
            f"{col_sh} LIKE ?",
            f"{col_sh} LIKE ?",
            f"{col_sh} LIKE ?",
            f"{col_card} = ?",
            f"{col_card} LIKE ?",
            f"{col_card} LIKE ?",
            f"{col_card} LIKE ?",
            f"{col_card} LIKE ?",
        ]
        params = [
            v_slash,
            f"{v_slash}/%",
            f"{v_slash} %",
            f"% {v_slash}%",
            f"%-{v_slash}%",
            vb,
            f"{v_dash}-%",
            f"%-{v_dash}-%",
            f"%-{v_dash}",
            f"% {v_dash}%",
        ]
        return "(" + " OR ".join(conds) + ")", params
    return f"({col_card} LIKE ? OR {col_sh} LIKE ?)", [f"%{vb}%", f"%{vb}%"]


def search_legal(vault_path: str, query: str, linh_vuc=None, cap_bac=None, van_ban=None,
                 only_forms=False, only_wiki=False, top=6, follow_links=False, as_of=None,
                 as_json=False, db_path: str = DEFAULT_DB_PATH):
    # Tự động chuyển sang CSDL Định mức 5 số nếu người dùng gõ thẳng mã định mức (vd: AB.51311, SA.21111, C5111)
    if RE_NORM_QUERY.match(query) and os.path.exists(DEFAULT_NORMS_DB):
        search_norms(query, top=top, as_json=as_json, as_of=as_of)
        return

    t0 = time.time()
    ensure_fresh_index(vault_path, db_path)

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    where = []
    params = []
    if linh_vuc:
        lv_sql, lv_params = resolve_linh_vuc_sql(linh_vuc)
        if lv_sql:
            where.append(lv_sql)
            params.extend(lv_params)
    if cap_bac:
        where.append("d.cap_bac LIKE ?")
        params.append(f"%{cap_bac}%")
    if van_ban:
        vb_sql, vb_params = build_van_ban_sql(van_ban, alias="d.")
        where.append(vb_sql)
        params.extend(vb_params)
    if only_forms:
        where.append("d.chunk_kind IN ('mau', 'phuluc')")
    if only_wiki:
        where.append("d.source_group IN ('wiki_crosslink', 'wiki_topic', 'wiki_index')")

    extra_sql = (" AND " + " AND ".join(where)) if where else ""

    # Phát hiện mẫu câu hỏi thẳng "Điều <N>"
    m_dieu = RE_DIEU_QUERY.search(unicodedata.normalize("NFC", query))
    target_dieu_num = m_dieu.group(1).lower() if m_dieu else None

    qa = analyze_query(query)
    core_q = qa["core"]
    soft_phr = qa["soft"]
    terms = core_terms(core_q)
    fts_q = build_fts_query_v2(query)
    fetch_limit = max(top * 5, 30)
    sql = f"""
        SELECT d.*, bm25(docs_fts, 2.5, 4.5, 6.0, 8.0, 2.5, 1.2) AS raw_bm25
        FROM docs_fts
        JOIN docs d ON docs_fts.rowid = d.id
        WHERE docs_fts MATCH ? {extra_sql}
        ORDER BY raw_bm25
        LIMIT ?
    """
    rows = list(cur.execute(sql, [fts_q] + params + [fetch_limit]).fetchall())
    and_ids = {r["id"] for r in rows}
    # Bậc chặt: nếu truy vấn có số tiền/tỷ lệ/ngày, thử AND kèm cả các số đó (khớp đúng ngưỡng ghi trong văn bản)
    if qa["nums"]:
        try:
            strict_rows = cur.execute(sql, [build_fts_query_v2(query, keep_numbers=True)] + params + [fetch_limit]).fetchall()
        except sqlite3.OperationalError:
            strict_rows = []
        and_ids.update(r["id"] for r in strict_rows)
        rows = list(strict_rows) + [r for r in rows if r["id"] not in {x["id"] for x in strict_rows}]

    # Nếu hỏi "Điều <N>" mà truy vấn FTS chưa lôi đúng Điều <N> lên, bổ sung truy vấn trực tiếp cột heading
    if target_dieu_num:
        rem_q = RE_DIEU_QUERY.sub("", unicodedata.normalize("NFC", query)).strip()
        rem_fts = build_fts_query_v2(rem_q) if len(rem_q) >= 2 else None
        if rem_fts:
            dieu_rows = cur.execute(
                f"""SELECT d.*, bm25(docs_fts, 4.0, 8.0, 8.0, 4.0, 1.5, 1.0) - 25.0 AS raw_bm25
                    FROM docs_fts JOIN docs d ON docs_fts.rowid = d.id
                    WHERE docs_fts MATCH ? AND (d.heading LIKE ? OR d.heading LIKE ?) {extra_sql}
                    ORDER BY raw_bm25 LIMIT 6""",
                [rem_fts, f"Điều {target_dieu_num}.%", f"Điều {target_dieu_num} %"] + params,
            ).fetchall()
            seen_ids = {r["id"] for r in dieu_rows}
            and_ids.update(seen_ids)
            rows = list(dieu_rows) + [r for r in rows if r["id"] not in seen_ids]

    # Thử lại bằng OR khi AND quá chặt (câu hỏi tự nhiên có từ không xuất hiện trong văn bản, vd 'ký hợp đồng',
    # 'chậm tiến độ'); kết quả OR bị phạt theo độ phủ từ khóa ở bước xếp hạng nên không lấn kết quả AND tốt.
    if len(rows) < max(top * 4, 24):
        fts_or = build_fts_query_v2(query, mode="or")
        if fts_or and " OR " in fts_or:
            sql_or = f"""
                SELECT d.*, bm25(docs_fts, 2.5, 4.5, 6.0, 8.0, 2.5, 1.2) AS raw_bm25
                FROM docs_fts
                JOIN docs d ON docs_fts.rowid = d.id
                WHERE docs_fts MATCH ? {extra_sql}
                ORDER BY raw_bm25
                LIMIT ?
            """
            or_rows = cur.execute(sql_or, [fts_or] + params + [450]).fetchall()
            seen_ids = {r["id"] for r in rows}
            rows.extend(r for r in or_rows if r["id"] not in seen_ids)

    # Rerank kết hợp: BM25 + khớp cụm 2 từ liên tiếp (bigram tiếng Việt: "bảo hành" != "bảo đảm + ban hành") + khớp số Điều
    q_asc = strip_accents(core_q)
    _wl = [(w.lower(), strip_accents(w)) for w in re.findall(r"\w+", core_q)]
    q_meaningful = terms
    q_bigrams = list(dict.fromkeys(
        f"{_wl[i][1]} {_wl[i+1][1]}" for i in range(len(_wl) - 1)
        if _wl[i][0] not in STOPWORDS_ACC and _wl[i+1][0] not in STOPWORDS_ACC))
    q_mentions_dang = ("dang" in q_meaningful and ("co quan dang" in q_asc or "cua dang" in q_asc or "don vi cua dang" in q_asc))

    # Ánh xạ đồng nghĩa cấp từ khóa cho tính toán độ phủ (vd 'truong' + 'hoc' được thỏa mãn khi đoạn có 'giao duc')
    syn_token_alts = {}
    for abbrs, phrases in SYNONYM_GROUPS:
        all_forms = abbrs + phrases
        if any(re.search(r"(?<![a-z0-9])" + re.escape(f) + r"(?![a-z0-9])", q_asc) for f in all_forms):
            for f in all_forms:
                for sub_t in f.split():
                    if sub_t in q_meaningful:
                        syn_token_alts.setdefault(sub_t, set()).update(all_forms)

    # Trích số tiền (quy về đơn vị tỷ đồng) từ câu hỏi để đối chiếu khoảng ngưỡng bậc thang ("từ 90 tỷ đến dưới 1.600 tỷ", "dưới 90 tỷ"...)
    def _parse_vn_num(num_s: str, unit_s: str) -> float:
        ns = re.sub(r"\.(?=\d{3}(?:\D|$))", "", num_s.strip()).replace(",", ".")
        val = float(ns)
        return val / 1000.0 if "trieu" in unit_s else val

    queried_money_ty = []
    for nm in qa["nums"]:
        mm = re.match(r"^(\d+(?:[.,]\d+)*)\s*(ty|trieu)\b", nm)
        if mm:
            try:
                queried_money_ty.append(_parse_vn_num(mm.group(1), mm.group(2)))
            except ValueError:
                pass

    re_self_bref = re.compile(r"\[\[#\^([a-zA-Z0-9][a-zA-Z0-9\-]*)(?:\|[^\]]*)?\]\]")
    ref_lookup = {}
    needed_refs = set()
    for r in rows:
        if "[[#^" in r["content"]:
            for mb in re_self_bref.finditer(r["content"]):
                needed_refs.add((r["card_name"], mb.group(1).lower()))
    if needed_refs:
        cards_need = list({c for c, _ in needed_refs})
        ph_c = ",".join("?" for _ in cards_need)
        for bc, bbid, bft in cur.execute(
            f"SELECT card_name, lower(block_id), full_text FROM blocks WHERE card_name IN ({ph_c})", cards_need
        ):
            if (bc, bbid) in needed_refs:
                ref_lookup[(bc, bbid)] = strip_accents(re.sub(r"\d+", " ", bft[:800]))

    generic_proj_terms = {
        "du", "an", "dau", "tu", "cong", "tong", "muc", "nhom", "trinh",
        "xay", "dung", "thuoc", "linh", "vuc", "loai", "tieu", "chi", "phan"
    }
    specific_q_phrases = []
    for w in q_meaningful:
        if w in syn_token_alts:
            for af in syn_token_alts[w]:
                if af not in specific_q_phrases:
                    specific_q_phrases.append(af)
        elif w not in generic_proj_terms and len(w) >= 3:
            specific_q_phrases.append(w)

    re_iv_between = re.compile(r"tu\s+(\d+(?:[.,]\d+)*)\s*(ty|trieu)(?:\s*dong)?\s*den\s*(duoi\s+)?(\d+(?:[.,]\d+)*)\s*(ty|trieu)")
    re_iv_under = re.compile(r"(?:duoi|nho\s+hon|khong\s+qua|toi\s+da)\s+(\d+(?:[.,]\d+)*)\s*(ty|trieu)")
    re_iv_over = re.compile(r"(?:tu\s+(\d+(?:[.,]\d+)*)\s*(ty|trieu)(?:\s*dong)?\s*tro\s+len|(?:tren|lon\s+hon)\s+(\d+(?:[.,]\d+)*)\s*(ty|trieu))")

    def _eval_money_intervals(content_raw: str, card_nm: str):
        """Kiểm tra từng đoạn/khoản (đã mở rộng [[#^bid]]) xem có khớp đồng thời chủ đề + khoảng ngưỡng số tiền không."""
        best_fit = 0       # 2 = cùng khoản khớp cả chủ đề + khoảng tiền; 1 = khớp khoảng tiền; -1 = có khoảng tiền nhưng lệch hết
        has_any_iv = False
        for para in content_raw.split("\n"):
            ps = para.strip()
            if not ps:
                continue
            p_extra = " ".join(ref_lookup.get((card_nm, m.group(1).lower()), "") for m in re_self_bref.finditer(ps))
            p_asc_num = strip_accents(ps)
            p_asc_topic = p_asc_num + (" " + p_extra if p_extra else "")

            ivs = []
            consumed_spans = []
            for m in re_iv_between.finditer(p_asc_num):
                lo = _parse_vn_num(m.group(1), m.group(2))
                hi = _parse_vn_num(m.group(4), m.group(5))
                strict_hi = bool(m.group(3))
                ivs.append((lo, hi, strict_hi))
                consumed_spans.append((m.start(), m.end()))
            for m in re_iv_under.finditer(p_asc_num):
                if any(cs <= m.start() < ce for cs, ce in consumed_spans):
                    continue
                hi = _parse_vn_num(m.group(1), m.group(2))
                ivs.append((0.0, hi, "duoi" in m.group(0) or "nho" in m.group(0)))
            for m in re_iv_over.finditer(p_asc_num):
                if any(cs <= m.start() < ce for cs, ce in consumed_spans):
                    continue
                n_s = m.group(1) or m.group(3)
                u_s = m.group(2) or m.group(4)
                lo = _parse_vn_num(n_s, u_s)
                ivs.append((lo, float("inf"), False))

            if not ivs:
                continue
            has_any_iv = True
            topic_ok = (not specific_q_phrases) or any(
                re.search(r"(?<![a-z0-9])" + re.escape(sp) + r"(?![a-z0-9])", p_asc_topic)
                for sp in specific_q_phrases
            )
            for qv in queried_money_ty:
                for lo, hi, strict_hi in ivs:
                    in_range = (lo <= qv < hi) if strict_hi else (lo <= qv <= hi)
                    if in_range:
                        if topic_ok:
                            return 2
                        best_fit = max(best_fit, 1)
        if best_fit > 0:
            return best_fit
        return -1 if has_any_iv else 0

    scored = []
    per_card_count = {}
    for r in rows:
        s = float(r["raw_bm25"])  # càng âm càng tốt
        h_low = r["heading"].lower()
        h_asc = strip_accents(r["heading"])
        ref_extra = ""
        if "[[#^" in r["content"]:
            ref_extra = " ".join(
                ref_lookup.get((r["card_name"], m.group(1).lower()), "")
                for m in re_self_bref.finditer(r["content"])
            )
        c_asc = strip_accents(r["heading"] + " " + r["content"]) + (" " + ref_extra if ref_extra else "")
        full_asc = strip_accents(f"{r['card_name'].replace('-', ' ')} {r['so_hieu']} {r['title']} {r['heading']} {r['content']}") + (" " + ref_extra if ref_extra else "")

        if q_meaningful:
            matched_toks = 0
            for w in q_meaningful:
                if re.search(r"(?<![a-z0-9])" + re.escape(w) + r"(?![a-z0-9])", full_asc):
                    matched_toks += 1
                elif w in syn_token_alts and any(
                    re.search(r"(?<![a-z0-9])" + re.escape(af) + r"(?![a-z0-9])", full_asc)
                    for af in syn_token_alts[w]
                ):
                    matched_toks += 1
            cov = matched_toks / len(q_meaningful)
        else:
            cov = 1.0

        if target_dieu_num and (h_low.startswith(f"điều {target_dieu_num}.") or h_low.startswith(f"điều {target_dieu_num} ")):
            s -= 30.0
        if len(q_asc) >= 6 and q_asc in c_asc:
            s -= 15.0
        # Giới hạn điểm cộng tiêu đề tối đa 2 cụm (-36.0) để các Điều có tiêu đề dài trùng nhiều từ rời (vd Điều 126 Luật Đất đai)
        # không đè bẹp Điều ngắn đúng trọng tâm câu hỏi (vd Điều 172. Đất sử dụng có thời hạn)
        h_bg_hits = 0
        for bg in q_bigrams:
            if bg in h_asc:
                h_bg_hits += 1
                s -= 18.0 if h_bg_hits <= 2 else 5.0
            elif bg in c_asc:
                s -= 5.0
        if "thoi han" in qa["intents"] and ("thoi han" in h_asc or "thoi gian" in h_asc):
            s -= 22.0
        if r["source_group"] == "wiki_crosslink":
            s *= 1.18
        elif r["source_group"] == "wiki_topic":
            s *= 1.08
        if r["chunk_kind"] == "dieu":
            s *= 1.06
        if ("cua dang" in h_asc) and not q_mentions_dang:
            s *= 0.72
        # Cụm mềm (ý định câu hỏi, số tiền, ngày): cộng điểm, không bắt buộc
        for ph in soft_phr:
            if ph in h_asc:
                s -= 12.0
            elif ph in c_asc:
                s -= 6.0
        for ph in qa["nums"]:  # đúng con số/ngưỡng: bằng chứng mạnh
            if re.search(r"(?<![0-9.,])" + re.escape(ph), c_asc):
                s -= 25.0
        if queried_money_ty:
            iv_fit = _eval_money_intervals(r["content"], r["card_name"])
            if iv_fit == 2:
                s -= 42.0
            elif iv_fit == 1:
                s -= 16.0
            elif iv_fit == -1:
                s *= 0.80
        if "giai thich tu ngu" in qa["intents"] and "giai thich tu ngu" in h_asc:
            s = (s - 60.0) * 1.5
        if r["id"] not in and_ids:  # chỉ khớp ở bước OR
            s *= 0.8
        if "hieu luc" in q_asc and "hieu luc" in h_asc:
            s -= 20.0
        # Độ phủ từ khóa lõi: kết quả thiếu nhiều từ khóa (thường đến từ bước OR) bị kéo xuống
        s *= 0.25 + 0.75 * cov * cov
        scored.append((s, cov, r))

    scored.sort(key=lambda x: x[0])

    # Chống 1 phụ lục khổng lồ chiếm hết toàn bộ top kết quả (tối đa 2 chunk/card trừ khi người dùng lọc --van-ban)
    max_per_card = top if van_ban else 2
    final_rows = []
    dup_map = {}      # vị trí trong final_rows -> danh sách bản trùng nội dung (vd Luật 135 ↔ VBHN 146)
    key_pos = {}

    def _dup_key(r):
        t = re.sub(r"\[\[[^\]|]*\|([^\]]*)\]\]", r"\1", r["content"])
        t = re.sub(r"\^[\w-]+|\(\d+\)|[^\w ]", " ", strip_accents(t))
        return re.sub(r"\s+", " ", t).strip()[:300]

    def _pref(r):  # văn bản đang áp dụng được ưu tiên đứng chính
        return 1 if (r["trang_thai"] or "").startswith("Đang áp dụng") else 0

    for s, cov, r in scored:
        cn = r["card_name"]
        k = _dup_key(r) if len(r["content"]) >= 200 else None
        if k and k in key_pos:
            pos = key_pos[k]
            ps, pc, pr = final_rows[pos]
            if pr["card_name"] == cn:
                continue
            if _pref(r) > _pref(pr):
                final_rows[pos] = (ps, cov, r)
                dup_map.setdefault(pos, []).append(pr)
            else:
                dup_map.setdefault(pos, []).append(r)
            continue
        if per_card_count.get(cn, 0) >= max_per_card:
            continue
        per_card_count[cn] = per_card_count.get(cn, 0) + 1
        if k:
            key_pos[k] = len(final_rows)
        final_rows.append((s, cov, r))
        if len(final_rows) >= top:
            break

    results = []
    linked_targets = []
    for pos, (s, cov, r) in enumerate(final_rows):
        item = {
            "card_name": r["card_name"],
            "source_group": r["source_group"],
            "so_hieu": r["so_hieu"],
            "cap_bac": r["cap_bac"],
            "ma_linh_vuc": r["ma_linh_vuc"],
            "linh_vuc": r["linh_vuc"],
            "trang_thai": r["trang_thai"],
            "ngay_hieu_luc": r["ngay_hieu_luc"],
            "dieu_chuyen_tiep": r["dieu_chuyen_tiep"],
            "bi_sua_doi_boi": r["bi_sua_doi_boi"],
            "is_ocr": bool(r["is_ocr"]),
            "heading": r["heading"],
            "rel_path": r["rel_path"],
            "lines": f"{r['start_line']}-{r['end_line']}",
            "score": round(s, 2),
            "match_coverage": round(cov, 2),
            "block_ids": [b for b in r["block_ids"].split(",") if b][:12],
            "outlinks": [l for l in r["outlinks"].split(",") if l][:10],
            "pdf_link": r["pdf_link"],
            "snippet": best_snippet(r["content"], q_meaningful, soft_phr + q_bigrams),
        }
        item["snippet_block_ids"] = extract_chunk_block_ids(item["snippet"])[:8]
        if pos in dup_map:
            item["ban_trung_noi_dung"] = [
                {"card_name": d["card_name"], "so_hieu": d["so_hieu"], "trang_thai": d["trang_thai"],
                 "heading": d["heading"], "lines": f"{d['start_line']}-{d['end_line']}"} for d in dup_map[pos]]
        warns = evaluate_as_of_warnings(item, as_of)
        if len(q_meaningful) >= 3 and (cov < 0.45 or (cov < 0.60 and s > -45.0)):
            warns.append(
                f"⚠️ ĐỘ KHỚP THẤP (phủ {int(round(cov * 100))}% từ khóa): Nội dung có thể NGOÀI PHẠM VI Vault — không suy diễn, cần kiểm tra lại nguồn."
            )
        item["warnings"] = warns
        results.append(item)
        if follow_links:
            for lk in item["outlinks"]:
                if lk not in linked_targets and lk != r["card_name"]:
                    linked_targets.append(lk)

    oos = detect_out_of_scope(cur, query, [r for _, _, r in final_rows])
    if not results:
        oos.append("Không có đoạn nào khớp truy vấn.")
    elif len(q_meaningful) >= 4 and max(c for _, c, _ in final_rows) < 0.5:
        oos.append(f"Kết quả tốt nhất chỉ phủ {int(round(max(c for _, c, _ in final_rows) * 100))}% từ khóa.")
    khong_tim_thay = {"ly_do": oos,
                      "huong_dan": "Trả lời rằng vault chưa có văn bản này; không dùng các kết quả dưới đây làm căn cứ."} if oos else None

    cross_summaries = []
    if follow_links and linked_targets:
        for lk in linked_targets[:6]:
            cr = cur.execute(
                """SELECT card_name, so_hieu, cap_bac, trang_thai, ngay_hieu_luc, bi_sua_doi_boi, is_ocr, rel_path
                   FROM cards_meta WHERE card_name = ? OR so_hieu = ? LIMIT 1""",
                (lk, lk),
            ).fetchone()
            if cr:
                cross_summaries.append(dict(cr))

    conn.close()
    elapsed = round(time.time() - t0, 3)

    if as_json:
        print(json.dumps({
            "elapsed_sec": elapsed,
            "query": query,
            "as_of": as_of,
            "count": len(results),
            "query_core": core_q,
            "khong_tim_thay": khong_tim_thay,
            "results": results,
            "cross_links": cross_summaries,
        }, ensure_ascii=False, indent=2))
        return

    as_of_tag = f" | Ngày ký kiểm tra: {as_of}" if as_of else ""
    print(f"=== OBSIDIAN LEGAL SEARCH v2.0 | {len(results)} kết quả | {elapsed}s{as_of_tag} ===")
    if khong_tim_thay:
        print("⛔ KHÔNG TÌM THẤY VĂN BẢN PHÙ HỢP TRONG VAULT:")
        for ld in khong_tim_thay["ly_do"]:
            print(f"   - {ld}")
        print(f"   → {khong_tim_thay['huong_dan']}")
    for idx, it in enumerate(results, 1):
        _bid = (it.get("snippet_block_ids") or it["block_ids"] or [None])[0]
        cite = f"[[{it['card_name']}#^{_bid}]]" if _bid else f"[[{it['card_name']}]]"
        print(f"\n[{idx}] {it['so_hieu'] or it['card_name']} | {it['cap_bac']} | {it['trang_thai']}")
        print(f"    Đề mục: {it['heading']} (dòng {it['lines']}) | Trích dẫn: {cite}")
        if it["ngay_hieu_luc"] or it["dieu_chuyen_tiep"] or it["bi_sua_doi_boi"]:
            print(f"    Hiệu lực: {it['ngay_hieu_luc']} | Chuyển tiếp: {it['dieu_chuyen_tiep']} | Sửa đổi: {it['bi_sua_doi_boi']}")
        for w in it["warnings"]:
            print(f"    {w}")
        for d in it.get("ban_trung_noi_dung", []):
            print(f"    Bản trùng nội dung: {d['so_hieu'] or d['card_name']} | {d['trang_thai']} | {d['heading']} (dòng {d['lines']})")
        if it["outlinks"]:
            print(f"    Liên kết chéo trong đoạn: {', '.join(it['outlinks'][:5])}")
        print(f"    Trích nguyên văn:\n{it['snippet']}")
    if cross_summaries:
        print("\n=== VĂN BẢN ĐƯỢC DẪN CHIẾU CHÉO (--follow-links) ===")
        for cs in cross_summaries:
            ocr_flag = " | 🟠 OCR" if cs.get("is_ocr") else ""
            print(f"  -> {cs['card_name']} ({cs['so_hieu']} | {cs['cap_bac']} | Hiệu lực: {cs['ngay_hieu_luc']} | Sửa đổi: {cs['bi_sua_doi_boi']}{ocr_flag})")


def get_article(vault_path: str, van_ban: str, dieu_num: str, db_path: str = DEFAULT_DB_PATH):
    ensure_fresh_index(vault_path, db_path)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    vb_sql, vb_params = build_van_ban_sql(van_ban)
    rows = conn.execute(
        f"""SELECT card_name, so_hieu, heading, rel_path, start_line, end_line, is_ocr, content
           FROM docs
           WHERE {vb_sql}
             AND (heading = ? OR heading LIKE ? OR heading LIKE ?)
           ORDER BY id LIMIT 6""",
        (*vb_params, f"Điều {dieu_num}", f"Điều {dieu_num}.%", f"Điều {dieu_num} %"),
    ).fetchall()
    conn.close()
    if not rows:
        print(f"Không tìm thấy Điều {dieu_num} trong '{van_ban}'")
        return
    for r in rows:
        ocr_note = " [NGUỒN OCR – kiểm bản Công báo trước khi ký ban hành]" if r["is_ocr"] else ""
        print(f"=== {r['card_name']} ({r['so_hieu']}) | {r['heading']} | dòng {r['start_line']}-{r['end_line']}{ocr_note} ===")
        print(r["content"])


def get_block(vault_path: str, card_query: str, block_id: str, db_path: str = DEFAULT_DB_PATH):
    ensure_fresh_index(vault_path, db_path)
    clean_bid = block_id.lstrip("^").strip()
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    vb_sql, vb_params = build_van_ban_sql(card_query, alias="b.")
    row = conn.execute(
        f"""SELECT b.*, c.is_ocr, c.trang_thai, c.bi_sua_doi_boi
           FROM blocks b
           LEFT JOIN cards_meta c ON b.card_name = c.card_name
           WHERE (b.card_name = ? OR {vb_sql})
             AND lower(b.block_id) = lower(?)
           ORDER BY CASE WHEN b.card_name = ? THEN 0 ELSE 1 END
           LIMIT 1""",
        (card_query, *vb_params, clean_bid, card_query),
    ).fetchone()
    conn.close()
    if not row:
        print(f"Không tìm thấy block ^{clean_bid} trong '{card_query}'")
        return
    ocr_note = " | NGUỒN OCR – kiểm bản Công báo trước khi ký ban hành" if row["is_ocr"] else ""
    print(f"=== [[{row['card_name']}#^{row['block_id']}]] ({row['so_hieu']}) | {row['heading']} (dòng {row['start_line']}-{row['end_line']}){ocr_note} ===")
    if row["bi_sua_doi_boi"]:
        print(f"[Lưu ý sửa đổi]: {row['bi_sua_doi_boi']}")
    print(row["full_text"])


def format_citation_nd30(vault_path: str, van_ban_query: str, db_path: str = DEFAULT_DB_PATH):
    """Xuất dòng 'Căn cứ ...' chuẩn Nghị định 30/2020/NĐ-CP & Rule 12 (100% nguyên văn, không tự chế)."""
    ensure_fresh_index(vault_path, db_path)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    vb_sql, vb_params = build_van_ban_sql(van_ban_query)
    rows = conn.execute(
        f"""SELECT * FROM cards_meta
           WHERE source_group IN ('legal_card', 'tai_lieu_lam_sach')
             AND (card_name = ? OR so_hieu = ? OR {vb_sql})
           ORDER BY
             CASE WHEN loai_van_ban LIKE 'Phụ lục%' OR cap_bac LIKE '5 -%' THEN 1 ELSE 0 END,
             CASE WHEN card_name = ? OR so_hieu = ? THEN 0 ELSE 1 END,
             cap_bac ASC
           LIMIT 3""",
        (van_ban_query, van_ban_query, *vb_params, van_ban_query, van_ban_query),
    ).fetchall()
    conn.close()

    if not rows:
        print(f"CHƯA TÌM THẤY '{van_ban_query}' TRONG KHO PHÁP LÝ OBSIDIAN — CẤM TỰ CHẾ TRÍCH YẾU (Rule 12).")
        return

    for r in rows:
        print(f"=== THÔNG TIN TRÍCH DẪN CHUẨN NĐ 30 & RULE 12: [[{r['card_name']}]] ===")
        is_vbhn = "VBHN" in (r["so_hieu"] or "").upper() or "hợp nhất" in (r["loai_van_ban"] or "").lower()
        if is_vbhn:
            print("⚠️ CẢNH BÁO THỂ THỨC: Đây là VĂN BẢN HỢP NHẤT — chỉ dùng để tra cứu nội dung hợp nhất, KHÔNG đưa trực tiếp số VBHN vào dòng 'Căn cứ...' ban hành văn bản hành chính. Hãy dẫn văn bản quy phạm gốc kèm các văn bản sửa đổi, bổ sung liên quan:")
            if r["bi_sua_doi_boi"]:
                print(f"   Lịch sử hợp nhất ghi nhận: {r['bi_sua_doi_boi']}")

        nbh = r["ngay_ban_hanh"] or ""
        date_str = "[CHƯA RÕ NGÀY BAN HÀNH - MỞ FILE GỐC KIỂM TRA]"
        m_dt = re.match(r"^(\d{4})-(\d{2})-(\d{2})$", nbh)
        if m_dt:
            y, mo, d = m_dt.group(1), int(m_dt.group(2)), int(m_dt.group(3))
            mo_str = f"0{mo}" if mo in (1, 2) else str(mo)
            d_str = f"{d:02d}" if d < 10 else str(d)
            date_str = f"ngày {d_str} tháng {mo_str} năm {y}"

        loai = (r["loai_van_ban"] or "").split(" (")[0].strip()
        # Chuẩn hóa tên loại văn bản hành chính theo Nghị định 30/2020/NĐ-CP (loại bỏ tên cơ quan hoặc hậu tố "sửa đổi")
        loai_low = loai.lower()
        if loai_low.startswith("thông tư liên tịch"):
            loai = "Thông tư liên tịch"
        elif loai_low.startswith("thông tư"):
            loai = "Thông tư"
        elif loai_low.startswith("nghị định"):
            loai = "Nghị định"
        elif loai_low.startswith("quyết định"):
            loai = "Quyết định"
        elif loai_low.startswith("nghị quyết"):
            loai = "Nghị quyết"
        elif loai_low.startswith("văn bản hợp nhất"):
            loai = "Văn bản hợp nhất"
        elif loai_low.startswith("công văn"):
            loai = "Công văn"
        elif loai_low.startswith("thông báo"):
            loai = "Thông báo"
        elif loai_low.startswith("luật"):
            loai = "Luật"
        sh = r["so_hieu"] or "[CHƯA CÓ SỐ HIỆU]"
        cq = r["co_quan_ban_hanh"] or "[MỞ FILE GỐC KIỂM TRA CƠ QUAN BAN HÀNH]"
        if loai in ("Thông tư", "Quyết định") and cq.startswith("Bộ ") and not cq.startswith("Bộ trưởng"):
            cq_cite = f"Bộ trưởng {cq}"
        else:
            cq_cite = cq
        ty = r["trich_yeu_nguyen_van"]
        if not ty:
            print(f"   Số hiệu: {sh} | Ngày: {date_str} | Cơ quan: {cq_cite}")
            print(f"   [CHƯA TÁCH SẴN TRÍCH YẾU NGUYÊN VĂN TRONG METADATA - BẮT BUỘC ĐỌC ĐẦU FILE {r['rel_path']} ĐỂ CHÉP NGUYÊN VĂN 100%]")
            if r["is_ocr"]:
                print("   🟠 Lưu ý nguồn OCR: Bắt buộc kiểm tra lại PDF gốc.")
            continue

        ty_clean = ty[0].lower() + ty[1:] if (len(ty) > 1 and not ty[:2].isupper()) else ty
        if loai == "Luật":
            ty_law = re.sub(r"^Luật\s+", "", ty.strip(), flags=re.I).strip()
            if sh and ty_law.endswith(sh):
                ty_law = ty_law[: -len(sh)].strip(" -–")
            line = f"Căn cứ Luật {ty_law} số {sh} {date_str};" if len(ty_law) < 90 else f"Căn cứ Luật số {sh} {date_str} {ty_clean};"
        elif ty_clean.startswith(("quy định", "hướng dẫn", "sửa đổi", "ban hành", "phê duyệt")):
            line = f"Căn cứ {loai} số {sh} {date_str} của {cq_cite} {ty_clean};"
        else:
            line = f"Căn cứ {loai} số {sh} {date_str} của {cq_cite} về việc {ty_clean};"

        print(f"   Dòng căn cứ gợi ý (đối chiếu nguyên văn file gốc {r['rel_path']}):\n   {line}")
        if r["bi_sua_doi_boi"] and not is_vbhn:
            print(f"   ⚠️ Lưu ý văn bản này có sửa đổi/cập nhật bởi: {r['bi_sua_doi_boi']}")
        if r["is_ocr"]:
            print("   🟠 Lưu ý nguồn OCR: Bắt buộc kiểm tra lại PDF gốc.")


def main():
    ap = argparse.ArgumentParser(description="Obsidian Legal Search Engine v2.0 (FTS5/BM25 + Block ID + TT38 Norms)")
    ap.add_argument("query", nargs="?", default="", help="Câu truy vấn pháp lý hoặc mã định mức tiếng Việt")
    ap.add_argument("--vault", default=DEFAULT_VAULT, help="Đường dẫn Obsidian Vault")
    ap.add_argument("--rebuild", action="store_true", help="Xây dựng lại toàn bộ chỉ mục FTS5 v2.0")
    ap.add_argument("--linh-vuc", default=None, help="Lọc theo lĩnh vực hoặc mã 01..11 (vd: Xây dựng, Đấu thầu, Giao thông, Hạ tầng kỹ thuật, Thủy lợi, Quản lý nhà nước)")
    ap.add_argument("--cap-bac", default=None, help="Lọc theo tầng (Luật, Nghị định, Thông tư, Quy chuẩn)")
    ap.add_argument("--van-ban", default=None, help="Lọc theo tên thẻ hoặc số hiệu văn bản")
    ap.add_argument("--only-forms", action="store_true", help="Chỉ tìm trong Mẫu biểu và Phụ lục")
    ap.add_argument("--only-wiki", action="store_true", help="Chỉ tìm trong wiki/topics và cross-links")
    ap.add_argument("--follow-links", action="store_true", help="Mở rộng thông tin các văn bản dẫn chiếu chéo")
    ap.add_argument("--as-of", default=None, help="Kiểm tra hiệu lực tại ngày ký dự kiến (YYYY-MM-DD)")
    ap.add_argument("--top", type=int, default=6, help="Số lượng kết quả tối đa")
    ap.add_argument("--json", action="store_true", help="Xuất JSON")
    ap.add_argument("--get-article", nargs=2, metavar=("VAN_BAN", "SO_DIEU"), help="Đọc nguyên văn 1 Điều")
    ap.add_argument("--get-block", nargs=2, metavar=("VAN_BAN", "BLOCK_ID"), help="Đọc trọn vẹn 1 Khoản/Điểm theo Block ID")
    ap.add_argument("--format-citation", metavar="VAN_BAN", help="Xuất dòng 'Căn cứ...' chuẩn Nghị định 30 & Rule 12")
    ap.add_argument("--get-norm", metavar="MA_HOAC_TU_KHOA", help="Tra cứu định mức 5 chữ số TT 38/2026/TT-BXD")
    args = ap.parse_args()

    if args.rebuild:
        rep = rebuild_index(args.vault, full=True)
        print(json.dumps(rep, ensure_ascii=False, indent=2))
        return
    if args.get_article:
        get_article(args.vault, args.get_article[0], args.get_article[1])
        return
    if args.get_block:
        get_block(args.vault, args.get_block[0], args.get_block[1])
        return
    if args.format_citation:
        format_citation_nd30(args.vault, args.format_citation)
        return
    if args.get_norm:
        search_norms(args.get_norm, top=args.top, as_json=args.json, as_of=args.as_of)
        return
    if not args.query:
        ap.print_help()
        return
    search_legal(args.vault, args.query, args.linh_vuc, args.cap_bac, args.van_ban,
                 args.only_forms, args.only_wiki, args.top, args.follow_links, args.as_of, args.json)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Trích xuất & làm sạch toàn văn + 114 bảng biểu định mức từ PDF gốc ký số
Thông tư số 85/2026/TT-BXD ngày 30/11/2026 của Bộ trưởng Bộ Xây dựng
(sửa đổi, bổ sung một số định mức ban hành kèm theo Thông tư số 38/2026/TT-BXD).

Đầu ra:
1. 05 ghi chú Obsidian chuẩn định dạng tại:
   00_Obsidian/02_Van_ban_phap_ly/01_Xay_dung_QLDA/
   - TT-85-2026-Sua-doi-TT-38-Dinh-muc-xay-dung.md (Toàn văn Điều 1–3)
   - TT-85-2026-PL-1-Sua-doi-Dinh-muc-xay-dung.md (Phụ lục I -> sửa PL II TT 38)
   - TT-85-2026-PL-2-Sua-doi-Lap-dat-thiet-bi.md (Phụ lục II -> sửa PL IV TT 38)
   - TT-85-2026-PL-3-Sua-doi-Sua-chua-bao-duong.md (Phụ lục III -> sửa PL VI TT 38)
   - TT-85-2026-PL-4-Sua-doi-Vat-lieu-xay-dung.md (Phụ lục IV -> sửa PL VII TT 38)
2. Tệp JSON định mức chuẩn hóa 2D tại:
   .agents/skills/tra-cuu-phap-ly/data/tt85_norms.json
   (để nạp vào norms.sqlite với mốc hiệu lực 2027-01-15).
"""
import json
import os
import re
import sys
import unicodedata
from collections import OrderedDict, defaultdict
from pathlib import Path
import pymupdf

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

HERE = Path(__file__).resolve()
VAULT_DIR = HERE.parents[4] if (HERE.parents[4] / "00_Home.md").is_file() else Path(r"H:\My Drive\2. Obsidian Vault")
OUT_DIR = VAULT_DIR / "00_Obsidian" / "02_Van_ban_phap_ly" / "01_Xay_dung_QLDA"
DATA_DIR = VAULT_DIR / ".agents" / "skills" / "tra-cuu-phap-ly" / "data"
PDF_PATH = Path(
    r"H:\My Drive\Thư viện pháp lý\01. Xây dựng – Quản lý dự án đầu tư công\01 · Luật, nghị định, thông tư\TT-85-2026-Sua-doi-TT-38-Dinh-muc-xay-dung.pdf"
)
PDF_URI = (
    "file:///H:/My%20Drive/Th%C6%B0%20vi%E1%BB%87n%20ph%C3%A1p%20l%C3%BD/"
    "01.%20X%C3%A2y%20d%E1%BB%B1ng%20%E2%80%93%20Qu%E1%BA%A3n%20l%C3%BD%20d%E1%BB%B1%20%C3%A1n%20%C4%91%E1%BA%A7u%20t%C6%B0%20c%C3%B4ng/"
    "01%20%C2%B7%20Lu%E1%BA%ADt%2C%20ngh%E1%BB%8B%20%C4%91%E1%BB%8Bnh%2C%20th%C3%B4ng%20t%C6%B0/"
    "TT-85-2026-Sua-doi-TT-38-Dinh-muc-xay-dung.pdf"
)
SOURCE_URL = "https://vanban.chinhphu.vn/?pageid=27160&docid=220564&classid=1&typegroupid=6"

# Import 2D component parser from build_norms_db
SCRIPTS_DIR = VAULT_DIR / ".agents" / "skills" / "tra-cuu-phap-ly" / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))
import build_norms_db as bnd

PUA_MAP = {
    "\uf0b8": "÷",
    "\uf03e": ">",
    "\uf03c": "<",
    "\uf066": "Φ",
    "\uf064": "δ",
    "\uf0b3": "≥",
    "\uf0a3": "≤",
    "\uf0b1": "±",
    "\uf0d7": "×",
}

RE_NORM_PREFIX = re.compile(r"^([A-ZĐ]{2}\.\d{3,5}|\d{2}\.\d{4,5}|[A-Z]\d{4})$")
RE_MIX_CODE = re.compile(r"^([A-Z]\d{4}|\d{2}\.\d{5})$")
RE_SUFFIX_CELL = re.compile(r"^(\d{1,2})$")


def clean_str(s: str) -> str:
    if s is None:
        return ""
    s = unicodedata.normalize("NFC", str(s))
    for k, v in PUA_MAP.items():
        s = s.replace(k, v)
    s = s.replace("\u00a0", " ")
    return s


def norm_one_line(s: str) -> str:
    return re.sub(r"\s+", " ", clean_str(s)).strip()


def esc_md(s: str) -> str:
    return norm_one_line(s).replace("|", r"\|")


def get_page_words(page):
    spans = []
    for w in page.get_text("words"):
        t = clean_str(w[4]).strip()
        if t:
            spans.append((w[0], w[1], w[2], w[3], t))
    return spans


def extract_lines_in_bbox(page_spans, bbox, y_tol: float = 3.8):
    if not bbox:
        return []
    bx0, by0, bx1, by1 = bbox
    picked = []
    for x0, y0, x1, y1, txt in page_spans:
        cx = 0.5 * (x0 + x1)
        cy = 0.5 * (y0 + y1)
        if (bx0 - 1.2) <= cx <= (bx1 + 1.2) and (by0 - 1.2) <= cy <= (by1 + 1.2):
            picked.append((cy, x0, x1, txt))
    if not picked:
        return []
    picked.sort(key=lambda z: (z[0], z[1]))
    clusters = []
    for cy, x0, x1, txt in picked:
        if clusters and abs(cy - clusters[-1][0]) <= y_tol:
            g = clusters[-1]
            n = len(g[1])
            g[0] = (g[0] * n + cy) / (n + 1)
            g[1].append((x0, x1, txt))
        else:
            clusters.append([cy, [(x0, x1, txt)]])
    out = []
    for avg_y, items in clusters:
        items.sort(key=lambda z: z[0])
        parts = []
        prev_x1 = None
        for x0, x1, t in items:
            if (
                prev_x1 is not None
                and (x0 - prev_x1) > 0.9
                and not parts[-1].endswith((" ", "("))
                and not t.startswith((" ", ")", ",", ".", ";", ":"))
            ):
                parts.append(" " + t)
            else:
                parts.append(t)
            prev_x1 = max(prev_x1 or x1, x1)
        line = norm_one_line("".join(parts))
        if line:
            out.append((avg_y, line))
    return out


def get_col_bounds(tab, ncols: int, data_start_r: int):
    bounds = {}
    for ci in range(ncols):
        xs = []
        for ri in range(data_start_r, len(tab.rows)):
            cells = tab.rows[ri].cells
            if ci < len(cells) and cells[ci] is not None:
                c = cells[ci]
                w = c[2] - c[0]
                if w > 4.0:
                    xs.append((w, c[0], c[2]))
        if not xs:
            for ri in range(len(tab.rows)):
                cells = tab.rows[ri].cells
                if ci < len(cells) and cells[ci] is not None:
                    c = cells[ci]
                    w = c[2] - c[0]
                    if w > 4.0:
                        xs.append((w, c[0], c[2]))
        if xs:
            xs.sort(key=lambda z: z[0])
            bounds[ci] = (xs[0][1], xs[0][2])
    return bounds


def build_multi_row_headers(tab, page_spans, ncols: int, header_rows: list[int], col_bounds: dict):
    """
    Ghép tiêu đề cột nhiều tầng (1–4 tầng, xử lý ô gộp ngang chính xác theo tọa độ X thực của tab.rows[r].cells).
    """
    headers = []
    for ci in range(ncols):
        if ci not in col_bounds:
            headers.append("")
            continue
        cx = 0.5 * (col_bounds[ci][0] + col_bounds[ci][1])
        parts = []
        for hr in header_rows:
            row_cells = tab.rows[hr].cells
            # Tìm ô không None ở hàng hr mà phủ lên tâm cx của cột ci
            matched_bbox = None
            for cell in row_cells:
                if cell is not None and (cell[0] - 1.5) <= cx <= (cell[2] + 1.5):
                    matched_bbox = cell
                    break
            if matched_bbox is not None:
                lines = extract_lines_in_bbox(page_spans, matched_bbox)
                txt = norm_one_line(" ".join(t for _, t in lines))
                if txt and (not parts or txt != parts[-1]):
                    parts.append(txt)
        headers.append(" · ".join(parts))
    return headers


def classify_table(grid):
    h_all = " ".join(clean_str(c).lower() for row in grid[:3] for c in row if c)
    if "thành phần hao phí" in h_all or "thành phần" in h_all:
        return "NORM_HORIZ"
    if "cấp cường độ" in h_all or "mác vữa" in h_all or "vật liệu dùng cho" in h_all:
        return "MIX_VERT"
    return "OTHER"


def parse_norm_horiz_table(tab, page_spans, card_name: str, pno: int, ctx: dict):
    """Parse 1 bảng định mức ngang (PL I/II/III) bằng 2D tọa độ chính xác."""
    grid = tab.extract()
    if not grid:
        return [], ""
    ncols = len(grid[0])

    # Xác định hàng đầu tiên chứa mã định mức (data_start_r)
    data_start_r = None
    for ri, row in enumerate(grid):
        c0 = norm_one_line(row[0] or "")
        first_tok = c0.split()[0] if c0 else ""
        if RE_NORM_PREFIX.match(first_tok):
            data_start_r = ri
            break
    if data_start_r is None:
        return [], ""

    # Xác định hàng đuôi mã số ở cuối bảng (suffix row)
    data_end_r = len(grid)
    suffix_map = {}
    last_r = grid[-1]
    left_empty = all(not norm_one_line(last_r[c] or "") for c in range(min(4, ncols)))
    right_vals = [norm_one_line(last_r[c] or "") for c in range(4, ncols)]
    if left_empty and any(right_vals) and all((not v or RE_SUFFIX_CELL.match(v)) for v in right_vals):
        for ci in range(4, ncols):
            if norm_one_line(last_r[ci] or ""):
                suffix_map[ci] = norm_one_line(last_r[ci])
        data_end_r = len(grid) - 1

    col_bounds = get_col_bounds(tab, ncols, data_start_r)
    header_rows = list(range(0, data_start_r))
    col_headers = build_multi_row_headers(tab, page_spans, ncols, header_rows, col_bounds)

    # Tìm chỉ số cột Thành phần hao phí (2), Đơn vị (3), Giá trị (4..)
    c_item = 2
    c_unit = 3
    val_start = 4

    # Đọc mã gốc & tên công tác trong khối data_start_r..data_end_r
    y0s, y1s = [], []
    for ri in range(data_start_r, data_end_r):
        for cell in tab.rows[ri].cells:
            if cell is not None:
                y0s.append(cell[1])
                y1s.append(cell[3])
    if not y0s:
        return [], ""
    yb = (min(y0s), max(y1s))

    code_lines = [t for _, t in extract_lines_in_bbox(page_spans, (col_bounds[0][0], yb[0], col_bounds[0][1], yb[1]))]
    work_lines = [t for _, t in extract_lines_in_bbox(page_spans, (col_bounds[1][0], yb[0], col_bounds[1][1], yb[1]))]

    # Mã gốc (thường 1 dòng, riêng SE.511/SE.512 có 2 dòng lặp nhau)
    code_prefixes = [t for t in code_lines if RE_NORM_PREFIX.match(t)]
    ma_goc = code_prefixes[0] if code_prefixes else norm_one_line(" ".join(code_lines))
    wname_full = norm_one_line(" ".join(work_lines))

    # Trường hợp đặc biệt: 2 công tác ghép chung 1 bảng (SE.511, SE.512)
    per_col_work_name = {}
    if len(code_prefixes) == 2 and (ncols - val_start) == 2:
        # Tách tên công tác theo tọa độ Y của 2 mã prefix trong cột 0
        c0_with_y = extract_lines_in_bbox(page_spans, (col_bounds[0][0], yb[0], col_bounds[0][1], yb[1]))
        w_with_y = extract_lines_in_bbox(page_spans, (col_bounds[1][0], yb[0], col_bounds[1][1], yb[1]))
        if len(c0_with_y) >= 2:
            split_y = 0.5 * (c0_with_y[0][0] + c0_with_y[1][0])
            w1 = norm_one_line(" ".join(t for y, t in w_with_y if y < split_y))
            w2 = norm_one_line(" ".join(t for y, t in w_with_y if y >= split_y))
            if w1 and w2:
                per_col_work_name[val_start] = w1
                per_col_work_name[val_start + 1] = w2

    # Ghép 2D thành phần hao phí - đơn vị - giá trị
    it_x0 = col_bounds[c_item][0]
    it_x1 = max(col_bounds[c_item][1], col_bounds[c_unit][0] - 0.5)
    un_x0 = col_bounds[c_unit][0]
    un_x1 = max(col_bounds[c_unit][1], col_bounds[val_start][0] - 0.5)
    b_it = (it_x0, yb[0], it_x1, yb[1])
    b_un = (un_x0, yb[0], un_x1, yb[1])
    val_cols = list(range(val_start, ncols))
    b_vals = [(col_bounds[ci][0], yb[0], col_bounds[ci][1], yb[1]) for ci in val_cols]

    comps_list = bnd.prepare_block_components_2d(page_spans, b_it, b_un, b_vals)

    records = []
    cols_for_md = []
    for ci, comps in zip(val_cols, comps_list):
        # Clean PUA in comps
        clean_comps = []
        for cp in comps:
            clean_comps.append({
                "nhom": norm_one_line(cp.get("nhom", "")),
                "ten": norm_one_line(cp.get("ten", "")),
                "don_vi": norm_one_line(cp.get("don_vi", "")),
                "dinh_muc": norm_one_line(cp.get("dinh_muc", "")),
            })
        suf = suffix_map.get(ci, "")
        full_code = f"{ma_goc}{suf}".upper() if suf else ma_goc.upper()
        cond = col_headers[ci] if ci < len(col_headers) else ""
        if cond.lower() == "số lượng":
            cond = ""
        wname = per_col_work_name.get(ci) or wname_full or ctx.get("group_title", "")
        rec = {
            "ma_hieu": full_code,
            "ma_goc": ma_goc.upper(),
            "card_name": card_name,
            "page": pno,
            "nhom_cong_tac": ctx.get("group_title", ""),
            "ten_cong_tac": wname,
            "dieu_kien": cond,
            "don_vi_tinh": ctx.get("unit", ""),
            "hao_phi": clean_comps,
            "van_ban": "85/2026/TT-BXD",
            "ngay_hieu_luc": "2027-01-15",
            "phu_luc_tt85": ctx.get("appendix_label", ""),
            "sua_phu_luc_tt38": ctx.get("target_tt38_pl", ""),
        }
        records.append(rec)
        cols_for_md.append({"ma_hieu": full_code, "dieu_kien": cond, "ten_cong_tac": wname, "hp": clean_comps})

    # Render Markdown GFM table
    md_lines = []
    row_keys = OrderedDict()
    for idx_c, c in enumerate(cols_for_md):
        seen_in_col = defaultdict(int)
        for item in c["hp"]:
            kb = (esc_md(item["nhom"]), esc_md(item["ten"]), esc_md(item["don_vi"]))
            seen_in_col[kb] += 1
            key = kb if seen_in_col[kb] == 1 else (kb[0], f"{kb[1]} ({seen_in_col[kb]})", kb[2])
            if key not in row_keys:
                row_keys[key] = {}
            row_keys[key][idx_c] = esc_md(item["dinh_muc"])

    col_hdrs_md = []
    for c in cols_for_md:
        if c["dieu_kien"]:
            col_hdrs_md.append(f"**{c['ma_hieu']}**<br>{esc_md(c['dieu_kien'])}")
        else:
            col_hdrs_md.append(f"**{c['ma_hieu']}**")

    codes_str = ", ".join(f"`{c['ma_hieu']}`" for c in cols_for_md)
    meta_parts = [f"**Mã hiệu:** {codes_str}"]
    if ctx.get("unit"):
        meta_parts.append(f"**ĐVT:** `{esc_md(ctx['unit'])}`")
    if wname_full:
        meta_parts.append(f"**Công tác:** {esc_md(wname_full)}")
    md_lines.append("> " + " · ".join(meta_parts))
    md_lines.append("")
    md_lines.append("| Nhóm | Thành phần hao phí | ĐVT | " + " | ".join(col_hdrs_md) + " |")
    md_lines.append("| :--- | :--- | :---: | " + " | ".join([":---:"] * len(cols_for_md)) + " |")
    for (nhom, ten, dv), vals in row_keys.items():
        cells = [vals.get(i, "—") for i in range(len(cols_for_md))]
        md_lines.append(f"| {nhom} | {ten} | {dv} | " + " | ".join(cells) + " |")
    md_lines.append("")

    return records, "\n".join(md_lines)


def parse_mix_vert_table(tab, page_spans, card_name: str, pno: int, ctx: dict):
    """
    Parse 1 bảng định mức cấp phối vữa bê tông / vữa xi măng (PL I & PL IV)
    bằng ánh xạ tọa độ dọc Y chính xác từng dòng Mã hiệu -> từng cột vật liệu & phụ gia!
    (Khắc phục triệt để lỗi lệch dòng ở cột Phụ gia khi các cấp thấp không dùng phụ gia).
    """
    grid = tab.extract()
    if not grid:
        return [], ""
    ncols = len(grid[0])

    # Tìm hàng bắt đầu dữ liệu (hàng đầu tiên có mã dạng C5111 hoặc 11.14111 hoặc 12.10162)
    data_start_r = None
    for ri, row in enumerate(grid):
        c0 = norm_one_line(row[0] or "")
        toks = c0.split()
        if toks and RE_MIX_CODE.match(toks[0]):
            data_start_r = ri
            break
    if data_start_r is None:
        return [], ""

    col_bounds = get_col_bounds(tab, ncols, data_start_r)
    header_rows = list(range(0, data_start_r))
    raw_headers = build_multi_row_headers(tab, page_spans, ncols, header_rows, col_bounds)

    # Làm gọn tên cột (bỏ tiền tố lặp "Vật liệu dùng cho 1 m3 vữa bê tông · " để bảng gọn đẹp)
    clean_headers = []
    unit_caption = "1m3 vữa bê tông"
    for h in raw_headers:
        m_cap = re.search(r"Vật liệu dùng cho\s+(.+?)(?:\s*·|$)", h, re.I)
        if m_cap:
            unit_caption = norm_one_line(m_cap.group(1))
        h2 = re.sub(r"^Vật liệu dùng cho\s+[^·]+·\s*", "", h, flags=re.I).strip()
        h2 = re.sub(r"^Phụ gia\s*·\s*", "Phụ gia: ", h2, flags=re.I).strip()
        clean_headers.append(h2 or h)

    records = []
    md_rows = []

    for ri in range(data_start_r, len(grid)):
        # Lấy y bounds của hàng nhóm vật liệu này
        row_cells = tab.rows[ri].cells
        y0s = [c[1] for c in row_cells if c is not None]
        y1s = [c[3] for c in row_cells if c is not None]
        if not y0s:
            continue
        ry0, ry1 = min(y0s), max(y1s)

        # Cột 0: danh sách (cy, code) thực tế
        c0_lines = extract_lines_in_bbox(page_spans, (col_bounds[0][0], ry0, col_bounds[0][1], ry1), y_tol=3.2)
        code_anchors = [(y, t) for y, t in c0_lines if RE_MIX_CODE.match(t)]
        if not code_anchors:
            continue

        # Cột 1: Loại vật liệu - quy cách (có thể trải nhiều dòng cho cả khối)
        c1_lines = extract_lines_in_bbox(page_spans, (col_bounds[1][0], ry0, col_bounds[1][1], ry1), y_tol=3.8)
        spec_text = norm_one_line(" ".join(t for _, t in c1_lines))

        # Trích (cy, text) cho tất cả các cột 2..ncols-1
        col_y_lines = {}
        for ci in range(2, ncols):
            col_y_lines[ci] = extract_lines_in_bbox(
                page_spans, (col_bounds[ci][0], ry0, col_bounds[ci][1], ry1), y_tol=3.2
            )

        # Ánh xạ từng cột 2..ncols-1 vào đúng anchor cy của cột Mã hiệu
        # Tính khoảng cách giữa 2 dòng mã kế tiếp để đặt ngưỡng khớp chặt
        if len(code_anchors) >= 2:
            gaps = [code_anchors[k + 1][0] - code_anchors[k][0] for k in range(len(code_anchors) - 1)]
            min_gap = min(gaps)
            match_tol = max(4.5, min(6.5, 0.48 * min_gap))
        else:
            match_tol = 8.0

        aligned_by_row = [{} for _ in code_anchors]
        for ci in range(2, ncols):
            for ly, ltxt in col_y_lines[ci]:
                # Tìm anchor gần nhất
                best_k = min(range(len(code_anchors)), key=lambda k: abs(code_anchors[k][0] - ly))
                if abs(code_anchors[best_k][0] - ly) <= match_tol:
                    prev = aligned_by_row[best_k].get(ci, "")
                    aligned_by_row[best_k][ci] = (prev + " " + ltxt).strip() if prev else ltxt

        # Tạo bản ghi định mức & dòng Markdown cho từng Mã hiệu
        nhom_ctx = " · ".join(x for x in (ctx.get("mix_cement"), ctx.get("mix_slump")) if x)
        if not nhom_ctx:
            nhom_ctx = ctx.get("group_title", "")

        for k, (_, code) in enumerate(code_anchors):
            row_vals = aligned_by_row[k]
            grade_val = row_vals.get(2, "")
            grade_col_name = clean_headers[2] if len(clean_headers) > 2 else "Cấp cường độ"

            comps = []
            md_cell_vals = [f"`{code}`", esc_md(spec_text), esc_md(grade_val)]
            for ci in range(3, ncols):
                val = row_vals.get(ci, "")
                md_cell_vals.append(esc_md(val) if val else "—")
                if val and val not in ("-", "–", "—"):
                    ch = clean_headers[ci]
                    # Tách đơn vị trong ngoặc đơn nếu có, vd "Xi măng (kg)" -> ten="Xi măng", dv="kg"
                    m_u = re.match(r"^(.*?)\s*\(([^()]+)\)\s*$", ch)
                    if m_u:
                        ten_vl, dv_vl = m_u.group(1).strip(), m_u.group(2).strip()
                    else:
                        ten_vl, dv_vl = ch, ""
                    comps.append({
                        "nhom": "Vật liệu",
                        "ten": ten_vl,
                        "don_vi": dv_vl,
                        "dinh_muc": val,
                    })

            md_rows.append("| " + " | ".join(md_cell_vals) + " |")
            records.append({
                "ma_hieu": code.upper(),
                "ma_goc": code.upper(),
                "card_name": card_name,
                "page": pno,
                "nhom_cong_tac": nhom_ctx,
                "ten_cong_tac": f"{spec_text} — {grade_col_name}: {grade_val}" if grade_val else spec_text,
                "dieu_kien": f"{nhom_ctx} | {grade_col_name}: {grade_val}".strip(" |"),
                "don_vi_tinh": unit_caption,
                "hao_phi": comps,
                "van_ban": "85/2026/TT-BXD",
                "ngay_hieu_luc": "2027-01-15",
                "phu_luc_tt85": ctx.get("appendix_label", ""),
                "sua_phu_luc_tt38": ctx.get("target_tt38_pl", ""),
            })

    if not md_rows:
        return [], ""

    md_lines = []
    hdr_row = "| " + " | ".join(esc_md(h) for h in clean_headers) + " |"
    aligns = [":---:", ":---", ":---:"] + [":---:"] * (ncols - 3)
    sep_row = "| " + " | ".join(aligns) + " |"
    ctx_parts = []
    if ctx.get("mix_cement"):
        ctx_parts.append(f"**{esc_md(ctx['mix_cement'])}**")
    if ctx.get("mix_slump"):
        ctx_parts.append(f"**{esc_md(ctx['mix_slump'])}**")
    ctx_parts.append(f"**ĐVT:** `{esc_md(unit_caption)}`")
    md_lines.append("> " + " · ".join(ctx_parts))
    md_lines.append("")
    md_lines.append(hdr_row)
    md_lines.append(sep_row)
    md_lines.extend(md_rows)
    md_lines.append("")
    return records, "\n".join(md_lines)


def is_noise_block(text: str, bbox, page_height: float) -> bool:
    s = norm_one_line(text)
    if not s:
        return True
    # Số trang đứng một mình ở đầu hoặc chân trang
    if re.fullmatch(r"\d{1,3}", s) and (bbox[1] < 85 or bbox[3] > page_height - 85):
        return True
    # Chữ ký số Cổng TTĐT Chính phủ ở trang 1
    if any(
        k in s
        for k in (
            "Người ký: CỤC THÔNG TIN VÀ TRUYỀN THÔNG CHÍNH PHỦ",
            "Email: thongtinchinhphu@chinhphu.vn",
            "Cơ quan: VĂN PHÒNG CHÍNH PHỦ",
            "Thời gian ký:",
        )
    ):
        return True
    return False


def bbox_overlaps_any(bbox, tab_bboxes, margin: float = 2.0) -> bool:
    x0, y0, x1, y1 = bbox
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    for tx0, ty0, tx1, ty1 in tab_bboxes:
        if (tx0 - margin) <= cx <= (tx1 + margin) and (ty0 - margin) <= cy <= (ty1 + margin):
            return True
    return False


def format_narrative_block(raw_text: str, ctx: dict) -> str:
    """Làm sạch khối văn bản thuyết minh ngoài bảng, giữ cấu trúc đoạn & cập nhật ngữ cảnh ctx."""
    lines = [clean_str(ln).rstrip() for ln in raw_text.split("\n")]
    lines = [ln for ln in lines if ln.strip()]
    if not lines:
        return ""

    # Lọc các dòng chữ ký số có thể dính cuối block
    lines = [
        ln
        for ln in lines
        if not re.match(r"^(Người ký:|Email:|Cơ quan:|Thời gian ký:)", ln.strip())
    ]
    if not lines:
        return ""

    joined = norm_one_line(" ".join(lines))

    # Cập nhật ngữ cảnh đơn vị tính / tiêu đề nhóm / độ sụt / loại xi măng
    m_unit = re.search(r"Đơn vị tính\s*:\s*(.+)$", joined, re.I)
    if m_unit:
        ctx["unit"] = m_unit.group(1).strip().rstrip(".")

    if re.match(r"^“?[A-ZĐ]{2}\.\d{5}\b", joined):
        ctx["group_title"] = joined.lstrip("“").strip()
    elif re.match(r"^\d+\.\s+(?:Bổ sung|Sửa đổi|Thay thế|Điều chỉnh)", joined):
        # Reset mix context when entering a new top-level item
        if "cấp phối" not in joined.lower():
            ctx["mix_cement"] = ""
            ctx["mix_slump"] = ""

    # Nhận diện tiêu đề cấp phối bê tông (1.4. / 1.5. / 1.6. / 11.14000 / 11.71000 / ...)
    if re.match(r"^4\.\s+Bổ sung định mức cấp phối vữa bê tông sử dụng cát nghiền", joined, re.I):
        ctx["is_crushed_sand"] = True
    elif re.match(r"^[56]\.\s+Bổ sung định mức cấp phối vữa xi măng", joined, re.I):
        ctx["is_crushed_sand"] = True

    if re.match(r"^(?:1\.\d+\.?\s+ĐỊNH MỨC CẤP PHỐI|11\.\d{5}\s+ĐỊNH MỨC CẤP PHỐI|“?ĐỊNH MỨC CẤP PHỐI)", joined, re.I):
        cem = joined.lstrip("“").strip()
        if ctx.get("is_crushed_sand") and "cát nghiền" not in cem.lower() and re.match(r"^11\.7\d{4}", cem):
            cem = cem + " (Cát nghiền)"
        ctx["mix_cement"] = cem
        ctx["mix_slump"] = ""
    if re.search(r"(?:Độ sụt|Độ cứng|Bê tông sử dụng|XI MĂNG\s+PC)", joined, re.I):
        if re.match(r"^(?:\d+\.\d+\.\d+\.?\s+|11\.\d{5}\s+)", joined):
            if "định mức cấp phối" in joined.lower() and "độ sụt" not in joined.lower():
                cem = joined.strip()
                if ctx.get("is_crushed_sand") and "cát nghiền" not in cem.lower() and re.match(r"^11\.7\d{4}", cem):
                    cem = cem + " (Cát nghiền)"
                ctx["mix_cement"] = cem
                ctx["mix_slump"] = ""
            else:
                ctx["mix_slump"] = joined.strip()
    if re.match(r"^5\.\s+Bổ sung định mức cấp phối vữa xi măng", joined, re.I):
        ctx["mix_cement"] = "Vữa xi măng sử dụng cát nghiền — Xi măng PCB 30"
        ctx["mix_slump"] = "Mác vữa 25 ÷ 125"
    elif re.match(r"^6\.\s+Bổ sung định mức cấp phối vữa xi măng", joined, re.I):
        ctx["mix_cement"] = "Vữa xi măng sử dụng cát nghiền — Xi măng PC 40 và PCB 40"
        ctx["mix_slump"] = "Mác vữa 50 ÷ 150"

    # Định dạng heading cho dễ đọc & dễ lập chỉ mục FTS5
    if re.match(r"^(\d+)\.\s+(?:Bổ sung|Sửa đổi|Thay thế|Bãi bỏ|Điều chỉnh)\b", joined):
        m_num = re.match(r"^(\d+)\.\s+(.*)$", joined)
        n_idx = m_num.group(1)
        bid = f"m{n_idx}"
        if bid not in ctx["used_bids"]:
            ctx["used_bids"].add(bid)
            ctx["toc_items"].append((n_idx, bid, joined[:115] + ("…" if len(joined) > 115 else "")))
            return f"### {joined}\n\n(Mục {n_idx} {ctx.get('appendix_label', '')}) ^{bid}"
        return f"### {joined}"

    if re.match(r"^(?:1\.\d+\.?\s+ĐỊNH MỨC CẤP PHỐI|11\.\d{5}\s+ĐỊNH MỨC CẤP PHỐI)", joined, re.I):
        return f"#### {joined.lstrip('“').strip()}"

    if re.match(r"^(?:\d+\.\d+\.\d+\.?\s+Độ\s+|11\.\d{5}\s+Độ\s+)", joined, re.I):
        return f"**{joined}**"

    if re.match(r"^“?[A-ZĐ]{2}\.\d{5}\b", joined):
        return f"#### {joined.lstrip('“').strip()}"

    # Ghép gọn các dòng bị ngắt cứng nhưng giữ riêng gạch đầu dòng / tiểu mục
    out_paras = []
    buf = []
    for ln in lines:
        s = ln.strip()
        if re.match(r"^(?:[-+•]|[a-zđ]\)|[IVX]+\.\s|\d+\.\d+\s|Thành phần công việc:|Quy định áp dụng:|Đơn vị tính:|Ghi chú:)", s):
            if buf:
                out_paras.append(norm_one_line(" ".join(buf)))
                buf = []
            buf.append(s)
        else:
            buf.append(s)
    if buf:
        out_paras.append(norm_one_line(" ".join(buf)))

    return "\n\n".join(out_paras)


def build_main_circular_md(doc):
    """Tạo file thẻ văn bản chính TT-85-2026-Sua-doi-TT-38-Dinh-muc-xay-dung.md (100% nguyên văn Trang 1–2)."""
    md = f"""---
title: "Thông tư 85/2026/TT-BXD"
so_hieu: "85/2026/TT-BXD"
loai_van_ban: "Thông tư"
co_quan_ban_hanh: "Bộ Xây dựng"
trich_yeu_nguyen_van: "Sửa đổi, bổ sung một số định mức ban hành kèm theo Thông tư số 38/2026/TT-BXD ngày 26 tháng 6 năm 2026 của Bộ trưởng Bộ Xây dựng ban hành định mức xây dựng"
ngay_ban_hanh: 2026-11-30
nam: 2026
cap_bac: "3 - Thông tư / QĐ"
linh_vuc: "Xây dựng – Quản lý dự án đầu tư công"
ma_linh_vuc: "01"
nhom_con: "01 · Luật, nghị định, thông tư"
trang_thai: "Sắp có hiệu lực"
ngay_hieu_luc: "2027-01-15"
ghi_chu_hieu_luc: "Sắp có hiệu lực từ 15/01/2027 (sửa đổi, bổ sung một số định mức tại Phụ lục II, IV, VI, VII ban hành kèm theo TT 38/2026/TT-BXD; không sửa đổi Phụ lục VIII về chi phí QLDA & tư vấn)"
dieu_chuyen_tiep: "Điều 3 (TMĐT, dự toán, giá gói thầu đã phê duyệt trước 15/01/2027 không phải phê duyệt lại; chưa phê duyệt thì cập nhật trước khi phê duyệt; hợp đồng đã giao kết thực hiện theo hợp đồng)"
sua_doi_bo_sung: "[[TT-38-2026-Dinh-muc-xay-dung]]"
co_phu_luc: true
loai_ghi_chu: van-ban-phap-ly
van_ban_cap_tren: "[[ND-206-2026-Quan-ly-chi-phi]]"
nguon: "PDF ký số Cổng TTĐT Chính phủ"
nguon_url: "{SOURCE_URL}"
do_tin_cay: "Văn bản gốc – PDF có lớp chữ ký số (Cổng TTĐT Chính phủ)"
so_dieu: 3
ten_file_pdf: "TT-85-2026-Sua-doi-TT-38-Dinh-muc-xay-dung.pdf"
duong_dan_goc: "01. Xây dựng – Quản lý dự án đầu tư công\\\\01 · Luật, nghị định, thông tư\\\\TT-85-2026-Sua-doi-TT-38-Dinh-muc-xay-dung.pdf"
ngay_cap_nhat: 2026-12-11
tags:
  - phap-ly
  - van-ban-phap-ly
  - phap-ly/xay-dung-qlda
  - cap/3-thong-tu
  - loai/thongtu
  - nam/y2026
  - nguon/pdf-chinh-phu
  - hieu-luc-2027
aliases:
  - "TT 85/2026"
  - "TT 85/2026/TT-BXD"
  - "85/2026/TT-BXD"
  - "Thông tư 85/2026/TT-BXD"
---
# Thông tư 85/2026/TT-BXD

> [!info] Thông tin & nguồn
> - **Văn bản cấp trên:** [[ND-206-2026-Quan-ly-chi-phi]] · **Sửa đổi, bổ sung:** [[TT-38-2026-Dinh-muc-xay-dung|Thông tư số 38/2026/TT-BXD]]
> - **PDF gốc (máy):** [TT-85-2026-Sua-doi-TT-38-Dinh-muc-xay-dung.pdf]({PDF_URI})
> - **Nguồn văn bản:** [PDF ký số Cổng TTĐT Chính phủ]({SOURCE_URL})
> - **Độ tin cậy:** Văn bản gốc – PDF có lớp chữ ký số (84 trang, ban hành ngày 30/11/2026, Thứ trưởng Bùi Xuân Dũng ký)
> - **Tra nhanh:** `[[TT-85-2026-Sua-doi-TT-38-Dinh-muc-xay-dung#^d3-k1]]` = khoản 1 Điều 3 (quy định chuyển tiếp) · nhúng nguyên khoản: `![[TT-85-2026-Sua-doi-TT-38-Dinh-muc-xay-dung#^d3-k1]]`
> - **Hiệu lực / Chuyển tiếp:** **Sắp có hiệu lực từ `2027-01-15`** (trước ngày 15/01/2027 áp dụng nguyên vẹn [[TT-38-2026-Dinh-muc-xay-dung|TT 38/2026/TT-BXD]]; từ 15/01/2027 tự động áp dụng các nội dung sửa đổi, bổ sung tại 04 Phụ lục kèm theo).

## 04 Phụ lục sửa đổi, bổ sung kèm theo

| Phụ lục TT 85/2026 | Nội dung sửa đổi, bổ sung | Sửa đổi tương ứng tại TT 38/2026 | Trang PDF |
| :--- | :--- | :--- | :---: |
| [[TT-85-2026-PL-1-Sua-doi-Dinh-muc-xay-dung\\|Phụ lục I]] | Sửa đổi, bổ sung một số định mức dự toán xây dựng công trình (16 mục: máy đào gầu <0,4m3, cọc AC.12400/AC.43200, biển báo & ATGT AD.32600–AD.34410, AF.25000/35000/88410, cấp phối vữa bê tông theo cấp cường độ chịu nén B7,5–B60, AG.52100, AL.19300, dàn giáo AL.60000) | [[TT-38-2026-PL-2-Xay-dung\\|Phụ lục II TT 38/2026]] | 3–30 |
| [[TT-85-2026-PL-2-Sua-doi-Lap-dat-thiet-bi\\|Phụ lục II]] | Sửa đổi, bổ sung một số định mức dự toán lắp đặt máy và thiết bị công nghệ (03 mục: ML.03201–03203, MO.01500, MO.01600) | [[TT-38-2026-PL-4-Lap-dat-thiet-bi\\|Phụ lục IV TT 38/2026]] | 31–32 |
| [[TT-85-2026-PL-3-Sua-doi-Sua-chua-bao-duong\\|Phụ lục III]] | Sửa đổi, bổ sung một số định mức dự toán sửa chữa và bảo dưỡng công trình xây dựng (20 mục: hệ số k=1,15 trong hầm đường sắt, SE.35300–35400, sửa chữa đường sắt & cầu thép SE.44440–SE.53111) | [[TT-38-2026-PL-6-Sua-chua\\|Phụ lục VI TT 38/2026]] | 33–46 |
| [[TT-85-2026-PL-4-Sua-doi-Vat-lieu-xay-dung\\|Phụ lục IV]] | Sửa đổi, bổ sung định mức sử dụng vật liệu xây dựng (06 mục: cấp phối vữa bê tông theo cấp cường độ chịu nén mã 11.14xxx–11.16xxx, cấp phối vữa bê tông & vữa xi măng sử dụng cát nghiền mã 11.71xxx–11.77xxx, 12.10162–12.10285) | [[TT-38-2026-PL-7-Vat-lieu\\|Phụ lục VII TT 38/2026]] | 47–84 |

> [!note] Phạm vi không sửa đổi
> Thông tư 85/2026/TT-BXD **không sửa đổi** Phụ lục I (Khảo sát), Phụ lục III (Lắp đặt hệ thống kỹ thuật công trình), Phụ lục V (Thí nghiệm chuyên ngành xây dựng) và **Phụ lục VIII (Định mức chi phí quản lý dự án và tư vấn xây dựng)** của [[TT-38-2026-Dinh-muc-xay-dung|Thông tư số 38/2026/TT-BXD]].

---

%% trang 1 %%
BỘ XÂY DỰNG — Số: 85/2026/TT-BXD

CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM — Độc lập - Tự do - Hạnh phúc

Hà Nội, ngày 30 tháng 11 năm 2026

THÔNG TƯ Sửa đổi, bổ sung một số định mức ban hành kèm theo Thông tư số 38/2026/TT-BXD ngày 26 tháng 6 năm 2026 của Bộ trưởng Bộ Xây dựng ban hành định mức xây dựng

Căn cứ [[Luat-135-2025-QH15|Luật Xây dựng số 135/2025/QH15]];

Căn cứ Nghị định số 33/2025/NĐ-CP của Chính phủ quy định chức năng, nhiệm vụ, quyền hạn và cơ cấu tổ chức của Bộ Xây dựng được sửa đổi, bổ sung bởi Nghị định số 109/2025/NĐ-CP, Nghị định số 193/2025/NĐ-CP, Nghị định số 35/2026/NĐ-CP, Nghị định số 354/2026/NĐ-CP và Nghị định số 429/2026/NĐ-CP của Chính phủ;

Căn cứ [[ND-206-2026-Quan-ly-chi-phi|Nghị định số 206/2026/NĐ-CP]] của Chính phủ quy định chi tiết về quản lý chi phí đầu tư xây dựng;

Theo đề nghị của Cục trưởng Cục Kinh tế - Quản lý đầu tư xây dựng và Viện trưởng Viện Kinh tế xây dựng;

Bộ trưởng Bộ Xây dựng ban hành Thông tư sửa đổi, bổ sung một số định mức ban hành kèm theo [[TT-38-2026-Dinh-muc-xay-dung|Thông tư số 38/2026/TT-BXD]] ngày 26 tháng 6 năm 2026 của Bộ trưởng Bộ Xây dựng ban hành định mức xây dựng.

#### Điều 1. Sửa đổi, bổ sung một số định mức ban hành kèm theo Thông tư số 38/2026/TT-BXD ngày 26 tháng 6 năm 2026 của Bộ trưởng Bộ Xây dựng ban hành định mức xây dựng, cụ thể như sau:

1. Định mức dự toán xây dựng công trình theo quy định tại [[TT-85-2026-PL-1-Sua-doi-Dinh-muc-xay-dung|Phụ lục I]] ban hành kèm theo Thông tư này; ^d1-k1

2. Định mức dự toán lắp đặt máy và thiết bị công nghệ theo quy định tại [[TT-85-2026-PL-2-Sua-doi-Lap-dat-thiet-bi|Phụ lục II]] ban hành kèm theo Thông tư này; ^d1-k2

3. Định mức dự toán sửa chữa và bảo dưỡng công trình xây dựng theo quy định tại [[TT-85-2026-PL-3-Sua-doi-Sua-chua-bao-duong|Phụ lục III]] ban hành kèm theo Thông tư này; ^d1-k3

4. Định mức sử dụng vật liệu xây dựng theo quy định tại [[TT-85-2026-PL-4-Sua-doi-Vat-lieu-xay-dung|Phụ lục IV]] ban hành kèm theo Thông tư này. ^d1-k4

#### Điều 2. Điều khoản thi hành

Thông tư này có hiệu lực kể từ ngày 15 tháng 01 năm 2027. ^d2

%% trang 2 %%
#### Điều 3. Quy định chuyển tiếp

1. Đối với tổng mức đầu tư xây dựng, dự toán xây dựng, giá gói thầu xây dựng dự án đầu tư công, dự án đầu tư theo phương thức đối tác công tư, dự án sử dụng chi thường xuyên từ ngân sách nhà nước, vốn ngân sách nhà nước khác không thuộc phạm vi điều chỉnh của pháp luật về đầu tư công đã phê duyệt trước ngày Thông tư này có hiệu lực thi hành thì không phải phê duyệt lại; trường hợp tổng mức đầu tư xây dựng, dự toán xây dựng, giá gói thầu xây dựng chưa được phê duyệt thì cập nhật các quy định tại Thông tư này trước khi phê duyệt. ^d3-k1

2. Đối với gói thầu xây dựng đã giao kết hợp đồng xây dựng thì thực hiện theo nội dung hợp đồng đã giao kết và quy định của pháp luật về hợp đồng xây dựng; dự án đầu tư theo phương thức đối tác công tư đã ký kết hợp đồng dự án thì thực hiện theo nội dung hợp đồng dự án đã ký kết và quy định của pháp luật về đầu tư theo phương thức đối tác công tư./. ^d3-k2

Nơi nhận:
- Thủ tướng Chính phủ;
- Các Phó Thủ tướng Chính phủ;
- Các Bộ, cơ quan ngang Bộ;
- Văn phòng Quốc hội;
- Văn phòng Chủ tịch nước;
- Văn phòng Trung ương Đảng và các Ban của Đảng;
- Tòa án nhân dân tối cao;
- Viện Kiểm sát nhân dân tối cao;
- Kiểm toán Nhà nước;
- UBND các tỉnh, thành phố;
- Sở Xây dựng các tỉnh, thành phố;
- Bộ Xây dựng: Bộ trưởng, các Thứ trưởng, các đơn vị thuộc Bộ;
- Cục Kiểm tra văn bản và Tổ chức thi hành pháp luật (Bộ Tư pháp);
- Cục Thông tin và Truyền thông Chính phủ (để đăng tải);
- Công báo;
- Cổng Thông tin điện tử Bộ Xây dựng;
- Báo Xây dựng, Tạp chí Xây dựng;
- Lưu: VT, Cục KTQLXD, Viện KTXD.

KT. BỘ TRƯỞNG
THỨ TRƯỞNG

Bùi Xuân Dũng
"""
    return md


APPENDIX_SPECS = [
    {
        "card_name": "TT-85-2026-PL-1-Sua-doi-Dinh-muc-xay-dung",
        "title": "Thông tư 85/2026/TT-BXD – Phụ lục I: Sửa đổi, bổ sung định mức dự toán xây dựng công trình",
        "appendix_label": "Phụ lục I",
        "target_tt38_card": "TT-38-2026-PL-2-Xay-dung",
        "target_tt38_pl": "Phụ lục II TT 38/2026/TT-BXD",
        "trich_yeu": "Phụ lục I sửa đổi, bổ sung một số định mức dự toán xây dựng công trình ban hành tại Phụ lục II Thông tư số 38/2026/TT-BXD ngày 26/6/2026 của Bộ trưởng Bộ Xây dựng",
        "pages": (3, 30),
    },
    {
        "card_name": "TT-85-2026-PL-2-Sua-doi-Lap-dat-thiet-bi",
        "title": "Thông tư 85/2026/TT-BXD – Phụ lục II: Sửa đổi, bổ sung định mức dự toán lắp đặt máy và thiết bị công nghệ",
        "appendix_label": "Phụ lục II",
        "target_tt38_card": "TT-38-2026-PL-4-Lap-dat-thiet-bi",
        "target_tt38_pl": "Phụ lục IV TT 38/2026/TT-BXD",
        "trich_yeu": "Phụ lục II sửa đổi, bổ sung một số định mức dự toán lắp đặt máy và thiết bị công nghệ ban hành tại Phụ lục IV Thông tư số 38/2026/TT-BXD ngày 26/6/2026 của Bộ trưởng Bộ Xây dựng",
        "pages": (31, 32),
    },
    {
        "card_name": "TT-85-2026-PL-3-Sua-doi-Sua-chua-bao-duong",
        "title": "Thông tư 85/2026/TT-BXD – Phụ lục III: Sửa đổi, bổ sung định mức dự toán sửa chữa và bảo dưỡng công trình xây dựng",
        "appendix_label": "Phụ lục III",
        "target_tt38_card": "TT-38-2026-PL-6-Sua-chua",
        "target_tt38_pl": "Phụ lục VI TT 38/2026/TT-BXD",
        "trich_yeu": "Phụ lục III sửa đổi, bổ sung một số định mức dự toán sửa chữa và bảo dưỡng công trình xây dựng ban hành tại Phụ lục VI Thông tư số 38/2026/TT-BXD ngày 26/6/2026 của Bộ trưởng Bộ Xây dựng",
        "pages": (33, 46),
    },
    {
        "card_name": "TT-85-2026-PL-4-Sua-doi-Vat-lieu-xay-dung",
        "title": "Thông tư 85/2026/TT-BXD – Phụ lục IV: Sửa đổi, bổ sung định mức sử dụng vật liệu xây dựng",
        "appendix_label": "Phụ lục IV",
        "target_tt38_card": "TT-38-2026-PL-7-Vat-lieu",
        "target_tt38_pl": "Phụ lục VII TT 38/2026/TT-BXD",
        "trich_yeu": "Phụ lục IV sửa đổi, bổ sung định mức sử dụng vật liệu xây dựng ban hành tại Phụ lục VII Thông tư số 38/2026/TT-BXD ngày 26/6/2026 của Bộ trưởng Bộ Xây dựng",
        "pages": (47, 84),
    },
]


def extract_appendix(doc, spec: dict):
    card_name = spec["card_name"]
    p_start, p_end = spec["pages"]
    ctx = {
        "appendix_label": spec["appendix_label"],
        "target_tt38_pl": spec["target_tt38_pl"],
        "unit": "",
        "group_title": "",
        "mix_cement": "",
        "mix_slump": "",
        "is_crushed_sand": False,
        "used_bids": set(),
        "toc_items": [],
    }

    body_parts = []
    all_norms = []
    table_stats = {"NORM_HORIZ": 0, "MIX_VERT": 0, "OTHER": 0}

    for pno in range(p_start, p_end + 1):
        pg = doc[pno - 1]
        page_spans = get_page_words(pg)
        tabs = sorted(pg.find_tables().tables, key=lambda t: t.bbox[1])
        tab_bboxes = [t.bbox for t in tabs]

        elements = []
        # 1. Text blocks outside tables
        for blk in pg.get_text("blocks"):
            if blk[6] != 0:
                continue
            bx0, by0, bx1, by1, btxt = blk[0], blk[1], blk[2], blk[3], blk[4]
            if is_noise_block(btxt, (bx0, by0, bx1, by1), pg.rect.height):
                continue
            if bbox_overlaps_any((bx0, by0, bx1, by1), tab_bboxes):
                continue
            elements.append((by0, "text", btxt))

        # 2. Tables
        for tab in tabs:
            elements.append((tab.bbox[1], "table", tab))

        elements.sort(key=lambda e: e[0])

        page_chunks = [f"%% trang {pno} %%"]
        for _, kind, obj in elements:
            if kind == "text":
                fmt = format_narrative_block(obj, ctx)
                if fmt:
                    page_chunks.append(fmt)
            else:
                g = obj.extract()
                tkind = classify_table(g)
                table_stats[tkind] += 1
                if tkind == "NORM_HORIZ":
                    recs, md_tbl = parse_norm_horiz_table(obj, page_spans, card_name, pno, ctx)
                    all_norms.extend(recs)
                    if md_tbl:
                        page_chunks.append(md_tbl)
                elif tkind == "MIX_VERT":
                    recs, md_tbl = parse_mix_vert_table(obj, page_spans, card_name, pno, ctx)
                    all_norms.extend(recs)
                    if md_tbl:
                        page_chunks.append(md_tbl)
                else:
                    # Fallback generic GFM table
                    rows_md = []
                    for ri, row in enumerate(g):
                        rows_md.append("| " + " | ".join(esc_md(c or "") for c in row) + " |")
                        if ri == 0:
                            rows_md.append("| " + " | ".join(["---"] * len(row)) + " |")
                    page_chunks.append("\n".join(rows_md))

        body_parts.append("\n\n".join(page_chunks))

    body_text = "\n\n".join(body_parts)
    toc_lines = ["## Mục lục các khoản sửa đổi, bổ sung", ""]
    for n_idx, bid, lbl in ctx["toc_items"]:
        toc_lines.append(f"- [[#^{bid}|Mục {n_idx}: {lbl}]]")
    toc_md = "\n".join(toc_lines) if ctx["toc_items"] else ""

    # Build frontmatter
    fm = f"""---
title: "{spec['title']}"
so_hieu: "85/2026/TT-BXD"
loai_van_ban: "Phụ lục Thông tư"
co_quan_ban_hanh: "Bộ Xây dựng"
trich_yeu_nguyen_van: "{spec['trich_yeu']}"
ngay_ban_hanh: 2026-11-30
nam: 2026
cap_bac: "5 - Phụ lục / Sửa đổi / Bản tra cứu"
linh_vuc: "Xây dựng – Quản lý dự án đầu tư công"
ma_linh_vuc: "01"
nhom_con: "01 · Luật, nghị định, thông tư"
trang_thai: "Sắp có hiệu lực"
ngay_hieu_luc: "2027-01-15"
ghi_chu_hieu_luc: "Sắp có hiệu lực từ 15/01/2027 (sửa đổi, bổ sung {spec['target_tt38_pl']})"
dieu_chuyen_tiep: "Điều 3 TT 85/2026/TT-BXD"
sua_doi_bo_sung: "[[{spec['target_tt38_card']}]]"
co_phu_luc: true
loai_ghi_chu: van-ban-phap-ly
van_ban_cap_tren: "[[TT-85-2026-Sua-doi-TT-38-Dinh-muc-xay-dung]]"
nguon: "PDF ký số Cổng TTĐT Chính phủ"
nguon_url: "{SOURCE_URL}"
do_tin_cay: "Văn bản gốc – PDF có lớp chữ ký số (đã làm sạch & trích xuất bảng 2D)"
so_dieu: 0
ten_file_pdf: "TT-85-2026-Sua-doi-TT-38-Dinh-muc-xay-dung.pdf"
duong_dan_goc: "01. Xây dựng – Quản lý dự án đầu tư công\\\\01 · Luật, nghị định, thông tư\\\\TT-85-2026-Sua-doi-TT-38-Dinh-muc-xay-dung.pdf"
ngay_cap_nhat: 2026-12-11
tags:
  - phap-ly
  - van-ban-phap-ly
  - phap-ly/xay-dung-qlda
  - cap/5-phu-luc
  - loai/phulucthongtu
  - nam/y2026
  - nguon/pdf-chinh-phu
  - hieu-luc-2027
aliases:
  - "TT 85/2026 {spec['appendix_label']}"
  - "{card_name}"
---
# {spec['title']}

> [!info] Thông tin & nguồn
> - **Văn bản cấp trên:** [[TT-85-2026-Sua-doi-TT-38-Dinh-muc-xay-dung|Thông tư số 85/2026/TT-BXD]]
> - **Sửa đổi, bổ sung trực tiếp:** [[{spec['target_tt38_card']}|{spec['target_tt38_pl']}]]
> - **PDF gốc (máy):** [TT-85-2026-Sua-doi-TT-38-Dinh-muc-xay-dung.pdf]({PDF_URI}) *(trang {p_start}–{p_end})*
> - **Hiệu lực:** **Sắp có hiệu lực từ `2027-01-15`** · Quy định chuyển tiếp: [[TT-85-2026-Sua-doi-TT-38-Dinh-muc-xay-dung#^d3-k1|Điều 3 Thông tư số 85/2026/TT-BXD]]
> - **Thống kê bóc tách:** {len(all_norms)} mã định mức · {table_stats['NORM_HORIZ']} bảng định mức dự toán · {table_stats['MIX_VERT']} bảng cấp phối vật liệu

{toc_md}

---

{body_text}
"""
    return fm, all_norms, table_stats


def main():
    doc = pymupdf.open(str(PDF_PATH))
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Main circular note
    main_md = build_main_circular_md(doc)
    main_path = OUT_DIR / "TT-85-2026-Sua-doi-TT-38-Dinh-muc-xay-dung.md"
    main_path.write_text(main_md, encoding="utf-8")

    # 2. 4 Appendix notes + extracted norms
    all_norms = []
    summary = {}
    for spec in APPENDIX_SPECS:
        md_txt, recs, tstats = extract_appendix(doc, spec)
        out_p = OUT_DIR / f"{spec['card_name']}.md"
        out_p.write_text(md_txt, encoding="utf-8")
        all_norms.extend(recs)
        distinct_codes = len({r["ma_hieu"] for r in recs})
        summary[spec["card_name"]] = {
            "pages": f"{spec['pages'][0]}-{spec['pages'][1]}",
            "records": len(recs),
            "distinct_codes": distinct_codes,
            "tables": tstats,
            "md_size_kb": round(out_p.stat().st_size / 1024, 1),
        }

    doc.close()

    # Save JSON
    json_path = DATA_DIR / "tt85_norms.json"
    json_path.write_text(json.dumps(all_norms, ensure_ascii=False, indent=2), encoding="utf-8")

    print(
        json.dumps(
            {
                "status": "ok",
                "main_card": str(main_path),
                "total_norm_records": len(all_norms),
                "total_distinct_codes": len({r["ma_hieu"] for r in all_norms}),
                "json_path": str(json_path),
                "appendices": summary,
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()

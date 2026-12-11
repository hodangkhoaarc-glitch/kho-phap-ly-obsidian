#!/usr/bin/env python3
"""
Bộ trích xuất & xây dựng CSDL Định mức Xây dựng 5 chữ số (TT 38/2026/TT-BXD PL-1..PL-8)
Đầu ra: %LOCALAPPDATA%\\obsidian_legal_cache\\norms.sqlite
Phiên bản 2.1: Ghép thành phần hao phí – đơn vị – định mức theo tọa độ 2D (x, y) trực tiếp từ từ vựng PDF
(xử lý triệt để tên vật tư/nhân công/máy xuống dòng mềm nhiều hàng, công thức hóa học chỉ số dưới H2SO4/AgNO3,
bảng gộp dòng dọc và cả 2 cấu trúc bảng vật liệu PL-7).
"""
import os
import re
import json
import time
import glob
import sqlite3
import unicodedata
import urllib.parse
import pymupdf

DEFAULT_VAULT = r"H:\My Drive\2. Obsidian Vault"
DEFAULT_NORMS_DB = os.path.join(os.path.expandvars(r"%LOCALAPPDATA%"), "obsidian_legal_cache", "norms.sqlite")

RE_NORM_PREFIX = re.compile(r"^([A-ZĐ]{2}\.\d{3,5}|\d{2}\.\d{4,5})$")
RE_SUFFIX_CELL = re.compile(r"^(\d{1,2})$")
RE_GROUP_HEADER_ITEM = re.compile(
    r"^(?:[a-c]\.?\s*)?(?:Vật\s*liệu|Nhân\s*công|Máy\s*thi\s*công)\s*:?$",
    re.I,
)
RE_CONT_START = re.compile(
    r"^(?:[a-zàáảãạăắằẳẵặâấầẩẫậđèéẻẽẹêếềểễệìíỉĩịòóỏõọôốồổỗộơớờởỡợùúủũụưứừửữựỳýỷỹỵ0-9\)\],;:/\.]|(?:kW|cv|HP|mm|cm|kg/|t$))",
)


def strip_accents(s: str) -> str:
    s = s.replace("đ", "d").replace("Đ", "D")
    nfd = unicodedata.normalize("NFD", unicodedata.normalize("NFC", s))
    return "".join(c for c in nfd if not unicodedata.combining(c)).lower()


def clean_sym(s) -> str:
    if s is None:
        return ""
    s = unicodedata.normalize("NFC", str(s))
    s = (
        s.replace("\uf066", "Φ")
        .replace("\uf064", "δ")
        .replace("\uf0b3", "≥")
        .replace("\uf0a3", "≤")
        .replace("\uf0b1", "±")
        .replace("\uf0d7", "×")
    )
    return s


def norm_text(s) -> str:
    if s is None:
        return ""
    s = clean_sym(s)
    return re.sub(r"[ \t\u00a0]+", " ", s).strip()


def norm_single_line(s) -> str:
    return re.sub(r"\s+", " ", norm_text(s)).strip()


def get_page_word_spans(page):
    """Trích danh sách từ kèm tọa độ (x0, y0, x1, y1, word) một lần cho cả trang (tách sạch span trải ngang nhiều cột)."""
    spans = []
    for w in page.get_text("words"):
        raw_t = w[4]
        if raw_t and raw_t.strip():
            spans.append((w[0], w[1], w[2], w[3], raw_t))
    return spans


def extract_visual_lines_in_bbox(page_spans, bbox, y_merge_tol: float = 4.2):
    """
    Gom các từ có tâm nằm trong bbox thành từng dòng thị giác theo trục dọc y
    (tự động gộp chỉ số trên/dưới như m3, AgNO3, H2SO4 trong ngưỡng y_merge_tol) và sắp trái qua phải theo x0.
    """
    if not bbox:
        return []
    bx0, by0, bx1, by1 = bbox
    cell_spans = []
    for x0, y0, x1, y1, txt in page_spans:
        cx = 0.5 * (x0 + x1)
        cy = 0.5 * (y0 + y1)
        if (bx0 - 1.2) <= cx <= (bx1 + 1.2) and (by0 - 1.2) <= cy <= (by1 + 1.2):
            cell_spans.append((cy, x0, x1, txt))
    if not cell_spans:
        return []
    cell_spans.sort(key=lambda s: (s[0], s[1]))

    clusters = []
    for cy, x0, x1, txt in cell_spans:
        if clusters and abs(cy - clusters[-1][0]) <= y_merge_tol:
            grp = clusters[-1]
            n = len(grp[1])
            grp[0] = (grp[0] * n + cy) / (n + 1)
            grp[1].append((x0, x1, txt))
        else:
            clusters.append([cy, [(x0, x1, txt)]])

    out = []
    for avg_y, sp_list in clusters:
        sp_list.sort(key=lambda z: z[0])
        parts = []
        prev_x1 = None
        for x0, x1, t in sp_list:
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
        line_txt = norm_single_line("".join(parts))
        if line_txt:
            out.append((avg_y, line_txt))
    return out


def get_col_x_bounds(tab, ncols: int, first_data_r: int):
    """Xác định biên trái-phải (x0, x1) chuẩn của từng cột từ các dòng dữ liệu (bỏ qua ô gộp ngang)."""
    bounds = {}
    for ci in range(ncols):
        xs = []
        for ri in range(first_data_r, len(tab.rows)):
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
            xs.sort(key=lambda t: t[0])
            bounds[ci] = (xs[0][1], xs[0][2])
    return bounds


def get_rows_y_bounds(tab, r_start: int, r_end: int):
    y0s, y1s = [], []
    for sr in range(r_start, min(r_end, len(tab.rows))):
        for c in tab.rows[sr].cells:
            if c is not None:
                y0s.append(c[1])
                y1s.append(c[3])
    if not y0s:
        return None
    return (min(y0s), max(y1s))


def prepare_block_components_2d(page_spans, bbox_item, bbox_unit, val_bboxes, default_cat: str = ""):
    """
    Ghép 2D cho toàn bộ 1 khối định mức (dùng chung cho mọi cột giá trị của khối đó):
    1. Lấy danh sách dòng đơn vị (anchors) + kiểm tra gộp nếu bản thân đơn vị bị xuống dòng mềm.
    2. Gom tất cả các dòng tên vật tư/nhân công/máy (kể cả rớt 2–3 dòng) về đúng anchor theo tọa độ y,
       có rào chắn không nhảy qua tiêu đề nhóm ('Vật liệu', 'Nhân công', 'Máy thi công') và bảo vệ bảng canh lề trên.
    3. Đối chiếu từng cột giá trị vào đúng anchor theo y.
    Trả về list (theo từng cột trong val_bboxes) của các list hao phí.
    """
    item_lines = extract_visual_lines_in_bbox(page_spans, bbox_item)
    unit_lines = extract_visual_lines_in_bbox(page_spans, bbox_unit)
    val_lines_per_col = [extract_visual_lines_in_bbox(page_spans, bv) for bv in val_bboxes]

    if not unit_lines and not any(val_lines_per_col):
        return [[] for _ in val_bboxes]

    # Tập hợp các mốc y thực sự có con số / dấu '-' ở bất kỳ cột định mức nào
    raw_vys = sorted(vy for vcol in val_lines_per_col for vy, _ in vcol)
    clustered_vys = []
    for vy in raw_vys:
        if clustered_vys and abs(vy - clustered_vys[-1][0]) <= 4.5:
            g = clustered_vys[-1]
            g[0] = (g[0] * g[1] + vy) / (g[1] + 1)
            g[1] += 1
        else:
            clustered_vys.append([vy, 1])
    val_row_ys = [g[0] for g in clustered_vys]

    # Nếu cột đơn vị có dòng bị wrap (nhiều dòng đơn vị hơn số hàng giá trị), gộp 2 dòng đơn vị cùng trỏ vào 1 hàng giá trị
    if unit_lines:
        if val_row_ys and len(unit_lines) > len(val_row_ys):
            merged_units = []
            for uy, utxt in unit_lines:
                nearest_vy = min(val_row_ys, key=lambda vy: abs(vy - uy))
                if (
                    merged_units
                    and (uy - merged_units[-1][0]) <= 13.0
                    and abs(nearest_vy - merged_units[-1][2]) <= 1.0
                ):
                    prev_y, prev_u, prev_vy = merged_units[-1]
                    merged_units[-1] = (0.5 * (prev_y + uy), norm_single_line(f"{prev_u} {utxt}"), prev_vy)
                else:
                    merged_units.append((uy, utxt, nearest_vy))
            anchors = [(uy, utxt) for uy, utxt, _ in merged_units]
        else:
            anchors = list(unit_lines)
    else:
        anchors = [(vy, "") for vy in val_row_ys]

    if not anchors:
        return [[] for _ in val_bboxes]

    cat_headers = []
    comp_lines = []
    for idx_l, (y, txt) in enumerate(item_lines):
        if RE_GROUP_HEADER_ITEM.match(txt):
            low = txt.lower()
            # Cẩn trọng: 'Nhân công\nnhóm 1' (bảng không có tiêu đề nhóm 'Nhân công' riêng) -> dòng 1 là 'Nhân công', dòng 2 là 'nhóm 1'!
            next_txt = item_lines[idx_l + 1][1].lower() if (idx_l + 1) < len(item_lines) else ""
            next_y = item_lines[idx_l + 1][0] if (idx_l + 1) < len(item_lines) else 1e9
            if "nhân công" in low and (next_y - y) <= 18.0 and next_txt.startswith(("nhóm", "bậc", "kỹ thuật", "3,", "4,")):
                comp_lines.append((y, txt))
                continue
            if "vật liệu" in low:
                cat = "Vật liệu"
            elif "nhân công" in low:
                cat = "Nhân công"
            elif "máy" in low:
                cat = "Máy thi công"
            else:
                cat = default_cat or "Hao phí"
            cat_headers.append((y, cat))
        else:
            comp_lines.append((y, txt))

    n_anc = len(anchors)
    assigned_names = [[] for _ in range(n_anc)]

    for cy, ctxt in comp_lines:
        best_k = 0
        best_dist = 1e9
        for k, (ay, _) in enumerate(anchors):
            lo, hi = min(cy, ay), max(cy, ay)
            crossed_cat = any((lo + 1.5) < hy < (hi - 1.5) for hy, _ in cat_headers)
            dist = abs(cy - ay) + (500.0 if crossed_cat else 0.0)
            if dist < best_dist:
                best_dist = dist
                best_k = k

        # Bảo vệ trường hợp bảng canh lề trên (top-aligned): mảnh chữ rớt dòng không được nhảy xuống đầu mục kế tiếp
        if best_k > 0 and RE_CONT_START.match(ctxt):
            prev_k = best_k - 1
            prev_ay = anchors[prev_k][0]
            next_ay = anchors[best_k][0]
            if (
                assigned_names[prev_k]
                and prev_ay <= cy + 2.0
                and cy < next_ay - 2.5
                and (cy - prev_ay) <= 18.0
                and not any((prev_ay + 1.0) < hy < (cy - 1.0) for hy, _ in cat_headers)
            ):
                best_k = prev_k

        assigned_names[best_k].append(ctxt)

    # Chốt thông tin cố định (nhom, ten, don_vi) cho từng anchor
    anchor_meta = []
    cur_cat = default_cat
    for k, (ay, utxt) in enumerate(anchors):
        for hy, hcat in cat_headers:
            if hy <= ay + 2.5:
                cur_cat = hcat
        name = norm_single_line(" ".join(assigned_names[k]))
        if "nhân công" in name.lower() and cur_cat in ("", "Vật liệu"):
            cat_use = "Nhân công"
        else:
            cat_use = cur_cat or ("Nhân công" if "nhân công" in name.lower() else "Hao phí")
        anchor_meta.append((ay, cat_use, name, utxt))

    # Ghép giá trị cho từng cột
    per_col_results = []
    for vlines in val_lines_per_col:
        assigned_vals = [""] * n_anc
        for vy, vtxt in vlines:
            best_k = min(range(n_anc), key=lambda k: abs(vy - anchor_meta[k][0]))
            if abs(vy - anchor_meta[best_k][0]) <= 13.0:
                assigned_vals[best_k] = f"{assigned_vals[best_k]} {vtxt}".strip() if assigned_vals[best_k] else vtxt
        col_rows = []
        for k, (_, cat_use, name, utxt) in enumerate(anchor_meta):
            val = assigned_vals[k].strip()
            if not val or val in ("-", "–"):
                continue
            col_rows.append({"nhom": cat_use, "ten": name, "don_vi": utxt, "dinh_muc": val})
        per_col_results.append(col_rows)

    return per_col_results


def align_components_fallback(items_raw: str, units_raw: str, vals_raw: str):
    """Fallback thuần văn bản (chỉ dùng khi bảng thiếu thông tin bbox)."""
    raw_items = [ln.strip() for ln in norm_text(items_raw).split("\n") if ln.strip()]
    units = [ln.strip() for ln in norm_text(units_raw).split("\n") if ln.strip()]
    vals = [ln.strip() for ln in norm_text(vals_raw).split("\n") if ln.strip()]
    if not raw_items and not vals:
        return []

    # Gộp trước các mảnh rớt dòng hiển nhiên (bắt đầu bằng chữ thường / chữ số) vào dòng ngay trên
    items = []
    for ln in raw_items:
        if RE_GROUP_HEADER_ITEM.match(ln):
            items.append(ln)
        elif items and not RE_GROUP_HEADER_ITEM.match(items[-1]) and RE_CONT_START.match(ln):
            items[-1] = norm_single_line(f"{items[-1]} {ln}")
        else:
            items.append(ln)

    rows = []
    cur_cat = ""
    u_idx = 0
    for it in items:
        if RE_GROUP_HEADER_ITEM.match(it):
            low = it.lower()
            if "vật liệu" in low:
                cur_cat = "Vật liệu"
            elif "nhân công" in low:
                cur_cat = "Nhân công"
            elif "máy" in low:
                cur_cat = "Máy thi công"
            continue
        u = units[u_idx] if u_idx < len(units) else ""
        v = vals[u_idx] if u_idx < len(vals) else ""
        u_idx += 1
        if "nhân công" in it.lower() and cur_cat == "Vật liệu":
            cur_cat = "Nhân công"
        if v not in ("-", "–", ""):
            rows.append({"nhom": cur_cat or "Hao phí", "ten": it, "don_vi": u, "dinh_muc": v})
    return rows


def extract_page_context_blocks(page):
    """Lấy danh sách (y0, text) trên trang để tìm 'Đơn vị tính:' và tiêu đề mục ngay phía trên bảng."""
    blocks = page.get_text("blocks")
    res = []
    for b in blocks:
        if len(b) >= 5 and b[6] == 0:
            txt = norm_text(b[4])
            if txt:
                res.append((b[1], txt))
    res.sort(key=lambda x: x[0])
    return res


def table_to_markdown(grid):
    clean_rows = []
    for r in grid:
        clean_rows.append([norm_single_line(c) for c in r])
    if not clean_rows:
        return ""
    ncols = max(len(r) for r in clean_rows)
    padded = [r + [""] * (ncols - len(r)) for r in clean_rows]
    lines = ["| " + " | ".join(padded[0]) + " |", "| " + " | ".join(["---"] * ncols) + " |"]
    for r in padded[1:]:
        lines.append("| " + " | ".join(r) + " |")
    return "\n".join(lines)


def parse_appendix_pdf(card_name: str, pdf_path: str):
    doc = pymupdf.open(pdf_path)
    norm_records = []
    rate_tables = []

    cur_group_title = ""
    cur_table_title = ""
    cur_unit = ""

    re_group = re.compile(r"\b([A-Z]{2}\.\d{4,5}|\d{2}\.\d{4,5})\s+([^\n]{4,140})")
    re_table_title = re.compile(r"(Bảng\s+\d+(?:\.\d+)?\s*[:.\-–]?\s*[^\n]{4,220})", re.I)
    re_unit = re.compile(r"Đơn\s*vị\s*tính\s*:\s*([^\n]{1,60})", re.I)

    def update_ctx(btxt: str):
        nonlocal cur_group_title, cur_table_title, cur_unit
        single = norm_single_line(btxt)
        for mg in re_group.finditer(btxt):
            cur_group_title = f"{mg.group(1)} {norm_single_line(mg.group(2))}"
        for mt in re_table_title.finditer(single):
            cand = norm_single_line(mt.group(1))
            if re.match(r"^Bảng\s+\d+(?:\.\d+)?\s*:", cand, re.I) or len(cand) <= 140:
                if not re.search(r"\bkèm theo\b|\bquy định tại\b", cand, re.I):
                    cur_table_title = cand
        for mu in re_unit.finditer(btxt):
            cur_unit = norm_single_line(mu.group(1))

    for pno in range(len(doc)):
        pg = doc[pno]
        ctx_blocks = extract_page_context_blocks(pg)
        tabs = pg.find_tables().tables

        if not tabs:
            for _, btxt in ctx_blocks:
                update_ctx(btxt)
            continue

        page_spans = None  # Lazy load only when page has norm tables
        prev_y = 0.0

        for t_idx, tab in enumerate(tabs):
            ty0 = tab.bbox[1]
            for by0, btxt in ctx_blocks:
                if prev_y - 2 <= by0 <= ty0 + 4:
                    update_ctx(btxt)
            prev_y = tab.bbox[3]

            grid = tab.extract()
            if not grid or len(grid) < 2:
                continue

            ncols = max(len(r) for r in grid)
            if ncols < 3:
                continue

            # Bỏ qua bảng MỤC LỤC cuối sách (cột tiêu đề có "Trang" / "Số trang")
            row0_cells = [strip_accents(norm_single_line(c)) for c in (grid[0] or []) if c]
            row1_cells = [strip_accents(norm_single_line(c)) for c in (grid[1] or []) if c] if len(grid) > 1 else []
            if any(c in ("trang", "so trang") for c in row0_cells + row1_cells):
                continue

            # Save PL-8 (and general tables without norm code column) into rate_tables
            h0_asc = strip_accents(" ".join(norm_single_line(c) for r in grid[:3] for c in (r[:2] if r else []) if c))
            effective_heading = cur_table_title if card_name.endswith("PL-8-QLDA-va-tu-van") else (cur_group_title or cur_table_title)
            if card_name.endswith("PL-8-QLDA-va-tu-van") or "ma" not in h0_asc:
                md_tbl = table_to_markdown(grid)
                if len(md_tbl) >= 60:
                    rate_tables.append({
                        "card_name": card_name,
                        "page": pno + 1,
                        "context_heading": effective_heading,
                        "markdown_table": md_tbl,
                    })
                if card_name.endswith("PL-8-QLDA-va-tu-van") or "ma" not in h0_asc:
                    continue

            header_flat = " ".join(norm_single_line(c) for r in grid[:2] for c in r if c)
            header_asc = strip_accents(header_flat)
            has_component_col = ("thanh phan" in header_asc or "hao phi" in header_asc)
            is_material_mix = ("loai vat lieu" in header_asc or "mac be tong" in header_asc or card_name.endswith("PL-7-Vat-lieu"))

            first_data_r = None
            for ri, r in enumerate(grid):
                for probe_c in range(min(2, len(r))):
                    c_probe = norm_text(r[probe_c] if r else "")
                    first_tok = c_probe.split("\n")[0].strip() if c_probe else ""
                    if RE_NORM_PREFIX.match(first_tok):
                        first_data_r = ri
                        break
                if first_data_r is not None:
                    break
            if first_data_r is None:
                rate_tables.append({
                    "card_name": card_name,
                    "page": pno + 1,
                    "context_heading": effective_heading,
                    "markdown_table": table_to_markdown(grid),
                })
                continue

            # Nhận diện động vị trí cột Thành phần hao phí (c_item), Đơn vị (c_unit) và cột bắt đầu giá trị (val_start_col)
            # Xử lý cả bảng trang tiếp theo bỏ cột 'Công tác xây dựng' (c_item=1, c_unit=2, val_start_col=3)
            # lẫn bảng bị PyMuPDF chèn cột rỗng phụ (AD.241 ncols=17)
            c_item = None
            c_unit = None
            if has_component_col:
                for ci_h in range(ncols):
                    h_col_asc = strip_accents(" ".join(norm_single_line(hr[ci_h]) for hr in grid[:first_data_r] if ci_h < len(hr) and hr[ci_h]))
                    if c_item is None and ("thanh phan" in h_col_asc or "hao phi" in h_col_asc):
                        c_item = ci_h
                    elif c_item is not None and c_unit is None and ("don vi" in h_col_asc and "don vi tinh" not in h_col_asc):
                        c_unit = ci_h
                if c_item is None:
                    c_item = 2 if ncols >= 5 else 1
                if c_unit is None:
                    c_unit = c_item + 1
                # Nếu sau c_unit có cột phụ hoàn toàn rỗng ở header nhưng cùng ô gộp với c_unit, đẩy val_start_col sang cột có số/header thực
                val_start_col = c_unit + 1
                while val_start_col < ncols - 1:
                    has_any = any(norm_single_line(grid[rr][val_start_col]) for rr in range(len(grid)) if val_start_col < len(grid[rr]) and grid[rr][val_start_col])
                    if has_any:
                        break
                    val_start_col += 1
            else:
                val_start_col = 2

            if page_spans is None:
                page_spans = get_page_word_spans(pg)
            col_x = get_col_x_bounds(tab, ncols, first_data_r)

            header_rows = grid[:first_data_r]
            col_headers = []
            for ci in range(ncols):
                parts = []
                for hr in header_rows:
                    val = norm_single_line(hr[ci]) if ci < len(hr) else ""
                    if not val and ci >= val_start_col:
                        for left_c in range(ci - 1, val_start_col - 1, -1):
                            lv = norm_single_line(hr[left_c]) if left_c < len(hr) else ""
                            if lv:
                                if hr is header_rows[0] and len(header_rows) > 1:
                                    val = lv
                                break
                    if val and val not in parts:
                        parts.append(val)
                col_headers.append(" / ".join(parts))

            suffix_by_row = {}
            last_suf = None
            for ri in range(len(grid) - 1, first_data_r - 1, -1):
                r = grid[ri]
                c0 = norm_single_line(r[0] if r else "")
                c1 = norm_single_line(r[1] if len(r) > 1 else "")
                val_cells = [norm_single_line(r[ci]) if ci < len(r) else "" for ci in range(val_start_col, ncols)]
                non_empty_vals = [v for v in val_cells if v]
                if not c0 and not c1 and non_empty_vals and all(RE_SUFFIX_CELL.match(v) for v in non_empty_vals):
                    last_suf = {ci: (norm_single_line(r[ci]) if ci < len(r) else "") for ci in range(val_start_col, ncols)}
                else:
                    suffix_by_row[ri] = last_suf

            if is_material_mix and not has_component_col:
                # Kiểm tra xem đây là bảng PL-7 dạng dọc (Schema 7B: có các cột 'Loại vật liệu', 'Đơn vị', 'Số lượng')
                # hay dạng ma trận ngang (Schema 7A: vữa bê tông Xi măng / Cát / Đá / Nước)
                sub_hdr_asc = [strip_accents(ch) for ch in col_headers]
                c_lvl = next((i for i, h in enumerate(sub_hdr_asc) if "loai vat lieu" in h), None)
                c_sl = next((i for i, h in enumerate(sub_hdr_asc) if "so luong" in h), None)
                c_dv = next((i for i, h in enumerate(sub_hdr_asc) if h.endswith("don vi") or "/ don vi" in h), None)
                c_qc = next((i for i, h in enumerate(sub_hdr_asc) if "quy cach" in h), None)
                c_dvt = next((i for i, h in enumerate(sub_hdr_asc) if "don vi tinh" in h), None)

                if c_lvl is not None and c_dv is not None and c_sl is not None:
                    # Schema 7B: Dùng ghép tọa độ 2D cho từng khối mã định mức PL-7
                    ri = first_data_r
                    while ri < len(grid):
                        r = grid[ri]
                        c0_lines = [x.strip() for x in norm_text(r[0] if r else "").split("\n") if x.strip()]
                        if not c0_lines or not RE_NORM_PREFIX.match(c0_lines[0]):
                            ri += 1
                            continue
                        rj = ri + 1
                        while rj < len(grid):
                            nc0 = norm_single_line(grid[rj][0] if grid[rj] else "")
                            if nc0 and RE_NORM_PREFIX.match(nc0.split()[0]):
                                break
                            rj += 1

                        if len(c0_lines) == 1:
                            code = c0_lines[0].upper()
                            spec = " ".join(norm_single_line(grid[sr][1]) for sr in range(ri, rj) if len(grid[sr]) > 1 and norm_single_line(grid[sr][1]))
                            dvt_val = norm_single_line(r[c_dvt]) if (c_dvt is not None and c_dvt < len(r) and norm_single_line(r[c_dvt])) else (cur_unit or "1 đơn vị")
                            yb = get_rows_y_bounds(tab, ri, rj)
                            it_x1_col = c_qc if (c_qc is not None and c_qc in col_x) else c_lvl
                            if yb and c_lvl in col_x and it_x1_col in col_x and c_dv in col_x and c_sl in col_x:
                                b_it = (col_x[c_lvl][0], yb[0], col_x[it_x1_col][1], yb[1])
                                b_un = (col_x[c_dv][0], yb[0], col_x[c_dv][1], yb[1])
                                b_va = (col_x[c_sl][0], yb[0], col_x[c_sl][1], yb[1])
                                comps = prepare_block_components_2d(page_spans, b_it, b_un, [b_va], default_cat="Vật liệu")[0]
                            else:
                                comps = align_components_fallback(
                                    r[c_lvl] if c_lvl < len(r) else "",
                                    r[c_dv] if c_dv < len(r) else "",
                                    r[c_sl] if c_sl < len(r) else "",
                                )
                            if comps:
                                norm_records.append({
                                    "ma_hieu": code,
                                    "ma_goc": code,
                                    "card_name": card_name,
                                    "page": pno + 1,
                                    "nhom_cong_tac": cur_group_title,
                                    "ten_cong_tac": spec,
                                    "dieu_kien": "",
                                    "don_vi_tinh": dvt_val,
                                    "hao_phi": comps,
                                })
                        ri = rj
                    continue

                # Schema 7A: Ma trận cấp phối ngang (vữa / bê tông)
                for ri in range(first_data_r, len(grid)):
                    r = grid[ri]
                    c0_lines = [x.strip() for x in norm_text(r[0] if r else "").split("\n") if x.strip()]
                    if not c0_lines or not all(RE_NORM_PREFIX.match(x) for x in c0_lines):
                        continue
                    spec = norm_single_line(r[1] if len(r) > 1 else "")
                    for sub_i, code in enumerate(c0_lines):
                        comps = []
                        cond_extra = ""
                        for ci in range(2, ncols):
                            ch = col_headers[ci] if ci < len(col_headers) else f"Cột {ci}"
                            cell_lines = [x.strip() for x in norm_text(r[ci] if ci < len(r) else "").split("\n") if x.strip()]
                            v = cell_lines[sub_i] if sub_i < len(cell_lines) else (cell_lines[0] if len(cell_lines) == 1 else "")
                            if "mac" in strip_accents(ch):
                                cond_extra = f"{ch}: {v}"
                            elif v and v not in ("-", "–"):
                                comps.append({"nhom": "Vật liệu", "ten": ch, "don_vi": "", "dinh_muc": v})
                        norm_records.append({
                            "ma_hieu": code.upper(),
                            "ma_goc": code.upper(),
                            "card_name": card_name,
                            "page": pno + 1,
                            "nhom_cong_tac": cur_group_title,
                            "ten_cong_tac": spec,
                            "dieu_kien": cond_extra,
                            "don_vi_tinh": cur_unit or "1m3",
                            "hao_phi": comps,
                        })
                continue

            # Standard PL-1..PL-6 norm tables
            def _row_code_lines(row_obj):
                max_code_c = min(2, c_item if (has_component_col and c_item) else 1, len(row_obj))
                for cc in range(max_code_c):
                    lns = [x.strip() for x in norm_text(row_obj[cc] or "").split("\n") if x.strip()]
                    if lns and RE_NORM_PREFIX.match(lns[0]):
                        return cc, lns
                return 0, []

            ri = first_data_r
            while ri < len(grid):
                r = grid[ri]
                code_col_idx, c0_lines = _row_code_lines(r)
                if not c0_lines:
                    ri += 1
                    continue

                # Case A: multi-code compact cell without component col (e.g. AA.1111\nAA.1112)
                if len(c0_lines) > 1 and not has_component_col:
                    w_lines = [x.strip() for x in norm_text(r[1] if len(r) > 1 else "").split("\n") if x.strip()]
                    suf_map = suffix_by_row.get(ri) or {}
                    for sub_i, pref in enumerate(c0_lines):
                        if not RE_NORM_PREFIX.match(pref):
                            continue
                        wname = w_lines[sub_i] if sub_i < len(w_lines) else (w_lines[0] if w_lines else cur_group_title)
                        for ci in range(val_start_col, ncols):
                            v_lines = [x.strip() for x in norm_text(r[ci] if ci < len(r) else "").split("\n") if x.strip()]
                            val = v_lines[sub_i] if sub_i < len(v_lines) else ""
                            if not val or val in ("-", "–"):
                                continue
                            suf = suf_map.get(ci, "")
                            full_code = f"{pref}{suf}".upper() if (suf and len(pref.split(".")[1]) + len(suf) <= 5) else pref.upper()
                            norm_records.append({
                                "ma_hieu": full_code,
                                "ma_goc": pref.upper(),
                                "card_name": card_name,
                                "page": pno + 1,
                                "nhom_cong_tac": cur_group_title,
                                "ten_cong_tac": wname,
                                "dieu_kien": col_headers[ci] if ci < len(col_headers) else "",
                                "don_vi_tinh": cur_unit,
                                "hao_phi": [{"nhom": "Hao phí", "ten": "Định mức", "don_vi": "công", "dinh_muc": val}],
                            })
                    ri += 1
                    continue

                # Case B: Standard norm block (may span multiple sub-rows ri..rj-1)
                pref = c0_lines[0]
                block_rows = [r]
                rj = ri + 1
                while rj < len(grid):
                    nr = grid[rj]
                    _, nxt_codes = _row_code_lines(nr)
                    if nxt_codes:
                        break
                    work_end_c = c_item if (has_component_col and c_item) else 2
                    left_text = " ".join(norm_single_line(nr[cc]) for cc in range(min(work_end_c, len(nr))) if nr[cc])
                    nvals = [norm_single_line(nr[ci]) if ci < len(nr) else "" for ci in range(val_start_col, ncols)]
                    non_empty = [v for v in nvals if v]
                    if not left_text and non_empty and all(RE_SUFFIX_CELL.match(v) for v in non_empty):
                        break
                    block_rows.append(nr)
                    rj += 1

                work_cols = list(range(code_col_idx + 1, c_item if (has_component_col and c_item) else 2))
                wname_parts = [
                    norm_single_line(br[wc])
                    for br in block_rows
                    for wc in work_cols
                    if wc < len(br) and norm_single_line(br[wc])
                ]
                wname = " ".join(wname_parts) or cur_group_title
                suf_map = suffix_by_row.get(rj - 1) or suffix_by_row.get(ri) or {}

                # Dùng ghép tọa độ 2D cho toàn bộ khối ri..rj-1 (kéo dải X của cột Thành phần sát tới biên trái cột Đơn vị để nuốt trọn cột phụ tách đôi như AD.241)
                active_val_cols = [
                    ci for ci in range(val_start_col, ncols)
                    if ci in col_x and any(ci < len(br) and norm_single_line(br[ci]) for br in block_rows)
                ]
                comps_by_col = None
                if has_component_col and active_val_cols:
                    yb = get_rows_y_bounds(tab, ri, rj)
                    if yb and c_item in col_x and c_unit in col_x:
                        it_x0 = col_x[c_item][0]
                        it_x1 = max(col_x[c_item][1], col_x[c_unit][0] - 0.5)
                        un_x0 = col_x[c_unit][0]
                        un_x1 = max(col_x[c_unit][1], col_x[active_val_cols[0]][0] - 0.5) if col_x[active_val_cols[0]][0] > un_x0 else col_x[c_unit][1]
                        b_it = (it_x0, yb[0], it_x1, yb[1])
                        b_un = (un_x0, yb[0], un_x1, yb[1])
                        b_vals = [(col_x[ci][0], yb[0], col_x[ci][1], yb[1]) for ci in active_val_cols]
                        comps_by_col = {ci: res for ci, res in zip(active_val_cols, prepare_block_components_2d(page_spans, b_it, b_un, b_vals))}

                for ci in range(val_start_col, ncols):
                    if has_component_col:
                        if comps_by_col is not None:
                            all_comps = comps_by_col.get(ci, [])
                        else:
                            all_comps = []
                            for br in block_rows:
                                it_cell = br[c_item] if (c_item is not None and c_item < len(br)) else ""
                                un_cell = br[c_unit] if (c_unit is not None and c_unit < len(br)) else ""
                                va_cell = br[ci] if ci < len(br) else ""
                                all_comps.extend(align_components_fallback(it_cell, un_cell, va_cell))
                    else:
                        all_comps = []
                        va_cell = "\n".join(norm_text(br[ci]) for br in block_rows if ci < len(br) and norm_text(br[ci]))
                        if va_cell and va_cell not in ("-", "–"):
                            all_comps.append({"nhom": "Hao phí", "ten": "Định mức", "don_vi": "", "dinh_muc": va_cell})

                    if not all_comps:
                        continue
                    suf = suf_map.get(ci, "")
                    digits_after_dot = len(pref.split(".")[1]) if "." in pref else 0
                    if suf and (digits_after_dot + len(suf) <= 6):
                        full_code = f"{pref}{suf}".upper()
                    elif not suf and ncols - val_start_col == 1:
                        full_code = pref.upper()
                    else:
                        full_code = f"{pref}{suf}".upper() if suf else pref.upper()

                    norm_records.append({
                        "ma_hieu": full_code,
                        "ma_goc": pref.upper(),
                        "card_name": card_name,
                        "page": pno + 1,
                        "nhom_cong_tac": cur_group_title,
                        "ten_cong_tac": wname,
                        "dieu_kien": col_headers[ci] if ci < len(col_headers) else "",
                        "don_vi_tinh": cur_unit,
                        "hao_phi": all_comps,
                    })

                ri = rj

    doc.close()
    return norm_records, rate_tables


def build_norms_sqlite(vault_path: str = DEFAULT_VAULT, db_path: str = DEFAULT_NORMS_DB):
    t0 = time.time()
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    if os.path.exists(db_path):
        os.remove(db_path)

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE norms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ma_hieu TEXT,
            ma_hieu_nodot TEXT,
            ma_goc TEXT,
            card_name TEXT,
            page INTEGER,
            nhom_cong_tac TEXT,
            ten_cong_tac TEXT,
            dieu_kien TEXT,
            don_vi_tinh TEXT,
            hao_phi_json TEXT,
            hao_phi_text TEXT
        )
    """)
    cur.execute("CREATE INDEX idx_norms_ma ON norms(ma_hieu)")
    cur.execute("CREATE INDEX idx_norms_nodot ON norms(ma_hieu_nodot)")
    cur.execute("CREATE INDEX idx_norms_goc ON norms(ma_goc)")
    cur.execute("""
        CREATE VIRTUAL TABLE norms_fts USING fts5(
            ma_hieu,
            ten_cong_tac,
            dieu_kien,
            nhom_cong_tac,
            hao_phi_text,
            ascii_blob,
            tokenize='unicode61'
        )
    """)
    cur.execute("""
        CREATE TABLE rate_tables (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            card_name TEXT,
            page INTEGER,
            context_heading TEXT,
            markdown_table TEXT
        )
    """)
    cur.execute("""
        CREATE VIRTUAL TABLE rate_tables_fts USING fts5(
            card_name,
            context_heading,
            markdown_table,
            ascii_blob,
            tokenize='unicode61'
        )
    """)

    pl_cards = sorted(glob.glob(os.path.join(vault_path, "00_Obsidian", "02_Van_ban_phap_ly", "01_Xay_dung_QLDA", "TT-38-2026-PL-*.md")))
    per_appendix = {}
    total_norms = 0
    total_tables = 0

    for md_p in pl_cards:
        card = os.path.splitext(os.path.basename(md_p))[0]
        head = open(md_p, encoding="utf-8").read()[:2500]
        m = re.search(r"\[([^\]]+\.pdf)\]\((file:///[^)]+)\)", head)
        if not m:
            continue
        pdf_p = urllib.parse.unquote(m.group(2).replace("file:///", ""))
        if not os.path.exists(pdf_p):
            continue

        recs, rtabs = parse_appendix_pdf(card, pdf_p)
        per_appendix[card] = {"norms": len(recs), "rate_tables": len(rtabs)}

        for r in recs:
            hp_lines = [f"[{c['nhom']}] {c['ten']}: {c['dinh_muc']} {c['don_vi']}".strip() for c in r["hao_phi"]]
            hp_txt = "\n".join(hp_lines)
            hp_json = json.dumps(r["hao_phi"], ensure_ascii=False)
            nodot = r["ma_hieu"].replace(".", "")
            cur.execute(
                """INSERT INTO norms (ma_hieu, ma_hieu_nodot, ma_goc, card_name, page, nhom_cong_tac,
                   ten_cong_tac, dieu_kien, don_vi_tinh, hao_phi_json, hao_phi_text)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                (r["ma_hieu"], nodot, r["ma_goc"], r["card_name"], r["page"],
                 r["nhom_cong_tac"], r["ten_cong_tac"], r["dieu_kien"], r["don_vi_tinh"], hp_json, hp_txt)
            )
            rid = cur.lastrowid
            asc = strip_accents(f"{r['ma_hieu']} {nodot} {r['ten_cong_tac']} {r['dieu_kien']} {r['nhom_cong_tac']} {hp_txt}")
            cur.execute(
                "INSERT INTO norms_fts (rowid, ma_hieu, ten_cong_tac, dieu_kien, nhom_cong_tac, hao_phi_text, ascii_blob) VALUES (?,?,?,?,?,?,?)",
                (rid, r["ma_hieu"], r["ten_cong_tac"], r["dieu_kien"], r["nhom_cong_tac"], hp_txt, asc)
            )
            total_norms += 1

        for rt in rtabs:
            cur.execute(
                "INSERT INTO rate_tables (card_name, page, context_heading, markdown_table) VALUES (?,?,?,?)",
                (rt["card_name"], rt["page"], rt["context_heading"], rt["markdown_table"])
            )
            tid = cur.lastrowid
            asc = strip_accents(f"{rt['context_heading']} {rt['markdown_table']}")
            cur.execute(
                "INSERT INTO rate_tables_fts (rowid, card_name, context_heading, markdown_table, ascii_blob) VALUES (?,?,?,?,?)",
                (tid, rt["card_name"], rt["context_heading"], rt["markdown_table"], asc)
            )
            total_tables += 1

    conn.commit()
    distinct_codes = cur.execute("SELECT COUNT(DISTINCT ma_hieu) FROM norms").fetchone()[0]
    conn.close()

    # Tự động hợp nhất thêm dữ liệu sửa đổi, bổ sung từ TT 85/2026/TT-BXD (nếu có tt85_norms.json)
    tt85_merge = None
    try:
        from pathlib import Path
        import merge_tt85_norms
        tt85_json = Path(vault_path) / ".agents" / "skills" / "tra-cuu-phap-ly" / "data" / "tt85_norms.json"
        if tt85_json.exists():
            tt85_merge = merge_tt85_norms.merge_tt85_into_db(Path(db_path), tt85_json)
            distinct_codes = tt85_merge["distinct_codes"]
            total_norms = tt85_merge["total_rows"]
    except Exception as exc:
        tt85_merge = {"warning": str(exc)}

    elapsed = round(time.time() - t0, 2)
    size_mb = round(os.path.getsize(db_path) / 1048576, 2)
    return {
        "status": "ok",
        "db_path": db_path,
        "size_mb": size_mb,
        "elapsed_sec": elapsed,
        "total_norm_records": total_norms,
        "distinct_norm_codes": distinct_codes,
        "total_rate_tables": total_tables,
        "per_appendix": per_appendix,
        "tt85_merge": tt85_merge,
    }


if __name__ == "__main__":
    rep = build_norms_sqlite()
    print(json.dumps(rep, ensure_ascii=False, indent=2))

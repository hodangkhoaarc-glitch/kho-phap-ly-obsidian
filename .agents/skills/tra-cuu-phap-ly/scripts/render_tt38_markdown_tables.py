#!/usr/bin/env python3
"""
Render clean GitHub-Flavored Markdown tables into the 8 TT 38/2026/TT-BXD
appendix files (PL-1 through PL-8) using verified 2D-parsed data from norms.sqlite.

Preserves:
- YAML frontmatter, info callouts, Mục lục, Danh mục Phụ lục (100% verbatim)
- All pages without norms/rate_tables (100% verbatim)
- Narrative paragraphs (headings, block IDs, Thành phần công việc, Hướng dẫn áp dụng,
  Ghi chú, Quy định áp dụng, bullet lists) on pages with tables
Replaces:
- Broken flat-text tables with clean GFM Markdown tables including full 5-digit codes.
"""

import json
import os
import re
import sqlite3
from collections import OrderedDict, defaultdict
from pathlib import Path

VAULT_DIR = Path(r"H:\My Drive\2. Obsidian Vault")
PL_DIR = VAULT_DIR / "00_Obsidian" / "02_Van_ban_phap_ly" / "01_Xay_dung_QLDA"
NORMS_DB = Path(os.environ["LOCALAPPDATA"]) / "obsidian_legal_cache" / "norms.sqlite"

BLOCK_ID_RE = re.compile(r"\^[a-zA-Z0-9\-]+\s*$")
PAGE_MARKER_RE = re.compile(r"^%% trang (\d+) %%\s*$")

# Narrative cues that should ALWAYS be preserved on pages with tables
NARRATIVE_START_RE = re.compile(
    r"^(?:#{1,6}\s|"
    r"Thành phần công việc\s*:|"
    r"Hướng dẫn áp dụng\s*:?|"
    r"Ghi chú\s*:?|"
    r"Lưu ý\s*:?|"
    r"Quy định áp dụng\s*:?|"
    r"Điều kiện áp dụng\s*:?|"
    r"[-+*]\s|"
    r"\\\+\s|"
    r"Chương\s+[IVX0-9]+|"
    r"Mục\s+[0-9IVX]+|"
    r"Phụ lục\b|"
    r"[a-zđ]\)\s|"
    r"\d+\.\d+(?:\.\d+)?\s+[A-ZĐÀ-Ỹ])",
    re.IGNORECASE,
)

# Table header / flat-table noise cues to stop narrative capture
TABLE_START_RE = re.compile(
    r"^(?:Đơn vị tính\s*:|"
    r"Mã hiệu\b|"
    r"Công Mã tác|"
    r"Thành phần hao phí\b|"
    r"Tên công tác\b|"
    r"Bảng\s+\d+(?:\.\d+)?\s*:|"
    r"TT\s*$|"
    r"Chi phí xây dựng và thiết bị|"
    r"Loại công trình\b|"
    r"Vật liệu dùng cho\b)",
    re.IGNORECASE,
)

# Pure numeric / unit / short table cell line
PURE_CELL_RE = re.compile(
    r"^(?:[\d\.,\s%÷≤≥\-\–\+/()]+|"
    r"(?:kg|m3|m2|m|tấn|lít|cái|bộ|công|ca|%|t|cv|kW|mm|cm|km|h|giờ|chiếc|sợi|cuộn|tấm|thanh|viên)\b.*|"
    r"[A-Z]{2}\.\d{3,5}\s*|"
    r"\d{2}\.\d{5}\s*)$",
    re.IGNORECASE,
)


def esc(val: str) -> str:
    if val is None:
        return ""
    s = str(val).strip()
    s = re.sub(r"\s+", " ", s)
    return s.replace("|", r"\|")


def render_horizontal_norm_group(records: list[dict]) -> str:
    """Render a group of norms sharing ma_goc (PL-1..PL-6) as one GFM table."""
    first = records[0]
    ma_goc = first["ma_goc"] or first["ma_hieu"]
    ten_ct = esc(first["ten_cong_tac"])
    nhom_ct = esc(first["nhom_cong_tac"])
    dvt = esc(first["don_vi_tinh"])

    # Deduplicate columns if any duplicate ma_hieu+dieu_kien, preserve order
    cols = []
    for r in records:
        hp_list = json.loads(r["hao_phi_json"]) if r["hao_phi_json"] else []
        cols.append({
            "ma_hieu": esc(r["ma_hieu"]),
            "dieu_kien": esc(r["dieu_kien"]),
            "hp": hp_list,
        })

    codes_str = ", ".join(f"`{c['ma_hieu']}`" for c in cols)
    out = [f"#### {ma_goc} — {ten_ct}" if ten_ct else f"#### {ma_goc}"]
    meta_parts = []
    if nhom_ct:
        meta_parts.append(f"**Nhóm:** {nhom_ct}")
    if dvt:
        meta_parts.append(f"**ĐVT:** `{dvt}`")
    meta_parts.append(f"**Mã hiệu:** {codes_str}")
    out.append("> " + " · ".join(meta_parts))
    out.append("")

    # Build unified ordered row keys: (nhom, ten, don_vi)
    row_keys: OrderedDict[tuple[str, str, str], dict[int, str]] = OrderedDict()
    for ci, c in enumerate(cols):
        # Track duplicate (nhom, ten, don_vi) within same column if any
        seen_in_col = defaultdict(int)
        for item in c["hp"]:
            key_base = (
                esc(item.get("nhom", "")),
                esc(item.get("ten", "")),
                esc(item.get("don_vi", "")),
            )
            seen_in_col[key_base] += 1
            key = key_base if seen_in_col[key_base] == 1 else (
                key_base[0],
                f"{key_base[1]} ({seen_in_col[key_base]})",
                key_base[2],
            )
            if key not in row_keys:
                row_keys[key] = {}
            row_keys[key][ci] = esc(item.get("dinh_muc", ""))

    # Table header
    col_headers = []
    for c in cols:
        if c["dieu_kien"]:
            col_headers.append(f"**{c['ma_hieu']}**<br>{c['dieu_kien']}")
        else:
            col_headers.append(f"**{c['ma_hieu']}**")

    header = "| Nhóm | Thành phần hao phí | ĐVT | " + " | ".join(col_headers) + " |"
    sep = "| :--- | :--- | :---: | " + " | ".join([":---:"] * len(cols)) + " |"
    out.append(header)
    out.append(sep)

    for (nhom, ten, don_vi), vals in row_keys.items():
        cells = [vals.get(ci, "—") for ci in range(len(cols))]
        out.append(f"| {nhom} | {ten} | {don_vi} | " + " | ".join(cells) + " |")

    out.append("")
    return "\n".join(out)


def render_vertical_norm_group(records: list[dict]) -> str:
    """Render PL-7 material norms grouped by nhom_cong_tac as a vertical GFM table."""
    first = records[0]
    nhom_ct = esc(first["nhom_cong_tac"]) or esc(first["ma_goc"])
    dvt = esc(first["don_vi_tinh"])

    # Collect all hao_phi column names in order
    raw_cols: OrderedDict[str, None] = OrderedDict()
    parsed_rows = []
    for r in records:
        hp_list = json.loads(r["hao_phi_json"]) if r["hao_phi_json"] else []
        hp_map = {}
        for item in hp_list:
            t = esc(item.get("ten", ""))
            dv = esc(item.get("don_vi", ""))
            col_name = f"{t} ({dv})" if (dv and dv not in t) else t
            raw_cols[col_name] = None
            hp_map[col_name] = esc(item.get("dinh_muc", ""))
        parsed_rows.append({
            "ma_hieu": esc(r["ma_hieu"]),
            "ten_cong_tac": esc(r["ten_cong_tac"]),
            "dieu_kien": esc(r["dieu_kien"]),
            "hp_map": hp_map,
        })

    col_list = list(raw_cols.keys())
    # Strip common "Prefix / " if all columns share it
    common_prefix = ""
    if col_list and all(" / " in c for c in col_list):
        prefixes = {c.split(" / ", 1)[0] for c in col_list}
        if len(prefixes) == 1:
            common_prefix = prefixes.pop()

    short_cols = [
        c.split(" / ", 1)[1] if common_prefix else c for c in col_list
    ]

    out = [f"#### {nhom_ct}"]
    meta = []
    if dvt:
        meta.append(f"**ĐVT:** `{dvt}`")
    if common_prefix:
        meta.append(f"**{common_prefix}**")
    if meta:
        out.append("> " + " · ".join(meta))
    out.append("")

    has_dk = any(r["dieu_kien"] for r in parsed_rows)
    base_headers = ["Mã hiệu", "Loại vật liệu / Quy cách"] + (["Điều kiện"] if has_dk else [])
    base_seps = [":---", ":---"] + ([":---"] if has_dk else [])

    out.append("| " + " | ".join(base_headers + short_cols) + " |")
    out.append("| " + " | ".join(base_seps + [":---:"] * len(short_cols)) + " |")

    for r in parsed_rows:
        row_cells = [f"`{r['ma_hieu']}`", r["ten_cong_tac"]]
        if has_dk:
            row_cells.append(r["dieu_kien"])
        for c_full in col_list:
            row_cells.append(r["hp_map"].get(c_full, "—"))
        out.append("| " + " | ".join(row_cells) + " |")

    out.append("")
    return "\n".join(out)


def clean_rate_table(context_heading: str, md_table: str) -> str:
    """Clean up a rate_table markdown block from norms.sqlite."""
    out = []
    heading = (context_heading or "").strip()
    if heading:
        out.append(f"#### {heading}")
        out.append("")
    lines = [l.rstrip() for l in (md_table or "").splitlines() if l.strip()]
    out.extend(lines)
    out.append("")
    return "\n".join(out)


def extract_narrative_lines(page_lines: list[str], is_pl8: bool) -> tuple[list[str], list[str]]:
    """
    Split narrative lines on a page into (before_table, after_table).
    Strictly preserves headings, block IDs, Thành phần công việc, Hướng dẫn áp dụng,
    Ghi chú, and explanatory bullets while dropping broken flat-table rows.
    """
    before: list[str] = []
    after: list[str] = []
    in_table = False
    in_post_narrative = False

    for line in page_lines:
        s = line.strip()
        if not s:
            continue

        # Always keep headings and lines with block IDs
        if s.startswith("#") or BLOCK_ID_RE.search(s):
            if in_table:
                in_post_narrative = True
                after.append(line)
            else:
                before.append(line)
            continue

        # Detect start of post-table narrative (Hướng dẫn áp dụng / Ghi chú / Lưu ý)
        if in_table and re.match(
            r"^(?:Hướng dẫn áp dụng|Ghi chú|Lưu ý|Quy định áp dụng|Điều kiện áp dụng|Thành phần công việc)\b",
            s,
            re.IGNORECASE,
        ):
            in_post_narrative = True
            after.append(line)
            continue

        # If already in post-table narrative, keep until another table starts
        if in_post_narrative:
            if TABLE_START_RE.match(s) or (is_pl8 and re.match(r"^\d+\s+Công trình\b", s)):
                in_post_narrative = False
                in_table = True
                continue
            if PURE_CELL_RE.match(s) and len(s) < 30:
                continue
            after.append(line)
            continue

        # Detect table start
        if TABLE_START_RE.match(s):
            in_table = True
            continue

        # Before table: keep meaningful narrative paragraphs
        if not in_table:
            if "Thành phần công việc" in s or NARRATIVE_START_RE.match(s):
                before.append(line)
            elif is_pl8 and not PURE_CELL_RE.match(s) and len(s) > 15:
                # Keep section titles like "2\. Định mức chi phí ..." in PL-8
                if not re.match(r"^\d+\s+Công trình\b", s):
                    before.append(line)
        else:
            # Even inside table region, never drop a "Thành phần công việc:" paragraph
            if "Thành phần công việc:" in s or "Thành phần công việc :" in s:
                before.append(line)

    return before, after


def process_file(md_path: Path, norms_by_page: dict[int, list[dict]], rates_by_page: dict[int, list[dict]]):
    card_name = md_path.stem
    is_pl7 = "PL-7" in card_name
    is_pl8 = "PL-8" in card_name

    raw_text = md_path.read_text(encoding="utf-8")
    orig_lines = raw_text.splitlines()
    orig_block_ids = set(re.findall(r"\^[a-zA-Z0-9\-]+(?=\s*$)", raw_text, flags=re.MULTILINE))

    # Split into preamble (before %% trang 1 %%) and pages
    preamble: list[str] = []
    pages: list[tuple[int, list[str]]] = []
    cur_page: int | None = None
    cur_lines: list[str] = []

    for line in orig_lines:
        m = PAGE_MARKER_RE.match(line)
        if m:
            if cur_page is not None:
                pages.append((cur_page, cur_lines))
            cur_page = int(m.group(1))
            cur_lines = []
        else:
            if cur_page is None:
                preamble.append(line)
            else:
                cur_lines.append(line)
    if cur_page is not None:
        pages.append((cur_page, cur_lines))

    out_lines: list[str] = list(preamble)
    tables_rendered = 0
    norms_rendered = 0
    rates_rendered = 0

    for page_num, p_lines in pages:
        p_norms = norms_by_page.get(page_num, [])
        p_rates = rates_by_page.get(page_num, [])

        out_lines.append(f"%% trang {page_num} %%")

        if not p_norms and not p_rates:
            # Keep non-table page 100% verbatim
            out_lines.extend(p_lines)
            continue

        before_narr, after_narr = extract_narrative_lines(p_lines, is_pl8=is_pl8)

        if before_narr:
            out_lines.append("")
            for nl in before_narr:
                out_lines.append(nl)
                out_lines.append("")

        # Render norms on this page
        if p_norms:
            if is_pl7:
                groups: OrderedDict[str, list[dict]] = OrderedDict()
                for r in p_norms:
                    key = r["nhom_cong_tac"] or r["ma_goc"] or r["ma_hieu"]
                    groups.setdefault(key, []).append(r)
                for grp_records in groups.values():
                    out_lines.append(render_vertical_norm_group(grp_records))
                    tables_rendered += 1
                    norms_rendered += len(grp_records)
            else:
                groups = OrderedDict()
                for r in p_norms:
                    key = r["ma_goc"] or r["ma_hieu"]
                    groups.setdefault(key, []).append(r)
                for grp_records in groups.values():
                    out_lines.append(render_horizontal_norm_group(grp_records))
                    tables_rendered += 1
                    norms_rendered += len(grp_records)

        # Render rate tables on this page
        if p_rates:
            for rt in p_rates:
                out_lines.append(clean_rate_table(rt["context_heading"], rt["markdown_table"]))
                rates_rendered += 1
                tables_rendered += 1

        if after_narr:
            for nl in after_narr:
                out_lines.append(nl)
                out_lines.append("")

    new_text = "\n".join(out_lines)
    # Collapse >2 consecutive blank lines
    new_text = re.sub(r"\n{3,}", "\n\n", new_text).strip() + "\n"

    # Verify all original block IDs are preserved
    new_block_ids = set(re.findall(r"\^[a-zA-Z0-9\-]+(?=\s*$)", new_text, flags=re.MULTILINE))
    missing_bids = orig_block_ids - new_block_ids
    if missing_bids:
        raise RuntimeError(f"{card_name}: Missing block IDs: {missing_bids}")

    md_path.write_text(new_text, encoding="utf-8")
    return {
        "file": md_path.name,
        "old_lines": len(orig_lines),
        "new_lines": len(new_text.splitlines()),
        "old_kb": round(len(raw_text.encode("utf-8")) / 1024, 1),
        "new_kb": round(len(new_text.encode("utf-8")) / 1024, 1),
        "tables": tables_rendered,
        "norms": norms_rendered,
        "rates": rates_rendered,
        "block_ids_kept": len(new_block_ids),
    }


def main():
    con = sqlite3.connect(str(NORMS_DB))
    con.row_factory = sqlite3.Row
    cur = con.cursor()

    norms_map: dict[str, dict[int, list[dict]]] = defaultdict(lambda: defaultdict(list))
    for r in cur.execute("SELECT * FROM norms ORDER BY id"):
        norms_map[r["card_name"]][int(r["page"])].append(dict(r))

    rates_map: dict[str, dict[int, list[dict]]] = defaultdict(lambda: defaultdict(list))
    for r in cur.execute("SELECT * FROM rate_tables ORDER BY id"):
        rates_map[r["card_name"]][int(r["page"])].append(dict(r))

    con.close()

    pl_files = sorted(PL_DIR.glob("TT-38-2026-PL-*.md"))
    print(f"Found {len(pl_files)} PL files to convert...")
    results = []
    for p in pl_files:
        card = p.stem
        res = process_file(p, norms_map.get(card, {}), rates_map.get(card, {}))
        results.append(res)
        print(
            f"  [OK] {res['file']}: "
            f"{res['old_lines']} -> {res['new_lines']} lines | "
            f"{res['old_kb']} -> {res['new_kb']} KB | "
            f"{res['tables']} tables ({res['norms']} norms, {res['rates']} rates) | "
            f"block_ids={res['block_ids_kept']}"
        )

    tot_norms = sum(r["norms"] for r in results)
    tot_rates = sum(r["rates"] for r in results)
    tot_tables = sum(r["tables"] for r in results)
    print(f"\nDONE! Total: {tot_tables} Markdown tables ({tot_norms} norms + {tot_rates} rate tables).")


if __name__ == "__main__":
    main()

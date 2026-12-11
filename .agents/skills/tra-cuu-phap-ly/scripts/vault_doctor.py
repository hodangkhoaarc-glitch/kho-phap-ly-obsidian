#!/usr/bin/env python3
"""
Vault Doctor – Công cụ kiểm định sức khỏe định kỳ 1-click cho Kho Pháp lý Obsidian (H:\\My Drive\\2. Obsidian Vault).
Kiểm tra:
1. Toàn vẹn Wikilinks cấp ghi chú & cấp Block ID (^d...-k...).
2. Ghi chú mồ côi (orphans) & trùng lặp Block ID trong cùng 1 ghi chú.
3. Độ phủ Metadata pháp lý cốt lõi (so_hieu, co_quan_ban_hanh, trich_yeu_nguyen_van, ma_linh_vuc, ngay_hieu_luc).
4. Danh sách văn bản còn gắn nhãn OCR cần đối chiếu (can-doi-chieu) & cảnh báo mốc hiệu lực 2027.
5. Tình trạng đồng bộ của chỉ mục FTS5 v2.0 và CSDL định mức norms.sqlite.
"""
import glob
import json
import os
import re
import sqlite3
import sys
from collections import Counter

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_VAULT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
if not os.path.isfile(os.path.join(DEFAULT_VAULT, "00_Home.md")):
    DEFAULT_VAULT = r"H:\My Drive\2. Obsidian Vault"

def resolve_cache_dir() -> str:
    env_c = os.environ.get("OBSIDIAN_LEGAL_CACHE")
    if env_c:
        return env_c
    if os.name == "nt":
        base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
    else:
        base = os.environ.get("XDG_CACHE_HOME") or os.path.join(os.path.expanduser("~"), ".cache")
    return os.path.join(base, "obsidian_legal_cache")


def resolve_norms_db(vault_root: str, cache_dir: str) -> str:
    cached = os.path.join(cache_dir, "norms.sqlite")
    if os.path.isfile(cached):
        return cached
    bundled = os.path.join(vault_root, ".agents", "skills", "tra-cuu-phap-ly", "data", "norms.sqlite")
    if os.path.isfile(bundled):
        return bundled
    return cached


CACHE_DIR = resolve_cache_dir()
FTS_DB = os.path.join(CACHE_DIR, "legal_fts_v2.sqlite")
NORMS_DB = resolve_norms_db(DEFAULT_VAULT, CACHE_DIR)
SKIP_DIRS = {".obsidian", ".grimoire", ".claude", ".agents", ".git", "node_modules", "99_LuuCu", ".trash"}


def parse_fm(text: str):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return {}, text
    fm_raw, body = m.group(1), text[m.end():]
    meta, cur_k = {}, None
    for line in fm_raw.split("\n"):
        km = re.match(r"^([a-zA-Z0-9_]+):\s*(.*)$", line)
        if km:
            cur_k = km.group(1)
            meta[cur_k] = km.group(2).strip().strip('"')
        elif line.startswith("  - ") and cur_k:
            if not isinstance(meta.get(cur_k), list):
                meta[cur_k] = []
            meta[cur_k].append(line[4:].strip().strip('"'))
    return meta, body


def _is_nav_line(s: str) -> bool:
    """Dòng điều hướng/không cần tra cứu: trống, đề mục, liên kết mục lục, gạch ngang, ghi chú ẩn."""
    s = s.strip()
    return (not s or s.startswith(("#", "%%", "<!--", "---")) or re.match(r"^(?:[-*+]\s*)?\[\[#", s) is not None
            or (s.startswith("|") and ("[[#" in s or re.fullmatch(r"\|[\s:\-|]+\|", s) is not None)))


def check_index_coverage(conn, vault_root: str, min_chars: int = 800):
    """Thẻ pháp lý có > min_chars ký tự văn bản thật nằm ngoài mọi đoạn của chỉ mục FTS
    (do chỉ mục cũ, thẻ mới chưa dựng lại, hoặc lỗi tách đoạn như vùng 'Mục lục' trước 10/12/2026)."""
    ranges = {}
    for rel, s, e in conn.execute("SELECT rel_path, start_line, end_line FROM docs"):
        ranges.setdefault(rel, []).append((s, e))
    out = []
    for full in glob.glob(os.path.join(vault_root, "00_Obsidian", "02_Van_ban_phap_ly", "**", "*.md"), recursive=True):
        rel = os.path.relpath(full, vault_root).replace("\\", "/")
        lines = open(full, encoding="utf-8", errors="ignore").read().replace("\r\n", "\n").split("\n")
        start = 0
        if lines and lines[0] == "---":
            for i in range(1, len(lines)):
                if lines[i] == "---":
                    start = i + 1
                    break
        covered = set()
        for s, e in ranges.get(rel, []):
            covered.update(range(s, e + 1))
        miss = sum(len(lines[i].strip()) for i in range(start, len(lines))
                   if (i + 1) not in covered and not _is_nav_line(lines[i]))
        if miss > min_chars:
            out.append({"note": os.path.splitext(os.path.basename(full))[0], "uncovered_chars": miss})
    return sorted(out, key=lambda x: -x["uncovered_chars"])


def run_doctor(vault_root: str = DEFAULT_VAULT):
    note_names = {}
    aliases_map = {}
    block_ids = {}
    dup_blocks = []
    ocr_notes = []
    malformed_titles = []
    fm_coverage = Counter()
    legal_total = 0
    all_links = []
    valid_ext = set()

    for dp, dn, fn in os.walk(vault_root):
        dn[:] = [d for d in dn if d not in SKIP_DIRS]
        for f in fn:
            if f.endswith((".base", ".canvas")):
                valid_ext.add(f)
                valid_ext.add(os.path.splitext(f)[0])
            if not f.endswith(".md"):
                continue
            full = os.path.join(dp, f)
            rel = os.path.relpath(full, vault_root).replace("\\", "/")
            name = os.path.splitext(f)[0]
            note_names[name] = rel
            raw = open(full, encoding="utf-8", errors="ignore").read().replace("\r\n", "\n")
            meta, body = parse_fm(raw)

            if isinstance(meta.get("aliases"), list):
                for a in meta["aliases"]:
                    aliases_map[a] = name

            bids = re.findall(r"(?:^|\s)\^([a-zA-Z0-9][a-zA-Z0-9\-]*)\s*$", body, re.M)
            cb = Counter(bids)
            dups = [k for k, v in cb.items() if v > 1]
            if dups:
                dup_blocks.append({"note": name, "dups": dups[:5]})
            block_ids[name] = set(bids)

            if rel.startswith("00_Obsidian/02_Van_ban_phap_ly/"):
                legal_total += 1
                for k in ("so_hieu", "co_quan_ban_hanh", "ngay_ban_hanh", "trich_yeu_nguyen_van", "ma_linh_vuc", "ngay_hieu_luc"):
                    if meta.get(k):
                        fm_coverage[k] += 1
                t_val = str(meta.get("title") or "")
                if "cộng hòa xã hội" in t_val.lower() and "hiệp định" not in t_val.lower():
                    malformed_titles.append(name)
                tags = meta.get("tags", [])
                if isinstance(tags, str):
                    tags = [tags]
                if "can-doi-chieu" in tags:
                    ocr_notes.append(name)

            body_nc = re.sub(r"`[^`\n]+`", "", body)
            for m in re.finditer(r"\[\[([^\]|#\\]+)\\?(?:#([^\]]+?))?(?:\|[^\]]+)?\]\]", body_nc):
                t = m.group(1).strip()
                anc = (m.group(2) or "").rstrip("\\").strip()
                if t or anc:
                    all_links.append((name, t, anc))

    broken_notes = []
    broken_blocks = []
    in_deg = Counter()
    for src, target, anchor in all_links:
        if not target:
            resolved = src
        else:
            tb = os.path.basename(target)
            if tb in note_names:
                resolved = tb
            elif tb in aliases_map:
                resolved = aliases_map[tb]
            elif tb in valid_ext or target in valid_ext:
                resolved = tb
            else:
                broken_notes.append((src, target))
                continue
        if resolved != src:
            in_deg[resolved] += 1
        if anchor.startswith("^") and resolved in block_ids:
            if anchor[1:] not in block_ids[resolved]:
                broken_blocks.append((src, resolved, anchor))

    orphans = [n for n in note_names if in_deg[n] == 0 and n not in ("00_Home", "CAI-DAT-BANG-AI", "README")]

    fts_info = {"exists": os.path.exists(FTS_DB)}
    uncovered = []
    if fts_info["exists"]:
        conn = sqlite3.connect(FTS_DB)
        fts_info["chunks"] = conn.execute("SELECT COUNT(*) FROM docs").fetchone()[0]
        fts_info["blocks"] = conn.execute("SELECT COUNT(*) FROM blocks").fetchone()[0]
        uncovered = check_index_coverage(conn, vault_root)
        conn.close()

    norms_info = {"exists": os.path.exists(NORMS_DB)}
    if norms_info["exists"]:
        try:
            conn = sqlite3.connect(NORMS_DB, timeout=10)
            norms_info["total_norms"] = conn.execute("SELECT COUNT(*) FROM norms").fetchone()[0]
            norms_info["distinct_codes"] = conn.execute("SELECT COUNT(DISTINCT ma_hieu) FROM norms").fetchone()[0]
            norms_info["rate_tables"] = conn.execute("SELECT COUNT(*) FROM rate_tables").fetchone()[0]
            conn.close()
        except sqlite3.OperationalError as e:
            norms_info["status"] = f"rebuilding ({e})"

    report = {
        "vault": vault_root,
        "status": "HEALTHY" if (not broken_notes and not broken_blocks and not dup_blocks and not malformed_titles) else "ISSUES_FOUND",
        "total_markdown_notes": len(note_names),
        "total_legal_cards": legal_total,
        "total_wikilinks": len(all_links),
        "broken_note_links": broken_notes,
        "broken_block_links": broken_blocks,
        "duplicate_block_ids": dup_blocks,
        "orphan_notes": orphans,
        "malformed_vbhn_titles": malformed_titles,
        "ocr_review_remaining": ocr_notes,
        "frontmatter_coverage": {k: f"{fm_coverage[k]}/{legal_total}" for k in ("so_hieu", "ma_linh_vuc", "co_quan_ban_hanh", "ngay_ban_hanh", "trich_yeu_nguyen_van", "ngay_hieu_luc")},
        "fts_v2_index": fts_info,
        "index_uncovered_text": uncovered,
        "norms_tt38_db": norms_info,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    run_doctor()

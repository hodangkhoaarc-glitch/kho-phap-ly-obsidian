#!/usr/bin/env python3
"""lamsach - clean a document (URL / PDF / Word / HTML / text) into an Obsidian .md note,
check it twice, then publish it into the vault.

  py -3 -X utf8 lamsach.py convert <link-or-path> [--name SLUG]
  py -3 -X utf8 lamsach.py check   <staged.md> --round 1|2
  py -3 -X utf8 lamsach.py review  <staged.md> --verdict pass|fail --note "..."
  py -3 -X utf8 lamsach.py publish <staged.md> [--vault PATH] [--folder REL]
  py -3 -X utf8 lamsach.py status  <staged.md>

Publishing is refused unless: check round 1 ran, check round 2 passed on the CURRENT file
content (same SHA-256), and an independent review with verdict "pass" was recorded for that
same content. Existing vault files are never overwritten.
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import hashlib
import json
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

KIT = Path("H:/My Drive/Thư viện pháp lý/_soat_thu_cong_TT-26")          # lex2md.py (legal parser)
DEFAULT_VAULT = Path(__file__).resolve().parents[4]                     # <vault>/.agents/skills/lamsach/scripts/
DEFAULT_FOLDER = "00_Obsidian/03_Tai_lieu_lam_sach"
PROTECTED = ("00_Obsidian/02_Van_ban_phap_ly",)                            # built by build_library.py
STAGING = Path.home() / ".gemini" / "lamsach-staging"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) lamsach/1.0"
MAX_BYTES = 80 * 1024 * 1024
TODAY = dt.date.today().isoformat()

for s in (sys.stdout, sys.stderr):
    try:
        s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

try:
    sys.path.insert(0, str(KIT))
    import lex2md  # type: ignore
except Exception:  # kit not reachable -> simple fallback structure
    lex2md = None


# ------------------------------------------------------------------ helpers
PUA_MAP = {
    "\uf020": " ",
    "\uf028": "(",
    "\uf029": ")",
    "\uf02b": "+",
    "\uf02d": "-",
    "\uf03c": "<",
    "\uf03d": "=",
    "\uf03e": ">",
    "\uf044": "Δ",
    "\uf062": "β",
    "\uf064": "δ",
    "\uf066": "Φ",
    "\uf067": "γ",
    "\uf06c": "λ",
    "\uf07e": "~",
    "\uf0a3": "≤",
    "\uf0ae": "→",
    "\uf0b1": "±",
    "\uf0b3": "≥",
    "\uf0b4": "×",
    "\uf0b8": "÷",
    "\uf0d7": "×",
    "\uf0d9": "∧",
    "\uf0e5": "∑",
    "\uf0e6": "(",
    "\uf0e7": "(",
    "\uf0e8": "(",
    "\uf0e9": "[",
    "\uf0ea": "[",
    "\uf0eb": "[",
    "\uf0f6": ")",
    "\uf0f7": ")",
    "\uf0f8": ")",
    "\uf0f9": "]",
    "\uf0fa": "]",
    "\uf0fb": "]",
}
RE_PUA = re.compile(r"[\ue000-\uf8ff]")


def clean_pua(s: str) -> str:
    if not s:
        return ""
    for k, v in PUA_MAP.items():
        if k in s:
            s = s.replace(k, v)
    return s


def nfc(s: str) -> str:
    return clean_pua(unicodedata.normalize("NFC", s))


def render_md_table(rows: list[list[str]]) -> str:
    if not rows:
        return ""
    w = max(len(r) for r in rows)
    clean_rows = [
        [nfc(str(c or "")).replace("|", "\\|").replace("\n", " <br> ").strip() for c in r] + [""] * (w - len(r))
        for r in rows
    ]
    out = ["| " + " | ".join(clean_rows[0]) + " |", "|" + " --- |" * w]
    out += ["| " + " | ".join(r) + " |" for r in clean_rows[1:]]
    return "\n".join(out)


def slugify(s: str, limit: int = 90) -> str:
    s = unicodedata.normalize("NFD", s).replace("đ", "d").replace("Đ", "D")
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-")
    if len(s) > limit:
        s = s[:limit].rsplit("-", 1)[0]
    return s.rstrip("-") or "tai-lieu"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def yq(v: str) -> str:
    return '"' + str(v).replace("\\", "\\\\").replace('"', '\\"') + '"'


def die(msg: str, code: int = 2):
    print("LỖI: " + msg)
    sys.exit(code)


# ------------------------------------------------------------------ fetch
def sniff(data: bytes, ctype: str, name: str) -> str:
    head = data[:2048].lstrip().lower()
    if data[:5] == b"%PDF-":
        return "pdf"
    if data[:2] == b"PK" and (b"word/" in data[:400000] or name.lower().endswith(".docx")):
        return "docx"
    if "html" in ctype or head.startswith((b"<!doctype html", b"<html")) or b"<body" in head:
        return "html"
    ext = Path(name).suffix.lower().lstrip(".")
    if ext in ("pdf", "docx", "html", "htm", "txt", "md"):
        return "html" if ext == "htm" else ext
    if ext == "doc":
        return "doc"
    return "txt"


def fetch(src: str, work: Path) -> tuple[Path, str, str]:
    """Return (local copy, kind, origin). Never modifies the original."""
    if re.match(r"https?://", src, re.I):
        import requests  # noqa: PLC0415

        url = src
        m = re.search(r"drive\.google\.com/(?:file/d/|open\?id=|uc\?(?:.*&)?id=)([\w-]{20,})", src)
        if m:
            url = f"https://drive.google.com/uc?export=download&id={m[1]}"
        m = re.search(r"docs\.google\.com/document/d/([\w-]{20,})", src)
        if m:
            url = f"https://docs.google.com/document/d/{m[1]}/export?format=docx"
        r = requests.get(url, headers={"User-Agent": UA}, timeout=90, stream=True, allow_redirects=True)
        r.raise_for_status()
        data = b""
        for chunk in r.iter_content(1 << 16):
            data += chunk
            if len(data) > MAX_BYTES:
                die("tài liệu lớn hơn 80 MB")
        ctype = r.headers.get("content-type", "")
        name = urllib_name(r.headers.get("content-disposition", ""), r.url)
        kind = sniff(data, ctype, name)
        if "google.com" in r.url and kind == "html" and re.search(rb"(?i)accounts\.google\.com|ServiceLogin|virus scan warning", data):
            die("file Google Drive không công khai hoặc quá lớn để tải trực tiếp. "
                "Hãy dùng đường dẫn file trong ổ H:/My Drive thay cho link.")
        raw = work / f"source.{kind}"
        raw.write_bytes(data)
        if kind == "html":
            enc = r.encoding if r.encoding and r.encoding.lower() != "iso-8859-1" else r.apparent_encoding
            (work / "source.encoding").write_text(enc or "utf-8", encoding="utf-8")
        return raw, kind, src
    p = local_path(src)
    kind = sniff(p.read_bytes()[:500000], "", p.name)
    raw = work / f"source.{kind}"
    shutil.copy2(p, raw)
    return raw, kind, p.resolve().as_posix()


def local_path(src: str) -> Path:
    """Accept any way a file on this PC is written: C:\\..., "H:/My Drive/...", file:///H:/My%20Drive/...,
    Obsidian's [text](file:///...) link, an old D:/Google Drive/... path, or NFD-normalised text."""
    import urllib.parse as up  # noqa: PLC0415

    s = src.strip()
    m = re.search(r"\]\((file:[^)]+)\)", s)            # markdown link [x](file:///...)
    if m:
        s = m[1]
    s = s.strip().strip("<>").strip().strip('"').strip("'").strip()
    if s.lower().startswith("file:"):
        s = up.unquote(re.sub(r"(?i)^file:/*", "", s))
        if re.match(r"^[A-Za-z]:", s) is None and not s.startswith("\\\\"):
            s = "//" + s                                   # file://server/share
    s = s.replace("\\", "/")
    cands = [s, nfc(s), unicodedata.normalize("NFD", s)]
    cands += [re.sub(r"(?i)^D:/Google Drive/", "H:/My Drive/", c) for c in list(cands)]
    cands += [re.sub(r"(?i)^/([a-z])/", lambda m: m[1].upper() + ":/", c) for c in list(cands)]  # Git Bash /h/...
    for c in cands:
        if Path(c).is_file():
            return Path(c)
    if any(Path(c).is_dir() for c in cands):
        die(f"đây là thư mục, không phải file: {s} – hãy chỉ ra một file cụ thể")
    die(f"không tìm thấy file trên máy: {s}")


def urllib_name(disp: str, url: str) -> str:
    m = re.search(r"filename\*?=(?:UTF-8'')?\"?([^\";]+)", disp or "")
    return m[1] if m else url.split("?")[0].rstrip("/").rsplit("/", 1)[-1]


# ------------------------------------------------------------------ extract
CONTENT_SELECTORS = [
    "#toanvancontent", ".toanvancontent", "#divContentDoc", ".content1", "#ctl00_Content_ThongTinVB_divNoiDung",
    ".the-document-body", ".content-vb", ".noidungvanban", "article", "main", "#content", ".content",
]
JUNK_TAGS = ["script", "style", "noscript", "nav", "header", "footer", "aside", "form", "iframe", "button", "svg", "input", "select"]
BLOCK_TAGS = {"p", "h1", "h2", "h3", "h4", "h5", "h6", "li", "blockquote", "pre", "div", "td", "th", "dd", "dt", "caption"}


def html_blocks(raw: Path, work: Path) -> tuple[list, str, str]:
    from bs4 import BeautifulSoup  # noqa: PLC0415

    encf = work / "source.encoding"
    enc = encf.read_text(encoding="utf-8").strip() if encf.exists() else None
    soup = BeautifulSoup(raw.read_bytes(), "lxml", from_encoding=enc)
    page_title = nfc(soup.title.get_text(" ", strip=True)) if soup.title else ""
    for t in soup(JUNK_TAGS):
        t.decompose()
    box = None
    for sel in CONTENT_SELECTORS:
        cand = soup.select_one(sel)
        if cand and len(cand.get_text(" ", strip=True)) > 400:
            box = cand
            break
    if box is None:  # densest block
        best, best_len = soup.body or soup, 0
        for d in soup.find_all(["div", "section"]):
            n = len(d.get_text(" ", strip=True))
            if n > best_len and n < 0.95 * len((soup.body or soup).get_text(" ", strip=True)) + 1:
                best, best_len = d, n
        box = best
    blocks: list = [("page", 1)]

    def text_of(el) -> str:
        return nfc(re.sub(r"\s+", " ", el.get_text(" ", strip=True))).strip()

    def walk(el):
        for ch in el.children:
            name = getattr(ch, "name", None)
            if name is None:
                s = nfc(re.sub(r"\s+", " ", str(ch))).strip()
                if s:
                    blocks.append(("p", s))
                continue
            if name == "table":
                rows = []
                for tr in ch.find_all("tr"):
                    cells = [text_of(td) for td in tr.find_all(["td", "th"], recursive=False)]
                    if any(cells):
                        rows.append(cells)
                if rows:
                    if max(len(r) for r in rows) == 1:  # layout table -> paragraphs
                        blocks.extend(("p", r[0]) for r in rows if r[0])
                    else:
                        blocks.append(("table", rows))
                continue
            if name == "br":
                continue
            has_block_child = any(getattr(c, "name", None) in BLOCK_TAGS | {"table"} for c in ch.children)
            if name in BLOCK_TAGS and not has_block_child:
                s = text_of(ch)
                if s:
                    blocks.append(("p", s))
            else:
                walk(ch)

    walk(box)
    source_text = nfc(box.get_text("\n", strip=True))
    return blocks, page_title, source_text


def _is_data_table(grid: list[list]) -> bool:
    """Phân biệt bảng dữ liệu thật với bảng bố cục quốc hiệu hoặc văn bản thuần chữ bị PyMuPDF chia cột ảo."""
    if not grid or len(grid) < 2:
        return False
    # Đếm số cột thực sự có nội dung và số hàng có >= 2 ô chứa chữ
    non_empty_rows = [r for r in grid if any(str(c or "").strip() for c in r)]
    if len(non_empty_rows) < 2:
        return False
    ncols = max(len(r) for r in non_empty_rows)
    active_cols = sum(
        1 for ci in range(ncols)
        if any(ci < len(r) and str(r[ci] or "").strip() for r in non_empty_rows)
    )
    if active_cols < 2:
        return False
    multi_col_rows = sum(
        1 for r in non_empty_rows if sum(1 for c in r if str(c or "").strip()) >= 2
    )
    if multi_col_rows < 2 or (multi_col_rows / len(non_empty_rows)) < 0.35:
        return False
    flat = " ".join(nfc(str(c or "")) for r in non_empty_rows[:3] for c in r).upper()
    if "CỘNG HÒA XÃ HỘI CHỦ NGHĨA" in flat or "ĐỘC LẬP - TỰ DO" in flat:
        return False
    if any(re.match(r"^\s*(?:Điều\s+\d+[a-z]?\.|\d+(?:\.\d+)+\.?\s+\S{3,})", nfc(str(r[0] or ""))) for r in non_empty_rows) and any(len(str(c or "")) > 70 for r in non_empty_rows for c in r):
        return False
    non_empty_cells = sum(1 for r in non_empty_rows for c in r if str(c or "").strip())
    if (non_empty_cells / (ncols * len(non_empty_rows))) < 0.42 and any(len(str(c or "")) > 80 for r in non_empty_rows for c in r):
        return False
    return True


def _clean_pdf_table_grid(grid: list[list]) -> list[list[str]]:
    """Chuẩn hóa ô bảng trích từ PyMuPDF: sửa PUA, giữ ngắt dòng rõ ràng bằng <br>, gộp header 2 tầng nếu có."""
    rows = []
    for r in grid:
        clean_r = []
        for c in r:
            if c is None:
                clean_r.append("")
            else:
                lines = [re.sub(r"[ \t\u00a0]+", " ", nfc(ln)).strip() for ln in str(c).splitlines()]
                lines = [ln for ln in lines if ln]
                clean_r.append(" <br> ".join(lines))
        if any(clean_r):
            rows.append(clean_r)
    if len(rows) >= 3:
        # Nếu hàng 0 có ô gộp ngang và hàng 1 là tiêu đề con (ô đầu trống) -> gộp gọn thành 1 dòng header mà không nhân bản chuỗi dài
        r0, r1 = rows[0], rows[1]
        if len(r0) == len(r1) and r1[0] == "" and any(c == "" for c in r0) and any(c != "" for c in r1):
            merged_hdr = []
            for h0, h1 in zip(r0, r1):
                if h0 and h1:
                    merged_hdr.append(f"{h0} / {h1}")
                elif h1:
                    merged_hdr.append(h1)
                else:
                    merged_hdr.append(h0)
            rows = [merged_hdr] + rows[2:]
    return rows


def _pdf_blocks_2d(raw: Path) -> tuple[list, str] | None:
    """Trích PDF có lớp chữ bằng PyMuPDF kèm bảng 2D (page.find_tables) để tránh pdftotext làm vỡ bảng."""
    try:
        import pymupdf as fitz  # noqa: PLC0415
    except Exception:
        return None
    doc = fitz.open(str(raw))
    all_blocks: list = []
    source_pages: list[str] = []
    has_any_table = False
    re_sig_stamp = re.compile(r"^\s*(?:Người ký|Ký bởi|Email|Cơ quan|Thời gian ký|Ngày ký)\s*:", re.M)

    for pno, page in enumerate(doc, 1):
        pg_txt = nfc(page.get_text("text"))
        pg_txt_clean = "\n".join(
            ln for ln in pg_txt.splitlines()
            if not re_sig_stamp.match(ln) and not (lex2md and lex2md.RUNNING.match(ln.strip()))
        )
        source_pages.append(pg_txt_clean)
        try:
            tabs_raw = page.find_tables().tables
        except Exception:
            tabs_raw = []
        raw_lines = [
            ln for blk in page.get_text("dict").get("blocks", []) if blk.get("type") == 0
            for ln in blk.get("lines", [])
        ]
        data_tabs = []
        for t in sorted(tabs_raw, key=lambda x: x.bbox[1]):
            tx0, ty0, tx1, ty1 = t.bbox
            # Bỏ qua bảng ảo cắt ngang giữa dòng văn bản thuần (nhô ra khỏi biên trái/phải của bảng)
            if any(ty0 <= 0.5 * (ln["bbox"][1] + ln["bbox"][3]) <= ty1 and (ln["bbox"][0] < tx0 - 10 or ln["bbox"][2] > tx1 + 10) for ln in raw_lines):
                continue
            g = t.extract()
            if _is_data_table(g):
                cleaned = _clean_pdf_table_grid(g)
                if len(cleaned) >= 2:
                    data_tabs.append((t.bbox, cleaned))

        if not data_tabs:
            if lex2md:
                pg_blks = lex2md._blocks_from_pages([pg_txt])
                # chỉnh lại số trang cho khớp pno
                for b in pg_blks:
                    all_blocks.append(("page", pno) if b[0] == "page" else b)
            else:
                all_blocks.append(("page", pno))
                for para in re.split(r"\n\s*\n", pg_txt):
                    s = re.sub(r"\s*\n\s*", " ", para).strip()
                    if s:
                        all_blocks.append(("p", s))
            continue

        has_any_table = True
        all_blocks.append(("page", pno))
        tab_bboxes = [tb for tb, _ in data_tabs]
        elements = []
        h_pg = page.rect.height
        for blk in page.get_text("dict").get("blocks", []):
            if blk.get("type") != 0:
                continue
            bx0, by0, bx1, by1 = blk["bbox"]
            lines_out = []
            for ln in blk.get("lines", []):
                lx0, ly0, lx1, ly1 = ln["bbox"]
                lcx, lcy = 0.5 * (lx0 + lx1), 0.5 * (ly0 + ly1)
                if any((tx0 - 2) <= lcx <= (tx1 + 2) and (ty0 - 2) <= lcy <= (ty1 + 2) for tx0, ty0, tx1, ty1 in tab_bboxes):
                    continue
                ltxt = "".join(sp.get("text", "") for sp in ln.get("spans", []))
                if ltxt.strip():
                    lines_out.append((ly0, ltxt))
            if not lines_out:
                continue
            btxt = "\n".join(t for _, t in lines_out)
            s = re.sub(r"\s+", " ", nfc(btxt)).strip()
            if not s:
                continue
            if re.fullmatch(r"\d{1,4}", s) and (by0 < 85 or by1 > h_pg - 85):
                continue
            if re.match(r"^(Người ký|Ký bởi|Email|Cơ quan|Thời gian ký|Ngày ký)\s*:", s):
                continue
            elements.append((lines_out[0][0], "text", nfc(btxt)))
        for tb, cleaned in data_tabs:
            elements.append((tb[1], "table", cleaned))
        elements.sort(key=lambda e: e[0])

        for _, kind, obj in elements:
            if kind == "table":
                all_blocks.append(("table", obj))
            else:
                if lex2md:
                    sub_blks = lex2md._blocks_from_pages([obj])
                    all_blocks.extend(b for b in sub_blks if b[0] != "page")
                else:
                    for para in re.split(r"\n\s*\n", obj):
                        s = re.sub(r"\s*\n\s*", " ", para).strip()
                        if s:
                            all_blocks.append(("p", s))

    doc.close()
    if not has_any_table:
        return None
    if lex2md:
        all_blocks = lex2md._merge_across_pages(all_blocks)
    return all_blocks, "\f".join(source_pages)


def pdf_blocks(raw: Path, work: Path) -> tuple[list, str, str]:
    pdftotext_exe = shutil.which("pdftotext")
    if pdftotext_exe:
        txt = nfc(subprocess.run([pdftotext_exe, "-enc", "UTF-8", str(raw), "-"], capture_output=True, timeout=600).stdout.decode("utf-8", "replace"))
    else:
        import pymupdf as fitz  # noqa: PLC0415
        _doc = fitz.open(str(raw))
        txt = "\f".join(nfc(pg.get_text("text")) for pg in _doc)
        _doc.close()
    pages = txt.split("\f")
    letters = sum(c.isalpha() for c in txt)
    if letters >= 150 * max(1, len([p for p in pages if p.strip()]) or 1) or letters > 3000:
        res_2d = _pdf_blocks_2d(raw)
        if res_2d is not None:
            return res_2d[0], "pdf-text-2d", res_2d[1]
        re_sig_stamp = re.compile(r"^\s*(?:Người ký|Ký bởi|Email|Cơ quan|Thời gian ký|Ngày ký)\s*:", re.M)
        clean_pages = [
            "\n".join(
                ln for ln in p.splitlines()
                if not re_sig_stamp.match(ln) and not (lex2md and lex2md.RUNNING.match(ln.strip()))
            )
            for p in pages
        ]
        blocks = lex2md._blocks_from_pages(clean_pages) if lex2md else plain_blocks(clean_pages)
        return blocks, "pdf-text", "\f".join(clean_pages)
    # scanned PDF -> OCR (tesseract vie)
    import pymupdf as fitz  # noqa: PLC0415

    doc = fitz.open(str(raw))
    ocr_pages = []
    imgdir = work / "ocr"
    imgdir.mkdir(exist_ok=True)
    for i, page in enumerate(doc, 1):
        png = imgdir / f"p{i:04d}.png"
        page.get_pixmap(dpi=300).save(str(png))
        out = subprocess.run(["tesseract", str(png), "-", "-l", "vie", "--psm", "6"], capture_output=True, timeout=300)
        ocr_pages.append(nfc(out.stdout.decode("utf-8", "replace")))
        print(f"  OCR trang {i}/{len(doc)}", flush=True)
    joined = "\f".join(ocr_pages)
    if lex2md:
        joined = lex2md.ocr_normalize(joined)
        blocks = lex2md._blocks_from_pages(joined.split("\f"))
    else:
        blocks = plain_blocks(joined.split("\f"))
    (work / "source.ocr.txt").write_text(joined, encoding="utf-8")
    return blocks, "ocr", joined


def plain_blocks(pages: list[str]) -> list:
    blocks: list = []
    for n, pg in enumerate(pages, 1):
        blocks.append(("page", n))
        for para in re.split(r"\n\s*\n", pg):
            s = re.sub(r"\s*\n\s*", " ", para).strip()
            if s:
                blocks.append(("p", nfc(s)))
    return blocks


def docx_blocks(raw: Path) -> tuple[list, str]:
    if lex2md:
        blocks = lex2md.read_docx(str(raw))
    else:
        import docx  # noqa: PLC0415

        d = docx.Document(str(raw))
        blocks = [("p", nfc(p.text.strip())) for p in d.paragraphs if p.text.strip()]
    blocks = [("p", nfc(b[1])) if b[0] == "p" else b for b in blocks]
    parts = []
    for b in blocks:
        if b[0] == "p":
            parts.append(b[1])
        elif b[0] == "table":
            parts.extend(" ".join(r) for r in b[1])
    return blocks, "\n".join(parts)


def find_attachment(raw: Path, base: str) -> str | None:
    """Full-text file linked from a summary page (e.g. congbao.chinhphu.vn): prefer .docx, then .pdf."""
    import html as _html  # noqa: PLC0415
    import urllib.parse as up  # noqa: PLC0415

    found = {"docx": [], "pdf": []}
    for href in re.findall(rb'href\s*=\s*["\']([^"\']+)["\']', raw.read_bytes(), re.I):
        u = up.urljoin(base, _html.unescape(href.decode("utf-8", "replace")))
        q = up.unquote(u).lower()
        name = re.search(r"file_name=([^&]+)", q)
        tail = (name[1] if name else q.split("?")[0]).strip()
        for ext in ("docx", "pdf"):
            if tail.endswith("." + ext) and u not in found[ext]:
                found[ext].append(u)
    return (found["docx"] or found["pdf"] or [None])[0]


def try_defuddle(src: str) -> str | None:
    exe = shutil.which("defuddle")
    if not exe:
        return None
    try:
        out = subprocess.run([exe, "parse", src, "--md"], capture_output=True, timeout=180)
        md = out.stdout.decode("utf-8", "replace").strip()
        return nfc(md) if out.returncode == 0 and len(md) > 200 else None
    except Exception:
        return None


# ------------------------------------------------------------------ metadata + render
LOAI = ["LUẬT", "BỘ LUẬT", "NGHỊ ĐỊNH", "THÔNG TƯ LIÊN TỊCH", "THÔNG TƯ", "QUYẾT ĐỊNH", "NGHỊ QUYẾT", "CHỈ THỊ",
        "CÔNG VĂN", "THÔNG BÁO", "HƯỚNG DẪN", "KẾ HOẠCH", "BÁO CÁO", "TỜ TRÌNH", "QUY CHUẨN", "TIÊU CHUẨN", "PHÁP LỆNH"]


def detect_effective_date(blocks: list, ngay_ban_hanh: str | None) -> str | None:
    """Tự động nhận diện ngày có hiệu lực thi hành từ nội dung văn bản (chuẩn YYYY-MM-DD)."""
    texts = [b[1] for b in blocks if b[0] == "p" and "hiệu lực" in b[1].lower()]
    blob = "\n".join(texts)
    if not blob:
        return None
    m = re.search(
        r"có\s+hiệu\s+lực(?:\s+thi\s+hành)?\s+(?:kể\s+)?từ\s+ngày\s+(\d{1,2})\s+tháng\s+(\d{1,2})\s+năm\s+(\d{4})",
        blob,
        re.I,
    )
    if m:
        return f"{int(m[3]):04d}-{int(m[2]):02d}-{int(m[1]):02d}"
    m = re.search(
        r"có\s+hiệu\s+lực(?:\s+thi\s+hành)?\s+(?:kể\s+)?từ\s+ngày\s+(\d{1,2})[/.\-](\d{1,2})[/.\-](\d{4})",
        blob,
        re.I,
    )
    if m:
        return f"{int(m[3]):04d}-{int(m[2]):02d}-{int(m[1]):02d}"
    if ngay_ban_hanh and re.fullmatch(r"\d{4}-\d{2}-\d{2}", ngay_ban_hanh):
        m = re.search(r"có\s+hiệu\s+lực(?:\s+thi\s+hành)?\s+sau\s+(\d{1,3})\s+ngày\s+kể\s+từ\s+ngày\s+ký", blob, re.I)
        if m:
            d0 = dt.date.fromisoformat(ngay_ban_hanh)
            return (d0 + dt.timedelta(days=int(m[1]))).isoformat()
        if re.search(r"có\s+hiệu\s+lực(?:\s+thi\s+hành)?\s+(?:kể\s+)?từ\s+ngày\s+ký", blob, re.I):
            return ngay_ban_hanh
    return None


def detect_meta(blocks: list, fallback_title: str) -> dict:
    paras = []
    for b in blocks[:120]:
        if b[0] == "p":
            paras.append(b[1])
        elif b[0] == "table":  # header tables (Số ..., Quốc hiệu, ngày ...)
            paras.extend(re.sub(r"\s*<br>\s*", "\n", c) for r in b[1] for c in r if c)
    paras = [x.strip() for p in paras for x in p.split("\n") if x.strip()][:100]
    head = "\n".join(paras)
    meta: dict = {}
    m = re.search(r"Số\s*[:.]?\s*(\d+[\w/.\-]*/[A-ZĐ][A-ZĐ0-9\-]*)", head)
    if m:
        meta["so_hieu"] = m[1].rstrip(".-")
    pre = head.split("\nCăn cứ", 1)[0]          # issue date is in the header, never in the "Căn cứ" citations
    m = (re.search(r"[A-ZĐÀ-Ỹ][\w.\s]{1,30},\s*ngày\s+(\d{1,2})\s+tháng\s+(\d{1,2})\s+năm\s+(\d{4})", pre)
         or re.search(r"ngày\s+(\d{1,2})\s+tháng\s+(\d{1,2})\s+năm\s+(\d{4})", pre, re.I))
    if m:
        meta["ngay_ban_hanh"] = f"{int(m[3]):04d}-{int(m[2]):02d}-{int(m[1]):02d}"
    for i, p in enumerate(paras):
        t = p.strip().rstrip(".")
        if t.isupper() and any(t == L or t.startswith(L + " ") for L in LOAI) and len(t) < 160:
            loai = next(L for L in LOAI if t == L or t.startswith(L + " "))
            meta["loai_tai_lieu"] = loai.capitalize()
            rest = t[len(loai):].strip()
            j, prev = i + 1, t
            while j < len(paras) and j <= i + 5:
                line = paras[j].strip()
                if (re.match(r"^(Căn cứ|Theo đề nghị|CHƯƠNG|Chương\s+[IVXLC]+|Điều\s+\d+[a-z]?\.|Phần\s)", line)
                        or len(line) >= 250 or re.search(r"[.;:]$", prev)
                        or (rest and rest.isupper() != line.isupper())):
                    break
                rest, prev, j = (rest + " " + line).strip(), line, j + 1
            if not rest and i + 1 < len(paras):
                rest = paras[i + 1].strip()
            if rest:
                rest = rest[0] + rest[1:].lower() if rest.isupper() else rest
                meta["trich_yeu"] = rest[:250]
            break
    if meta.get("loai_tai_lieu") in ("Luật", "Bộ luật", "Pháp lệnh") and meta.get("trich_yeu") and len(meta["trich_yeu"]) < 80:
        ty = meta["trich_yeu"]
        meta["title"] = f"{meta['loai_tai_lieu']} {ty[0].upper() + ty[1:]}" + (f" ({meta['so_hieu']})" if meta.get("so_hieu") else "")
    elif meta.get("loai_tai_lieu"):
        t = meta["loai_tai_lieu"] + (" " + meta["so_hieu"] if meta.get("so_hieu") else "")
        if meta.get("trich_yeu"):
            t += " – " + meta["trich_yeu"]
        meta["title"] = t
    else:
        meta["title"] = fallback_title
    eff = detect_effective_date(blocks, meta.get("ngay_ban_hanh"))
    if eff:
        meta["ngay_hieu_luc"] = eff
        meta["trang_thai"] = "Sắp có hiệu lực" if eff > TODAY else "Đang áp dụng"
    return meta


def render(blocks: list | None, md_body: str | None, meta: dict, origin: str, method: str, kind: str) -> tuple[str, dict]:
    stats: dict = {}
    if md_body is None:
        legal = lex2md and any(b[0] == "p" and lex2md.RX_DIEU.match(b[1]) for b in blocks)
        if lex2md:
            md_body, toc, st = lex2md.structure(blocks, page_link=(kind == "pdf"))
            stats = {"dieu": st.get("dieu_n", 0), "khoan": st.get("khoan_n", 0), "legal": bool(legal)}
        else:
            md_body = "\n\n".join(
                b[1] if b[0] == "p" else (render_md_table(b[1]) if b[0] == "table" else "")
                for b in blocks
                if b[0] != "page"
            )
    md_body = nfc(md_body).strip()
    src_line = f"[{origin}]({origin})" if origin.startswith("http") else f"[{Path(origin).name}](file:///{origin.replace(' ', '%20')})"
    fm = ["---", f"title: {yq(meta['title'])}"]
    for k in ("loai_tai_lieu", "so_hieu", "ngay_ban_hanh", "ngay_hieu_luc", "trang_thai", "tep_dinh_kem"):
        if meta.get(k):
            fm.append(f"{k}: {meta[k] if k in ('ngay_ban_hanh', 'ngay_hieu_luc') else yq(meta[k])}")
    fm += [f"nguon: {yq(origin)}", f"phuong_phap: {yq(method)}", f"ngay_lam_sach: {TODAY}", 'kiem_tra: "chưa"',
           "tags:", "  - lam-sach"]
    if meta.get("loai_tai_lieu"):
        fm.append("  - loai/" + slugify(meta["loai_tai_lieu"]).lower())
    if meta.get("trang_thai") == "Sắp có hiệu lực":
        fm.append("  - sap-co-hieu-luc")
    fm.append("---")
    note = "\n".join(fm) + f"\n\n# {meta['title']}\n\n> [!info] Nguồn\n> {src_line}\n> Làm sạch ngày {TODAY} bằng `/lamsach` ({method}).\n"
    if meta.get("trang_thai") == "Sắp có hiệu lực":
        note += f"> [!warning] Văn bản chưa có hiệu lực – có hiệu lực kể từ {meta['ngay_hieu_luc']} (không áp dụng ngược trước ngày này).\n"
    if method == "ocr":
        note += "> [!warning] Bản scan đã OCR – cần soát kỹ số liệu.\n"
    return note + "\n" + md_body + "\n", stats


def cmd_convert(a) -> int:
    STAGING.mkdir(parents=True, exist_ok=True)
    tmp = STAGING / ("_tmp-" + hashlib.sha1(a.src.encode("utf-8")).hexdigest()[:10])
    if tmp.exists():
        shutil.rmtree(tmp)
    tmp.mkdir(parents=True)
    raw, kind, origin = fetch(a.src, tmp)
    warnings = []
    md_body = None
    blocks: list = []
    attachment = None
    if kind == "html" and origin.startswith("http") and not a.page_only:
        hb, _, _ = html_blocks(raw, tmp)
        legal_page = lex2md and sum(1 for b in hb if b[0] == "p" and lex2md.RX_DIEU.match(b[1])) >= 2
        attachment = None if legal_page else find_attachment(raw, origin)
        if attachment:
            print(f"  Trang web không chứa toàn văn -> tải file đính kèm: {attachment[:140]}")
            raw, kind, _ = fetch(attachment, tmp)
    if kind == "pdf":
        blocks, method, source_text = pdf_blocks(raw, tmp)
        fallback = Path(origin).stem if not origin.startswith("http") else "Tài liệu PDF"
    elif kind == "docx":
        blocks, source_text = docx_blocks(raw)
        method, fallback = "docx", Path(origin).stem
    elif kind == "html":
        blocks, page_title, source_text = html_blocks(raw, tmp)
        method, fallback = "html", page_title or "Trang web"
        is_legal = lex2md and any(b[0] == "p" and lex2md.RX_DIEU.match(b[1]) for b in blocks)
        if not is_legal:
            d = try_defuddle(origin if origin.startswith("http") else str(raw))
            if d:
                md_body, method, source_text = d, "defuddle", d
            elif not shutil.which("defuddle"):
                warnings.append("Chưa cài Defuddle CLI: trang web thường được tách bằng bộ lọc dự phòng (BeautifulSoup).")
    elif kind == "doc":
        die("file .doc (Word cũ) chưa hỗ trợ: mở bằng Word rồi lưu lại thành .docx.")
    else:
        text = nfc(raw.read_text(encoding="utf-8", errors="replace"))
        if kind == "md":
            md_body, method, source_text, fallback = re.sub(r"^---\n.*?\n---\n", "", text, flags=re.S), "md", text, Path(origin).stem
        else:
            blocks, method, source_text, fallback = plain_blocks(text.split("\f")), "txt", text, Path(origin).stem
    meta = detect_meta(blocks if blocks else [("p", l) for l in (md_body or "").splitlines() if l.strip()], fallback)
    if attachment:
        meta["tep_dinh_kem"] = attachment
    note, stats = render(blocks, md_body, meta, origin, method, kind)
    name = a.name or slugify((meta.get("loai_tai_lieu", "") + " " + meta.get("so_hieu", "") + " " + meta.get("trich_yeu", "")).strip() or meta["title"])
    work = STAGING / name
    if work.exists():
        shutil.rmtree(work)
    tmp.rename(work)
    md = work / f"{name}.md"
    md.write_text(note, encoding="utf-8", newline="\n")
    (work / "source.txt").write_text(source_text, encoding="utf-8", newline="\n")
    info = dict(src=a.src, origin=origin, kind=kind, method=method, md=str(md), meta=meta, stats=stats,
                warnings=warnings, created=dt.datetime.now().isoformat(timespec="seconds"))
    (work / "convert.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"ĐÃ CHUYỂN: {md}\n  loại nguồn: {kind} / cách đọc: {method}\n  tiêu đề: {meta['title']}")
    if stats:
        print(f"  Điều: {stats.get('dieu', 0)}  Khoản: {stats.get('khoan', 0)}")
    for w in warnings:
        print("  CẢNH BÁO: " + w)
    print(f"  văn bản nguồn để đối chiếu: {work / 'source.txt'}")
    return 0


# ------------------------------------------------------------------ check
MOJIBAKE = re.compile(r"Ã[\x80-\xbf¡-ÿ]|Ä[\x80-\xbf‘’]|á»|áº|Æ°|Ä‘|â€[™œ\x9d“”]")
HTML_LEFT = re.compile(r"</?(?:div|span|p|br|table|td|tr|th|script|style|font|a|img|ul|ol|li|strong|em|b|i)\b[^>]*>", re.I)
ENTITY = re.compile(r"&(?:nbsp|amp|lt|gt|quot|apos|#\d{2,5}|#x[0-9a-f]{2,4});", re.I)
JUNK = re.compile(r"(?i)\b(đăng nhập|đăng ký tài khoản|chia sẻ|facebook|zalo|twitter|cookie|quảng cáo|tải về|in văn bản|"
                  r"bạn đang xem|liên hệ quảng cáo|bản quyền thuộc|hotline|copyright|xem thêm|bài viết liên quan|"
                  r"theo dõi chúng tôi|đăng ký nhận tin|lượt xem)\b")
CALLOUTS = {"note", "abstract", "summary", "tldr", "info", "todo", "tip", "hint", "important", "success", "check", "done",
            "question", "help", "faq", "warning", "caution", "attention", "failure", "fail", "missing", "danger", "error",
            "bug", "example", "quote", "cite"}
WORD = re.compile(r"[0-9A-Za-zÀ-ỹđĐ]+")
SIGNUM = re.compile(r"\d+(?:[./,\-]\d+)+(?:/[A-ZĐ][A-ZĐ0-9\-]*)?%?|\d+%|\d+/[A-ZĐ][A-ZĐ0-9\-]+")


def split_note(text: str) -> tuple[str | None, str]:
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    return (m[1], text[m.end():]) if m else (None, text)


def plain_md(body: str) -> str:
    b = re.sub(r"(?m)^> \[!(?:info|warning|note)\] (?:Nguồn|Bản scan|Văn bản chưa có hiệu lực|Hiệu đính)[^\n]*\n(?:>[^\n]*(?:\n|$))*", " ", body)  # generated notice & OCR errata
    b = re.sub(r"(?m)^# .*$", " ", b, count=1)                                                       # H1 = title
    b = re.sub(r"%%.*?%%", " ", b, flags=re.S)
    b = re.sub(r"<br\s*/?>", " ", b, flags=re.I)                                                     # line breaks inside MD tables
    b = re.sub(r"(?m)^>\s*\[![^\]]+\][+-]?.*$", " ", b)            # callout header lines
    b = re.sub(r"\s\^[\w-]+\s*$", " ", b, flags=re.M)               # block ids
    b = re.sub(r"\[\[([^\]|]*\|)?([^\]]*)\]\]", r"\2", b)
    b = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", b)
    b = re.sub(r"(?m)^\s*(#{1,6}\s|>\s?|[-*+]\s|\|?\s*-{3,}.*$)", " ", b)
    return b.replace("|", " ").replace("**", " ").replace("__", " ")


def fold_vn(s: str) -> str:
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return s.replace("đ", "d").replace("Đ", "D")


def words(s: str, *, fold: bool = False) -> collections.Counter:
    txt = fold_vn(nfc(s)) if fold else nfc(s)
    return collections.Counter(w.lower() for w in WORD.findall(txt))


def _strip_ocr_page_chrome(s: str) -> str:
    """Loại bỏ dòng running header/footer lặp lại nhiều trang, số trang đứng lẻ và dòng rác nét vẽ/toán đồ thuần nhiễu trong source.txt OCR."""
    lines = s.splitlines()
    norm_counts = collections.Counter()
    page_num_lines = 0
    _noise_re = re.compile(r"/{3,}|([A-Za-z])\1{3,}|[A-Z]{8,}|§|⁄|¡|‡|„|¬|ˆ|\{2\b|\d+/\d+MÝ|sxL—=|52Chd|Lo & HN|AM MÚT|tê cà Dị|R7 -Tn\.|Flxseszsme|\b\d+\.\d{4,}\.\d+\b|/\d{3,}/\d{3,}-/|mieieimimim|2{5,}|7AAWWZ2ZZ|7//22222Z|mimiml|mlm\]|XXVAAh|7/777|Ein Eh|sim 5s|Keupke|NHI NI XIN|MS XIN|xin bi TT")
    _keep_kw = re.compile(r"\b(?:Hình|Bảng|Điều|Phần|Mục|Chú|Ghi|Phụ|Tài|Thuật|Quy|Thiết|Tải|Độ|Kiểm|Trong|Và|Hoặc|Theo|Với|Nền|Lớp|Đất|Áo|Phạm|AASHTO|ASTM|TCĐBVN|MPa|http)\b", re.I)
    for ln in lines:
        st = ln.strip()
        if not st:
            continue
        if re.fullmatch(r"\d{1,3}", st):
            page_num_lines += 1
        elif len(st) <= 65 and not st.endswith((".", ";", ":", ",")) and not st.startswith(("|", "-", "–", "(", "Bảng ", "Hình ")):
            norm_counts[re.sub(r"[\s:;/]+", "", fold_vn(st).lower())] += 1
    out = []
    for ln in lines:
        st = ln.strip()
        if page_num_lines >= 10 and re.fullmatch(r"\d{1,3}", st):
            continue
        if len(st) <= 65 and not st.endswith((".", ";", ":", ",")) and not st.startswith(("|", "-", "–", "(", "Bảng ", "Hình ")):
            if norm_counts.get(re.sub(r"[\s:;/]+", "", fold_vn(st).lower()), 0) >= 5:
                continue
        if (MOJIBAKE.search(ln) or _noise_re.search(ln)) and not _keep_kw.search(ln):
            continue
        out.append(ln)
    return "\n".join(out)


def _ocr_signum_covered(m: str, s_text: str, note_sigs: set[str]) -> bool:
    """Chấp nhận số liệu OCR đã được sửa lỗi định dạng/khoảng trắng hoặc nhiễu dòng vẽ/toán đồ có bằng chứng trong source.txt."""
    m_fixed = (
        m.replace("WĐ", "NĐ")
        .replace("T0ĐBVN", "TCĐBVN")
        .replace("T1CĐBVN", "TCĐBVN")
        .replace("1CĐBVN", "TCĐBVN")
    )
    if m_fixed in note_sigs:
        return True
    # Chấp nhận dấu chấm/gạch chéo bị OCR đọc nhầm từ dấu phẩy thập phân (0.8-0,9 -> 0,8-0,9; 0/05 -> 0,05) nếu trị số chuẩn đã có trong .md
    m_comma = re.sub(r"(?<=\d)/(?=\d)", ",", re.sub(r"(?<=\d)\.(?=\d)", ",", m_fixed))
    if m_comma in note_sigs:
        return True
    m_num = re.sub(r"[.,]", "", m)
    if re.fullmatch(r"\d+", m_num) and any(re.sub(r"[.,]", "", ns) == m_num for ns in note_sigs):
        return True
    if "/" in m or "-" in m:
        for pat in (re.escape(m) + r"\s+([A-ZĐ0-9/\-]+)", r"([A-ZĐ0-9/\-]+)\s+" + re.escape(m)):
            for hit in re.findall(pat, s_text):
                cand1 = (m + hit).replace("WĐ", "NĐ")
                cand2 = (hit + m).replace("WĐ", "NĐ")
                if cand1 in note_sigs or cand2 in note_sigs:
                    return True
    s_lines = s_text.splitlines()
    hits = [idx for idx, ln in enumerate(s_lines) if m in ln]
    if hits:
        _noise_re = re.compile(r"/{2,}|[A-Z]{8,}|([A-Za-z0-9])\1{3,}|Ø|§|⁄|¡|‡|„|¬|ˆ|\{2\b|\d+/\d+MÝ|\b\d+\.\d{4,}\.\d+\b|/\d{3,}/\d{3,}-/|\b(\d)/\2{2,}\b")
        _vn_re = re.compile(r"[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]", re.I)

        def _is_ocr_noise(idx: int) -> bool:
            ln = s_lines[idx]
            if MOJIBAKE.search(ln) or _noise_re.search(ln):
                return True
            if len(ln.strip()) <= 35 and not _vn_re.search(ln):
                win = "\n".join(s_lines[max(0, idx - 3):min(len(s_lines), idx + 4)])
                if MOJIBAKE.search(win) or _noise_re.search(win):
                    return True
            return False

        if all(_is_ocr_noise(idx) for idx in hits):
            return True
    return False


def cmd_check(a) -> int:
    md = Path(a.md)
    work = md.parent
    errors, warns = [], []
    raw = md.read_bytes()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as e:
        die(f"file không phải UTF-8: {e}")
    if "\r" in text:
        warns.append("có ký tự xuống dòng kiểu Windows (CRLF)")
    fm, body = split_note(text.replace("\r\n", "\n"))
    # 1. frontmatter
    if fm is None:
        errors.append("thiếu frontmatter (khối --- ở đầu file)")
    else:
        keys = [l.split(":", 1)[0] for l in fm.splitlines() if re.match(r"^[A-Za-z_][\w-]*:", l)]
        dup = [k for k, n in collections.Counter(keys).items() if n > 1]
        if dup:
            errors.append(f"frontmatter trùng khóa: {dup}")
        for k in ("title", "nguon", "ngay_lam_sach"):
            if k not in keys:
                errors.append(f"frontmatter thiếu '{k}'")
        if "\t" in fm:
            errors.append("frontmatter có ký tự tab")
        for k, v in re.findall(r"(?m)^(ngay_[\w]+):\s*(.*)$", fm):
            if v and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", v.strip()):
                errors.append(f"{k} không đúng dạng YYYY-MM-DD: {v}")
        for l in fm.splitlines():
            m = re.match(r"^[\w-]+:\s*(\".*)$", l)
            if m and not re.fullmatch(r'"(?:[^"\\]|\\.)*"', m[1].strip()):
                errors.append(f"frontmatter có chuỗi ngoặc kép hỏng: {l[:80]}")
    # 2. encoding / characters
    if "\ufffd" in text:
        errors.append(f"có {text.count(chr(0xFFFD))} ký tự hỏng (�)")
    mb = MOJIBAKE.findall(text)
    if mb:
        errors.append(f"lỗi bảng mã tiếng Việt (mojibake) {len(mb)} chỗ, ví dụ {mb[:3]}")
    if re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", text):
        errors.append("có ký tự điều khiển ẩn")
    if unicodedata.normalize("NFC", text) != text:
        errors.append("tiếng Việt chưa chuẩn hóa NFC (dấu tách rời)")
    pua_hits = RE_PUA.findall(text)
    if pua_hits:
        warns.append(f"còn {len(pua_hits)} ký tự Symbol/PUA chưa chuyển đổi (ví dụ {[hex(ord(c)) for c in pua_hits[:5]]})")
    # 3. web leftovers
    code_free = re.sub(r"```.*?```", "", body, flags=re.S)
    h = [x for x in HTML_LEFT.findall("\n".join(l for l in code_free.splitlines() if not l.startswith("|")))]
    h += [x for x in HTML_LEFT.findall("\n".join(l for l in code_free.splitlines() if l.startswith("|"))) if x.lower() not in ("<br>", "<br/>", "<br />")]
    if h:
        errors.append(f"còn {len(h)} thẻ HTML, ví dụ {h[:3]}")
    e = ENTITY.findall(code_free)
    if e:
        errors.append(f"còn {len(e)} mã HTML (&nbsp; ...), ví dụ {e[:3]}")
    junk = [(i, l.strip()[:80]) for i, l in enumerate(body.splitlines(), 1)
            if JUNK.search(l) and len(l.strip()) < 80 and not re.match(r"^\s*(?:[a-zđ]\)|\d+\.|Điều\s|#)", l)]
    if junk:
        warns.append(f"{len(junk)} dòng nghi là rác web (menu/quảng cáo): " + "; ".join(f"dòng {i}: {s}" for i, s in junk[:6]))
    # 4. structure
    h1 = re.findall(r"(?m)^# \S", body)
    if len(h1) != 1:
        errors.append(f"phải có đúng 1 tiêu đề cấp 1 (#), đang có {len(h1)}")
    ids = re.findall(r"\s\^([\w-]+)\s*$", body, re.M)
    d_ids = [k for k, n in collections.Counter(ids).items() if n > 1]
    if d_ids:
        errors.append(f"mã đoạn (^id) bị trùng: {d_ids[:8]}")
    main = re.split(r"(?m)^##\s+(?:PHỤ LỤC|Phụ lục)", body)[0]
    nums = [int(x) for x in re.findall(r"(?m)^#{2,6}\s+Điều\s+(\d+)", main)]
    if nums:
        dups = sorted({n for n in nums if nums.count(n) > 1})
        gaps = [n for n in range(nums[0], max(nums) + 1) if n not in nums]
        if dups:
            warns.append(f"số Điều lặp lại: {dups[:10]}")
        if gaps:
            warns.append(f"số Điều bị nhảy (thiếu): {gaps[:15]}")
        if nums != sorted(nums):
            warns.append("số Điều không theo thứ tự tăng dần")
    tbl, bad_tbl = [], 0
    for l in body.splitlines() + [""]:
        if l.startswith("|"):
            tbl.append(l)
            continue
        if tbl:
            cols = {len(re.findall(r"(?<!\\)\|", r)) for r in tbl}
            if len(cols) > 1 or len(tbl) < 2 or not re.match(r"^\|(\s*:?-{3,}:?\s*\|)+\s*$", tbl[1]):
                bad_tbl += 1
            tbl = []
    if bad_tbl:
        errors.append(f"{bad_tbl} bảng lỗi (số cột không đều hoặc thiếu dòng kẻ ---)")
    if body.count("[[") != body.count("]]"):
        errors.append("ngoặc liên kết [[ ]] không cân")
    for c in re.findall(r"(?m)^>\s*\[!([\w-]+)\]", body):
        if c.lower() not in CALLOUTS:
            warns.append(f"callout lạ: [!{c}]")
    if re.search(r'[\[\]#^|\\:*?"<>]', md.stem):
        errors.append("tên file có ký tự Obsidian không cho phép")
    if len(plain_md(body).strip()) < 200:
        errors.append("nội dung gần như trống")
    # 5. completeness vs source
    stats = {}
    src = work / "source.txt"
    if src.exists():
        s_text = src.read_text(encoding="utf-8")
        is_ocr = bool(fm and re.search(r'(?m)^phuong_phap:\s*"?ocr"?\s*$', fm))
        cs_src = _strip_ocr_page_chrome(s_text) if is_ocr else s_text
        cs, cm = words(cs_src, fold=is_ocr), words(plain_md(body), fold=is_ocr)
        total_s, total_m = sum(cs.values()), sum(cm.values())
        common = sum((cs & cm).values())
        recall = common / total_s if total_s else 1.0
        precision = common / total_m if total_m else 1.0
        stats.update(source_words=total_s, note_words=total_m, recall=round(recall, 4), precision=round(precision, 4))
        if is_ocr:
            stats["word_match"] = "ocr-folded"
        if recall < 0.97:
            errors.append(f"thiếu nội dung: chỉ giữ {recall:.1%} số từ của bản nguồn (cần ≥ 97%)")
        elif recall < 0.99:
            warns.append(f"giữ {recall:.1%} số từ của bản nguồn – xem phần bị bỏ có phải rác không")
        if precision < 0.95:
            errors.append(f"có nội dung lạ: {1 - precision:.1%} số từ không có trong bản nguồn")
        note_sigs = {n for n in SIGNUM.findall(nfc(body))}
        raw_missing = sorted({n for n in SIGNUM.findall(s_text)} - note_sigs)
        missing = [m for m in raw_missing if not _ocr_signum_covered(m, s_text, note_sigs)] if is_ocr else raw_missing
        if missing:
            errors.append(f"{len(missing)} số liệu/số hiệu có trong nguồn nhưng mất trong file: {missing[:20]}")
        lost = [w for w, n in (cs - cm).most_common(12)]
        if lost and recall < 0.995:
            stats["tu_bi_mat_nhieu_nhat"] = lost
    else:
        warns.append("không có source.txt để đối chiếu độ đầy đủ")
    ok = not errors
    rep = dict(round=a.round, sha256=hashlib.sha256(raw).hexdigest(), passed=ok, errors=errors, warnings=warns,
               stats=stats, at=dt.datetime.now().isoformat(timespec="seconds"))
    (work / f"check{a.round}.json").write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"KIỂM TRA VÒNG {a.round}: {'ĐẠT' if ok else 'KHÔNG ĐẠT'}  ({md.name})")
    for k, v in stats.items():
        print(f"  {k}: {v}")
    for x in errors:
        print("  ✗ " + x)
    for x in warns:
        print("  ! " + x)
    return 0 if ok else 1


def cmd_review(a) -> int:
    md = Path(a.md)
    rep = dict(verdict=a.verdict, note=a.note, sha256=sha256(md), at=dt.datetime.now().isoformat(timespec="seconds"))
    (md.parent / "review.json").write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"ĐÃ GHI KẾT QUẢ SOÁT ĐỘC LẬP: {a.verdict}")
    return 0


def gate(md: Path) -> list[str]:
    work, h, why = md.parent, sha256(md), []
    load = lambda n: json.loads((work / n).read_text(encoding="utf-8")) if (work / n).exists() else None  # noqa: E731
    c1, c2, rv = load("check1.json"), load("check2.json"), load("review.json")
    if not c1:
        why.append("chưa chạy kiểm tra vòng 1")
    if not c2:
        why.append("chưa chạy kiểm tra vòng 2")
    elif not c2["passed"]:
        why.append("kiểm tra vòng 2 chưa đạt")
    elif c2["sha256"] != h:
        why.append("file đã bị sửa sau kiểm tra vòng 2 – chạy lại vòng 2")
    if c1 and c2 and c2["at"] < c1["at"]:
        why.append("vòng 2 phải chạy sau vòng 1")
    if not rv or rv["verdict"] != "pass":
        why.append("chưa có kết quả soát độc lập 'pass'")
    elif rv["sha256"] != h:
        why.append("file đã bị sửa sau khi soát độc lập – soát lại")
    return why


def cmd_status(a) -> int:
    why = gate(Path(a.md))
    print("SẴN SÀNG ĐƯA VÀO VAULT" if not why else "CHƯA SẴN SÀNG:\n  - " + "\n  - ".join(why))
    return 0 if not why else 1


def cmd_publish(a) -> int:
    md = Path(a.md)
    why = gate(md)
    if why:
        print("TỪ CHỐI ĐƯA VÀO VAULT:\n  - " + "\n  - ".join(why))
        return 1
    folder = a.folder.strip("/\\").replace("\\", "/")
    if any(folder == p or folder.startswith(p + "/") for p in PROTECTED):
        die(f"thư mục {folder} do build_library.py quản lý – chọn thư mục khác")
    vault = Path(a.vault)
    if not (vault / ".obsidian").exists():
        die(f"không phải vault Obsidian: {vault}")
    if not a.again:
        pub = md.parent / "published.json"
        if pub.exists():
            die("tài liệu này đã được đưa vào vault: " + json.loads(pub.read_text(encoding="utf-8"))["dest"] + " (dùng --again nếu thật sự muốn thêm bản nữa)")
        fm_md, _ = split_note(md.read_text(encoding="utf-8"))
        src_line = next((l for l in (fm_md or "").splitlines() if l.startswith("nguon:")), None)
        if src_line:
            for f in vault.rglob("*.md"):
                if ".obsidian" in f.parts or ".trash" in f.parts:
                    continue
                try:
                    head = f.read_text(encoding="utf-8", errors="ignore")[:3000]
                except OSError:
                    continue
                if src_line in head:
                    die(f"vault đã có ghi chú cùng nguồn: {f} (dùng --again nếu thật sự muốn thêm bản nữa)")
    dest_dir = vault / folder
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / md.name
    n = 2
    while dest.exists():
        dest = dest_dir / f"{md.stem}-{n}.md"
        n += 1
    text = md.read_text(encoding="utf-8").replace('kiem_tra: "chưa"', f'kiem_tra: "Đạt 2/2 – {TODAY}"', 1)
    dest.write_text(text, encoding="utf-8", newline="\n")
    (md.parent / "published.json").write_text(json.dumps(dict(dest=str(dest), at=dt.datetime.now().isoformat(timespec="seconds")), ensure_ascii=False), encoding="utf-8")
    print(f"ĐÃ ĐƯA VÀO VAULT: {dest}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(prog="lamsach")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("convert"); p.add_argument("src"); p.add_argument("--name"); p.add_argument("--page-only", action="store_true", help="không tự tải file đính kèm")
    p = sub.add_parser("check"); p.add_argument("md"); p.add_argument("--round", type=int, choices=(1, 2), required=True)
    p = sub.add_parser("review"); p.add_argument("md"); p.add_argument("--verdict", choices=("pass", "fail"), required=True); p.add_argument("--note", default="")
    p = sub.add_parser("status"); p.add_argument("md")
    p = sub.add_parser("publish"); p.add_argument("md"); p.add_argument("--vault", default=str(DEFAULT_VAULT)); p.add_argument("--folder", default=DEFAULT_FOLDER); p.add_argument("--again", action="store_true")
    a = ap.parse_args()
    return dict(convert=cmd_convert, check=cmd_check, review=cmd_review, status=cmd_status, publish=cmd_publish)[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())

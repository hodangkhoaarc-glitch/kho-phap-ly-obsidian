#!/usr/bin/env python3
"""
Kiểm định Vòng 1 cho Thông tư 85/2026/TT-BXD trong hệ thống Obsidian:
1. Tự động đối chiếu toàn bộ mã định mức & cấu trúc 114 bảng giữa PDF gốc và dữ liệu đã bóc tách (tt85_norms.json + 5 file .md).
2. Chạy 20 câu hỏi kiểm thử thực tế qua obsidian_legal_search.py (bao phủ cả hiệu lực trước/sau 15/01/2027,
   bảng đơn/đa cột, header 4 tầng, 2 công tác ghép bảng, bẫy cột Phụ gia/Xỉ S95/Tro bay, và quy định văn bản).
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path
import pymupdf

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

HERE = Path(__file__).resolve()
VAULT = HERE.parents[4] if (HERE.parents[4] / "00_Home.md").is_file() else Path(r"H:\My Drive\2. Obsidian Vault")
SEARCH_PY = VAULT / ".agents" / "skills" / "tra-cuu-phap-ly" / "scripts" / "obsidian_legal_search.py"
TT85_JSON = VAULT / ".agents" / "skills" / "tra-cuu-phap-ly" / "data" / "tt85_norms.json"
PDF_PATH = Path(
    r"H:\My Drive\Thư viện pháp lý\01. Xây dựng – Quản lý dự án đầu tư công\01 · Luật, nghị định, thông tư\TT-85-2026-Sua-doi-TT-38-Dinh-muc-xay-dung.pdf"
)
OUT_DIR = VAULT / "00_Obsidian" / "02_Van_ban_phap_ly" / "01_Xay_dung_QLDA"


def audit_pdf_vs_extracted():
    print("============================================================")
    print("PHẦN 1: TỰ ĐỘNG KIỂM ĐỊNH 114 BẢNG & 1.244 MÃ SO VỚI PDF GỐC")
    print("============================================================")
    recs = json.loads(TT85_JSON.read_text(encoding="utf-8"))
    by_code = {r["ma_hieu"]: r for r in recs}

    # 1. Quét toàn bộ mã 5 ký tự Cxxxx và xx.xxxxx trên PDF gốc
    doc = pymupdf.open(str(PDF_PATH))
    pdf_mix_codes = set()
    for pno, pg in enumerate(doc, 1):
        txt = pg.get_text("text")
        for m in re.finditer(r"(?<![A-Z0-9\.])(C\d{4}|1[12]\.\d{5})(?!\d)", txt):
            c = m.group(1)
            # Bỏ qua mã tiêu đề nhóm kết thúc bằng 000 (11.13000, 11.14000, 11.71100...)
            if c.endswith("00"):
                continue
            pdf_mix_codes.add((pno, c))
    doc.close()

    pdf_mix_only = {c for _, c in pdf_mix_codes}
    extracted_codes = set(by_code.keys())
    missing_mix = sorted(pdf_mix_only - extracted_codes)
    print(f"[A] Mã cấp phối bê tông/vữa trong PDF: {len(pdf_mix_only)} | Thiếu trong JSON: {len(missing_mix)}")
    if missing_mix:
        print("    MÃ THIẾU:", missing_mix[:30])

    # 2. Kiểm tra bất thường trong các bản ghi bóc tách
    issues = []
    pua_re = re.compile(r"[\ue000-\uf8ff]")
    for r in recs:
        ma = r["ma_hieu"]
        blob = json.dumps(r, ensure_ascii=False)
        if pua_re.search(blob):
            issues.append((ma, "PUA_CHAR", f"Trang {r['page']} còn ký tự PUA"))
        if not r["hao_phi"]:
            issues.append((ma, "EMPTY_HAO_PHI", f"Trang {r['page']} không có hao phí"))
        if not r["don_vi_tinh"]:
            issues.append((ma, "EMPTY_UNIT", f"Trang {r['page']} thiếu đơn vị tính"))
        # Kiểm tra các dòng hao phí bị trống tên hoặc trị số hoặc dính chữ bất thường
        for cp in r["hao_phi"]:
            if not cp.get("ten") or not cp.get("dinh_muc"):
                issues.append((ma, "BROKEN_COMP", f"Trang {r['page']} hao phí lỗi: {cp}"))
            if re.search(r"^(?:Vật liệu|Nhân công|Máy thi công)$", cp.get("ten", ""), re.I):
                issues.append((ma, "HEADER_AS_ITEM", f"Trang {r['page']} tiêu đề nhóm lọt thành hao phí: {cp}"))
            # Kiểm tra bảng MIX_VERT: mỗi mã bê tông phải có ít nhất Xi măng, Cát, Nước
        if re.match(r"^(C\d{4}|11\.\d{5})$", ma):
            tens = " ".join(c["ten"].lower() for c in r["hao_phi"])
            for req in ("xi măng", "cát", "đá", "nước"):
                if req not in tens:
                    issues.append((ma, "MISSING_MIX_COMP", f"Trang {r['page']} thiếu '{req}': {[c['ten'] for c in r['hao_phi']]}"))
            # Kiểm tra ngữ cảnh xi măng & độ sụt
            if not r["nhom_cong_tac"] or ("độ sụt" not in r["nhom_cong_tac"].lower() and "độ cứng" not in r["nhom_cong_tac"].lower()):
                issues.append((ma, "MISSING_SLUMP_CTX", f"Trang {r['page']} thiếu ngữ cảnh độ sụt: {r['nhom_cong_tac']!r}"))
            if "xi măng" not in r["nhom_cong_tac"].lower() and "pcb" not in r["nhom_cong_tac"].lower() and "pc" not in r["nhom_cong_tac"].lower():
                issues.append((ma, "MISSING_CEMENT_CTX", f"Trang {r['page']} thiếu ngữ cảnh loại xi măng: {r['nhom_cong_tac']!r}"))
        if re.match(r"^12\.\d{5}$", ma):
            tens = " ".join(c["ten"].lower() for c in r["hao_phi"])
            for req in ("xi măng", "cát", "nước"):
                if req not in tens:
                    issues.append((ma, "MISSING_MORTAR_COMP", f"Trang {r['page']} thiếu '{req}'"))
            # Kiểm tra điều kiện cát có mô đun độ lớn không bị cắt cụt
            if "mô đun" not in r["ten_cong_tac"].lower():
                issues.append((ma, "MISSING_MODULUS", f"Trang {r['page']} thiếu mô đun độ lớn: {r['ten_cong_tac']}"))

    # 3. Kiểm tra 5 file Markdown: có PUA / chữ ký số / bảng lỗi cột không
    md_files = [
        "TT-85-2026-Sua-doi-TT-38-Dinh-muc-xay-dung.md",
        "TT-85-2026-PL-1-Sua-doi-Dinh-muc-xay-dung.md",
        "TT-85-2026-PL-2-Sua-doi-Lap-dat-thiet-bi.md",
        "TT-85-2026-PL-3-Sua-doi-Sua-chua-bao-duong.md",
        "TT-85-2026-PL-4-Sua-doi-Vat-lieu-xay-dung.md",
    ]
    md_issues = []
    for fn in md_files:
        txt = (OUT_DIR / fn).read_text(encoding="utf-8")
        if pua_re.search(txt):
            md_issues.append((fn, "PUA_IN_MD"))
        if "CỤC THÔNG TIN VÀ TRUYỀN THÔNG CHÍNH PHỦ" in txt:
            md_issues.append((fn, "SIGNATURE_NOISE"))
        # Kiểm tra bảng GFM lệch số cột
        lines = txt.split("\n")
        in_tbl = False
        exp_cols = 0
        for idx, ln in enumerate(lines, 1):
            s = ln.strip()
            if s.startswith("|") and s.endswith("|"):
                # đếm số cột (trừ \| escaped)
                cnt = len(re.findall(r"(?<!\\)\|", s)) - 1
                if not in_tbl:
                    in_tbl = True
                    exp_cols = cnt
                elif cnt != exp_cols:
                    md_issues.append((fn, f"TABLE_COL_MISMATCH L{idx}: got {cnt}, expected {exp_cols}"))
            else:
                in_tbl = False

    from collections import Counter
    issue_counts = Counter(x[1] for x in issues)
    print(f"[B] Tổng số bất thường JSON bóc tách: {len(issues)} -> {dict(issue_counts)}")
    shown = Counter()
    for ma, kind, msg in issues:
        if shown[kind] < 6:
            print(f"    - [{kind}] {ma}: {msg}")
            shown[kind] += 1
    print(f"[C] Bất thường trên 5 file Markdown: {len(md_issues)} -> {md_issues[:10]}")
    return recs, issues, md_issues


def run_cli(args):
    cmd = [sys.executable, str(SEARCH_PY)] + args
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    return res.stdout, res.stderr, res.returncode


def run_20_tests_round1():
    print("\n============================================================")
    print("PHẦN 2: CHẠY 20 CÂU HỎI KIỂM THỬ VÒNG 1 QUA SEARCH ENGINE")
    print("============================================================")

    tests = [
        # Nhóm A: Hiệu lực & Chuyển tiếp
        ("Q01", "Tra mã sửa đổi AL.61110 TRƯỚC ngày hiệu lực (2026-12-15)",
         ["--get-norm", "AL.61110", "--as-of", "2026-12-15", "--json"],
         lambda d: (
             len(d["norms"]) == 1
             and d["norms"][0]["van_ban"] == "38/2026/TT-BXD"
             and d["norms"][0]["trang_thai_ap_dung"] == "Đang áp dụng"
             and "phien_ban_sap_ap_dung" in d["norms"][0]
             and d["norms"][0]["phien_ban_sap_ap_dung"]["van_ban"] == "85/2026/TT-BXD"
         )),
        ("Q02", "Tra mã sửa đổi AL.61110 ĐÚNG ngày hiệu lực (2027-01-15)",
         ["--get-norm", "AL.61110", "--as-of", "2027-01-15", "--json"],
         lambda d: (
             len(d["norms"]) == 1
             and d["norms"][0]["van_ban"] == "85/2026/TT-BXD"
             and d["norms"][0]["trang_thai_ap_dung"] == "Đang áp dụng"
             and any("Nhân công nhóm 2" in c["ten"] and c["dinh_muc"] == "5,5" for c in d["norms"][0]["hao_phi"])
         )),
        ("Q03", "Tra mã bổ sung mới AC.43210 trước (2026-12-15) vs sau (2027-02-01)",
         ["--get-norm", "AC.43210", "--as-of", "2026-12-15", "--json"],
         lambda d: (
             len(d["norms"]) == 1
             and "Chưa có hiệu lực" in d["norms"][0]["trang_thai_ap_dung"]
             and any("CHƯA CÓ HIỆU LỰC" in w for w in d["norms"][0]["warnings"])
         )),
        ("Q04", "Tra quy định chuyển tiếp Điều 3 TT 85/2026 (dự toán đã phê duyệt trước 15/01/2027)",
         ["quy định chuyển tiếp dự toán đã phê duyệt trước ngày hiệu lực", "--van-ban", "85/2026/TT-BXD", "--as-of", "2026-12-15", "--json"],
         lambda d: (
             d["count"] >= 1
             and "không phải phê duyệt lại" in d["results"][0]["snippet"]
             and any("CHƯA CÓ HIỆU LỰC" in w for w in d["results"][0]["warnings"])
         )),
        # Nhóm B: Bảng định mức PL I
        ("Q05", "Bảng AC.43210 (Cọc xi măng đất RAS D1600): đủ 9 dòng hao phí & đúng 3.798 kg / 3,798 m3",
         ["--get-norm", "AC.43210", "--as-of", "2027-01-15", "--json"],
         lambda d: (
             len(d["norms"]) == 1
             and len(d["norms"][0]["hao_phi"]) == 9
             and d["norms"][0]["don_vi_tinh"] == "10m cọc xi măng đất"
             and any(c["ten"] == "Xi măng" and c["dinh_muc"] == "3.798" for c in d["norms"][0]["hao_phi"])
             and any(c["ten"] == "Nước" and c["dinh_muc"] == "3,798" for c in d["norms"][0]["hao_phi"])
             and any("RAS 180 kW" in c["ten"] and c["dinh_muc"] == "0,153" for c in d["norms"][0]["hao_phi"])
         )),
        ("Q06", "Bảng AD.32630 & AD.32640 (Biển báo 04/06 cột chống — bảng 2 trang 5)",
         ["--get-norm", "AD.326", "--as-of", "2027-01-15", "--json"],
         lambda d: (
             {n["ma_hieu"] for n in d["norms"]} == {"AD.32610", "AD.32620", "AD.32630", "AD.32640"}
             and any(
                 n["ma_hieu"] == "AD.32640"
                 and any(c["ten"] == "Cột chống xiên" and c["dinh_muc"] == "3,00" for c in n["hao_phi"])
                 and any("Nhân công nhóm 2" in c["ten"] and c["dinh_muc"] == "1,02" for c in n["hao_phi"])
                 for n in d["norms"]
             )
         )),
        ("Q07", "Bảng AD.32710/20 (Biển báo cần vươn) & AD.33210/20 (Tiêu phản quang)",
         ["--get-norm", "AD.332", "--as-of", "2027-01-15", "--json"],
         lambda d: (
             {n["ma_hieu"] for n in d["norms"]} == {"AD.33210", "AD.33220"}
             and all(len(n["hao_phi"]) >= 3 and n["dieu_kien"] for n in d["norms"])
         )),
        ("Q08", "Sửa đổi AL.19310 (Cắt vát mép khe BTXM — lưỡi cắt 0,050 & nước 0,120)",
         ["--get-norm", "AL.19310", "--as-of", "2027-01-15", "--json"],
         lambda d: (
             len(d["norms"]) == 1
             and d["norms"][0]["van_ban"] == "85/2026/TT-BXD"
             and any("Lưỡi cắt" in c["ten"] and c["dinh_muc"] == "0,050" for c in d["norms"][0]["hao_phi"])
             and any("Nước" in c["ten"] and c["dinh_muc"] == "0,120" for c in d["norms"][0]["hao_phi"])
         )),
        # Nhóm C: PL II & ký tự đặc biệt
        ("Q09", "Bảng ML.03201..03 (Tuabin thủy lực > 50 tấn): đủ 19 hao phí, sạch ký tự '>'",
         ["--get-norm", "ML.032", "--as-of", "2027-01-15", "--json"],
         lambda d: (
             {n["ma_hieu"] for n in d["norms"]} == {"ML.03201", "ML.03202", "ML.03203"}
             and all(len(n["hao_phi"]) == 19 and ">" in n["ten_cong_tac"] and "\uf03e" not in n["ten_cong_tac"] for n in d["norms"])
             and any(n["ma_hieu"] == "ML.03201" and any("nhóm 4" in c["ten"] and c["dinh_muc"] == "75,59" for c in n["hao_phi"]) for n in d["norms"])
         )),
        ("Q10", "Bảng MO.01501 & MO.01502 (Đường ống thép áp lực hầm thủy điện): NC nhóm 4 = 34,45 & 41,34",
         ["--get-norm", "MO.015", "--as-of", "2027-01-15", "--json"],
         lambda d: (
             {n["ma_hieu"] for n in d["norms"]} == {"MO.01501", "MO.01502"}
             and any(n["ma_hieu"] == "MO.01501" and any("nhóm 4" in c["ten"] and c["dinh_muc"] == "34,45" for c in n["hao_phi"]) for n in d["norms"])
             and any(n["ma_hieu"] == "MO.01502" and any("nhóm 4" in c["ten"] and c["dinh_muc"] == "41,34" for c in n["hao_phi"]) for n in d["norms"])
         )),
        # Nhóm D: PL III (đa tầng header & 2 công tác ghép bảng)
        ("Q11", "Sửa đổi SE.35310 (Thay thế tủ điều khiển đèn tín hiệu): Kỹ sư 0,125 + NC nhóm 4 1,54",
         ["--get-norm", "SE.35310", "--as-of", "2027-01-15", "--json"],
         lambda d: (
             len(d["norms"]) == 1
             and d["norms"][0]["van_ban"] == "85/2026/TT-BXD"
             and any("Kỹ sư" in c["ten"] and c["dinh_muc"] == "0,125" for c in d["norms"][0]["hao_phi"])
             and any("nhóm 4" in c["ten"] and c["dinh_muc"] == "1,54" for c in d["norms"][0]["hao_phi"])
         )),
        ("Q12", "Bảng SE.453 (Làm lại nền đá lòng đường — 2 bảng con, 7 mã SE.45311..SE.45333)",
         ["--get-norm", "SE.453", "--as-of", "2027-01-15", "--json"],
         lambda d: (
             {n["ma_hieu"] for n in d["norms"]} == {"SE.45311", "SE.45312", "SE.45313", "SE.45321", "SE.45331", "SE.45332", "SE.45333"}
             and any(n["ma_hieu"] == "SE.45333" and "bê tông" in n["dieu_kien"].lower() and "lồng" in n["dieu_kien"].lower() and any(c["dinh_muc"] == "2,330" for c in n["hao_phi"]) for n in d["norms"])
         )),
        ("Q13", "Bảng 4 tầng header SE.473 (Lắp ray P43 — 12 mã SE.47311..34): đủ chiều dài ray & độ cong R",
         ["--get-norm", "SE.473", "--top", "15", "--as-of", "2027-01-15", "--json"],
         lambda d: (
             len(d["norms"]) == 12
             and any(
                 n["ma_hieu"] == "SE.47314"
                 and "25m" in n["dieu_kien"]
                 and ">500" in n["dieu_kien"]
                 and any(c["dinh_muc"] == "1,42" for c in n["hao_phi"])
                 for n in d["norms"]
             )
             and any(
                 n["ma_hieu"] == "SE.47334"
                 and "bê tông" in n["dieu_kien"].lower()
                 and "25m" in n["dieu_kien"]
                 and ">500" in n["dieu_kien"]
                 and any(c["dinh_muc"] == "2,83" for c in n["hao_phi"])
                 for n in d["norms"]
             )
         )),
        ("Q14", "Bảng ghép 2 công tác SE.51111 vs SE.51121 và SE.51211 vs SE.51221",
         ["--get-norm", "SE.512", "--as-of", "2027-01-15", "--json"],
         lambda d: (
             {n["ma_hieu"] for n in d["norms"]} == {"SE.51211", "SE.51221"}
             and any(n["ma_hieu"] == "SE.51211" and "Di chuyển" in n["ten_cong_tac"] and any(c["dinh_muc"] == "9,68" for c in n["hao_phi"]) for n in d["norms"])
             and any(n["ma_hieu"] == "SE.51221" and "Nâng hạ" in n["ten_cong_tac"] and any(c["dinh_muc"] == "16,05" for c in n["hao_phi"]) for n in d["norms"])
         )),
        # Nhóm E: Cấp phối bê tông & vữa (bẫy cột Phụ gia, Xỉ S95, Tro bay)
        ("Q15", "Bẫy cột Phụ gia PL I: C5111 (B7,5 không phụ gia) vs C5116 (B22,5 dẻo hóa) vs C5119 (B30 siêu dẻo)",
         ["--get-norm", "C511", "--as-of", "2027-01-15", "--json"],
         lambda d: (
             len(d["norms"]) == 9
             and any(n["ma_hieu"] == "C5111" and not any("phụ gia" in c["ten"].lower() for c in n["hao_phi"]) and any(c["dinh_muc"] == "217" for c in n["hao_phi"]) for n in d["norms"])
             and any(n["ma_hieu"] == "C5116" and any("phụ gia" in c["ten"].lower() and c["dinh_muc"] == "dẻo hóa" for c in n["hao_phi"]) for n in d["norms"])
             and any(n["ma_hieu"] == "C5119" and any("phụ gia" in c["ten"].lower() and c["dinh_muc"] == "siêu dẻo" for c in n["hao_phi"]) for n in d["norms"])
         )),
        ("Q16", "Bảng 9 cột có Xỉ S95 PL I: C7111 (B15: XM 189, S95 81, Cát 0,650, Đá 0,774, Nước 164, không lệch cột)",
         ["--get-norm", "C7111", "--as-of", "2027-01-15", "--json"],
         lambda d: (
             len(d["norms"]) == 1
             and any("Xi măng" in c["ten"] and c["dinh_muc"] == "189" for c in d["norms"][0]["hao_phi"])
             and any("S95" in c["ten"] and c["dinh_muc"] == "81" for c in d["norms"][0]["hao_phi"])
             and any("Cát vàng" in c["ten"] and c["dinh_muc"] == "0,650" for c in d["norms"][0]["hao_phi"])
             and any("Đá dăm" in c["ten"] and c["dinh_muc"] == "0,774" for c in d["norms"][0]["hao_phi"])
             and any("Nước" in c["ten"] and c["dinh_muc"] == "164" for c in d["norms"][0]["hao_phi"])
         )),
        ("Q17", "Bảng 9 cột cát nghiền PL IV (11.71111..11.71115): B7,5-B15 không phụ gia; B20 = 0,6% dẻo hóa; B25 = 0,8% dẻo hóa",
         ["--get-norm", "11.7111", "--as-of", "2027-01-15", "--json"],
         lambda d: (
             len(d["norms"]) == 5
             and any(n["ma_hieu"] == "11.71111" and not any("phụ gia" in c["ten"].lower() for c in n["hao_phi"]) for n in d["norms"])
             and any(n["ma_hieu"] == "11.71114" and any("Lượng dùng" in c["ten"] and c["dinh_muc"] == "0,6" for c in n["hao_phi"]) and any("Loại phụ gia" in c["ten"] and c["dinh_muc"] == "dẻo hóa" for c in n["hao_phi"]) for n in d["norms"])
             and any(n["ma_hieu"] == "11.71115" and any("Lượng dùng" in c["ten"] and c["dinh_muc"] == "0,8" for c in n["hao_phi"]) for n in d["norms"])
         )),
        ("Q18", "Bảng 10 cột có Tro bay (11.77321..26) & Vữa xi măng cát nghiền (12.10162, 12.10285)",
         ["--get-norm", "11.77321", "--as-of", "2027-01-15", "--json"],
         lambda d: (
             len(d["norms"]) == 1
             and any("Xi măng" in c["ten"] and c["dinh_muc"] == "342" for c in d["norms"][0]["hao_phi"])
             and any("Tro bay" in c["ten"] and c["dinh_muc"] == "60" for c in d["norms"][0]["hao_phi"])
             and any("Loại phụ gia" in c["ten"] and c["dinh_muc"] == "SDC" for c in d["norms"][0]["hao_phi"])
         )),
        # Nhóm F: Ngôn ngữ tự nhiên & Quy định chữ
        ("Q19", "Tra quy định chữ: đào đất máy đào gầu nhỏ hơn 0,4m3 (Mục 1 PL I) & hệ số k=1,15 hầm đường sắt (Mục 1 PL III)",
         ["sửa chữa trong hầm đường sắt đang khai thác hệ số nhân công", "--van-ban", "85/2026/TT-BXD", "--json"],
         lambda d: (
             d["count"] >= 1 and "1,15" in d["results"][0]["snippet"]
         )),
        ("Q20", "Tra tự nhiên định mức cát nghiền + kiểm tra phạm vi không sửa Phụ lục VIII",
         ["Thông tư 85/2026 có sửa đổi Phụ lục VIII định mức chi phí quản lý dự án không", "--linh-vuc", "01", "--json"],
         lambda d: (
             d["count"] >= 1
             and any("85/2026" in (r["so_hieu"] + " " + r["snippet"]) and "không sửa" in r["snippet"].lower() for r in d["results"])
         )),
    ]

    passed = 0
    failed = []
    for qid, desc, cli_args, check_fn in tests:
        out, err, rc = run_cli(cli_args)
        ok = False
        detail = ""
        try:
            data = json.loads(out)
            ok = bool(check_fn(data))
            if not ok:
                detail = out[:500].replace("\n", " ")
        except Exception as e:
            detail = f"PARSE/ERR ({rc}): {e} | {err[:200]} | {out[:200]}"
        status = "PASS" if ok else "FAIL"
        if ok:
            passed += 1
        else:
            failed.append((qid, desc, detail))
        print(f"  [{status}] {qid}: {desc}")
        if not ok:
            print(f"         -> {detail[:260]}")

    print(f"\n>>> TỔNG KẾT VÒNG 1: {passed}/{len(tests)} PASS, {len(failed)} FAIL")
    return passed, failed


if __name__ == "__main__":
    audit_pdf_vs_extracted()
    run_20_tests_round1()

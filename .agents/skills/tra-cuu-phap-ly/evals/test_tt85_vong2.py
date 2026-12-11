#!/usr/bin/env python3
"""
Kiểm thử Vòng 2 (Sau khi khắc phục 3 điểm từ Vòng 1):
25 câu hỏi toàn diện phủ 100% 4 Phụ lục, các bảng dễ sai nhất (4 tầng header, dấu '-',
2 công tác ghép bảng, cột Phụ gia/Xỉ S95/Tro bay, cát nghiền), hiệu lực tự động trước/sau 15/01/2027,
trích dẫn chuẩn NĐ 30 (Rule 12), và kiểm định sức khỏe Vault cuối cùng.
"""
import json
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

HERE = Path(__file__).resolve()
VAULT = HERE.parents[4] if (HERE.parents[4] / "00_Home.md").is_file() else Path(r"H:\My Drive\2. Obsidian Vault")
SEARCH_PY = VAULT / ".agents" / "skills" / "tra-cuu-phap-ly" / "scripts" / "obsidian_legal_search.py"
DOCTOR_PY = VAULT / ".agents" / "skills" / "tra-cuu-phap-ly" / "scripts" / "vault_doctor.py"


def run_cli(args, script=SEARCH_PY):
    res = subprocess.run([sys.executable, str(script)] + args, capture_output=True, text=True, encoding="utf-8")
    return res.stdout, res.stderr, res.returncode


def main():
    tests = [
        # --- A. Xác minh lại 3 lỗi đã khắc phục ở Vòng 1 ---
        ("R2-01", "[Fix V1] Prefix 3 số C511 trả đủ 9 mã C5111..C5119 & đúng Phụ gia (B7,5 trống, B22,5 dẻo hóa, B30 siêu dẻo)",
         ["--get-norm", "C511", "--as-of", "2027-01-15", "--json"],
         lambda d: (
             len(d["norms"]) == 9
             and any(n["ma_hieu"] == "C5111" and not any("phụ gia" in c["ten"].lower() for c in n["hao_phi"]) for n in d["norms"])
             and any(n["ma_hieu"] == "C5116" and any("phụ gia" in c["ten"].lower() and c["dinh_muc"] == "dẻo hóa" for c in n["hao_phi"]) for n in d["norms"])
             and any(n["ma_hieu"] == "C5119" and any("phụ gia" in c["ten"].lower() and c["dinh_muc"] == "siêu dẻo" for c in n["hao_phi"]) for n in d["norms"])
         )),
        ("R2-02", "[Fix V1] AL.61110 đúng ngày 2027-01-15 tự động áp dụng TT 85 (Nhân công nhóm 1 = 5,5 công, thay thế TT 38)",
         ["--get-norm", "AL.61110", "--as-of", "2027-01-15", "--json"],
         lambda d: (
             len(d["norms"]) == 1
             and d["norms"][0]["van_ban"] == "85/2026/TT-BXD"
             and d["norms"][0].get("thay_the_phien_ban")
             and any(c["ten"] == "Nhân công nhóm 1" and c["dinh_muc"] == "5,5" for c in d["norms"][0]["hao_phi"])
         )),
        ("R2-03", "[Fix V1] Hợp nhất 2 tầng ML.032 sau 15/01/2027: ML.03201..03 dùng TT 85, ML.03204..06 giữ nguyên TT 38",
         ["--get-norm", "ML.032", "--as-of", "2027-01-15", "--json"],
         lambda d: (
             {n["ma_hieu"]: n["van_ban"] for n in d["norms"]} == {
                 "ML.03201": "85/2026/TT-BXD", "ML.03202": "85/2026/TT-BXD", "ML.03203": "85/2026/TT-BXD",
                 "ML.03204": "38/2026/TT-BXD", "ML.03205": "38/2026/TT-BXD", "ML.03206": "38/2026/TT-BXD",
             }
         )),
        ("R2-04", "[Fix V1] Nhãn (Cát nghiền) hiển thị rõ trong nhom_cong_tac của nhóm 11.71xxx..11.77xxx & vữa 12.10162",
         ["--get-norm", "11.71115", "--as-of", "2027-01-15", "--json"],
         lambda d: (
             len(d["norms"]) == 1 and "cát nghiền" in d["norms"][0]["nhom_cong_tac"].lower()
         )),

        # --- B. Kiểm thử sâu bảng biểu mới ở Phụ lục I ---
        ("R2-05", "AD.32710 & AD.32720 (Biển báo cần vươn 10-20m2 & 20-30m2, trang 6)",
         ["--get-norm", "AD.327", "--as-of", "2027-01-15", "--json"],
         lambda d: (
             {n["ma_hieu"] for n in d["norms"]} == {"AD.32710", "AD.32720"}
             and any(n["ma_hieu"] == "AD.32710" and "10m2≤S≤20m2" in n["dieu_kien"] for n in d["norms"])
             and any(n["ma_hieu"] == "AD.32720" and "20m2<S≤30m2" in n["dieu_kien"] for n in d["norms"])
         )),
        ("R2-06", "AD.34410 (Dải phân cách mềm cột cao su, ĐVT 1 cột, trang 8)",
         ["--get-norm", "AD.34410", "--as-of", "2027-01-15", "--json"],
         lambda d: (
             len(d["norms"]) == 1
             and d["norms"][0]["don_vi_tinh"] == "1 cột"
             and any("Cột cao su" in c["ten"] for c in d["norms"][0]["hao_phi"])
         )),
        ("R2-07", "AF.88410 trước vs sau 15/01/2027 (Ván khuôn hệ treo đỡ dầm đúc hẫng, trang 9)",
         ["--get-norm", "AF.88410", "--as-of", "2026-12-15", "--json"],
         lambda d: (
             len(d["norms"]) == 1
             and d["norms"][0]["van_ban"] == "38/2026/TT-BXD"
             and "phien_ban_sap_ap_dung" in d["norms"][0]
             and any("Thép hình" in c["ten"] and c["dinh_muc"] == "3,683" for c in d["norms"][0]["phien_ban_sap_ap_dung"]["hao_phi"])
         )),
        ("R2-08", "AL.61220 (Dàn giáo trong mỗi 1,2m tăng thêm — không lọt dấu '-', chỉ có Giáo thép 2,12 kg & NC nhóm 1 0,96)",
         ["--get-norm", "AL.61220", "--as-of", "2027-01-15", "--json"],
         lambda d: (
             len(d["norms"]) == 1
             and len(d["norms"][0]["hao_phi"]) == 2
             and any(c["ten"] == "Giáo thép" and c["dinh_muc"] == "2,12" for c in d["norms"][0]["hao_phi"])
             and any(c["ten"] == "Nhân công nhóm 1" and c["dinh_muc"] == "0,96" for c in d["norms"][0]["hao_phi"])
         )),
        ("R2-09", "C6548 & C6549 (Trang 25, cấp phối PCB40/PC40 độ sụt 14÷17cm, đá Dmax 70mm: B35 siêu dẻo, B40 SDC)",
         ["--get-norm", "C654", "--as-of", "2027-01-15", "--json"],
         lambda d: (
             any(n["ma_hieu"] == "C6548" and "14 ÷ 17" in n["nhom_cong_tac"] and any("Phụ gia" in c["ten"] and c["dinh_muc"] == "siêu dẻo" for c in n["hao_phi"]) for n in d["norms"])
             and any(n["ma_hieu"] == "C6549" and any("Phụ gia" in c["ten"] and c["dinh_muc"] == "SDC" for c in n["hao_phi"]) for n in d["norms"])
         )),
        ("R2-10", "C7143 (Trang 27, cuối PL I: Xỉ S95, độ sụt 19 ± 1 cm)",
         ["--get-norm", "C7143", "--as-of", "2027-01-15", "--json"],
         lambda d: (
             len(d["norms"]) == 1
             and "19 ± 1" in d["norms"][0]["nhom_cong_tac"]
             and any("S95" in c["ten"] for c in d["norms"][0]["hao_phi"])
         )),

        # --- C. Kiểm thử sâu bảng biểu Phụ lục II & III ---
        ("R2-11", "SE.35410 trước (TT 38) vs sau 15/01/2027 (TT 85: Thay thế vỏ tủ đèn tín hiệu, ĐVT 1 vỏ tủ)",
         ["--get-norm", "SE.35410", "--as-of", "2027-01-15", "--json"],
         lambda d: (
             len(d["norms"]) == 1
             and d["norms"][0]["van_ban"] == "85/2026/TT-BXD"
             and d["norms"][0]["don_vi_tinh"] == "1 vỏ tủ"
             and d["norms"][0].get("thay_the_phien_ban")
         )),
        ("R2-12", "SE.44441..44443 (Tháo dỡ ghi 3 khổ đường) & SE.44451 (Thay ray hộ luân ghi)",
         ["--get-norm", "SE.444", "--as-of", "2027-01-15", "--json"],
         lambda d: (
             {"SE.44441", "SE.44442", "SE.44443", "SE.44451"}.issubset({n["ma_hieu"] for n in d["norms"]})
         )),
        ("R2-13", "SE.471 (Tháo ray 10m ray & tháo tà vẹt 1 cái — đủ 10 mã SE.47111..47142)",
         ["--get-norm", "SE.471", "--top", "15", "--as-of", "2027-01-15", "--json"],
         lambda d: (
             len(d["norms"]) == 10
             and any(n["ma_hieu"] == "SE.47111" and n["don_vi_tinh"] == "10m ray" for n in d["norms"])
             and any(n["ma_hieu"] == "SE.47142" and n["don_vi_tinh"] == "1 cái" for n in d["norms"])
         )),
        ("R2-14", "SE.51111 vs SE.51121 (Lắp mới vs Tháo dỡ hệ mặt cầu — không lẫn cột dấu '-', SE.51121 chỉ có 3 hao phí)",
         ["--get-norm", "SE.511", "--as-of", "2027-01-15", "--json"],
         lambda d: (
             {n["ma_hieu"] for n in d["norms"]} == {"SE.51111", "SE.51121"}
             and any(n["ma_hieu"] == "SE.51111" and "Lắp mới" in n["ten_cong_tac"] and len(n["hao_phi"]) >= 10 for n in d["norms"])
             and any(n["ma_hieu"] == "SE.51121" and "Tháo dỡ" in n["ten_cong_tac"] and len(n["hao_phi"]) == 3 and any(c["dinh_muc"] == "2,74" for c in n["hao_phi"]) for n in d["norms"])
         )),
        ("R2-15", "SE.53111 (Đắp bao tải đất cát: đất 1,22 m3, bao tải 24,0 cái, VL khác 1%, NC 1,26 công)",
         ["--get-norm", "SE.53111", "--as-of", "2027-01-15", "--json"],
         lambda d: (
             len(d["norms"]) == 1
             and len(d["norms"][0]["hao_phi"]) == 4
             and any("1,22" == c["dinh_muc"] for c in d["norms"][0]["hao_phi"])
             and any("24,0" == c["dinh_muc"] for c in d["norms"][0]["hao_phi"])
             and any("1,26" == c["dinh_muc"] for c in d["norms"][0]["hao_phi"])
         )),

        # --- D. Kiểm thử sâu bảng biểu Phụ lục IV (740 mã) ---
        ("R2-16", "11.14179 (Trang 50, continuation table PL IV: Đá Dmax 70mm, B30, XM 416, phụ gia dẻo hóa)",
         ["--get-norm", "11.14179", "--as-of", "2027-01-15", "--json"],
         lambda d: (
             len(d["norms"]) == 1
             and any("Xi măng" in c["ten"] and c["dinh_muc"] == "416" for c in d["norms"][0]["hao_phi"])
             and any("Phụ gia" in c["ten"] and c["dinh_muc"] == "dẻo hóa" for c in d["norms"][0]["hao_phi"])
         )),
        ("R2-17", "11.75326 (Trang 79, bảng 10 cột PC50 + Xỉ lò cao S95 + Cát nghiền: B60, XM 398, S95 171, Cát 0,452, PG 1% SDC)",
         ["--get-norm", "11.75326", "--as-of", "2027-01-15", "--json"],
         lambda d: (
             len(d["norms"]) == 1
             and any("Xi măng" in c["ten"] and c["dinh_muc"] == "398" for c in d["norms"][0]["hao_phi"])
             and any("S95" in c["ten"] and c["dinh_muc"] == "171" for c in d["norms"][0]["hao_phi"])
             and any("Cát nghiền" in c["ten"] and c["dinh_muc"] == "0,452" for c in d["norms"][0]["hao_phi"])
             and any("Loại phụ gia" in c["ten"] and c["dinh_muc"] == "SDC" for c in d["norms"][0]["hao_phi"])
         )),
        ("R2-18", "11.76111 (Trang 79, bảng 10 cột PCB40 + Tro bay + Cát nghiền: B25, XM 311, Tro bay 55, PG 0,8% siêu dẻo)",
         ["--get-norm", "11.76111", "--as-of", "2027-01-15", "--json"],
         lambda d: (
             len(d["norms"]) == 1
             and any("Xi măng" in c["ten"] and c["dinh_muc"] == "311" for c in d["norms"][0]["hao_phi"])
             and any("Tro bay" in c["ten"] and c["dinh_muc"] == "55" for c in d["norms"][0]["hao_phi"])
             and any("Lượng dùng" in c["ten"] and c["dinh_muc"] == "0,8" for c in d["norms"][0]["hao_phi"])
             and any("Loại phụ gia" in c["ten"] and c["dinh_muc"] == "siêu dẻo" for c in d["norms"][0]["hao_phi"])
         )),
        ("R2-19", "12.10166 (Trang 83, Vữa xi măng cát nghiền PCB 30 Mác 125: XM 386, Cát 1,06, Nước 292)",
         ["--get-norm", "12.10166", "--as-of", "2027-01-15", "--json"],
         lambda d: (
             len(d["norms"]) == 1
             and "PCB 30" in d["norms"][0]["nhom_cong_tac"]
             and any("Xi măng" in c["ten"] and c["dinh_muc"] == "386" for c in d["norms"][0]["hao_phi"])
             and any("Cát nghiền" in c["ten"] and c["dinh_muc"] == "1,06" for c in d["norms"][0]["hao_phi"])
             and any("Nước" in c["ten"] and c["dinh_muc"] == "292" for c in d["norms"][0]["hao_phi"])
         )),
        ("R2-20", "12.10285 (Trang 84, mã cuối cùng của TT 85: Vữa XM cát nghiền PC40/PCB40 Mác 100: XM 330, Cát 1,02, Nước 330)",
         ["--get-norm", "12.10285", "--as-of", "2027-01-15", "--json"],
         lambda d: (
             len(d["norms"]) == 1
             and "PC 40" in d["norms"][0]["nhom_cong_tac"]
             and any("Xi măng" in c["ten"] and c["dinh_muc"] == "330" for c in d["norms"][0]["hao_phi"])
             and any("Cát nghiền" in c["ten"] and c["dinh_muc"] == "1,02" for c in d["norms"][0]["hao_phi"])
             and any("Nước" in c["ten"] and c["dinh_muc"] == "330" for c in d["norms"][0]["hao_phi"])
         )),

        # --- E. Kiểm thử hiệu lực tự động, văn bản thuần chữ & trích dẫn NĐ 30 ---
        ("R2-21", "Tra TT 85 ĐÚNG ngày hiệu lực (2027-01-15): KHÔNG còn cảnh báo 'CHƯA CÓ HIỆU LỰC' hay 'Sắp có hiệu lực'",
         ["Điều 2 Thông tư 85/2026 hiệu lực", "--van-ban", "85/2026/TT-BXD", "--as-of", "2027-01-15", "--json"],
         lambda d: (
             d["count"] >= 1
             and not any("CHƯA CÓ HIỆU LỰC" in w or "Sắp có hiệu lực" in w for w in d["results"][0]["warnings"])
         )),
        ("R2-22", "Tra TT 38 SAU mốc 15/01/2027 (--as-of 2027-02-01): tự động bật cảnh báo MỐC 15/01/2027 TT 85 đã có hiệu lực",
         ["định mức dự toán xây dựng công trình", "--van-ban", "38/2026/TT-BXD", "--as-of", "2027-02-01", "--json"],
         lambda d: (
             d["count"] >= 1
             and any("MỐC 15/01/2027" in w for r in d["results"] for w in r["warnings"])
         )),
        ("R2-23", "Tra quy định văn bản PL I: đào đất máy đào gầu nhỏ hơn 0,4m3 (Mục 1) & bê tông chống thấm tăng xi măng 5% cát 12% (Mục 13)",
         ["đào đất bằng máy đào có dung tích gầu nhỏ hơn 0,4m3", "--van-ban", "85/2026/TT-BXD", "--json"],
         lambda d: (
             d["count"] >= 1 and "0,4m3" in d["results"][0]["snippet"]
         )),
        ("R2-24", "Tra tự nhiên từ khóa định mức: '--get-norm \"cọc xi măng đất RAS\"' với --as-of 2027-01-15",
         ["--get-norm", "cọc xi măng đất RAS", "--as-of", "2027-01-15", "--json"],
         lambda d: (
             len(d["norms"]) >= 1 and d["norms"][0]["ma_hieu"] == "AC.43210"
         )),
        ("R2-25", "Xuất dòng 'Căn cứ...' chuẩn NĐ 30 & Rule 12 cho 85/2026/TT-BXD (100% nguyên văn trích yếu)",
         ["--format-citation", "85/2026/TT-BXD"],
         "RAW_CHECK"),
    ]

    passed = 0
    failed = []
    for qid, desc, cli_args, check_fn in tests:
        out, err, rc = run_cli(cli_args)
        ok = False
        detail = ""
        if check_fn == "RAW_CHECK":
            expected = (
                "Căn cứ Thông tư số 85/2026/TT-BXD ngày 30 tháng 11 năm 2026 của Bộ trưởng Bộ Xây dựng "
                "sửa đổi, bổ sung một số định mức ban hành kèm theo Thông tư số 38/2026/TT-BXD "
                "ngày 26 tháng 6 năm 2026 của Bộ trưởng Bộ Xây dựng ban hành định mức xây dựng;"
            )
            ok = expected in out
            if not ok:
                detail = out[:400].replace("\n", " ")
        else:
            try:
                data = json.loads(out)
                ok = bool(check_fn(data))
                if not ok:
                    detail = out[:400].replace("\n", " ")
            except Exception as e:
                detail = f"ERR ({rc}): {e} | {err[:200]}"
        status = "PASS" if ok else "FAIL"
        if ok:
            passed += 1
        else:
            failed.append((qid, desc, detail))
        print(f"  [{status}] {qid}: {desc}")
        if not ok:
            print(f"         -> {detail[:260]}")

    print(f"\n>>> TỔNG KẾT VÒNG 2: {passed}/{len(tests)} PASS, {len(failed)} FAIL")

    print("\n=== CHẠY VAULT_DOCTOR XÁC MINH CUỐI ===")
    doc_out, doc_err, _ = run_cli([], script=DOCTOR_PY)
    doc_rep = json.loads(doc_out)
    print(json.dumps({
        "status": doc_rep["status"],
        "total_legal_cards": doc_rep["total_legal_cards"],
        "broken_note_links": len(doc_rep["broken_note_links"]),
        "broken_block_links": len(doc_rep["broken_block_links"]),
        "duplicate_block_ids": len(doc_rep["duplicate_block_ids"]),
        "orphan_notes": len(doc_rep["orphan_notes"]),
        "index_uncovered_text": len(doc_rep["index_uncovered_text"]),
        "norms_tt38_db": doc_rep["norms_tt38_db"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

---
title: "LLM Wiki – Nhật ký Ingest & Provenance"
type: log
status: active
created: 2026-12-16
updated: 2026-12-16
loai_ghi_chu: wiki-log
ngay_cap_nhat: 2026-12-16
tags:
  - phap-ly
  - wiki
  - wiki/log
---

# Nhật ký Ingest (`wiki-ingest`)

## 2026-12-16 (bổ sung) – Bổ sung NĐ 67/2023/NĐ-CP về bảo hiểm bắt buộc

- **[[Nghi-dinh-67-2023-ND-CP-Quy-dinh-ve-bao-hiem-bat-buoc-trach-nhiem-dan-su-cua-chu-xe-co|NĐ 67/2023/NĐ-CP]]:** bản trên Drive và cổng Chính phủ chỉ là ảnh scan, nên lấy toàn văn từ Cơ sở dữ liệu quốc gia về pháp luật (vbpl.vn), chuyển qua Word rồi làm sạch bằng lamsach (78 Điều, Phụ lục I–X, đạt 2/2).
- **Đối chiếu bản scan:** bảng phí Phụ lục I–VII khớp ảnh trang; sửa các lỗi gõ của bản vbpl theo bản scan (tiêu đề Điều 28, 40, 45, 52; "số chỗ", "Tổn thất", "nấm mốc"; ký hiệu điểm đ), e) tại Điều 10, 20, 25, 27, 43, 56, 60; dấu chấm phẩy dòng căn cứ; "Các bộ" ở Nơi nhận).
- Ghi chú hiệu lực: đã được sửa đổi, bổ sung, bãi bỏ một số điều bởi Điều 44 NĐ 105/2025/NĐ-CP (thay Phụ lục II), Điều 44 này được sửa bởi Điều 28 NĐ 347/2026/NĐ-CP; thẻ là bản gốc. Gắn vào MOC 01, MOC 06; cẩm nang 06 trỏ về thẻ.

---

## 2026-12-16 (bổ sung) – Bổ sung NĐ 106/2025, NĐ 69/2026, NĐ 96/2026; đổi thêm liên kết ngoài về thẻ

- **Làm sạch và đưa vào `03_Tai_lieu_lam_sach` (lamsach, đạt 2/2):** [[Nghi-dinh-106-2025-ND-CP-Quy-dinh-xu-phat-vi-pham-hanh-chinh-trong-linh-vuc-phong-chay|NĐ 106/2025/NĐ-CP]] (PDF có lớp chữ; sửa điểm c khoản 1 Điều 10 bị dựng nhầm thành bảng, dòng số trang 60, tiêu đề Điều 38; giữ "mô trưởng" đúng bản gốc), [[Nghi-dinh-69-2026-ND-CP-Sua-doi-bo-sung-mot-so-dieu-cua-Nghi-dinh-so-106-2025-ND-CP-ngay|NĐ 69/2026/NĐ-CP]] (docx), [[Nghi-dinh-96-2026-ND-CP-Quy-dinh-chi-tiet-va-huong-dan-thi-hanh-mot-so-dieu-cua-Luat-Dau|NĐ 96/2026/NĐ-CP]] (docx; hiệu lực từ ngày ký 31/3/2026, Điều 11, 12 từ 01/7/2026). Gắn vào MOC 04, MOC 06.
- **Cẩm nang:** đổi thêm các liên kết ngoài sang thẻ đã có: TCVN 7568-14:2025, TCVN 13456:2022, QCVN 12:2014/BXD, 56/VBHN-VPQH, 98/VBHN-VPQH, 55/VBHN-BNNMT, VPSAS 17, VPSAS 24, QĐ 1074/QĐ-BXD, Mẫu 7B TT 79/2025, QĐ 81/2026, NĐ 106/2025, NĐ 69/2026, Điều 99 NĐ 96/2026.
- **Chưa làm:** NĐ 67/2023 chỉ có bản scan (179 trang, nhiều bảng phí), OCR vỡ cấu trúc, chưa đưa vào kho. Phụ lục I–V QĐ 821/QĐ-KTNN bổ sung sau.

---

## 2026-12-16 (bổ sung) – Khép kín kho: bỏ dẫn chiếu Drive/PDF trong cẩm nang

- **11 cẩm nang, danh mục tại `01_Cam_nang_va_Danh_muc`:** đổi toàn bộ 117 liên kết Google Drive (96 tệp PDF, 21 thư mục) thành liên kết tới thẻ toàn văn tương ứng trong kho hoặc MOC của nhánh; đổi các câu "Xem PDF và bản tra cứu trong cùng nhánh", "đã có trong Drive", "Mở PDF và biểu mẫu trên Drive" thành dẫn tới thẻ, MOC.
- **Liên kết cổng Chính phủ, Công báo:** 115 liên kết tới văn bản kho đã có thẻ được đổi thành liên kết thẻ. Giữ liên kết ngoài cho văn bản kho chưa có (TCVN tra tại VSQI, NĐ 67/2023, NĐ 106/2025, Luật 42/2026, QCVN 12:2014, QCVN 02:2020/BCA, QCVN 03:2023/BCA, dự thảo, văn bản địa phương lẻ) và nguồn xác thực Công báo.
- **Công cụ tra cứu:** đổi nhãn "NGUỒN OCR - CẦN ĐỐI CHIẾU PDF GỐC" thành "NGUỒN OCR – kiểm bản Công báo trước khi ký ban hành".
- Giữ trường `duong_dan_goc`, `ten_file_pdf` và dòng "PDF gốc (máy)" trên thẻ làm thông tin xuất xứ; không dùng để tra cứu.

---

## 2026-12-16 (bổ sung) – Sửa lỗi OCR Điều 1–17 Luật 59/2026/QH16

- **[[Luat-59-2026-QH16-Dieu-khoan-ap-dung-som-hieu-luc-chung-01-01-2027|Luật 59/2026/QH16]]:** OCR lại trang 1–17 bằng Tesseract, so từng từ với thẻ, xem ảnh trang ở chỗ nghi ngờ. Sửa chữ "chỉ" thành "chi" theo nghĩa (nhiệm vụ chi, bội chi, chi đầu tư…; giữ "chỉ được", "chỉ đạo"), chữ lặp và dính chữ, QUỐC HỌI → QUỐC HỘI, khần → khẩn, điều chinh → điều chỉnh, Kết dự/kết du → Kết dư và các lỗi chính tả khác.
- **Cấu trúc:** tách 3 khoản Điều 2 (`^d2-k1`…`^d2-k3`), tách tiêu đề Điều 6, đổi ID điểm khoản 1 Điều 6 thành `^d6-k1-x`, bổ sung `^d4-k8`, `^d4-k45`, `^d6-k1`, `^d15`; ghép 4 đoạn bị ngắt qua trang 6, 9, 10, 14.
- **Kiểm tra 2 vòng (lamsach, phần Điều 1–17):** vòng 1 đạt (giữ 99,9% số từ của lớp chữ trang 1–17, độ chính xác 99,5%, đủ số liệu); soát độc lập PASS. Cập nhật `do_tin_cay`.

---

## 2026-12-16 – Bổ sung toàn văn Điều 18–103 Luật Ngân sách nhà nước số 59/2026/QH16

- **[[Luat-59-2026-QH16-Dieu-khoan-ap-dung-som-hieu-luc-chung-01-01-2027|Luật 59/2026/QH16]]:** thẻ chỉ có Điều 1–18 (trang 1–17), phần sau là các mốc trang rỗng 18–100. Trang 18–99 của PDF tại `duong_dan_goc` là ảnh quét không có lớp chữ: dựng ảnh 300 dpi bằng PyMuPDF, OCR Tesseract (vie), sửa dấu, rồi đối chiếu ảnh từng trang. Bổ sung phần còn lại của Điều 18 và Điều 19–103, Chương III–XI, Mục 1–2 của Chương VII, dòng thông qua (khóa XVI, Kỳ họp thứ 2, ngày 21/11/2026) và chữ ký Chủ tịch Quốc hội Trần Thanh Mẫn. Bỏ mốc `%% trang 100 %%` (PDF chỉ có 99 trang). Tách tiêu đề Điều 18 khỏi khoản 1, sửa "TỎ CHỨC" thành "TỔ CHỨC" ở tiêu đề Chương II; bổ sung Chương III–XI vào mục lục; `so_dieu: 103`; cập nhật `do_tin_cay` và dòng Độ tin cậy.
- **Số liệu chốt theo ảnh trang (OCR đọc sai):** 15% và 85% tại điểm g khoản 2 Điều 36 (OCR: 13%, 8554); "từ 02 đơn vị hành chính cấp xã" tại Điều 75 (OCR: 07); "ngày 01 tháng 5", "ngày 10 tháng 7" tại khoản 3 Điều 91; "12 tháng" tại khoản 5 Điều 92; "Luật số 135/2025/QH15" tại khoản 3 Điều 100 (OCR: 35/2025); "01 tháng 01 năm 2027" tại khoản 1 Điều 100; "83/2015/QH13" tại khoản 3 Điều 102. Đoạn không đánh số (ví dụ các ý của điểm d khoản 1 Điều 47, khoản 1 Điều 96) giữ đúng như bản in, không gắn block ID; Điều 95 một đoạn dùng `^d95`.
- **Kiểm tra 2 vòng (lamsach):** vòng 1 đạt (giữ 99,5% số từ của nguồn, độ chính xác 98,6%, đủ số liệu sau khi sửa trong nguồn đối chiếu các số OCR thô đọc sai nêu trên và bỏ dòng quảng cáo của trang nguồn ở lớp chữ trang 1–17); soát độc lập vòng 2 đối chiếu ảnh trang: đạt (11 chỗ, 15 ảnh trang, không sai lệch; agent lamsach-reviewer không khởi chạy được do khai báo công cụ không hợp lệ nên dùng agent đa năng theo đúng quy trình soát của nó). Số Điều liên tục 1–103, 1.127 block ID không trùng.
- **Còn lại:** Điều 1–17 vẫn là lớp chữ OCR của bên thứ ba, còn lỗi chính tả (chữ "chi" bị nhận thành "chỉ", "QUỐC HỌI"), khoản 1–3 Điều 2 gộp một đoạn, tiêu đề Điều 6 dính vào nội dung, Điều 15 thiếu block ID; giữ thẻ `can-doi-chieu`.
- **Chỉ mục:** dựng lại chỉ mục tra cứu (322 tệp, 29.571 đoạn); `--get-article` trả đúng Điều 103; vault_doctor HEALTHY (0 liên kết hỏng, 0 block ID trùng).

---

## 2026-12-16 (bổ sung) – Sửa ngày ban hành thẻ VBHN 91/2026/VBHN-NĐ-BXD

- **[[91-2026-VBHN-BXD-Quan-ly-hoat-dong-xay-dung|VBHN 91/2026/VBHN-NĐ-BXD]]:** trường ngày ban hành đang để 2025-06-19 (lấy theo dòng gõ nhầm năm trong bản gốc). Sửa thành 2026-09-25 theo ngày ký ghi trên trang 1 bản PDF; sửa `nam` và thẻ năm thành 2026.
- **Lỗi gõ năm trong bản gốc:** phần đầu văn bản hợp nhất ghi "Nghị định số 217/2026/NĐ-CP ngày 19 tháng 6 năm 2025"; đúng là 19/6/2026 (các phụ lục cùng văn bản và VBHN 89/2026 ghi đúng). Giữ nguyên văn trong thân thẻ, ghi chú vào `do_tin_cay` và callout thông tin.

---

## 2026-12-16 – Bổ sung phần thiếu NĐ 186/2025/NĐ-CP và QĐ 821/QĐ-KTNN

- **[[ND-186-2025-ND-CP-kem-phu-luc|NĐ 186/2025/NĐ-CP]]:** thẻ dừng ở khoản 5 Điều 64 vì bản Công báo dùng làm thẻ chỉ là số đầu (phần sau ghi "Xem tiếp Công báo số 963 + 964"). PDF bản quét 139 trang tại `duong_dan_goc` có đủ toàn văn: tách trang 82–139, OCR Tesseract, sửa theo ảnh từng trang. Bổ sung Chương IV–XV (Điều 65–114), nơi nhận, chữ ký (TM. Chính phủ, KT. Thủ tướng, Phó Thủ tướng Hồ Đức Phớc) và Phụ lục 9 mẫu biểu (Mẫu số 01/TSC-XLTS đến 08b/TSC-QSDĐ). Bỏ trang bìa sau của Công báo. Điền `ngay_hieu_luc: 2025-07-01` (khoản 1 Điều 114), `so_dieu: 114`; cập nhật `do_tin_cay`, dòng Hiệu lực/Chuyển tiếp (bãi bỏ NĐ 151/2017, 114/2024, 50/2025, khoản 2 Điều 14 NĐ 125/2025, Điều 3 NĐ 127/2025) và mục lục Chương IV–XV, Phụ lục.
- **Kiểm tra 2 vòng (lamsach) NĐ 186:** vòng 1 đạt (giữ 97,3% từ nguồn, độ chính xác 97,9%, đủ số liệu sau khi sửa 4 số hiệu OCR đọc sai trong nguồn theo ảnh: 30% tại khoản 2 Điều 90, 02/TSC-BBGN hai chỗ, 08a/TSC-QSDĐ); soát độc lập đối chiếu 21 trang ảnh đạt; vòng 2 đạt. Các chỗ trông như lỗi nhưng đúng nguyên văn bản quét được giữ nguyên (ví dụ "khoản 6 Điều 91" tại điểm c khoản 4 Điều 92, "mua sắp tập trung" tại khoản 3 Điều 78, "tính trừ vào vào giá gói thầu" tại khoản 3 Điều 94).
- **[[QD-821-2026-QD-KTNN-Kiem-toan-du-an-DTXD|QĐ 821/QĐ-KTNN]]:** bổ sung phần thân Quyết định từ PDF Phần 1 (bản quét sao y 1 trang): căn cứ, Điều 1–3 (block ID `^qd-d1` đến `^qd-d3`), nơi nhận, chữ ký Phó Tổng Kiểm toán nhà nước Trần Minh Khương. Điền `ngay_hieu_luc: 2026-07-13` (Điều 2: hiệu lực từ ngày ký, thay thế Quyết định số 47/QĐ-KTNN ngày 14/01/2021); kiểm tra 2 vòng đạt.
- **Còn thiếu:** nội dung Phụ lục I–V (tham khảo một số sai sót) kèm Hướng dẫn của QĐ 821. PDF Phần 2 chỉ có danh mục tên 5 phụ lục; trang văn bản trên Cổng TTĐT Kiểm toán nhà nước chỉ đính kèm 2 tệp (Quyết định, Hướng dẫn). Đã ghi rõ trong `do_tin_cay` và callout cảnh báo trên thẻ; cần xin bản Phụ lục I–V từ Kiểm toán nhà nước.
- **Chỉ mục:** dựng lại chỉ mục tra cứu (322 tệp, 29.463 đoạn); `--get-article` trả đúng Điều 114 NĐ 186 và Điều 2 QĐ 821; vault_doctor HEALTHY (0 liên kết hỏng, 0 block ID trùng).

---

## 2026-12-15 (bổ sung) – Đối chiếu dấu so sánh trong phụ lục QĐ 81/2026/QĐ-UBND

- **Phạm vi:** [[QD 81-2026-QD-UBND TP.HCM - Quy che kien truc do thi - du 31 phu luc - ban gop Cong bao|QĐ 81/2026/QĐ-UBND]], phần phụ lục (trang 71–928). Liệt kê mọi dấu <, > đứng cạnh số hoặc cạnh "lộ giới" (288 vị trí trên 100 trang, kèm dấu đầu của các cặp dạng "9m < L < 16m"), dựng ảnh trang PDF Công báo bằng PyMuPDF và xem từng dấu; các dấu giữ nguyên là > hoặc < được xem lại ở độ phóng lớn.
- **Sửa 152 dấu bị nhận thành >, <** (87 dấu ≥, 65 dấu ≤) tại trang 147–153 (chiều cao, diện tích, lộ giới, bảng mật độ xây dựng), 648, 668, 683–692 (Bảng 1, 2, 3, 5, 7: tầng cao, cao độ chuẩn, độ vươn ban công, vạt góc, lộ giới hẻm), 766, 776, 785, 789, 815–827, 844–847, 856, 860, 873–874, 880–888, 900–905, 923, 925.
- **Số liệu trong các bảng có dấu so sánh:** đổi "^", "+" thành "÷" (trang 827, 873, 885, 902); sửa số đo góc 450, 900, 1350 thành 45°, 90°, 135° (Bảng 4 trang 690) và 600 thành 60° (trang 900); bổ sung ô "3" cuối cột Số tầng tối đa (Bảng 1 trang 684), ô tiêu đề "22 ÷<28" (trang 885), "19 ÷<22" và "22 ÷<28" (Bảng 2 trang 902); sửa "ỡ" thành 6 và "L< 0" thành "L< 6" (trang 845), "í 2", "Z0", "1.4" thành 12, 20, 1,4 (trang 847). "Góc vát 450" ở trang 845 giữ nguyên vì bản gốc in như vậy.
- **Giữ nguyên:** các dấu >, < đúng bản gốc (như "hẻm < 4,0m", "diện tích > 3.000m2", "<90cm", ">80m", "> 10m … > 15m" trang 855, "L < 3,5", "lộ giới > 19m", "< 12m" trang 892) và nhãn trong hình vẽ (">= 1m", "16m > L >= 6m", "4M ≤ L ≤ 6M", ">1000").
- **Chưa đối chiếu:** các số liệu khác của phụ lục ngoài các bảng nêu trên, nên giữ thẻ `can-doi-chieu`; cập nhật `do_tin_cay` và dòng Độ tin cậy ghi rõ phạm vi đã kiểm. Block ID giữ nguyên (611).
- **Chỉ mục:** dựng lại `legal_fts_v2.sqlite`.

---

## 2026-12-15 – Khám sức khỏe kho, bổ sung siêu dữ liệu, đối chiếu OCR

- **Khám sức khỏe:** vault_doctor đạt (0 liên kết hỏng, 0 block ID trùng); trình lint wiki 0 liên kết chết, 0 trang mồ côi.
- **Siêu dữ liệu (54 thẻ):** bổ sung ngày hiệu lực, ngày ban hành, trích yếu nguyên văn. Bản tra cứu và phụ lục của TT 37/2026, TT 38/2026, NĐ 212/2026, NĐ 85/2025 kế thừa từ thẻ gốc; điền mới cho QCVN 07:2023 (Tập 1–2), QCVN 02:2022, QCVN 18:2021, NQ 54/2026/NQ-HĐND, QĐ 44/2026/QĐ-UBND, QĐ 1676, VPSAS 24, Luật 72/2025 và trích yếu cho các thẻ VBHN, nghị định, nghị quyết còn thiếu. Sửa cơ quan ban hành 04/VBHN-BGDĐT thành Bộ Giáo dục và Đào tạo.
- **QĐ 109/2026/QĐ-UBND:** ghi rõ thẻ ở nhánh 08 là bản chính; bản làm sạch giữ để đối chiếu (nội dung điều khoản trùng khớp).
- **Đối chiếu OCR** (nhận dạng lại độc lập bằng Tesseract, xem ảnh trang ở mọi chỗ lệch có chữ số):
  - Đạt, bỏ thẻ `can-doi-chieu`: [[QD-258-2023-QD-TTg-Lo-trinh-ap-dung-BIM|QĐ 258/2023/QĐ-TTg]], [[NQ-46-2026-QH16-CTMTQG-van-hoa-xa-hoi-nong-thon-dan-toc-mien-nui-2026-2035|NQ 46/2026/QH16]], [[QD-2597-2025-QD-TTg-De-an-chuyen-doi-so-xay-dung-ket-cau-ha-tang|QĐ 2597/2025/QĐ-TTg]] (kể cả 6 trang bảng Phụ lục).
  - [[QD 81-2026-QD-UBND TP.HCM - Quy che kien truc do thi - du 31 phu luc - ban gop Cong bao|QĐ 81/2026/QĐ-UBND]], phần Quyết định và Quy chế (trang 1–70): bổ sung tiêu đề Điều 23 (trước bị dính vào điểm b khoản 4 Điều 22; block ID đổi từ `p1-d22-…-r2` sang `p1-d23-…`); sửa 19 dấu ≥, ≤ bị nhận thành >, < tại khoản 18, 27 Điều 3, Bảng 15-1, 15-3, 15-4, 15-5, Điều 18, Điều 19. 31 phụ lục chưa đối chiếu, giữ thẻ `can-doi-chieu`.
  - [[Luat-59-2026-QH16-Dieu-khoan-ap-dung-som-hieu-luc-chung-01-01-2027|Luật 59/2026/QH16]]: Điều 1–18 khớp; bổ sung ngày thông qua 21/11/2026 và trích yếu "Luật Ngân sách nhà nước". Thẻ còn thiếu Điều 19–103 (trang 18–99 của PDF), giữ thẻ `can-doi-chieu`.
  - TCVN 14177-1:2024: nguồn là bản Word không chính thức, chưa có bản gốc để đối chiếu, giữ nguyên.
- **Dọn dẹp:** chuyển chỉ mục FTS cũ (v1, khoảng 161 MB) và thư mục sao lưu `backup_tt38_md_20261210` vào Thùng rác; xóa 194 tệp `desktop.ini` do Google Drive tạo trong `.git`.
- **Chỉ mục:** dựng lại toàn bộ `legal_fts_v2.sqlite`.

---

## 2026-12-14 (bổ sung) – Gắn 17 thẻ làm sạch vào MOC

- MOC 01: QCVN 12:2014/BXD, TCVN 9206:2012.
- MOC 05 (liên kết chéo) và MOC 11: NĐ 63/2019/NĐ-CP, NĐ 55/2026/NĐ-CP.
- MOC 06: TCVN 7568-14:2025, TCVN 7435-1:2004, TCVN 13456:2022.
- MOC 08: 7 tiêu chuẩn đường (TCVN 4054, 9436, 10380, 13592; TCCS 37, 38, 39) và bản làm sạch QĐ 109/2026/QĐ-UBND.
- MOC 09: QCVN 26:2025/BCT, 11 TCN-18-2006.
- Ghi chú: QĐ 109/2026 hiện có 2 bản (thẻ pháp lý ở nhánh 08 và bản trong `03_Tai_lieu_lam_sach`), cùng nguồn DOCX.

---

## 2026-12-14 (chiều) – Bổ sung 5 nghị định phân cấp/VLXD, chuẩn hóa NFC, alias VBHN, sửa OCR

- **Văn bản mới (DOC Công báo, có ID khoản/điểm):**
  - [[ND-140-2025-Phan-dinh-tham-quyen-CQDP-2-cap-linh-vuc-Xay-dung|NĐ 140/2025/NĐ-CP]] – phân định thẩm quyền CQĐP 2 cấp lĩnh vực xây dựng; *áp dụng một phần* (Điều 4–8, 20, khoản 3 Điều 29 đã bãi bỏ); hết hiệu lực 01/03/2027.
  - [[ND-144-2025-Phan-quyen-phan-cap-linh-vuc-Xay-dung-kem-phu-luc|NĐ 144/2025/NĐ-CP]] – phân quyền, phân cấp lĩnh vực Bộ Xây dựng, kèm Phụ lục I–VIII (ghép 2 số Công báo); *áp dụng một phần*; hết hiệu lực 01/03/2027.
  - [[ND-209-2026-Quan-ly-vat-lieu-xay-dung|NĐ 209/2026/NĐ-CP]] – quản lý vật liệu xây dựng, hiệu lực 01/07/2026 (thay NĐ 09/2021).
  - [[ND-125-2025-Phan-dinh-tham-quyen-CQDP-2-cap-linh-vuc-Tai-chinh|NĐ 125/2025/NĐ-CP]] – phân định thẩm quyền CQĐP 2 cấp lĩnh vực Bộ Tài chính; *áp dụng một phần*; hết hiệu lực 01/03/2027.
  - [[ND-127-2025-Phan-cap-quan-ly-su-dung-tai-san-cong|NĐ 127/2025/NĐ-CP]] – phân cấp quản lý tài sản công; hiệu lực đến hết 28/02/2027; Điều 9 đã bãi bỏ.
- **Alias số hiệu gốc** cho 47 thẻ VBHN (ví dụ 91/2026/VBHN-NĐ-BXD có alias `217/2026/NĐ-CP`, 89/2026/VBHN-TT-BXD có alias `36/2026/TT-BXD`).
- **Chuẩn hóa Unicode NFC** cho 52 thẻ (trước đó lưu dạng tổ hợp NFD, tìm kiếm dễ bỏ sót).
- **Sửa OCR:** NĐ 122/2021 (569 chỗ “Điêu/đôi với/đâu tư…”), QĐ 50/2026/QĐ-UBND thủy lợi (37 chỗ).
- PDF gốc lưu tại `Thư viện pháp lý` theo nhánh 01/04/05.
- **Bổ sung thêm:** [[NQ-190-2025-QH15-Xu-ly-van-de-sap-xep-to-chuc-bo-may|NQ 190/2025/QH15]] (xử lý vấn đề khi sắp xếp bộ máy, thực hiện đến hết 28/02/2027) và [[ND-108-2024-Nha-dat-tai-san-cong-giao-to-chuc-kinh-doanh-nha-kem-mau|NĐ 108/2024/NĐ-CP]] (nhà, đất tài sản công; ghi chú 14 điều đã sửa bởi NĐ 286/2025).
- **Sửa YAML:** nhân đôi dấu `\` trong `duong_dan_goc` của 31 thẻ (nhánh 08–11) – trước đó bị hiểu sai thành ký tự điều khiển.

## 2026-12-14 – Bổ sung 4 văn bản, đối chiếu NQ 16 với Công báo, sửa OCR & tiêu đề Điều

- **Văn bản mới (bản gốc tải từ Cổng TTĐT Chính phủ / Công báo, PDF gốc đã chép vào `Thư viện pháp lý`):**
  - [[TT-36-2025-TT-BCA-Huong-dan-Luat-PCCC-va-ND-105-kem-6-phu-luc|TT 36/2025/TT-BCA]] – hướng dẫn Luật PCCC & CNCH và NĐ 105/2025 (DOC Công báo, 15 Điều + 6 phụ lục); Điều 9 ghi chú đã bị [[TT-62-2026-TT-BCA-sua-dieu-9-TT-36|TT 62/2026]] sửa, TT 62 trỏ ngược về.
  - [[TT-172-2026-TT-BTC-Dang-ky-cap-su-dung-ma-so-DVQHNS|TT 172/2026/TT-BTC]] – mã số ĐVQHNS (bản quét → OCR; 26 Điều đã soát; phụ lục 19 biểu mẫu chỉ đưa phần hướng dẫn kê khai, chưa soát từng chữ). Ký 30/11/2026, hiệu lực 01/02/2027, thay [[TT-185-2015-TT-BTC-Ma-NS-kem-bieu-mau-Ban-tra-cuu|TT 185/2015]].
  - [[TT-16-2026-TT-BTC-Bai-bo-TT-89-2021-va-TT-17-2024|TT 16/2026/TT-BTC]] – bãi bỏ TT 89/2021 và TT 17/2024 (bản quét, soát tay từng chữ); hiệu lực 05/3/2026.
- **[[TT-46-2026-TT-BXD-QCVN-01-2026-Quy-hoach-DTNT|TT 46/2026/TT-BXD – QCVN 01:2026/BXD]]:** dựng lại toàn văn Quy chuẩn từ PDF lớp chữ gốc (64 trang, 36 bảng Markdown, mục lục theo chương, block ID theo mục `^c2-1-2-4`); giữ nguyên tên thẻ và frontmatter cũ.
- **[[TPHCM-NQ-16-2026-Phan-bo-von-dau-tu-cong|NQ 16/2026/NQ-HĐND]]:** dựng lại toàn văn theo bản Công báo TP.HCM số 225+226 ngày 01/8/2026 (Nghị quyết Điều 1–3, Quy định Điều 1–5, bảng chấm điểm, công thức phân bổ).
- **Sửa OCR / cấu trúc (ghép 3 chiều trên bản H:):** TT 185/2015 (khôi phục tiêu đề Điều 9, 14; Chương II–V; tách Điều 2, 3), QĐ 76/2026 (tiêu đề gốc Điều 9, 23–29, 38), QĐ 44/2026, QĐ 81/2026, và tách tiêu đề Điều bị dính nội dung ở 20 thẻ khác.
- **Liên kết hiệu lực:** QCVN 01:2021 → `bi_sua_doi_boi` TT 46/2026 (từ 01/01/2027); TT 185/2015 → `bi_sua_doi_boi` TT 172/2026 (từ 01/02/2027); MOC 04/06 và README cập nhật số thẻ.
- **Lưu ý:** các chỉnh sửa này ban đầu làm nhầm trên bản sao cũ `D:\2. Obsidian Vault` rồi mới chuyển sang vault chính; bản D: không dùng nữa. Cần dựng lại chỉ mục FTS5 (`setup_vault.py --in-place` hoặc chạy lại bộ lập chỉ mục) để tra cứu thấy nội dung mới.

---

## 2026-12-10 – Gắn mã khối cho bảng và điều một đoạn; sửa CSDL định mức; gộp kết quả trùng (P3)

- **Mã khối mới trong 161 thẻ pháp lý** (script tự động, chỉ thêm `^id` cuối dòng hoặc một dòng riêng sau bảng, không đổi nội dung):
  - 226 bảng nằm trong Điều: dòng riêng `^dN-bangK` sau bảng (vd `[[ND-193-2026-Quyet-toan-von#^d21-bang1]]` bảng thời gian quyết toán; `[[ND-62-2025-ND-CP-Bao-ve-an-toan-cong-trinh-dien-luc#^d4-bang1]]` khoảng cách an toàn).
  - 1.232 đoạn trong các Điều chưa có mã khối nào: khoản `^dN-kK`, điểm `^dN-kK-a`, mục `^dN-m3-1`, đoạn thường `^dN` hoặc `^dN-p1, -p2…` (vd `[[28-VBHN-VPQH-Luat-Khieu-nai#^d28-p1]]`).
  - Gắn tay: `[[CV-3038-2026-C07-Huong-dan-chu-dau-tu-tu-nghiem-thu-PCCC#^pl2-bang-5-buoc]]` (bảng 5 bước); `^pl1-p1-m1-k1…k7` trong Phụ lục I NĐ 30/2020 (mục I Phần I).
  - Bỏ qua các Điều có số trùng trong cùng thẻ (thẻ gộp nhiều văn bản) để tránh trùng mã.
- **Bộ lập chỉ mục:** mã khối đứng riêng sau bảng → khối là cả bảng (`--get-block` trả nguyên bảng). Chỉ mục: 65.932 → 67.398 khối.
- **CSDL định mức (`build_norms_db.py`):** gộp tên hao phí bị ngắt dòng trong PDF (vd "Nhân công nhóm" + "1") khi số dòng tên nhiều hơn số dòng đơn vị; mã có tên hao phí chỉ là con số: 279 → 78. Tra theo tên công tác ưu tiên tên trùng nguyên cụm, hạ mã sửa chữa (PL-6)/khảo sát (PL-1) khi câu hỏi không nhắc tới; "bê tông lót móng" → AF.11110 hạng 1.
- **Tra cứu:** kết quả trùng nội dung giữa hai văn bản (Luật 135 ↔ VBHN 146, VBHN 15 ↔ NQ 98…) gộp thành một, bản "Đang áp dụng" đứng chính, bản kia ghi ở `ban_trung_noi_dung`.
- **Kết quả 40 câu (thang 100, bộ câu hỏi nay yêu cầu đúng mã khối ở câu 17, 18, 23, 24, 29, 32, 35):** câu hỏi nguyên văn 92,5; từ khóa 96,75. `vault_doctor` HEALTHY, 0 liên kết hỏng, 0 mã khối trùng.
- **Sao lưu:** `Obsidian Vault Backup 2026-12-10/_truoc-them-ma-khoi/` (161 thẻ gốc trong `the/`, script, norms.sqlite, log.md).

---

## 2026-12-10 – Nâng cấp công cụ tra cứu: câu hỏi tự nhiên, đoạn trích, tín hiệu "không tìm thấy" (P2)

- **Sửa `obsidian_legal_search.py`:**
  - `analyze_query()`: bỏ từ để hỏi ("bao nhiêu", "bao lâu", "phải không", "là gì", "đã… chưa", "phần trăm"…), ghi nhận ý định (thời hạn → cộng điểm "thời hạn/không quá"; định nghĩa → ưu tiên "Giải thích từ ngữ"). Số tiền/tỷ lệ/ngày thành điều kiện mềm, có thêm bậc AND giữ nguyên con số.
  - Từ dừng so khớp có dấu (trước đây "bảo" bị bỏ vì trùng "bao", "tư" trùng "từ"); từ đồng nghĩa chỉ tiêu thụ đúng vị trí khớp; thêm "trường học ↔ giáo dục", "đập lớn ↔ đập, hồ chứa nước lớn".
  - Thử lại bằng OR khi AND trả < 12 đoạn; xếp hạng nhân theo độ phủ từ khóa, kết quả chỉ khớp OR bị hạ.
  - `best_snippet()`: đoạn trích là cửa sổ quanh chỗ khớp nhất (thay 1.150 ký tự đầu), thêm `snippet_block_ids`; dòng "Trích dẫn" dùng mã khối trong cửa sổ.
  - `detect_out_of_scope()`: trả `khong_tim_thay` khi câu hỏi nêu tên Luật không có trong vault hoặc tỉnh không xuất hiện trong kết quả.
- **SKILL.md:** thêm hướng dẫn xử lý `khong_tim_thay` và đoạn trích mới.
- **Kết quả 40 câu (thang 100):** câu hỏi nguyên văn 70,25 → 92,5; từ khóa 95,25 → 95,75; điểm chặt (đáp án hiện ngay trong đoạn trích) 61,75 → 79,5 và 77,75 → 91,75. Không có câu thường nào bị báo nhầm "không tìm thấy". `vault_doctor` HEALTHY.
- **Sao lưu:** `Obsidian Vault Backup 2026-12-10/_truoc-sua-P2-truy-van/`.

---

## 2026-12-10 – Sửa chỉ mục tra cứu: nội dung dưới "Mục lục" không được lập chỉ mục

- **Phát hiện:** bộ kiểm thử 40 câu (`.agents/skills/tra-cuu-phap-ly/evals/`) cho thấy vùng sau đề mục `Mục lục` / `Danh mục Phụ lục & Mẫu biểu` / `Văn bản cấp dưới` bị bỏ cả phần văn bản thật đi sau danh sách liên kết (quốc hiệu, "Căn cứ…", thuyết minh, có khi cả nội dung chính). `vault_doctor` đo trên chỉ mục cũ: 158 thẻ, ~418.000 ký tự không tìm được (nặng nhất TT 38/2026 PL 1 gần như cả thẻ).
- **Sửa:** `obsidian_legal_search.py` – thêm `is_toc_line()`; trong vùng mục lục chỉ bỏ dòng liên kết `[[#…]]`, bảng liên kết, dòng trống, `---`, ghi chú ẩn; gặp dòng văn bản đầu tiên thì mở đoạn mới "Phần mở đầu / Nội dung chính". `vault_doctor.py` – thêm kiểm tra `index_uncovered_text` (thẻ có > 800 ký tự văn bản nằm ngoài mọi đoạn chỉ mục).
- **Kết quả:** dựng lại chỉ mục 280 tệp, 24.823 → 25.145 đoạn; `index_uncovered_text` = 0; doctor HEALTHY. Chạy lại 40 câu: từ khóa 92,75 → 95,25/100; câu hỏi nguyên văn 67,75 → 70,25/100 (câu 5 – chi phí BIM TT 38 PL 8 – nay tìm được).
- **Sao lưu:** `Obsidian Vault Backup 2026-12-10/_truoc-sua-chi-muc-muc-luc/` (2 script + log.md). Không sửa thẻ nào.

---

## 2026-12-10 · Ưu tiên QĐ 1986 cho hướng dẫn BIM
- **Quyết định của người dùng:** QĐ 1986/QĐ-BXD là hướng dẫn BIM mới nhất, áp dụng theo văn bản này.
- **Thay đổi:** [[QD-347-2021-QD-BXD-Huong-dan-chi-tiet-BIM-dan-dung-HTKT-do-thi|QĐ 347/QĐ-BXD]] chuyển `trang_thai` sang "Tham khảo", thêm khung cảnh báo "Áp dụng theo QĐ 1986". Thẻ [[QD-1986-2026-QD-BXD-Huong-dan-chung-ap-dung-BIM|QĐ 1986]] thêm dòng "Ưu tiên áp dụng". Wiki Khung Luật 135: thêm ghi chú nguyên tắc, sửa vai trò hai dòng QĐ 1986/QĐ 347 trong bảng BIM; `index` ghi "(tham khảo)".
- **Sao lưu:** `_truoc-uu-tien-QD1986`.

---

## 2026-12-10 · Nhập QĐ 347/QĐ-BXD và TCVN 14177-1:2024
- **Thẻ mới:**
  - [[QD-347-2021-QD-BXD-Huong-dan-chi-tiet-BIM-dan-dung-HTKT-do-thi|QĐ 347/QĐ-BXD]] ngày 02/4/2021 – Hướng dẫn chi tiết áp dụng BIM cho công trình dân dụng và hạ tầng kỹ thuật đô thị. QĐ (2 điều) chép từ trang scan; Hướng dẫn 155 trang chuyển từ lớp chữ PDF: Mở đầu, Phần 1–2, Phụ lục 01–04; 50 bảng, 29 hình sơ đồ và 110 hình minh họa LOD nhúng trong bảng Phụ lục 03 (JPG trong `01_Xay_dung_QLDA/_hinh/QD-347-2021-BIM/`). Ma trận Phụ lục 02 (329 cấu kiện, 3.013 ô) gán dấu theo tọa độ, trình bày lại theo từng cấu kiện. Đối chiếu chữ: thân thiếu 55/20.866 từ, ma trận thiếu 2/14.727 từ.
  - [[TCVN-14177-1-2024-Quan-ly-thong-tin-BIM-Phan-1-Khai-niem-va-nguyen-tac|TCVN 14177-1:2024]] – Quản lý thông tin sử dụng BIM, Phần 1: Khái niệm và nguyên tắc (tham khảo ISO 19650-1:2018). 13 điều + Phụ lục A, 52 thuật ngữ, 2 bảng, 14 hình. Bản Word không chính thức → tag `can-doi-chieu`.
- **Nguồn:** PDF QĐ 347 và file .doc TCVN do người dùng cung cấp. Bản gốc: `Thư viện pháp lý/01. Xây dựng…/01 · Luật, nghị định, thông tư/QD-347-2021-QD-BXD-Huong-dan-chi-tiet-BIM-dan-dung-HTKT-do-thi/` và `03 · Tiêu chuẩn thiết kế và tra cứu/TCVN-14177-1-2024-Quan-ly-thong-tin-BIM-Phan-1-Khai-niem-va-nguyen-tac.doc`.
- **Liên kết:** wiki Khung Luật 135 – bảng BIM thêm 2 dòng; ghi chú "Chưa đưa vào vault" chỉ còn TCVN 14177-2 (người dùng không cần). Thẻ QĐ 1986 thêm 2 liên kết; `index`.
- **Sao lưu:** `_truoc-nhap-QD347-TCVN14177`.

---

## 2026-12-10 · Bổ sung văn bản BIM còn hiệu lực
- **Thẻ mới:**
  - [[QD-258-2023-QD-TTg-Lo-trinh-ap-dung-BIM|QĐ 258/QĐ-TTg]] ngày 17/3/2023 – Lộ trình áp dụng BIM (4 điều, 30 mã khối). Chưa thấy văn bản bãi bỏ; mốc bắt buộc nay theo Điều 8 NĐ 217/2026.
  - [[QD-2597-2025-QD-TTg-De-an-chuyen-doi-so-xay-dung-ket-cau-ha-tang|QĐ 2597/QĐ-TTg]] ngày 27/11/2025 – Đề án chuyển đổi số trong xây dựng, quản lý, khai thác kết cấu hạ tầng; toàn văn và Phụ lục 26 nhiệm vụ.
- **Nguồn:** PDF ký số trên Cổng TTĐT Chính phủ (datafiles.chinhphu.vn), bản scan → OCR Tesseract, soát thủ công; bảng Phụ lục QĐ 2597 chép từ ảnh trang. Gắn tag `can-doi-chieu` theo quy ước thẻ OCR.
- **Liên kết:** wiki Khung Luật 135 – viết lại mục "BIM" thành bảng văn bản đang áp dụng (Điều 8 NĐ 217, QĐ 258, QĐ 2597, QĐ 1986, TT 38 PL 8, NĐ 339); sửa link trong bảng sang dạng `\|` để không vỡ cột. Thẻ QĐ 1986 thêm dòng văn bản liên quan; `index`.
- **Chưa đưa vào:** QĐ 347/QĐ-BXD 2021 (bản gốc chính thức không truy cập được); TCVN 14177:2024 (tiêu chuẩn có bản quyền).
- **Sao lưu:** `_truoc-bo-sung-BIM`.

---

## 2026-12-10 · Nhập QĐ 1986/QĐ-BXD – Hướng dẫn chung áp dụng BIM
- **Thẻ mới:** [[QD-1986-2026-QD-BXD-Huong-dan-chung-ap-dung-BIM|QĐ 1986/QĐ-BXD]] ngày 18/11/2026, hiệu lực từ ngày ký, thay QĐ 348/QĐ-BXD năm 2021.
  - Toàn văn QĐ (3 điều, mã ^d1–^d3) và **toàn văn Hướng dẫn chung 189 trang**: Mở đầu, Phần 1–4, Phụ lục 01–04 (vai trò các bên, 13 nội dung áp dụng, mẫu EIR, mẫu BEP).
  - 87 bảng (gộp bảng nối trang) và 39 hình sơ đồ (PNG trong `01_Xay_dung_QLDA/_hinh/QD-1986-2026-BIM/`).
  - Đối chiếu chữ: thiếu 62/65.449 từ (trang bìa phụ lục).
- **Nguồn:** 2 PDF người dùng cung cấp (có lớp chữ). Bản gốc lưu tại `Thư viện pháp lý/01. Xây dựng…/01 · Luật, nghị định, thông tư/QD-1986-2026-QD-BXD-Huong-dan-chung-ap-dung-BIM/`.
- **Liên kết:** cấp trên [[91-2026-VBHN-BXD-Quan-ly-hoat-dong-xay-dung#^d8-k1|Điều 8 NĐ 217 (VBHN 91)]]; trang wiki Khung Luật 135 (mục mới "BIM – Mô hình thông tin công trình"); `index`.
- **Sao lưu:** `_truoc-nhap-QD1986`.

---

## 2026-12-10 · TB 44729/TB-SXD-KTVLXD – dựng lại thẻ từ PDF gốc
- Người dùng cung cấp bản gốc: Thông báo và 21 phụ lục, PDF ký số có lớp chữ. Thẻ [[TPHCM-TB-44729-2026-SXD-Cong-bo-gia-VLXD-thang-11-2026|TB 44729]] được **dựng lại toàn bộ từ PDF**, thay bản OCR.
  - 3.260 dòng giá; 21/21 phụ lục đúng số cột; mọi con số in trong PDF đều có trong bảng; STT liên tục (riêng PL 18 bản gốc không có STT 63).
  - Bản OCR trước đây bị chép PL 9 hai lần (646 dòng; đúng là 322 dòng).
  - Lời Thông báo: bổ sung tên người ký (PGĐ Khải Quốc Bình) và chú thích link trang thông báo của Sở.
  - Bỏ tag `can-doi-chieu`; mỗi phụ lục có link PDF gốc.
- **Bản gốc:** `Thư viện pháp lý/01. Xây dựng…/04 · Công bố giá TP.HCM/`: PDF Thông báo cùng tên thẻ, thư mục `… - Phu luc` chứa 21 PDF. Mỗi phụ lục 5, 9, 15, 16 có 2 file giống nhau; dùng bản đã đóng số/ngày.
- Bản OCR cũ chuyển ra thư mục sao lưu `_truoc-thay-gia-T11-PDF`.

---

## 2026-12-10 · Nhập Thông báo 44729/TB-SXD-KTVLXD – Công bố giá VLXD TP.HCM tháng 11/2026
- **Thẻ mới:** [[TPHCM-TB-44729-2026-SXD-Cong-bo-gia-VLXD-thang-11-2026|TB 44729/TB-SXD-KTVLXD]], nhóm mới `04 · Công bố giá TP.HCM` trong 01_Xay_dung_QLDA.
- **Nguồn:** file `Gia_thang_11_gop_1.md` người dùng cung cấp (chuyển OCR từ bản scan; chưa có bản gốc trên nguồn chính thức).
- **Làm sạch:**
  - Bỏ 3 phụ lục lặp nguyên văn (PL 5, 15, 16) và 50 dòng tiêu đề / dấu mộc lẫn vào bảng.
  - Tách lại PL 20 (màng phản quang) bị dấu mộc làm vỡ tiêu đề; nối lại 6 số STT bị OCR tách (51–56, PL 21).
  - Mỗi phụ lục thành 1 bảng chuẩn (11 cột thông tin + cột giá), giá căn về cột giá.
  - Kiểm tra: mọi con số dạng giá trong file gốc đều có trong thẻ (0 số thiếu). 21 phụ lục, 3.580 dòng; 6 dòng đánh dấu cần soát.
- **Liên kết:** trang wiki Quản lý chi phí (mục mới "Công bố giá vật liệu xây dựng TP.HCM") và `index`.
- **Bản gốc:** `Thư viện pháp lý/01. Xây dựng – Quản lý dự án đầu tư công/04 · Công bố giá TP.HCM/`.
- **Sao lưu:** `_truoc-nhap-gia-T11`.

---

## 2026-12-10 · NQ 72/NQ-HĐND – gộp toàn văn 15 biểu vào thẻ
- Thẻ [[TPHCM-NQ-72-2026-Ke-hoach-dau-tu-cong-trung-han-2026-2030|NQ 72/NQ-HĐND]] được bổ sung mục **Toàn văn các biểu kèm theo**:
  - 8.929 dòng bảng Markdown, chuyển từ lớp chữ PDF (trang 9–475); cột *Tr.* ghi số trang PDF gốc.
  - Kiểm tra: mọi con số in trên 467 trang biểu đều có trong bảng (0 số thiếu).
- Dung lượng thẻ: khoảng 1,9 MB.
- **Sao lưu** thẻ cũ: `_truoc-gop-bieu-NQ72`.

---

## 2026-12-10 · Nhập NQ 72/NQ-HĐND TP.HCM – KH đầu tư công trung hạn 2026-2030
- **Thẻ mới:** [[TPHCM-NQ-72-2026-Ke-hoach-dau-tu-cong-trung-han-2026-2030|NQ 72/NQ-HĐND]].
  - **Nguồn:** PDF có lớp chữ, 475 trang, 10,96 MB, Cổng HĐND TP.
  - **Nội dung thẻ:**
    - Toàn văn 8 điều, 62 mã trích dẫn.
    - Mục lục 15 biểu kèm số trang PDF.
    - Trích tự động 164 dòng dự án có chữ "Tân An Hội" từ 9 biểu; 37/37 trang có nhắc đến đều đã được trích.
- **Liên kết:**
  - Thẻ [[TPHCM-NQ-126-2026-Dieu-chinh-ke-hoach-dau-tu-cong-trung-han-2026-2030|NQ 126]]: phần căn cứ nay có link sang NQ 72.
  - Trang wiki Nông thôn mới và trang Đầu tư công: thêm NQ 72.
- **Bản gốc:** `Thư viện pháp lý/04. Đầu tư công – Ngân sách/`.
- **Sao lưu:** `_truoc-nhap-NQ72`.

---

## 2026-12-10 · Nhập NĐ 358/2025/NĐ-CP và QĐ 16/2026/QĐ-TTg
- **Thẻ mới** (DOCX Công báo, PDF Công báo lưu kèm):
  - [[ND-358-2025-Co-che-quan-ly-to-chuc-thuc-hien-CTMTQG|NĐ 358/2025/NĐ-CP]]: 60 điều, 9 chương, 8 mẫu biểu. Ghi chú: Điều 58 đã bị bãi bỏ bởi [[ND-193-2026-Quyet-toan-von#^d31-k3|k3 Điều 31 NĐ 193/2026]].
  - [[QD-16-2026-TTg-Phan-bo-NSTW-doi-ung-CTMTQG-NTM-giam-ngheo-2026-2030|QĐ 16/2026/QĐ-TTg]]: 11 điều; TP.HCM tự cân đối, 100% vốn từ NSĐP (k1 Điều 8).
- **Sửa thẻ có sẵn:**
  - QĐ 417 và NQ 68: nối link sang NĐ 358 và QĐ 16 ở phần căn cứ.
  - QĐ 19: tên Chương II, III trước bị cắt dở, nay đầy đủ (do sửa bộ chuyển đổi).
- **Trang wiki** [[Nông thôn mới – Chương trình MTQG 2026-2030 & Triển khai tại TP.HCM]]: thêm 2 dòng khung pháp lý, nguồn vốn 100% NSĐP của TP, các lưu ý về dự án quy mô nhỏ có sự tham gia của người dân.
- **Chưa nhập:** NQ 72/NQ-HĐND (PDF 10,96 MB trên Cổng HĐND TP, vượt mức 10 MB, chờ duyệt).
- **Sao lưu:** `_truoc-nhap-QD16-ND358`.

---

## 2026-12-10 · Nhập NQ 46/2026/QH16 (OCR) – Chương trình MTQG hợp nhất 2026-2035
- **Thẻ mới:** [[NQ-46-2026-QH16-CTMTQG-van-hoa-xa-hoi-nong-thon-dan-toc-mien-nui-2026-2035|NQ 46/2026/QH16]] (6 điều, 78 mã trích dẫn), tag `can-doi-chieu`.
- **Nguồn và cách làm:**
  - PDF ký số 15,3 MB từ datafiles.chinhphu.vn; bản scan 16 trang, không có lớp chữ.
  - OCR bằng Tesseract (tiếng Việt, 300 dpi), soát lỗi nhận dạng theo bảng sửa.
  - Số hiệu luật căn cứ đối chiếu với các thẻ có sẵn; 2 chỗ khó đọc đối chiếu ảnh gốc.
  - Tổng các nguồn vốn ở k5 Điều 1 cộng khớp 808.558 tỷ.
- **Liên kết:**
  - Thêm link NQ 46 ở phần căn cứ của các thẻ QĐ 51, QĐ 417, NQ 68 TP.HCM.
  - Cập nhật trang [[Nông thôn mới – Chương trình MTQG 2026-2030 & Triển khai tại TP.HCM]]: chuyển tiếp k2 Điều 2, nguồn lực 2026-2030.
- **Bản gốc:** `Thư viện pháp lý/04. Đầu tư công – Ngân sách/Chương trình MTQG – Nông thôn mới 2026-2030/`.
- **Sao lưu:** `_truoc-nhap-NQ46`.

---

## 2026-12-10 · Nhập 5 văn bản Nông thôn mới 2026-2030 + trang tổng hợp
- **Thẻ mới (`04_Dau_tu_cong_Ngan_sach`, `nhom_con: Chương trình MTQG – Nông thôn mới 2026-2030`):**
  - [[QD-51-2025-TTg-Bo-tieu-chi-quoc-gia-nong-thon-moi-2026-2030|QĐ 51/2025/QĐ-TTg]]: toàn văn HTML Cổng TTĐT Chính phủ + PDF ký số.
  - [[QD-19-2026-TTg-Cong-nhan-xa-dat-chuan-nong-thon-moi-2026-2030|QĐ 19/2026/QĐ-TTg]]: DOCX Công báo.
  - [[QD-417-2026-QD-BNNMT-Chuong-trinh-MTQG-NTM-giam-ngheo-giai-doan-I|QĐ 417/QĐ-BNNMT]]: PDF có lớp chữ.
  - [[TPHCM-NQ-68-2026-Phan-bo-ngan-sach-CTMTQG-nong-thon-moi|NQ 68/2026/NQ-HĐND]]: toàn văn Cổng Pháp luật quốc gia; chưa có PDF gốc.
  - [[TPHCM-NQ-126-2026-Dieu-chinh-ke-hoach-dau-tu-cong-trung-han-2026-2030|NQ 126/NQ-HĐND]]: PDF Cổng HĐND TP.
- **Trang wiki:** [[Nông thôn mới – Chương trình MTQG 2026-2030 & Triển khai tại TP.HCM]].
- **Bản gốc:** `Thư viện pháp lý/04. Đầu tư công – Ngân sách/Chương trình MTQG – Nông thôn mới 2026-2030/`.
- **Còn thiếu:** NQ 46/2026/QH16 (thay NQ 257/2025/QH15 từ 24/8/2026), QĐ 16/2026/QĐ-TTg, NĐ 358/2025/NĐ-CP, NQ 72/NQ-HĐND; KH 320/KH-UBND không tìm thấy trên nguồn chính thức.

---

## 2026-12-10 · Điền `trich_yeu_nguyen_van` (145 → 180/225 thẻ)
- **Điền mới 35 thẻ** bằng nguyên văn khối tên văn bản (sau dòng NGHỊ ĐỊNH/THÔNG TƯ/QUYẾT ĐỊNH…, trước phần *Căn cứ*).
- **Sửa 10 giá trị lỗi định dạng:** 9 luật đang ghi toàn chữ hoa ("XÂY DỰNG" → "Luật Xây dựng"…); NĐ 105/2025 bỏ dãy gạch dưới thừa.
- **Để trống (45 thẻ):** 22 phụ lục/bản tra cứu (kế thừa văn bản chính), 14 VBHN không có khối tên, 9 thẻ không tìm thấy khối tên (OCR, sổ tay, sách tình huống).

---

## 2026-12-10 · Điền `ngay_hieu_luc` từ điều khoản hiệu lực thi hành (40 → 138/225 thẻ)
- **Điền mới 98 thẻ** từ câu "… này có hiệu lực …" của chính văn bản ("kể từ ngày ký" → lấy ngày ban hành).
- **Sửa 3 giá trị sai:** [[TT-134-2026-TT-BTC-kem-toan-bo-bieu-mau-Ban-tra-cuu|TT 134/2026]] → `2026-09-09`; [[TT-168-2026-TT-BTC-voi-phu-luc-sua-mau-trong-nuoc|TT 168/2026]] → `2026-11-14`; [[ND-104-2026-ND-CP-kem-bieu-mau|NĐ 104/2026]] → `2026-03-31`.
- **Để trống có chủ đích (87 thẻ):** VBHN (nhiều mốc), phụ lục/bản tra cứu (kế thừa văn bản chính), 11 thẻ không có câu hiệu lực, NĐ 113/2007 ("sau 15 ngày" kể từ đăng Công báo).

---

## 2026-12-10 · Bộ thử 10 câu hỏi đa lĩnh vực (74/100) & bổ sung mục "Tra nhanh" cho 8 chuyên đề
- **Kết quả chấm:** nguồn gốc đủ & đúng ở cả 10 câu; điểm trừ do trang chuyên đề thiếu số liệu cụ thể và công cụ tìm kiếm trả sai điều (câu tài sản công, cấp phép thi công trên đường).
- **Bổ sung mục "Tra nhanh – Câu hỏi thường gặp"** (trích dẫn tới Block ID) vào: [[Xây dựng – Khung Luật 135 & Quản lý dự án (NĐ 217, NĐ 212, NĐ 207)]] (miễn GPXD), [[Đấu thầu – Hình thức LCNT & Chọn bộ mẫu E-HSMT]] (hạn mức chỉ định thầu), [[Quy hoạch – Khung pháp lý & Điều chỉnh cục bộ TP.HCM]] (thẩm quyền, 10 ngày), [[Đầu tư công – Kế hoạch vốn, Giám sát (MOF) & Mốc 2027]] (giải ngân 31/01, kéo dài), [[Môi trường – Thủ tục ĐTM, Phế thải xây dựng & Tiếng ồn, Độ rung]] (ĐTM/GPMT/đăng ký), [[Giao thông – Đường bộ, Đường thủy & Phân cấp TP.HCM]] (giấy phép thi công), [[Xây dựng – Quản lý chi phí, Định mức & Hợp đồng (NĐ 206, TT 37-38, NĐ 210)]] (tạm ứng), [[Quản lý nhà nước – Chính quyền 2 cấp, Công vụ, Thanh tra, Kiểm toán & Xử phạt VPHC]] (phạt không phép).

---

## 2026-12-10 · Kiểm tra sức khỏe vault & bổ sung Điều 140 vào chuyên đề Bảo đảm
- **Sửa frontmatter 47 thẻ:** escape `\` trong `duong_dan_goc` (43 thẻ YAML lỗi, Obsidian không đọc được thuộc tính); chuẩn hóa `loai_van_ban`, `co_quan_ban_hanh`.
- **Gộp bản trùng:** thẻ TT 15/2023 Công báo gộp vào [[QCVN-07-2023-Ha-tang-ky-thuat-Tap-1]] (giữ link Công báo); bản trùng và 2 base trống chuyển vào `.trash`.
- **Chuẩn hóa `trang_thai`** về 5 giá trị; chi tiết chuyển sang `ghi_chu_hieu_luc` (37 thẻ); bổ sung `ngay_hieu_luc` cho 15 thẻ có ngày rõ ràng.
- **Bổ sung chuyên đề** [[Đấu thầu – Bảo đảm dự thầu & Bảo đảm thực hiện hợp đồng]]: trường hợp bảo đảm thực hiện hợp đồng trên 10% đến 30% theo [[36-2026-VBHN-BTC-Lua-chon-nha-thau#^d140-k11|k11 Điều 140]].

---

## 2026-12-10 · Tranche 08 – Chuẩn hóa Obsidian Markdown (74 thẻ mới) & Nạp tri thức 4 chuyên đề LLM Wiki
- **Làm sạch chuẩn `obsidian-markdown` (74 thẻ Tranche 06 & 07):**
  - Chuẩn hóa **100% Unicode dựng sẵn (NFC)** cho 37 thẻ bị dính dấu tổ hợp NFD từ Công báo (khắc phục lỗi không khớp khi tìm kiếm tiếng Việt trong Obsidian).
  - Loại bỏ ký tự ẩn (`NBSP`/`zero-width`), xóa sạch đường gạch chân `____` thừa trong bảng Quốc hiệu (10 thẻ), gộp comment `%% trang %%` trùng và làm sạch phần tiêu đề trang 1 OCR của [[ND-122-2021-ND-CP-Xu-phat-VPHC-ke-hoach-dau-tu]].
- **Nạp tri thức vào `wiki/topics/` (4 trang chuyên đề mới đủ frontmatter `claude-obsidian`):**
  - [[Giao thông – Đường bộ, Đường thủy & Phân cấp TP.HCM]]
  - [[Hạ tầng kỹ thuật – Cấp thoát nước, Ngầm, Chiếu sáng & Điện lực]]
  - [[Thủy lợi – Đê điều, PCTT & Tài nguyên nước]]
  - [[Quản lý nhà nước – Chính quyền 2 cấp, Công vụ, Thanh tra, Kiểm toán & Xử phạt VPHC]]
- **Cập nhật mục lục:** [[index]] (`11/11 lĩnh vực`, `22` trang chuyên đề) và [[00_Home]].

---

## 2026-12-10 · Tranche 07 – Mở rộng nhánh 11 (Quản lý nhà nước – Công vụ – Thanh tra) & Bổ sung mốc 2026–2027, Điện lực
- **Bản thô lưu tại `H:\My Drive\Thư viện pháp lý`:** 31 văn bản mới (ưu tiên `.doc`/`.docx` Công báo Chính phủ; bổ sung `.pdf` chính thức cho `QĐ 821/QĐ-KTNN`, `QĐ 1040/QĐ-BXD` 9 file mẫu hợp đồng, `TT 46/2026/TT-BXD` QCVN 01:2026, `02/2026/VBHN-NĐ-BTP`, `NĐ 122/2021/NĐ-CP`).
- **Nhánh mới `11_Quan_ly_nha_nuoc_Cong_vu_Thanh_tra` (24 văn bản):** [[Luat-72-2025-QH15-To-chuc-chinh-quyen-dia-phuong]], [[Luat-64-2025-QH15-Ban-hanh-van-ban-QPPL]], [[Luat-80-2025-QH15-Can-bo-cong-chuc]], [[Luat-129-2025-QH15-Vien-chuc]], [[ND-60-2021-ND-CP-Tu-chu-tai-chinh-DVSNCL]], [[ND-111-2025-ND-CP-Sua-doi-ND-60-2021-DVSNCL]], [[ND-73-2023-ND-CP-Bao-ve-can-bo-nang-dong-sang-tao]], [[ND-30-2020-ND-CP-Cong-tac-van-thu]], [[Luat-33-2024-QH15-Luu-tru]], [[87-VBHN-VPQH-Luat-Thuc-hien-dan-chu-o-co-so]], [[15-VBHN-VPQH-Co-che-dac-thu-TPHCM]], [[NQ-98-2023-QH15-Co-che-dac-thu-TPHCM]], [[Luat-84-2025-QH15-Thanh-tra]], [[Luat-110-2025-QH15-Tiet-kiem-chong-lang-phi]], [[28-VBHN-VPQH-Luat-Khieu-nai]], [[29-VBHN-VPQH-Luat-To-cao]], [[30-VBHN-VPQH-Luat-Tiep-cong-dan]], [[65-VBHN-VPQH-Luat-Phong-chong-tham-nhung]], [[90-VBHN-VPQH-Luat-Xu-ly-vi-pham-hanh-chinh]], [[02-2026-VBHN-ND-BTP-Tham-quyen-xu-phat-VPHC]], [[ND-339-2026-ND-CP-Xu-phat-VPHC-xay-dung]], [[ND-122-2021-ND-CP-Xu-phat-VPHC-ke-hoach-dau-tu]], [[ND-288-2026-ND-CP-Sua-doi-ND-122-2021]], [[QD-821-2026-QD-KTNN-Kiem-toan-du-an-DTXD]].
- **Bổ sung nhánh `01_Xay_dung_QLDA` (5 văn bản):** [[146-2026-VBHN-VPQH-Luat-Xay-dung-2027]], [[TT-46-2026-TT-BXD-QCVN-01-2026-Quy-hoach-DTNT]], [[TT-61-2026-TT-BXD-QCVN-04-3-2026-Nang-luong-hieu-qua]], [[QD-1040-2026-QD-BXD-Mau-hop-dong-xay-dung]], [[11-VBHN-BTTTT-Quan-ly-dau-tu-CNTT-von-NSNN]].
- **Bổ sung nhánh `09_Ha_tang_ky_thuat` (2 văn bản Điện lực):** [[Luat-61-2024-QH15-Dien-luc]], [[ND-62-2025-ND-CP-Bao-ve-an-toan-cong-trinh-dien-luc]].
- **Cập nhật điều hướng & tìm kiếm:** Tạo [[MOC - 11. Quản lý nhà nước – Công vụ – Thanh tra]], cập nhật [[MOC - 01. Xây dựng – Quản lý dự án đầu tư công]], [[MOC - 09. Hạ tầng kỹ thuật]], [[00_Home]] và mở rộng `obsidian_legal_search.py` (mã lĩnh vực `11`).

---

## 2026-12-10 · Tranche 06 – Mở rộng 3 nhánh Giao thông (08), Hạ tầng kỹ thuật (09) & Thủy lợi (10)
- **Bản thô lưu tại `H:\My Drive\Thư viện pháp lý`:** 43 văn bản mới (34 văn bản `.doc`/`.docx` ưu tiên từ Công báo điện tử Chính phủ/Cổng TTĐT Chính phủ, 7 văn bản `.pdf` từ Cổng TTĐT Chính phủ & Công báo TP.HCM, 2 văn bản chuẩn hóa `.docx` từ toàn văn chính thức).
- **3 nhánh mới trong `00_Obsidian/02_Van_ban_phap_ly/`:**
  - `08_Giao_thong` (12 văn bản): [[49-VBHN-VPQH-Luat-Duong-bo]], [[55-VBHN-VPQH-Luat-Trat-tu-ATGT-duong-bo]], [[56-VBHN-VPQH-Luat-Giao-thong-duong-thuy-noi-dia]], [[ND-165-2024-ND-CP-Huong-dan-Luat-Duong-bo]], [[ND-44-2024-ND-CP-Tai-san-ket-cau-ha-tang-duong-bo]], [[27-VBHN-BXD-Quan-ly-khai-thac-bao-tri-duong-bo]], [[TT-21-2026-TT-BXD-Quan-ly-ket-cau-ha-tang-DTND]], [[64-VBHN-BXD-Quan-ly-cang-ben-duong-thuy-noi-dia]], [[TT-51-2024-TT-BGTVT-QCVN-41-2024-Bao-hieu-duong-bo]], [[TPHCM-QD-36-2025-QD-UBND-Quan-ly-duong-do-thi-duong-xa]], [[TPHCM-QD-98-2026-QD-CTUBND-Phan-cap-tai-san-duong-bo]], [[TPHCM-QD-109-2026-QD-UBND-Sua-doi-QD-31-va-QD-36]].
  - `09_Ha_tang_ky_thuat` (10 văn bản): [[47-VBHN-BXD-Su-dung-chung-cong-trinh-HTKT]], [[48-VBHN-BXD-Khong-gian-xay-dung-ngam-do-thi]], [[50-VBHN-BXD-Thoat-nuoc-va-xu-ly-nuoc-thai]], [[51-VBHN-BXD-San-xuat-cung-cap-nuoc-sach]], [[57-VBHN-BXD-Huong-dan-nuoc-sach]], [[ND-43-2022-ND-CP-Tai-san-ket-cau-ha-tang-cap-nuoc-sach]], [[ND-79-2009-ND-CP-Quan-ly-chieu-sang-do-thi]], [[TT-69-2026-TT-BXD-CSDL-cap-nuoc-sach-thoat-nuoc]], [[TT-75-2026-TT-BXD-Dinh-gia-dich-vu-thoat-nuoc]], [[TPHCM-QD-31-2025-QD-UBND-Phan-cap-quan-ly-HTKT]] *(liên kết chéo QCVN 07:2023/BXD & NĐ 258/2025, NĐ 178/2026 đã có ở nhánh 01, 05)*.
  - `10_Thuy_loi` (21 văn bản): [[94-VBHN-VPQH-Luat-Thuy-loi]], [[77-VBHN-VPQH-Luat-De-dieu]], [[85-VBHN-VPQH-Luat-Phong-chong-thien-tai]], [[Luat-28-2023-QH15-Tai-nguyen-nuoc]], [[ND-40-2026-ND-CP-Huong-dan-Luat-Thuy-loi]], [[ND-74-2026-ND-CP-Tai-san-ket-cau-ha-tang-thuy-loi]], [[ND-114-2018-ND-CP-Quan-ly-an-toan-dap-ho-chua]], [[ND-402-2026-ND-CP-Sua-doi-ND-114-2018-An-toan-dap]], [[ND-113-2007-ND-CP-Huong-dan-Luat-De-dieu]], [[29-VBHN-BNNMT-Huong-dan-Luat-PCTT-va-De-dieu]], [[ND-53-2024-ND-CP-Huong-dan-Luat-Tai-nguyen-nuoc]], [[ND-54-2024-ND-CP-Khai-thac-tai-nguyen-nuoc]], [[ND-136-2025-ND-CP-Phan-quyen-phan-cap-BNNMT]], [[22-VBHN-BNNMT-Huong-dan-Luat-Thuy-loi]], [[TT-05-2018-TT-BNNPTNT-Huong-dan-Luat-Thuy-loi]], [[TT-03-2022-TT-BNNPTNT-Sua-doi-TT-05-2018]], [[TT-03-2024-TT-BTNMT-Huong-dan-Luat-Tai-nguyen-nuoc]], [[TT-06-2026-TT-BNNMT-Sua-doi-thong-tu-tai-nguyen-nuoc]], [[TT-29-2022-TT-BNNPTNT-QCVN-04-05-2022-Cong-trinh-thuy-loi]], [[TPHCM-QD-50-2026-QD-UBND-Quan-ly-cong-trinh-thuy-loi]], [[TPHCM-QD-94-2026-QD-CTUBND-Phan-cap-tai-san-thuy-loi]].
- **Cập nhật điều hướng & tìm kiếm:** Tạo [[MOC - 08. Giao thông]], [[MOC - 09. Hạ tầng kỹ thuật]], [[MOC - 10. Thủy lợi]]; cập nhật [[00_Home]] và mở rộng `obsidian_legal_search.py` (mã lĩnh vực `08`, `09`, `10`).

---

## 2026-12-09 · Tranche 05 – Hướng dẫn Chủ đầu tư tự tổ chức nghiệm thu PCCC (Cục C07 – Công văn 3038/C07-P3,P4)
- **Nguồn nạp:** Thư mục `C:\Users\Dang Khoa\Downloads\Hướng dẫn nghiệm thu PCCC` (đã lưu trữ sạch 15 file gốc không file tạm vào `H:\My Drive\Thư viện pháp lý\06. PCCC và cứu nạn, cứu hộ\Huong-dan-nghiem-thu-PCCC-C07-3038-2026\`):
  - 02 ảnh chụp dấu đỏ: **Công văn số `3038/C07-P3,P4` ngày `28/08/2026`** của Cục Cảnh sát PCCC và CNCH (Thiếu tướng Nguyễn Đình Hoàn ký) & **Phụ lục II** (Quy trình 5 bước Chủ đầu tư tự kiểm tra nghiệm thu PCCC + Thành phần hồ sơ).
  - 13 file biểu mẫu thực tế (3 `.docx` + 10 `.doc`): Biên bản nghiệm thu thiết bị kiểm định đầu vào, 6 biên bản chạy thử đơn động (không tải/có tải: Báo cháy, Chữa cháy, Đèn sự cố/Exit), 3 biên bản chạy thử liên động có tải, Biên bản kiểm tra công tác nghiệm thu PCCC (**Mẫu PC16**) và Văn bản Nghiệm thu về PCCC của Chủ đầu tư (**Mẫu PC18**).
- **Trang mới tạo & cập nhật:**
  - [[CV-3038-2026-C07-Huong-dan-chu-dau-tu-tu-nghiem-thu-PCCC]] (toàn văn CV 3038 + Phụ lục II + bảng 13 biểu mẫu).
  - [[PCCC & CNCH – Quy trình 5 bước Chủ đầu tư tự nghiệm thu PCCC (CV 3038-C07)]] (checklist 5 bước & 6 hạng mục kiểm tra trường học theo QCVN 06).
  - Cập nhật liên kết chéo tại [[Cross-Link 04 · PCCC Trường học & Công trình công]], [[PCCC & CNCH – Thẩm định, Nghiệm thu & Trường học, Công trình công]], [[Danh mục Mẫu biểu & Phụ lục QLDA]] và [[index]].

---

## 2026-12-07 · Tranche 04 – Bổ sung chi tiết Điều/Khoản, Tiến độ 47 ngày & 49 Mẫu biểu
- Trích xuất trực tiếp từ [[0.So tay hoat dong quan ly dau tu cong nam 2026_]] (`tr. 16–42, 79–83`), [[89-2026-VBHN-BXD-Huong-dan-quan-ly-chi-phi]], [[91-2026-VBHN-BXD-Quan-ly-hoat-dong-xay-dung]], và toàn văn [[TPHCM-QD-28-2026-QD-UBND-Tham-quyen-chi-thuong-xuyen]].
- Nâng cấp 4 trang Wiki chuyên đề:
  - [[Sổ tay – Trình tự dự án ĐTC 2026 & 14 quy trình LCNT]] (đủ 3 giai đoạn, bảng tiến độ LCNT 47 ngày, danh mục 49 mẫu biểu Phụ lục 2).
  - [[Xây dựng – Khung Luật 135 & Quản lý dự án (NĐ 217, NĐ 212, NĐ 207)]] (mục lục tra nhanh 76 Điều VBHN 91/2026).
  - [[Xây dựng – Quản lý chi phí, Định mức & Hợp đồng (NĐ 206, TT 37-38, NĐ 210)]] (chi tiết 16 Điều VBHN 89/2026 + đủ phụ lục TT 37/38).
  - [[Chi thường xuyên – Công trình sửa chữa, cải tạo tại Tân An Hội (NĐ 104, QĐ 28)]] (trích đúng Đ1, Đ3, Đ4, Đ6 QĐ 28/2026/QĐ-UBND TP.HCM).

---

## 2026-12-07 · Tranche 03 – Bổ sung 2 Sổ tay & Sách tình huống từ `H:\My Drive\LUẬT VÀ CẨM NANG\`

### Nguồn đã xử lý & Mức độ đọc (Provenance)
| Nguồn | Loại đọc | Nội dung đã trích & Lưu ý hiệu lực |
| --- | --- | --- |
| [[0.So tay hoat dong quan ly dau tu cong nam 2026_]] (83 trang) | **Đọc text trực tiếp (PyMuPDF)** | Mục lục, danh mục văn bản năm 2026, Phần A (3 giai đoạn dự án), Phần B (14 quy trình LCNT & 49 mẫu biểu Phụ lục 2). *Cảnh báo đối chiếu NĐ 193/2026 & TT 73/2026 ở mẫu quyết toán.* |
| [[Sách 500 tình huống ĐẤU THẦU tập 02.Ki Wi]] (122 trang) | **Đọc text trực tiếp (PyMuPDF)** | Toàn bộ mục lục 122 câu hỏi tình huống đấu thầu. *Cảnh báo sách xuất bản `03/08/2017` (Luật 43/2013 & NĐ 63/2014) — chỉ tham khảo tư duy, phải đối chiếu `74/VBHN-VPQH` & `36/2026/VBHN-BTC`.* |

### Trang mới tạo
- Thẻ nguồn: [[0.So tay hoat dong quan ly dau tu cong nam 2026_]] · [[Sách 500 tình huống ĐẤU THẦU tập 02.Ki Wi]]
- Trang Wiki: [[Sổ tay – Trình tự dự án ĐTC 2026 & 14 quy trình LCNT]] · [[Đấu thầu – 122 Tình huống thực tế (Sách Ki Wi Tập 2 - Tham khảo)]]

---

## 2026-12-07 · Tranche 02 – Hoàn tất 6 nhánh còn lại (01, 03, 04, 05, 06, 07)

### Nguồn đã xử lý & Mức độ đọc (Provenance)
- **8 Cẩm nang & Danh mục áp dụng (Google Docs → Markdown, đọc toàn văn):**
  - [[01. Danh mục áp dụng – Xây dựng & QLDA (06-12-2026)]]
  - [[03. Danh mục áp dụng – Quy hoạch – Đất đai (06-12-2026)]]
  - [[04. Danh mục áp dụng – Đầu tư công – Ngân sách (06-12-2026)]]
  - [[04A. Cẩm nang tra nhanh – Công trình chi thường xuyên]]
  - [[04B. Cẩm nang tra nhanh – Kế toán, thanh toán và quyết toán vốn ĐTC]]
  - [[05. Cẩm nang – Tài sản công và bàn giao công trình tại Tân An Hội]]
  - [[06. Tra nhanh – PCCC và CNCH trường học và công trình công]]
  - [[07. Tra nhanh – Môi trường cho dự án trường học, công viên và sửa chữa]]
- **Kiểm tra lớp text 144 PDF thuộc 6 nhánh:** đã quét xác định khả năng trích xuất text trực tiếp (`01`: 43 text / 15 ảnh; `03`: 25 text / 4 ảnh; `04`: 10 text / 25 ảnh; `05`: 3 text / 5 ảnh; `06`: 3 text / 5 ảnh; `07`: 5 text / 1 ảnh). Toàn bộ thông số Điều/Khoản/mốc hiệu lực trong Tranche 02 được tổng hợp từ 8 Cẩm nang đã đối chiếu gốc ở trên; không suy diễn nội dung từ các PDF ảnh ký số chưa OCR.
- **12 trang Wiki mới tạo:** 3 trang nhánh 01, 2 trang nhánh 03, 3 trang nhánh 04, 2 trang nhánh 05, 1 trang nhánh 06, 1 trang nhánh 07.

---

## 2026-12-07 · Tranche 01 – Nhánh Đấu thầu trong nước (Pilot)

### Nguồn đã xử lý & Mức độ đọc (Provenance)
| Nguồn | Loại đọc | Phạm vi đã trích xuất |
| --- | --- | --- |
| [[74-VBHN-VPQH-Luat-Dau-thau]] (`74-VBHN-VPQH-Luat-Dau-thau.pdf`, 90 trang) | **Đọc text trực tiếp (PyMuPDF)** | Lịch sử hợp nhất 5 Luật sửa đổi; Điều 14, 20–28, 39, 40, 45, 68. |
| [[02. Danh mục áp dụng – Đấu thầu (06-12-2026)]] (Google Docs) | **Đọc toàn văn** | Khung áp dụng tại mốc 06/12/2026, VBHN 36/2026, 2 lớp sửa đổi TT 134 & TT 168, cảnh báo TT 80 & mốc 01/03/2027. |
| [[36-2026-VBHN-BTC-Lua-chon-nha-thau]], [[TT-79-2025-TT-BTC-kem-toan-bo-bieu-mau-Ban-tra-cuu]], [[TT-134-2026-TT-BTC-kem-toan-bo-bieu-mau-Ban-tra-cuu]], [[TT-168-2026-TT-BTC-voi-phu-luc-sua-mau-trong-nuoc]] | **PDF ảnh ký số (chưa OCR)** | Ghi nhận phạm vi từ Danh mục áp dụng; chưa trích chi tiết từ PDF ảnh. |

### Trang Wiki đã tạo
- [[Đấu thầu – Khung pháp lý & Mốc hiệu lực 2026–2027]]
- [[Đấu thầu – Hình thức LCNT & Chọn bộ mẫu E-HSMT]]
- [[Đấu thầu – Bảo đảm dự thầu & Bảo đảm thực hiện hợp đồng]]

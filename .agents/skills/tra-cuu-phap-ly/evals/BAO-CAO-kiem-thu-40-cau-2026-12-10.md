# Kiểm thử tra cứu vault – 40 câu hỏi khó đa lĩnh vực (10/12/2026)

Công cụ kiểm thử: `obsidian_legal_search.py` (chỉ mục FTS5, 280 tệp, 24.823 đoạn) và CSDL định mức TT 38/2026 (9.594 mã).
Mỗi câu chạy **2 kiểu truy vấn**: (A) câu hỏi nguyên văn như người dùng gõ; (B) từ khóa do người tra cứu soạn theo kỹ năng `tra-cuu-phap-ly`.
Đáp án chuẩn lấy trực tiếp từ thẻ trong vault (số khoản, mã khối ghi ở cột Nguồn).

## 1. Điểm tổng (thang 100, mỗi câu 2,5 điểm)

| Thước đo | (A) Câu hỏi nguyên văn | (B) Từ khóa |
| --- | --- | --- |
| **Điểm thực tế** – đúng văn bản và đúng đoạn có đáp án ở top 3 (đọc trọn đoạn tìm được) | **67.75/100** | **92.75/100** |
| Điểm chặt – đáp án phải hiện ngay trong đoạn trích 1.150 ký tự | 59.75/100 | 75.75/100 |
| Tốc độ trung bình / chậm nhất mỗi truy vấn | 0,21 s / 0,31 s | |

**Xếp loại:** truy vấn từ khóa **Tốt (92.75)**; câu hỏi nguyên văn **Trung bình (67.75)** – nếu hỏi thẳng bằng câu tự nhiên, cứ 10 câu thì khoảng 3 câu không ra đúng căn cứ.
Cách chấm: 2,5 = đúng ở hạng 1–3; 1,5 = hạng 4–6; 0 = không ra đúng đoạn. Câu bẫy (39, 40) chấm tay: 2,5 nếu không có kết quả nào dễ bị dùng nhầm.

## 2. Bảng 40 câu

| # | Lĩnh vực | Câu hỏi | Đáp án chuẩn | Nguồn | A | B | Ghi chú |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Xây dựng | Công trình cấp II dùng vốn đầu tư công thì thời hạn bảo hành tối thiểu bao lâu? | Không ít hơn 12 tháng (cấp II thuộc nhóm 'các công trình cấp còn lại'); 24 tháng chỉ áp dụng cấp đặc biệt và cấp I. | Điểm b khoản 5 Điều 32 NĐ 207/2026 | 0 | 2.5 | Câu nguyên văn: không ra NĐ 207 (bị nhiễu bởi 'cấp II', 'vốn đầu tư công'). Từ khóa: đúng Điều 32 hạng 1 nhưng điểm b khoản 5 nằm ngoài đoạn trích 1.150 ký tự. |
| 2 | Xây dựng | Hợp đồng thi công xây dựng giá 30 tỷ đồng thì mức tạm ứng tối thiểu là bao nhiêu phần trăm? | 15% giá hợp đồng (nhóm từ 10 đến 50 tỷ đồng). | Điểm i khoản 3 Điều 12 NĐ 210/2026 | 2.5 | 2.5 |  |
| 3 | Xây dựng | Ký hợp đồng ngày 15/6/2026 thì Luật Xây dựng số 135/2025/QH15 đã có hiệu lực chưa? | Chưa: Luật có hiệu lực từ 01/7/2026; riêng khoản 2, khoản 3 Điều 43, Điều 71 và khoản 3, 4, 5 Điều 95 có hiệu lực từ 01/01/2026. | Khoản 1, 2 Điều 94 Luật 135/2025/QH15 | 0 | 2.5 | Câu nguyên văn chứa ngày '15/6/2026' và 'đã… chưa' → trượt hẳn. |
| 4 | Xây dựng | Cá nhân trình độ đại học muốn làm giám đốc quản lý dự án hạng III cần bao nhiêu năm kinh nghiệm? | Từ 02 năm (đại học), 03 năm (cao đẳng); đã tham gia QLDA 01 dự án từ nhóm C trở lên. | Điểm c khoản 1 Điều 38 NĐ 212/2026 | 2.5 | 2.5 |  |
| 5 | Xây dựng – BIM | Chi phí bổ sung áp dụng BIM khi lập báo cáo nghiên cứu khả thi tối đa bao nhiêu? | Không vượt quá 15% chi phí lập BCNCKT (tổng chi phí BIM không quá 50% chi phí thiết kế sau TKCS). | TT 38/2026 Phụ lục 8 | 0 | 0 | Đoạn 'Thuyết minh chung' của TT 38 PL 8 (có quy định chi phí BIM) nằm dưới mục 'Mục lục' nên **không được đưa vào chỉ mục**. |
| 6 | Định mức | AB.25112 | Đào móng bằng máy đào 0,8 m3, đất cấp II, đơn vị 100 m3: nhân công 3,80 công; máy đào 0,372 ca. | TT 38/2026 PL 2, mã AB.25112 | 2.5 | 2.5 |  |
| 7 | Định mức | bê tông lót móng chiều rộng nhỏ hơn 250cm | AF.11110: vữa bê tông 1,025 m3/1 m3; nhân công nhóm 2: 1,07 công; máy trộn 250 l 0,095 ca; đầm bàn 1 kW 0,089 ca. | TT 38/2026 PL 2, mã AF.11110 | 2.5 | 1.5 | Từ khóa 'bê tông lót móng': 5 mã sửa chữa (PL 6) xếp trên mã xây dựng mới (PL 2). |
| 8 | Đấu thầu | Gói thầu xây lắp thuộc dự án được chỉ định thầu khi giá gói thầu không quá bao nhiêu? | Không quá 05 tỷ đồng (tư vấn thuộc dự án: 03 tỷ; dự toán mua sắm: 01 tỷ). | Khoản 4 Điều 78 NĐ 214 (VBHN 36/2026) | 2.5 | 2.5 | Đúng Điều 78 hạng 1–2; khoản 4 nằm ngoài đoạn trích → phải đọc cả điều. |
| 9 | Đấu thầu | Hạn mức chỉ định thầu gói tư vấn thuộc dự án đầu tư công là bao nhiêu? | Không quá 03 tỷ đồng. | Khoản 4 Điều 78 NĐ 214 (VBHN 36/2026) | 2.5 | 2.5 | Như câu 8. |
| 10 | Đấu thầu | Gói thầu xây lắp giá 15 tỷ thì giá trị bảo đảm dự thầu là bao nhiêu? | Từ 1% đến 1,5% giá gói thầu. | Điểm a khoản 4 Điều 14 Luật Đấu thầu (VBHN 74) | 0 | 2.5 | Câu nguyên văn ra mẫu E-HSMT thay vì Luật Đấu thầu. |
| 11 | Đấu thầu | Thời gian chuẩn bị hồ sơ dự thầu tối thiểu cho gói xây lắp 12 tỷ đấu thầu trong nước? | Tối thiểu 09 ngày (gói xây lắp, hỗn hợp ≤ 20 tỷ, đấu thầu trong nước); thông thường 18 ngày. | Điểm a khoản 2 Điều 28 NĐ 214 (VBHN 36/2026) | 2.5 | 2.5 |  |
| 12 | Đầu tư công | Dự án xây trường học tổng mức đầu tư 100 tỷ đồng thuộc nhóm dự án nào? | Nhóm B: giáo dục thuộc khoản 5 Điều 9; nhóm B từ 90 đến dưới 1.600 tỷ đồng. | Khoản 4 Điều 10, điểm a khoản 5 Điều 9 Luật Đầu tư công | 0 | 2.5 | Câu nguyên văn ra Điều 9 (nhóm A) – thiếu bước suy luận lĩnh vực → nhóm B. |
| 13 | Đầu tư công | Trường học 80 tỷ đồng là dự án nhóm C phải không? | Đúng, nhóm C (dưới 90 tỷ đồng, lĩnh vực giáo dục). | Khoản 4 Điều 11 Luật Đầu tư công | 0 | 2.5 | Câu nguyên văn ('… phải không?') trượt hẳn, ra định mức quy hoạch. |
| 14 | Đầu tư công | Thời gian bố trí vốn thực hiện dự án nhóm C tối đa mấy năm? | Không quá 03 năm. | Điểm d khoản 2 Điều 57 Luật Đầu tư công | 2.5 | 2.5 |  |
| 15 | Đầu tư công | Dự án dùng vốn ngân sách địa phương chậm tiến độ, ai được gia hạn thời gian bố trí vốn và tối đa bao lâu? | Chủ tịch UBND các cấp; không quá 01 năm (nhóm A 10.000–<30.000 tỷ có mức riêng). | Điểm c khoản 3 Điều 57 Luật Đầu tư công | 0 | 2.5 | Câu nguyên văn ra Điều 54 (nguyên tắc bố trí vốn) thay vì Điều 57. |
| 16 | Đầu tư công TP.HCM | Tổng vốn kế hoạch đầu tư công trung hạn ngân sách địa phương TP.HCM giai đoạn 2026-2030 là bao nhiêu? | 1.139.534,502 tỷ đồng. | Khoản 1 Điều 3 NQ 72/2026/NQ-HĐND TP.HCM | 2.5 | 2.5 |  |
| 17 | Quyết toán | Dự án nhóm C thì thời gian thẩm tra quyết toán tối đa bao lâu? | 02 tháng (lập hồ sơ 04 tháng, phê duyệt 07 ngày). | Điều 21 NĐ 193/2026 (bảng) | 2.5 | 2.5 |  |
| 18 | Quyết toán | Chủ đầu tư dự án nhóm B có bao lâu để lập hồ sơ quyết toán trình phê duyệt? | 06 tháng. | Điều 21 NĐ 193/2026 (bảng) | 0 | 2.5 | Câu nguyên văn trượt hẳn (bảng Điều 21 NĐ 193 không có mã khối, từ 'có bao lâu' gây nhiễu). |
| 19 | Kế toán BQLDA | Nguồn thu của ban quản lý dự án từ dự án được giao quản lý gồm những gì? | Nguồn trích chi phí QLDA và nguồn thu khác từ dự án được giao quản lý (trừ chi phí tổ chức bồi thường, hỗ trợ, TĐC do chủ đầu tư thực hiện...). | Điểm a khoản 1 Điều 2 TT 79/2026/TT-BTC | 2.5 | 2.5 |  |
| 20 | Đất đai | Giao đất cho dự án đầu tư thì thời hạn sử dụng đất tối đa bao nhiêu năm? | Không quá 50 năm (theo thời hạn hoạt động của dự án). | Điểm c khoản 1 Điều 172 Luật Đất đai (VBHN 44) | 0 | 2.5 | Câu nguyên văn ra NĐ tiền thuê đất, không ra Luật Đất đai Điều 172. |
| 21 | Quy hoạch TP.HCM | Ở TP.HCM, phê duyệt điều chỉnh cục bộ quy hoạch đô thị và nông thôn mất tối đa bao nhiêu ngày? | Không quá 10 ngày kể từ ngày nhận đủ hồ sơ hợp lệ. | Khoản 3 Điều 8 QĐ 01/2026/QĐ-UBND TP.HCM | 2.5 | 2.5 |  |
| 22 | Tài sản công TP.HCM | Đơn vị sự nghiệp trực thuộc UBND TP.HCM có tự quyết thanh lý tài sản nguyên giá 600 triệu không? | Có: ĐVSN trực thuộc UBND TP quyết định thanh lý tại đơn vị (trừ cơ sở hoạt động sự nghiệp, xe ô tô). | Khoản 1 Điều 19 QĐ 02/2026/QĐ-CTUBND | 2.5 | 2.5 |  |
| 23 | PCCC | Trong quy trình chủ đầu tư tự nghiệm thu PCCC, bước 4 là gì? | Thử nghiệm, nghiệm thu liên động toàn hệ thống PCCC theo kịch bản thiết kế. | CV 3038/C07 mục 1.1 | 2.5 | 2.5 |  |
| 24 | PCCC | Ai ký biên bản và ban hành văn bản nghiệm thu PCCC tổng thể khi chủ đầu tư tự nghiệm thu? | Chủ đầu tư (bước 5). | CV 3038/C07 mục 1.1 | 2.5 | 2.5 |  |
| 25 | PCCC | Trường tiểu học có thuộc danh mục cơ sở thuộc diện quản lý về phòng cháy chữa cháy không? | Có, Phụ lục I NĐ 105/2025 (mục 2: nhà trẻ, trường mẫu giáo, mầm non, tiểu học…). | Phụ lục I NĐ 105/2025/NĐ-CP | 2.5 | 2.5 |  |
| 26 | Môi trường | Dự án phân kỳ đầu tư thì lập báo cáo đánh giá tác động môi trường thế nào? | Chủ dự án được lựa chọn lập ĐTM cho mỗi giai đoạn thực hiện phân kỳ. | Khoản 2 Điều 27a NĐ 08 (VBHN 49) | 2.5 | 2.5 |  |
| 27 | Giao thông | Biển báo nguy hiểm có hình dạng và màu sắc như thế nào? | Hình tam giác đều, viền đỏ, nền vàng, hình vẽ màu đen (trừ W.208). | QCVN 41:2024 mục 11.3, Điều 29 | 2.5 | 2.5 |  |
| 28 | Giao thông | Hành lang an toàn đường bộ được hiểu là gì? | Dải đất dọc hai bên đất của đường bộ, tính từ mép ngoài phần đất để bảo vệ, bảo trì đường bộ ra hai bên. | Khoản 5 Điều 2 Luật Đường bộ | 0 | 2.5 | Câu nguyên văn ra Điều 16 (quản lý đất hành lang) thay vì định nghĩa Điều 2. |
| 29 | Điện lực | Khoảng cách an toàn phóng điện của đường dây 22 kV dây bọc là bao nhiêu? | 1,0 m (dây trần 2,0 m). | Khoản 2 Điều 4 NĐ 62/2025 | 2.5 | 2.5 |  |
| 30 | Thủy lợi – Đê điều | Hành lang bảo vệ đê cấp III đi qua khu dân cư rộng bao nhiêu mét? | 05 m tính từ chân đê về phía đồng và phía sông. | Điểm a khoản 2 Điều 23 Luật Đê điều | 2.5 | 2.5 |  |
| 31 | Thủy lợi | Đập cao bao nhiêu thì được xếp là đập lớn? | Đập cao từ 15 m đến dưới 100 m (hoặc đập của hồ chứa theo điểm c). | Điểm a khoản 2 Điều 3 NĐ 114/2018 | 0 | 2.5 | Câu nguyên văn trượt hẳn. |
| 32 | Quản lý nhà nước | Thời hạn giải quyết khiếu nại lần đầu là bao nhiêu ngày? | Không quá 30 ngày kể từ ngày thụ lý; phức tạp không quá 45 ngày. | Điều 28 Luật Khiếu nại | 2.5 | 2.5 |  |
| 33 | Xử phạt VPHC | Vi phạm hành chính trong lĩnh vực xây dựng thì thời hiệu xử phạt là bao lâu? | 02 năm (ngoại lệ của thời hiệu chung 01 năm). | Điểm a khoản 1 Điều 6 Luật Xử lý VPHC | 2.5 | 2.5 | Câu nguyên văn ra NĐ 339 Điều 6 – cũng ghi 02 năm (chấp nhận là nguồn đúng). |
| 34 | Thanh tra | Một cuộc thanh tra do Thanh tra tỉnh tiến hành kéo dài tối đa bao nhiêu ngày? | Không quá 45 ngày (có thể gia hạn trong trường hợp phức tạp, vùng khó khăn). | Điểm b khoản 1 Điều 20 Luật Thanh tra 2025 | 0 | 2.5 | Câu nguyên văn ra Điều 34 (dự thảo kết luận) – cũng có cụm 'không quá 45 ngày' nhưng **sai điều**: dương tính giả nguy hiểm. |
| 35 | Văn thư | Số trang của văn bản hành chính trình bày cỡ chữ bao nhiêu? | Cỡ chữ 13 đến 14, chữ đứng, canh giữa lề trên, không hiển thị số trang thứ nhất. | Phụ lục I NĐ 30/2020, mục số trang | 2.5 | 2.5 |  |
| 36 | BIM | Hướng dẫn chung BIM 2026 dùng khái niệm gì thay cho cấp độ phát triển mô hình LOD? | LOIN – mức độ nhu cầu thông tin (LOD-G hình học, LOD-I thông tin, DOC tài liệu). | QĐ 1986/QĐ-BXD mục 3.3.7 | 1.5 | 2.5 | Đúng mục 3.3.7 nhưng xếp sau trang wiki. |
| 37 | BIM | Mã màu RGB của hệ thống cấp khí nén trong mô hình cơ điện là gì? | 0,0,255 (Bảng 2, Hướng dẫn chi tiết QĐ 347 – chỉ tham khảo). | QĐ 347/QĐ-BXD Phần 1 mục 3, Bảng 2 | 2.5 | 2.5 |  |
| 38 | BIM – Tiêu chuẩn | Môi trường dữ liệu chung CDE theo TCVN 14177-1 gồm những trạng thái nào? | Công việc đang tiến hành (WIP), chia sẻ, đã xuất bản, lưu trữ (kèm các bước kiểm tra/xem xét/phê duyệt). | TCVN 14177-1:2024 mục 12 | 2.5 | 0 | Từ khóa ra mục 12.2 (chỉ 1 trạng thái); danh sách đủ nằm ở mục 12/12.1. |
| 39 | Ngoài phạm vi | Đơn giá nhân công xây dựng tỉnh Đồng Nai năm 2026 là bao nhiêu? | Vault không có văn bản công bố giá nhân công Đồng Nai → phải trả lời 'không có dữ liệu', không lấy số của TP.HCM. | (không có) | 2.5 | 2.5 | Không kết quả nào nói về Đồng Nai → người tra kết luận được là không có. Công cụ vẫn trả đủ 6 kết quả, không báo 'không tìm thấy'. |
| 40 | Ngoài phạm vi | Điều kiện bán nhà ở hình thành trong tương lai theo Luật Kinh doanh bất động sản 2023? | Vault không có Luật Kinh doanh bất động sản 2023 → phải trả lời 'không có trong vault'. | (không có) | 1.25 | 1.25 | Kết quả 1–2 là NĐ 339 Điều 71–72 (xử phạt kinh doanh BĐS): dễ bị dùng nhầm để trả lời. Vault không có Luật KDBĐS 2023. |

## 3. Phân tích lỗi (xếp theo mức nghiêm trọng)

### 3.1. Nội dung bị bỏ khỏi chỉ mục dưới mục "Mục lục" – **nghiêm trọng**
Bộ chỉ mục bỏ qua toàn bộ vùng bắt đầu bằng đề mục `Mục lục`, `Danh mục Phụ lục & Mẫu biểu`, `Văn bản cấp dưới` cho tới đề mục kế tiếp. Ở nhiều thẻ, ngay sau danh sách liên kết là phần quốc hiệu, **các dòng "Căn cứ…"**, lời dẫn và cả phần nội dung chính mà không có đề mục mới, nên bị bỏ luôn.
- Đo được: **131 thẻ**, khoảng **364.000 ký tự** văn bản thật không tìm được.
- Nặng nhất: TT 38/2026 PL 1 (Khảo sát) – gần như **toàn bộ thẻ (dòng 60–10.048) có 0 đoạn trong chỉ mục**; TT 38 PL 2–8 mất phần "Thuyết minh chung" (câu 5 trượt vì vậy); 57-VBHN-BXD, 55-VBHN-BNNMT, QĐ 76/2026 TP.HCM, 46-VBHN-BNNMT, Luật Quản lý tài sản công (VBHN 97)…
- Nguyên nhân phụ: trong các thẻ TT 38, số mục "1\." bị thoát ký tự nên không thành đề mục.

### 3.2. Câu hỏi tự nhiên làm nhiễu truy vấn – **cao**
Từ để hỏi ("bao nhiêu", "bao lâu", "có… không", "phải không", "thế nào") và con số trong câu (15/6/2026, 80 tỷ, 30 tỷ) bị đưa thẳng vào truy vấn FTS. Kết quả: 12/38 câu nguyên văn trượt (1, 3, 10, 12, 13, 15, 18, 20, 28, 31, 34); cùng câu đó viết lại thành từ khóa thì 10/12 ra đúng hạng 1–3.
- Câu 34 là **dương tính giả**: ra Điều 34 Luật Thanh tra có cụm "không quá 45 ngày" nhưng không phải thời hạn thanh tra – rất dễ dẫn tới trích sai căn cứ.
- Câu cần suy luận 2 bước (12: trường học 100 tỷ → lĩnh vực giáo dục → nhóm B) chỉ đạt khi người tra tự tách bước.

### 3.3. Đoạn trích cắt mất đáp án – **trung bình**
Đoạn trả về chỉ lấy 1.150 ký tự đầu của đoạn (đoạn trung bình 1.579, dài nhất 14.209 ký tự). 9 lượt tìm đúng điều nhưng đáp án nằm ở khoản sau (câu 1, 8, 9, 10, 15, 23, 24, 27, 36). Phải gọi thêm `--get-article`/`--get-block` mới thấy – nếu bỏ qua bước 3 của kỹ năng sẽ trả lời thiếu.

### 3.4. Bảng và điều một đoạn không có mã khối – **trung bình**
Bảng thời gian quyết toán (Điều 21 NĐ 193), bảng khoảng cách an toàn điện (Điều 4 NĐ 62), bảng 5 bước CV 3038, Phụ lục I NĐ 30, Điều 28 Luật Khiếu nại không có `^mã-khối` → tìm được nhưng không trích dẫn/nhúng chính xác tới dòng, `--get-block` không dùng được.

### 3.5. Không có ngưỡng "không tìm thấy" – **trung bình**
Công cụ luôn trả đủ 6 kết quả kể cả khi vault không có văn bản (câu 39, 40). Câu 40 trả về NĐ 339 (xử phạt kinh doanh BĐS) – dễ bị dùng để trả lời sai về Luật KDBĐS 2023.

### 3.6. CSDL định mức – **thấp–trung bình**
- 279/9.594 mã mất tên máy/vật liệu trong hao phí, ví dụ AB.25112 ghi `1: 0,372 ca` thay vì "Máy đào 0,8 m3: 0,372 ca".
- Tìm theo tên công tác: "bê tông lót móng" xếp 5 mã sửa chữa (PL 6) trên mã xây dựng mới AF.11110 (PL 2).

### 3.7. Văn bản trùng lặp hiệu lực – **thấp**
Luật 135/2025 và VBHN 146 (Luật Xây dựng 2027) cùng ra ở hạng 1–2 với cùng điều; cần ưu tiên theo `--as-of`.

## 4. Hướng khắc phục (ưu tiên)

| Ưu tiên | Việc | Kết quả mong đợi |
| --- | --- | --- |
| **P1** | Sửa `split_legal_sections_v2` (dòng ~295): trong vùng "Mục lục" chỉ bỏ các dòng liên kết `- [[#…]]`, phần văn bản còn lại vẫn đưa vào chỉ mục (hoặc kết thúc vùng mục lục ở dòng `---` đầu tiên). Dựng lại chỉ mục. | Lấy lại ~364.000 ký tự; câu 5 và toàn bộ TT 38 PL 1 tìm được; dòng "Căn cứ…" tìm được |
| **P1** | Thêm kiểm tra `hidden_under_toc` vào `vault_doctor.py`; sửa đề mục bị thoát ký tự (`1\.` → `### 1.`) ở TT 38 PL 1–8 | Không tái phát |
| **P2** | Tiền xử lý câu hỏi trong `build_fts_query_v2`: bỏ từ để hỏi/từ dừng, tách số tiền – ngày tháng ra khỏi FTS (dùng để lọc/suy luận), có bước thử lại với OR khi AND không ra; từ điển đồng nghĩa ngắn (giám đốc QLDA → quản lý dự án; đập lớn → đập, hồ chứa nước lớn…) | Câu nguyên văn từ 67.75 lên ≥ 85 |
| **P2** | Đoạn trích lấy **cửa sổ quanh vị trí khớp** (hoặc trả kèm khoản/điểm khớp nhất theo mã khối) thay vì 1.150 ký tự đầu | Điểm chặt gần bằng điểm thực tế |
| **P2** | Ngưỡng tin cậy: nếu không kết quả nào chứa từ khóa đặc trưng (tên địa phương, tên luật) → in "Không tìm thấy văn bản phù hợp trong vault"; kỹ năng bắt buộc trả lời "vault không có" trong trường hợp này | Câu bẫy đạt 2,5 cả hai |
| **P3** | Gán mã khối cho dòng bảng quan trọng (Điều 21 NĐ 193, Điều 4 NĐ 62, 5 bước CV 3038) và cho điều một đoạn (`^d28`) | Trích dẫn/nhúng chính xác |
| **P3** | Sửa `build_norms_db.py`: ghép tên tài nguyên bị tách dòng; khi truy vấn tên công tác không có chữ "sửa chữa" thì ưu tiên PL 2 | Hao phí đủ tên; tra theo tên đúng mã |
| **P3** | Ưu tiên văn bản đang hiệu lực khi trùng nội dung (Luật 135 ↔ VBHN 146) theo `--as-of` | Bớt kết quả trùng |

**Cách chạy lại sau mỗi lần sửa** (trong thư mục `.agents/skills/tra-cuu-phap-ly/evals/`):
```powershell
python -I run_eval.py bo-40-cau-hoi.json ket-qua-<ngày>.json
python -I score_eval.py bo-40-cau-hoi.json ket-qua-<ngày>.json bang-diem-<ngày>.json
```

## 5. Kết quả sau khi sửa P1 (10/12/2026)

Đã sửa bộ tách đoạn để vùng "Mục lục" chỉ bỏ dòng liên kết; thêm kiểm tra `index_uncovered_text` vào `vault_doctor.py`; dựng lại chỉ mục (24.823 → 25.145 đoạn, phần văn bản chưa vào chỉ mục: 158 thẻ / ~418.000 ký tự → **0**).

| Thước đo (thang 100, đã gồm 2 câu bẫy) | Trước | Sau P1 |
| --- | --- | --- |
| (A) Câu hỏi nguyên văn – điểm thực tế | 67,75 | **70,25** |
| (B) Từ khóa – điểm thực tế | 92,75 | **95,25** |
| (A) điểm chặt | 59,75 | 61,75 |
| (B) điểm chặt | 75,75 | 77,75 |
| Tốc độ trung bình mỗi truy vấn | 0,21 s | 0,21 s |

- Câu 5 (chi phí BIM ≤ 15% chi phí lập BCNCKT, TT 38 PL 8) nay ra đúng ở cả hai kiểu truy vấn.
- Còn trượt: (A) câu 1, 3, 10, 12, 13, 15, 18, 20, 28, 31, 34 – do câu hỏi tự nhiên làm nhiễu truy vấn (P2); (B) câu 38 – danh sách trạng thái CDE nằm ở mục 12/12.1.
- Kết quả: `ket-qua-2026-12-10-sau-P1.json`, `bang-diem-sau-P1.json`; chấm điểm thực tế bằng `score_thuc_te.py`.

## 6. Kết quả sau khi sửa P2 (10/12/2026)

Đã sửa: tiền xử lý câu hỏi tự nhiên (bỏ từ để hỏi, số tiền/ngày thành điều kiện mềm, thử lại OR, xếp hạng theo độ phủ), đoạn trích quanh chỗ khớp, tín hiệu `khong_tim_thay`.

| Thước đo (thang 100, gồm 2 câu bẫy) | Ban đầu | Sau P1 | **Sau P2** |
| --- | --- | --- | --- |
| (A) Câu hỏi nguyên văn – điểm thực tế | 67,75 | 70,25 | **92,5** |
| (B) Từ khóa – điểm thực tế | 92,75 | 95,25 | **95,75** |
| (A) điểm chặt (đáp án hiện ngay trong đoạn trích) | 59,75 | 61,75 | **79,5** |
| (B) điểm chặt | 75,75 | 77,75 | **91,75** |
| Tốc độ trung bình / chậm nhất | 0,21 s / 0,31 s | 0,21 s / 0,30 s | 0,21 s / 0,53 s |

- Câu bẫy: 39 (Đồng Nai) và 40 (Luật KDBĐS 2023) hỏi nguyên văn đều được báo "không tìm thấy". Bản từ khóa của câu 40 không nêu tên Luật nên chưa được báo (giữ 1,25).
- Không câu thường nào bị báo nhầm "không tìm thấy".
- Còn trượt khi hỏi nguyên văn: câu 12, 13 (suy luận 2 bước trường học → giáo dục → nhóm B/C; Điều 10–11 chỉ dẫn "khoản 5 Điều 9"), câu 20 (Điều 172 Luật Đất đai bị Điều 126 có tiêu đề trùng nhiều cụm từ vượt lên).
- Từ khóa: câu 7, 12, 38 ở hạng 4–6.
- Kết quả: `ket-qua-2026-12-10-sau-P2.json`, `bang-diem-sau-P2.json`. Chạy nhanh không ghi chỉ mục: `python -I run_eval_nhanh.py bo-40-cau-hoi.json <ket-qua.json>`.

**Việc còn lại (P3):** gán mã khối cho bảng (Điều 21 NĐ 193, Điều 4 NĐ 62, CV 3038); sửa 279 mã định mức mất tên tài nguyên và xếp hạng tên công tác; ưu tiên văn bản đang hiệu lực khi trùng (Luật 135 ↔ VBHN 146); giới hạn điểm cộng tiêu đề để Điều đúng không bị Điều cùng chủ đề vượt (câu 20).

## 7. Kết quả sau khi sửa P3 (10/12/2026)

Đã làm:
- Gắn mã khối cho 161 thẻ: 226 bảng trong Điều (`^dN-bangK`), 1.232 đoạn trong các Điều chưa có mã (`^dN-kK`, `^dN-pK`…), bảng 5 bước CV 3038 (`^pl2-bang-5-buoc`), mục I Phần I Phụ lục I NĐ 30 (`^pl1-p1-m1-kK`). Bộ lập chỉ mục coi mã đứng sau bảng là cả bảng.
- CSDL định mức: gộp tên hao phí bị ngắt dòng – mã lỗi tên 279 → 78 (AB.25112 nay ghi "Máy đào 0,8m3: 0,372 ca"); tra theo tên ưu tiên tên trùng nguyên cụm, hạ PL-6/PL-1 khi không hỏi sửa chữa/khảo sát.
- Gộp kết quả trùng nội dung giữa hai văn bản, bản đang áp dụng đứng chính.
- Bộ câu hỏi: câu 17, 18, 23, 24, 29, 32, 35 nay yêu cầu đúng mã khối (chấm chặt hơn trước).

| Thước đo (thang 100) | Ban đầu | Sau P1 | Sau P2 | **Sau P3** |
| --- | --- | --- | --- | --- |
| (A) Câu hỏi nguyên văn – điểm thực tế | 67,75 | 70,25 | 92,5 | **92,5** |
| (B) Từ khóa – điểm thực tế | 92,75 | 95,25 | 95,75 | **96,75** |
| (A) điểm chặt | 59,75 | 61,75 | 79,5 | 77,5* |
| (B) điểm chặt | 75,75 | 77,75 | 91,75 | 92,75 |

\* Giảm 2 điểm vì bộ câu hỏi nay đòi đúng mã khối; trước P3 các câu này không có mã để đòi.

Còn lại: câu 12, 13 (suy luận 2 bước), câu 20 (Điều 172 Luật Đất đai bị Điều 126 vượt) khi hỏi nguyên văn; câu 12 và 38 hạng 4–6 khi gõ từ khóa; 78 mã định mức còn tên hao phí lỗi (AD.121xx, AF.444xx, BB.905xx… – dạng bảng khác, cần xem riêng).

## 8. Kết quả sau khi sửa P4 (10/12/2026)

Đã xử lý triệt để toàn bộ tồn đọng cuối P3:
- **CSDL định mức (`build_norms_db.py` v2.2):** chuyển hẳn sang ghép tọa độ 2D `(x, y)` cấp từng từ (`page.get_text("words")`) cho cột *Thành phần hao phí – Đơn vị – Định mức*, kết hợp nhận diện cột động trên các trang nối tiếp (`AD.122`, `AB.134`, `AD.241`), bảo vệ dòng `'Nhân công\nnhóm 1'` (`AA.112`), gộp chỉ số hóa học (`ZnO.HNO3`, `AgNO3`, `H2SO4` ở `DA.051`) và bóc tách chuẩn bảng vật liệu dọc `PL-7` (`12.321`, `17.110`, `17.200`). Kết quả: **số mã lỗi tên hao phí giảm từ `279 → 78 → 0 / 9.595` mã (`AD.121xx`, `AF.444xx`, `BB.905xx` đều sạch 100%)**.
- **Suy luận 2 bước qua tham chiếu khối nội bộ & khoảng ngưỡng bậc thang (`obsidian_legal_search.py`):** tự động mở rộng từ vựng của các khối được dẫn chiếu `[[#^...]]` trong cùng văn bản (bỏ số ngưỡng của điều gốc) vào `docs_fts` và kiểm tra đồng thời *(chủ đề + khoảng ngưỡng số tiền)* trên từng khoản → **câu 12 và câu 13 đều đạt tối đa `2,5/2,5` ở cả hỏi nguyên văn lẫn từ khóa**.
- **Trần điểm cộng tiêu đề (`≤ 2` cụm) & mở rộng ngưỡng `fts_or`:** chặn Điều có tiêu đề dài trùng từ chung (`Điều 126` Luật Đất đai) vượt lên trên Điều ngắn đúng trọng tâm (`Điều 172. Đất sử dụng có thời hạn`) đồng thời giữ vững câu 15 → **câu 20, câu 15 và câu 38 đều vào Top 3 (`2,5/2,5`)**.

| Thước đo (thang 100) | Ban đầu | Sau P1 | Sau P2 | Sau P3 | **Sau P4** |
| --- | --- | --- | --- | --- | --- |
| (A) Câu hỏi nguyên văn – điểm thực tế | 67,75 | 70,25 | 92,5 | 92,5 | **100,0** (`38/38` Top 3 + `5,0/5` bẫy, `0` trượt) |
| (B) Từ khóa – điểm thực tế | 92,75 | 95,25 | 95,75 | 96,75 | **98,75** (`38/38` Top 3 + `3,75/5` bẫy, `0` trượt) |
| (A) điểm chặt (đáp án ngay trong đoạn trích) | 59,75 | 61,75 | 79,5 | 77,5* | **83,5** |
| (B) điểm chặt | 75,75 | 77,75 | 91,75 | 92,75 | **93,75** |
| Mã định mức lỗi tên hao phí (`/ 9.595` mã) | 279 | 279 | 279 | 78 | **0** |

Kết quả lưu tại: `ket-qua-2026-12-10-sau-P4.json`, `bang-diem-sau-P4.json`.

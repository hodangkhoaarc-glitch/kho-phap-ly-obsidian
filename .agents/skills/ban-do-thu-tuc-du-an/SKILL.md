---
name: ban-do-thu-tuc-du-an
description: "Lập Bản đồ thủ tục dự án đầu tư xây dựng từ A–Z (Đầu tư công, Chi thường xuyên sửa chữa/cải tạo, Dự án giao thời 2026–2027) từ 1 câu mô tả dự án: tự phân luồng nguồn vốn, xác định hồ sơ kỹ thuật (BCKTKT/BCNCKT), thẩm quyền thẩm định & phê duyệt, hình thức lựa chọn nhà thầu, quy trình PCCC, hồ sơ thanh quyết toán Kho bạc, bàn giao tài sản công và tự động cảnh báo bẫy hiệu lực theo ngày triển khai. Kích hoạt khi người dùng hỏi về trình tự/thủ tục/lộ trình làm một dự án hoặc công trình cụ thể (ví dụ: 'dự án 8 tỷ làm những bước gì', 'cải tạo trường học cần thủ tục gì', 'ai phê duyệt dự án này', 'dùng vốn chi thường xuyên hay đầu tư công')."
---

# Skill: Bản đồ Thủ tục Dự án Đầu tư Xây dựng (A–Z)

> **Nguyên tắc tối thượng:** Skill này dùng để dựng **lộ trình thực thi liên ngành có căn cứ pháp lý gốc 100%** dựa trên Kho Pháp lý Obsidian (`240` thẻ văn bản, `wiki/cross-links/`, `obsidian_legal_search.py` v2.0 và `norms.sqlite`). **TUYỆT ĐỐI KHÔNG** dùng kiến thức nhớ mang máng từ luật cũ (Luật XD 50/2014, NĐ 136/2020, TT 12/2021, TT 91/2025…) khi chưa kiểm tra mốc hiệu lực `--as-of`.

---

## Bước 1 — Tiếp nhận & Bóc tách 6 tham số đầu vào (Thiếu gì hỏi gọn tối đa 1 lượt)

Từ mô tả của người dùng, tách ngay 6 tham số sau:
1. **Loại công trình & Tính chất:** Xây mới / Cải tạo, nâng cấp / Bảo trì giữ nguyên công năng / Mua sắm thiết bị rời; Loại công trình (Trường học, Giao thông, Trụ sở, HTKT, Thủy lợi…); Quy mô tầng & diện tích sàn (nếu là nhà/trường học để kiểm tra ngưỡng PCCC).
2. **Tổng mức đầu tư / Dự toán dự kiến:** (đơn vị tỷ đồng / triệu đồng; tách riêng phần GPMB nếu có).
3. **Nguồn vốn:** Vốn **Đầu tư công** (NSNN chi ĐTPT) hay **Chi thường xuyên** (sự nghiệp/quản lý hành chính) hay **CTMTQG** hay **vốn khác**.
4. **Cấp quyết định đầu tư & Địa bàn:** Cấp xã / Cấp tỉnh; có áp dụng đặc thù TP.HCM (ví dụ `QĐ 28/2026/QĐ-UBND`, `QĐ 02/2026/QĐ-CTUBND`) hay áp dụng khung chung toàn quốc.
5. **Mốc thời gian thực hiện (BẮT BUỘC cho `--as-of`):** Ngày/tháng dự kiến trình duyệt chủ trương, duyệt BCKTKT/dự án, duyệt KHLCNT. Nếu là **dự án giao thời** (đã duyệt trước `01/07/2026` hoặc trước `09/09/2026`), ghi rõ từng mốc ngày cũ–mới.
6. **Cơ cấu gói thầu dự kiến (nếu có):** Giá gói xây lắp, gói thiết bị, các gói tư vấn.

> **Xử lý khi thiếu thông tin:**
> - Nếu thiếu **Nguồn vốn** hoặc **Tổng mức đầu tư** hoặc **Mốc thời gian**: **ưu tiên trình bày ngay theo giả định phổ biến nhất (ghi rõ dòng giả định ở đầu)** kèm ghi chú nhanh *"Nếu dự án của anh/chị thuộc nguồn vốn/mốc ngày khác thì đổi theo nhánh tương ứng bên dưới"* — chỉ dừng hỏi lại nếu câu hỏi quá mơ hồ đến mức không xác định được công trình gì.

---

## Bước 2 — Phân luồng gốc theo 3 trục quyết định

Đọc nhanh bảng đối chiếu tại [references/ma-tran-phan-loai-va-moc-hieu-luc.md](references/ma-tran-phan-loai-va-moc-hieu-luc.md) để khóa đúng nhánh:

1. **Trục 1 — Phân luồng Nguồn vốn (QUYẾT ĐỊNH LUẬT CHƠI):**
   - **Nhánh ĐTC (Vốn Đầu tư công):** Áp chuỗi `03/VBHN-VPQH` (Luật ĐTC) → `NĐ 85/2025` → `Luật XD 135/2025` → `91/2026/VBHN-NĐ-BXD` (`NĐ 217/2026`) + `NĐ 206/2026` + `TT 38/2026` → `74/VBHN-VPQH` + `36/2026/VBHN-NĐ-BTC` → `NĐ 210/2026` + `NĐ 207/2026` → `NĐ 254/2025` + `NĐ 193/2026` + `TT 73/2026`.
   - **Nhánh CTX (Vốn Chi thường xuyên):** Áp `NĐ 104/2026/NĐ-CP` (hiệu lực `31/03/2026`, thay NĐ 98/2025) + quy định phân cấp địa phương (tại TP.HCM là `QĐ 28/2026/QĐ-UBND`, hiệu lực `15/05/2026`), tách rạch ròi 4 tiểu nhánh:
     - *Bảo dưỡng giữ nguyên công năng, quy mô, tiêu chuẩn kỹ thuật ban đầu:* loại trừ khỏi NĐ 104 (`điểm c K2 Đ1`), áp `TT 65/2021/TT-BTC` + `NĐ 207/2026` + `TT 32/2026`.
     - *Cải tạo, nâng cấp, mở rộng, xây mới hạng mục trong dự án đã ĐTXD **< 500 triệu**:* không bắt lập BCKTKT, thanh toán `Đ6 NĐ 347/2025`, quyết toán NS năm.
     - *Cải tạo, nâng cấp, mở rộng, xây mới hạng mục **500 triệu – 20 tỷ**:* bắt buộc lập **BCKTKT**, thanh toán dẫn chiếu `NĐ 254/2025`, lập **cả 2 loại quyết toán** (quyết toán NS năm + quyết toán DAHT theo `NĐ 193/2026` & `TT 73/2026`).
     - *Xây mới độc lập hoặc **> 20 tỷ**:* **KHÔNG được dùng Chương VI NĐ 104/2026** — cảnh báo ngay!
   - **Nhánh Giao thời (Chuyển tiếp 2025–2026–2027):** Bắt buộc tra Điều khoản chuyển tiếp (`Đ95 Luật 135/2025`, `Đ75–76 VBHN 91/2026`, `Đ36 NĐ 206/2026`, `Đ6 QĐ 28/2026`) để phân định rõ khâu nào tiếp tục theo luật cũ, khâu nào chuyển sang luật mới.

2. **Trục 2 — Phân luồng Hồ sơ kỹ thuật & Thẩm định:**
   - **BCKTKT vs BCNCKT:** Theo `điểm b khoản 2 Điều 27 VBHN 91/2026` (hiệu lực `01/07/2026`), dự án có TMĐT **≤ 40 tỷ đồng** (không gồm GPMB, tiền SDĐ) hoặc dự án sửa chữa bảo trì nhóm C chỉ cần lập **BCKTKT**.
   - **Thẩm định CQCM về xây dựng:** Theo `khoản 2 Điều 27 Luật 135/2025` & `Điều 31 VBHN 91/2026`, dự án chỉ lập BCKTKT **không yêu cầu thẩm định tại CQCM về xây dựng** — Người QĐĐT tự tổ chức thẩm định và phê duyệt. (Nếu > 40 tỷ lập BCNCKT hoặc thuộc diện ảnh hưởng lớn đến cộng đồng/an toàn: phải đối chiếu `Cross-Link 01` và `Cross-Link 02`!).

3. **Trục 3 — Kiểm tra các thủ tục chuyên ngành đi kèm (không bỏ sót!):**
   - **PCCC & CNCH:** Kiểm tra ngưỡng `Phụ lục III NĐ 347/2026` (hiệu lực `15/09/2026`) + quy trình 5 bước CĐT tự nghiệm thu PCCC (`CV 3038/C07`, `NQ 66.18/2026`).
   - **Môi trường:** Rà xem thuộc diện đăng ký môi trường / giấy phép môi trường / ĐTM không (`wiki/topics/Môi trường – Thủ tục ĐTM, Phế thải xây dựng & Tiếng ồn, Độ rung.md`).
   - **Quy hoạch / Đất đai / GPMB:** Kiểm tra sự phù hợp quy hoạch (`Đ56 NĐ 70/2026`) nếu là xây mới hoặc mở rộng ngoài ranh cũ.
   - **CSDL HĐXD & Giám sát ĐTC:** Cập nhật mã định danh trên `csdlhdxd.gov.vn` (`TT 39/2026/TT-BXD`) và báo cáo GSĐT trên hệ thống MOF (`NĐ 19/2026`, `TT 44/2026`).

---

## Bước 3 — Tra cứu xác thực trực tiếp trên Kho Pháp lý Obsidian (BẮT BUỘC)

Trước khi viết câu trả lời cuối, **BẮT BUỘC** thực hiện tối thiểu các bước xác thực sau bằng `obsidian_legal_search.py` (với `--as-of YYYY-MM-DD` đúng mốc thời gian của dự án!):

1. **Đọc chuỗi Cross-Link liên quan trong `wiki/cross-links/`:**
   - Xây dựng / BCKTKT / Chi phí: `Cross-Link 02 · Thẩm định, Phê duyệt & Chi phí BCKTKT – BCNCKT.md`
   - Đấu thầu / Hạn mức / E-HSMT: `Cross-Link 03 · Đấu thầu, Hạn mức & Lớp sửa đổi E-HSMT.md`
   - PCCC trường học / công trình công: `Cross-Link 04 · PCCC Trường học & Công trình công.md`
   - Hợp đồng / Bảo hành / Thanh quyết toán / Tài sản công: `Cross-Link 05 · Hợp đồng, Bảo hành, Thanh quyết toán & Tài sản công.md`
   - Trình tự tổng thể ĐTC: `wiki/topics/Sổ tay – Trình tự dự án ĐTC 2026 & 14 quy trình LCNT.md`
   - Chi thường xuyên: `wiki/topics/Chi thường xuyên – Công trình sửa chữa, cải tạo tại Tân An Hội (NĐ 104, QĐ 28).md`

2. **Chạy kiểm chứng thực tế bằng `obsidian_legal_search.py` với `--as-of`:**
   ```bash
   # Kiểm chứng ngưỡng BCKTKT & thẩm định tại ngày dự kiến
   python "H:\My Drive\2. Obsidian Vault\.agents\skills\tra-cuu-phap-ly\scripts\obsidian_legal_search.py" "Báo cáo kinh tế kỹ thuật thẩm định phê duyệt" --linh-vuc 01 --as-of YYYY-MM-DD --top 3

   # Kiểm chứng hạn mức chỉ định thầu tại ngày duyệt KHLCNT (bắt bẫy 09/09/2026!)
   python "H:\My Drive\2. Obsidian Vault\.agents\skills\tra-cuu-phap-ly\scripts\obsidian_legal_search.py" "chỉ định thầu hạn mức" --linh-vuc 02 --as-of YYYY-MM-DD --follow-links --top 3

   # Tra nhanh định mức chi phí QLDA / Tư vấn PL-8 TT 38/2026 nếu cần báo tỷ lệ %
   python "H:\My Drive\2. Obsidian Vault\.agents\skills\tra-cuu-phap-ly\scripts\obsidian_legal_search.py" --get-norm "Bảng 1.1 quản lý dự án"
   ```
   > Nếu cài trên máy khác, dùng đường dẫn tương đối `.agents/skills/tra-cuu-phap-ly/scripts/obsidian_legal_search.py` từ thư mục gốc của Kho Pháp lý.

3. **Kiểm tra 5 bẫy bắt buộc (Self-Audit Checklist trước khi xuất):**
   - [ ] Đã đối chiếu **mốc hiệu lực `--as-of`** cho từng văn bản chính (`31/03/2026`, `15/05/2026`, `01/07/2026`, `09/09/2026`, `15/09/2026`, `01/01/2027`) — không áp dụng ngược?
   - [ ] Nếu là **Chi thường xuyên**: đã cảnh báo rõ **không dùng mốc 500 triệu của NĐ 104/2026 làm hạn mức chỉ định thầu**?
   - [ ] Nếu là **Trường học / Công trình công**: đã kiểm tra ngưỡng PCCC theo **Phụ lục III NĐ 347/2026** (bỏ tiêu chí khối tích m³ cũ) và nhắc **5 bước tự nghiệm thu CV 3038/C07**?
   - [ ] Nếu có **thẩm tra BCKTKT** theo `TT 38/2026`: đã nhắc hệ số **`k = 1,2`** tại Mục 4.4 PL VIII?
   - [ ] Phần **Quyết toán DAHT**: đã dẫn đúng **`NĐ 193/2026` + `TT 73/2026`** (không dùng nhầm `TT 91/2025` cũ)?

---

## Bước 4 — Cấu trúc đầu ra chuẩn (Chuyên nghiệp, tự nhiên, copy gửi đi dùng được ngay)

Trình bày câu trả lời bằng tiếng Việt hành chính – QLDA mạch lạc như chuyên viên nhiều kinh nghiệm tham mưu trực tiếp. **Tuyệt đối không dùng emoji/icon, mũi tên ký tự đặc biệt, dấu backtick bọc ngày tháng/số hiệu văn bản, mã wikilink `[[...]]`, mã block `^...` hay thuật ngữ kỹ thuật hệ thống** để người dùng có thể copy gửi thẳng Zalo/Word/Email cho lãnh đạo và đồng nghiệp đọc hiểu ngay.

Bố cục gọn trong **5 mục rõ ràng**:

1. **Tóm tắt phân loại và lưu ý quan trọng tại thời điểm triển khai**
   - Phân loại rõ: nguồn vốn, loại hồ sơ kỹ thuật phải lập (BCKTKT hay BCNCKT), có phải trình cơ quan chuyên môn về xây dựng thẩm định hay không, và có thuộc diện thẩm định PCCC hay môi trường không.
   - Nêu bật các lưu ý hiệu lực chuyển tiếp ngay trên đầu bằng văn xuôi tự nhiên (ví dụ: chưa tới ngày 09/09/2026 thì chưa được áp dụng hạn mức chỉ định thầu mới của Nghị định số 349/2026/NĐ-CP).

2. **Lộ trình thủ tục theo 4 giai đoạn**
   - Trình bày bằng bảng 4 cột gọn: `Giai đoạn` | `Thủ tục cần làm theo thứ tự` | `Thẩm quyền phê duyệt` | `Căn cứ pháp lý (Điều, Khoản, Số hiệu)`.
   - Chia đủ 4 giai đoạn: (1) Chuẩn bị đầu tư và chủ trương; (2) Khảo sát, lập, thẩm định và phê duyệt BCKTKT hoặc BCNCKT; (3) Kế hoạch lựa chọn nhà thầu và tổ chức chọn nhà thầu; (4) Thi công, giám sát, nghiệm thu, thanh quyết toán Kho bạc và bàn giao tài sản công.

3. **Hình thức lựa chọn nhà thầu dự kiến và các thông số cần lưu ý**
   - Tách rõ gói tư vấn, gói xây lắp, gói thiết bị hoặc hàng hóa theo đúng hạn mức tại thời điểm duyệt kế hoạch lựa chọn nhà thầu (kèm lưu ý ưu đãi doanh nghiệp nhỏ và siêu nhỏ nếu gói xây lắp không quá 5 tỷ đồng, và lưu ý ghép đủ 3 lớp Thông tư mẫu E-HSMT gồm Thông tư 79/2025, 134/2026 và 168/2026/TT-BTC).
   - Nêu thêm tỷ lệ chi phí quản lý dự án tham khảo theo Thông tư 38/2026/TT-BXD và mức bảo hành công trình theo Điều 32, Điều 33 Nghị định 207/2026/NĐ-CP nếu có đủ thông tin loại công trình và quy mô.

4. **Danh mục biểu mẫu cần chuẩn bị theo từng khâu**
   - Tra từ [references/bo-bieu-mau-theo-giai-doan.md](references/bo-bieu-mau-theo-giai-doan.md) và chỉ liệt kê đúng những mẫu dự án này phải dùng.

5. **Lưu ý đối chiếu bản gốc và thông tin cần làm rõ thêm (nếu có)**
   - Nếu có trích dẫn từ văn bản nguồn là bản quét OCR, ghi chú ngắn gọn bằng câu văn tự nhiên nhắc đối chiếu bản gốc Công báo trước khi ký ban hành.
   - Nếu người dùng cung cấp thiếu thông số (ví dụ chưa nêu số tầng hoặc diện tích sàn trường học để chốt diện thẩm định PCCC), hỏi gọn 1–2 ý ở cuối để chốt chính xác.

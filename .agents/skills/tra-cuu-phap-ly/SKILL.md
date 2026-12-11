---
name: tra-cuu-phap-ly
description: "Tra cứu chính xác quy định pháp luật, hiệu lực chuyển tiếp 2026–2027, biểu mẫu QLDA, trích dẫn căn cứ chuẩn Nghị định 30/2020/NĐ-CP và định mức xây dựng 5 chữ số TT 38/2026/TT-BXD trực tiếp trên Kho Pháp lý Obsidian bằng bộ máy SQLite FTS5/BM25 v2.0 + Block ID + norms.sqlite. Sử dụng mọi lúc khi hỏi đáp pháp lý, đối chiếu điều khoản, rà soát hồ sơ hoặc tra mã định mức."
---

# KỸ NĂNG TRA CỨU PHÁP LÝ & ĐỊNH MỨC OBSIDIAN v2.0 (`tra-cuu-phap-ly`)

Kỹ năng lõi dùng để tra cứu 100% cục bộ, tốc độ `< 1 giây`, không phụ thuộc mạng và hoạt động đa nền tảng (Windows/macOS/Linux) cho công tác **Quản lý dự án đầu tư xây dựng**.

> **Phối hợp skill:** Nếu người dùng yêu cầu lập **lộ trình/bản đồ thủ tục từ A–Z** cho một dự án cụ thể (phân luồng vốn ĐTC/Chi thường xuyên, thẩm quyền, hình thức LCNT, PCCC, mẫu biểu), kích hoạt hoặc phối hợp cùng skill `ban-do-thu-tuc-du-an`.

---

## 1. Quy trình 4 Bước Bắt buộc (Chống ảo giác 100%)

1. **Bước 1 – Định hướng hiệu lực & chuỗi liên kết chéo:**
   - Đọc nhanh `wiki/index.md` và trang `wiki/cross-links/` hoặc `wiki/topics/` tương ứng để nắm quy định chuyển tiếp, bẫy hiệu lực 2026–2027 và các lớp thông tư sửa đổi đè lên nhau (ví dụ `TT 79/2025 + TT 134/2026 + TT 168/2026`).
2. **Bước 2 – Truy vấn chỉ mục `obsidian_legal_search.py` v2.0:**
   - Lọc theo `--linh-vuc` (`01`..`11` hoặc tên lĩnh vực), bật `--follow-links` và truyền `--as-of YYYY-MM-DD` nếu đang kiểm tra cho một văn bản/hợp đồng có ngày ký cụ thể.
   - Công cụ tự động đồng bộ gia tăng (incremental sync) nếu có ghi chú mới hoặc vừa sửa trong Vault.
   - Có thể gõ thẳng câu hỏi tự nhiên: công cụ tự bỏ từ để hỏi ("bao nhiêu", "bao lâu", "phải không", "là gì", "đã… chưa"), coi số tiền/tỷ lệ/ngày là điều kiện mềm và tự thử lại bằng OR khi AND quá chặt. Câu cần suy luận 2 bước (vd *trường học 100 tỷ → lĩnh vực giáo dục → nhóm B*) vẫn nên tách thành từ khóa của từng bước.
   - **Nếu kết quả có `khong_tim_thay` (JSON) hoặc dòng `⛔ KHÔNG TÌM THẤY` (văn bản): trả lời rằng vault chưa có văn bản đó, không dùng các kết quả kèm theo làm căn cứ** (vd hỏi Luật Kinh doanh bất động sản, đơn giá tỉnh khác ngoài TP.HCM).
   - Kết quả có `ban_trung_noi_dung` (vd Luật 135/2025 ↔ VBHN 146/2026): cùng nội dung ở hai văn bản, bản đứng chính là bản đang áp dụng; nêu cả hai nếu câu hỏi liên quan mốc sửa đổi 2027.
   - Bảng trong Điều có mã khối riêng `^dN-bangK` (vd `--get-block "ND-193-2026" "d21-bang1"` trả nguyên bảng thời gian quyết toán).
   - Đoạn trích (`snippet`) là cửa sổ quanh chỗ khớp nhất, `snippet_block_ids` là mã khối trong cửa sổ đó – vẫn phải sang Bước 3 lấy trọn Điều/Khoản trước khi trích dẫn.
3. **Bước 3 – Trích nguyên văn Điều / Khoản / Mã định mức:**
   - Dùng `--get-article "<văn bản>" "<số điều>"` hoặc `--get-block "<card>" "<block_id>"` để lấy trọn vẹn toàn văn Điều/Khoản kèm các Điểm `a), b), c)`.
   - Khi cần dòng *"Căn cứ..."* để đưa vào Tờ trình, Quyết định, Hợp đồng: chạy `--format-citation "<văn bản>"` và đối chiếu nguyên văn 100% (Rule 12).
   - Khi cần tra định mức dự toán `TT 38/2026/TT-BXD` và lớp sửa đổi, bổ sung `TT 85/2026/TT-BXD` (hiệu lực từ `15/01/2027`): chạy `--get-norm "<mã 5 số hoặc tên công tác>"` kèm `--as-of YYYY-MM-DD` nếu kiểm tra theo ngày cụ thể (nếu bỏ qua `--as-of`, hệ thống tự động dùng ngày hiện tại: trước `15/01/2027` áp dụng TT 38/2026 kèm lưu ý sắp sửa đổi; từ `15/01/2027` tự động áp dụng định mức mới theo TT 85/2026). Dữ liệu `norms.sqlite` đã đóng gói sẵn trong `.agents/skills/tra-cuu-phap-ly/data/norms.sqlite`, đồng thời 8 file Phụ lục `TT-38-2026-PL-1`..`PL-8.md` và 4 file Phụ lục `TT-85-2026-PL-1`..`PL-4.md` đã được kẻ bảng Markdown chuẩn để mở đối chiếu trực tiếp thuyết minh & hướng dẫn áp dụng.
4. **Bước 4 – Trình bày tự nhiên, chuyên nghiệp như chuyên viên pháp lý (copy gửi người khác đọc hiểu ngay):**
   - **Đi thẳng vào kết luận** trong 1–2 câu đầu tiên bằng văn xuôi tự nhiên, dứt khoát; sau đó trình bày căn cứ pháp lý rõ ràng theo chuẩn hành chính Việt Nam (ví dụ: *Khoản 3 Điều 57 Luật Xây dựng số 135/2025/QH15*, *Điểm b Khoản 1 Điều 25 Nghị định số 207/2026/NĐ-CP*) và lưu ý thực tế nếu có.
   - **Tuyệt đối không dùng ký tự đặc biệt, biểu tượng hay thuật ngữ kỹ thuật làm rối bản copy:**
     - Không chèn emoji/icon (như cảnh báo đỏ, vàng, dấu tick, mũi tên ký tự đặc biệt).
     - Không bọc ngày tháng, số hiệu văn bản, số tiền hay tên biểu mẫu trong dấu backtick kỹ thuật (viết tự nhiên: ngày 01/07/2026, Thông tư số 38/2026/TT-BXD, Mẫu 02.a/TT, 5 tỷ đồng).
     - Không chèn mã wikilink thô (`[[...]]`), mã block (`^d...-k...`), tên file kỹ thuật hay các từ như "trong Vault", "chỉ mục FTS", "--as-of" vào nội dung trả lời pháp lý.
   - **Diễn đạt cảnh báo bằng lời tự nhiên:** Nếu văn bản chưa có hiệu lực tại ngày ký hoặc là bản quét OCR, viết gọn bằng câu tiếng Việt bình thường (ví dụ: *"Lưu ý: Quy định này có hiệu lực từ ngày 09/09/2026, không áp dụng ngược cho hồ sơ ký trước ngày này."* hoặc *"Lưu ý: Bản lưu hiện tại là bản quét OCR, nên đối chiếu lại bản gốc Công báo trước khi ký ban hành."*).
   - **Linh hoạt hình thức:** Chỉ kẻ bảng khi có nhiều mốc thời gian, nhiều hạn mức hoặc so sánh cũ–mới; với câu hỏi đơn, viết đoạn văn ngắn và gạch đầu dòng mạch lạc như người làm nghề trao đổi công việc thực tế.

---

## 2. Lệnh Gọi Nhanh Công cụ

```powershell
# 1. Tìm điều khoản theo lĩnh vực + kiểm tra hiệu lực tại ngày ký + mở rộng liên kết chéo
python "H:\My Drive\2. Obsidian Vault\.agents\skills\tra-cuu-phap-ly\scripts\obsidian_legal_search.py" "thời hạn bảo hành công trình cấp III" --linh-vuc "Xây dựng" --as-of 2026-12-15 --follow-links

# 2. Tìm thẳng theo số Điều hoặc Nhóm dự án (hỗ trợ đầy đủ token 1 ký tự & từ viết tắt PCCC, BCKTKT, LCNT...)
python "H:\My Drive\2. Obsidian Vault\.agents\skills\tra-cuu-phap-ly\scripts\obsidian_legal_search.py" "Điều 3 Luật Xây dựng" --linh-vuc 01
python "H:\My Drive\2. Obsidian Vault\.agents\skills\tra-cuu-phap-ly\scripts\obsidian_legal_search.py" "dự án nhóm C" --linh-vuc 04

# 3. Đọc trọn vẹn 1 Khoản kèm các Điểm con theo Block ID (kể cả khoản sửa đổi trong VBHN)
python "H:\My Drive\2. Obsidian Vault\.agents\skills\tra-cuu-phap-ly\scripts\obsidian_legal_search.py" --get-block "36-2026-VBHN-BTC-Lua-chon-nha-thau" "d78-k4"

# 4. Xuất câu "Căn cứ..." chuẩn Nghị định 30/2020/NĐ-CP & Rule 12 (cảnh báo tự động nếu là VBHN)
python "H:\My Drive\2. Obsidian Vault\.agents\skills\tra-cuu-phap-ly\scripts\obsidian_legal_search.py" --format-citation "ND-210-2026"

# 5. Lọc đúng văn bản theo số hiệu (không khớp nhầm chuỗi con) & lọc riêng biểu mẫu
python "H:\My Drive\2. Obsidian Vault\.agents\skills\tra-cuu-phap-ly\scripts\obsidian_legal_search.py" "hiệu lực" --van-ban "38/2026/TT-BXD" --as-of 2026-05-15 --top 3
python "H:\My Drive\2. Obsidian Vault\.agents\skills\tra-cuu-phap-ly\scripts\obsidian_legal_search.py" "Mẫu 02.a/TT" --only-forms --top 5

# 6. Tra mã định mức 5 chữ số hoặc bảng tỷ lệ chi phí QLDA/Tư vấn (TT 38/2026/TT-BXD PL-1..PL-8)
python "H:\My Drive\2. Obsidian Vault\.agents\skills\tra-cuu-phap-ly\scripts\obsidian_legal_search.py" --get-norm "AD.12111"
python "H:\My Drive\2. Obsidian Vault\.agents\skills\tra-cuu-phap-ly\scripts\obsidian_legal_search.py" --get-norm "Bảng 1.1 quản lý dự án"

# 7. Kiểm định sức khỏe toàn bộ Vault (liên kết, block ID, OCR, mốc hiệu lực 2027)
python "H:\My Drive\2. Obsidian Vault\.agents\skills\tra-cuu-phap-ly\scripts\vault_doctor.py"
```

> **Lưu ý quản trị:** `build_norms_db.py` chỉ dùng trên máy quản trị có 8 file PDF gốc TT 38/2026 để dựng lại `norms.sqlite` khi có thông tư định mức mới; người dùng tra cứu hằng ngày không cần chạy script này.

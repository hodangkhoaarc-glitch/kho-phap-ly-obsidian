# Hướng dẫn bắt buộc cho AI Agent (Codex / Antigravity / Claude)

Kho dữ liệu này là **Kho Pháp lý Obsidian – Quản lý Dự án Đầu tư Xây dựng** của **Ban Quản lý dự án đầu tư xây dựng xã Tân An Hội (Thành phố Hồ Chí Minh)** tại:
`H:\My Drive\2. Obsidian Vault`

## 1. Quy tắc tối thượng: Bắt buộc tra Kho cục bộ trước
Khi người dùng hỏi về pháp luật (xây dựng, đấu thầu, đầu tư công, quy hoạch, đất đai, PCCC, môi trường, giao thông, hạ tầng kỹ thuật, thủy lợi, tài sản công, công vụ), tiêu chuẩn/quy chuẩn kỹ thuật, hoặc định mức xây dựng (`TT 38/2026/TT-BXD`, `TT 85/2026/TT-BXD`):

1. **TUYỆT ĐỐI KHÔNG tự tìm kiếm trên mạng (web search) hoặc trả lời theo trí nhớ** khi chưa tra cứu trong Kho Pháp lý cục bộ này.
2. **Quy trình tra cứu 3 bước bắt buộc:**
   - **Bước 1 (Định hướng hiệu lực & liên kết chéo):** Đọc trước tại `wiki/index.md`, `wiki/cross-links/`, `wiki/topics/` hoặc `00_Obsidian/01_Cam_nang_va_Danh_muc/` để chốt đúng văn bản đang áp dụng, điều khoản chuyển tiếp và các văn bản sửa đổi/bổ sung.
   - **Bước 2 (Truy vấn bộ máy tìm kiếm cục bộ SQLite FTS5/BM25):** Chạy script:
     `python ".agents/skills/tra-cuu-phap-ly/scripts/obsidian_legal_search.py" --vault "H:\My Drive\2. Obsidian Vault" "<từ khóa>"`
     Hỗ trợ các cờ: `--get-article`, `--get-block`, `--get-norm`, `--as-of YYYY-MM-DD`, `--format-citation`.
   - **Bước 3 (Kiểm chứng nguyên văn):** Mở trực tiếp file `.md` tương ứng trong `00_Obsidian/02_Van_ban_phap_ly/` hoặc `00_Obsidian/03_Tai_lieu_lam_sach/` để đọc đúng Điều, Khoản, Điểm trước khi kết luận.
3. Chỉ được tra cứu bên ngoài khi đã kiểm tra đầy đủ trong kho cục bộ mà **không có văn bản đó**, và phải nói rõ với người dùng là chưa tìm thấy trong kho cục bộ.

## 2. Văn phong & Trình bày bắt buộc
Tuân thủ đầy đủ quy chuẩn tại `.agents/rules/01-phong-cach-tra-cuu.md`:
- **Ngôn ngữ:** Tiếng Việt chuẩn hành chính – đầu tư xây dựng; đi thẳng vào kết luận (1–2 câu đầu), sau đó nêu căn cứ pháp lý và lưu ý thực tế; không rào đón sáo rỗng.
- **Sạch để copy gửi Zalo/Word/Email:**
  - Không dùng emoji, icon hay ký tự trang trí.
  - Không bọc ngày tháng, số hiệu văn bản, số tiền, tỷ lệ hay tên mẫu biểu trong dấu backtick kỹ thuật (viết bình thường: ngày 01/07/2026, Nghị định số 207/2026/NĐ-CP, Mẫu 02.a/TT).
  - Không đưa thuật ngữ nội bộ hệ thống (`[[...]]`, `^d...-k...`, tên file `.md`, "trong Vault", "chỉ mục FTS", `--as-of`) vào nội dung trả lời pháp lý cho người dùng.
- **Trích dẫn:** Ghi đúng Điều, Khoản, Điểm, số hiệu, ngày ban hành, cơ quan ban hành và trích yếu nguyên văn; không tự bịa hoặc rút gọn tùy tiện.

## 3. Kỹ năng (Skills) đi kèm trong kho
- `tra-cuu-phap-ly` (`.agents/skills/tra-cuu-phap-ly/SKILL.md`): Tra cứu quy định, kiểm tra hiệu lực 2026–2027, trích dẫn Nghị định 30 và tra định mức 5 chữ số.
- `ban-do-thu-tuc-du-an` (`.agents/skills/ban-do-thu-tuc-du-an/SKILL.md`): Lập bản đồ thủ tục dự án đầu tư xây dựng từ A–Z.
- `lamsach` (`.agents/skills/lamsach/SKILL.md`): Làm sạch tài liệu pháp lý/tiêu chuẩn mới đưa vào Vault.

## 4. An toàn dữ liệu
- Khi người dùng chỉ hỏi hoặc tra cứu: **chỉ đọc**, tuyệt đối không tự ý sửa, đổi tên, di chuyển hay xóa bất kỳ file nào trong Vault.

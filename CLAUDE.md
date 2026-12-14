# Hướng dẫn bắt buộc cho Claude Code

Kho dữ liệu này là **Kho Pháp lý Obsidian – Quản lý Dự án Đầu tư Xây dựng** của **Ban Quản lý dự án đầu tư xây dựng xã Tân An Hội (Thành phố Hồ Chí Minh)** tại:
`H:\My Drive\2. Obsidian Vault`

Đọc và tuân thủ toàn bộ quy tắc tại `AGENTS.md` và `.agents/rules/01-phong-cach-tra-cuu.md`. Tóm tắt bắt buộc:

1. **LUÔN tra Kho Pháp lý cục bộ trước:** Tuyệt đối không dùng web search hay trả lời theo trí nhớ khi chưa tra cứu qua `python ".agents/skills/tra-cuu-phap-ly/scripts/obsidian_legal_search.py" --vault "H:\My Drive\2. Obsidian Vault" "<từ khóa>"` và kiểm chứng file `.md` gốc trong `00_Obsidian/02_Van_ban_phap_ly/`, `00_Obsidian/03_Tai_lieu_lam_sach/`, `wiki/`. Chỉ tra bên ngoài nếu kho cục bộ thực sự chưa có văn bản đó (và phải báo rõ).
2. **Văn phong chuẩn hành chính:** Tiếng Việt tự nhiên, kết luận ngắn gọn lên đầu, không rào đón, không emoji/icon, không bọc backtick quanh ngày tháng/số hiệu/số tiền/tên mẫu biểu, không chèn mã nội bộ (`[[...]]`, `^d...-k...`, tên file `.md`) vào câu trả lời chat.
3. **An toàn dữ liệu:** Chỉ đọc khi tra cứu, không tự ý sửa/xóa file trong Vault.

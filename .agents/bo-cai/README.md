# Kho Pháp lý Obsidian – Quản lý Dự án Đầu tư Xây dựng

Kho tra cứu pháp lý & định mức xây dựng 100% cục bộ cho công tác Quản lý dự án đầu tư xây dựng (Đầu tư công, Xây dựng, Đấu thầu, Quy hoạch – Đất đai, PCCC, Môi trường, Giao thông, Hạ tầng kỹ thuật, Thủy lợi, Tài sản công), tích hợp:

- **253 thẻ văn bản pháp lý chuẩn hóa** (Luật 135/2025/QH15, NĐ 206/2026, NĐ 207/2026, NĐ 210/2026, NĐ 217/2026, TT 37/2026, TT 38/2026, **TT 85/2026/TT-BXD** sửa đổi định mức có hiệu lực từ `15/01/2027`, VBHN Đấu thầu, PCCC, Công bố giá VLXD TP.HCM…).
- **Bộ máy tìm kiếm cục bộ SQLite FTS5/BM25 v2.0** (`obsidian_legal_search.py`) hỗ trợ truy vấn tự nhiên, Block ID (`^d...-k...`), trích dẫn căn cứ chuẩn Nghị định 30/2020/NĐ-CP và cảnh báo hiệu lực theo ngày (`--as-of`).
- **CSDL Định mức Xây dựng 5 chữ số (`norms.sqlite`)**: `10.839` bản ghi (`10.699` mã phân biệt) hợp nhất **TT 38/2026/TT-BXD** và **TT 85/2026/TT-BXD**, tự động áp dụng theo mốc hiệu lực `2027-01-15` và tự động đồng bộ cache sau mỗi lần `git pull`.
- **02 Bộ Cẩm nang thực chiến cập nhật 12/2026 – 2027** (tại `00_Obsidian/01_Cam_nang_va_Danh_muc/`):
  - **Sổ tay QLDA ĐTC 2026–2027 (`08`, `09`, `10`):** Trọn 3 giai đoạn dự án + 14 quy trình LCNT + 49 mẫu biểu chuẩn hóa (`NĐ 193/2026`, `TT 73/2026`, `TT 79/134/168`, `TT 85/2026`, `CV 3038/C07`).
  - **Cẩm nang 122 Tình huống Đấu thầu 2026–2027 (`11` + `11A`–`11F`):** Giữ khung 122 câu thực tế, cập nhật toàn bộ cách xử lý & căn cứ theo `74/VBHN-VPQH`, `36/2026/VBHN-NĐ-BTC`, `TT 79/2025 + TT 134/2026 + TT 168/2026` (gồm 82/122 câu có thay đổi lớn/đảo chiều).

## Cài đặt nhanh sau khi `git clone`

Yêu cầu: Python 3.10+ (không cần cài thêm thư viện ngoài để tra cứu).

```bash
git clone <URL_REPO_CUA_BAN>
cd <ten-thu-muc-repo>
python .agents/bo-cai/setup_vault.py --in-place
```

Lệnh `.agents/bo-cai/setup_vault.py --in-place` sẽ tự động:
1. Cập nhật đường dẫn Vault thực tế trên máy vào `AGENTS.md`, `CLAUDE.md`, `SKILL.md` và rules.
2. Tự động liên kết/cài bộ skill (`tra-cuu-phap-ly`, `ban-do-thu-tuc-du-an`, `lamsach`) sang `~/.codex/skills/` (nếu máy dùng Codex) và `~/.claude/skills/` (nếu máy dùng Claude Code).
3. Sao chép `norms.sqlite` vào thư mục cache cục bộ.
4. Dựng chỉ mục tìm kiếm FTS5 (`legal_fts_v2.sqlite`) và chạy kiểm định sức khỏe Vault (`vault_doctor.py`).

Để cập nhật về sau trên máy đã clone (Windows): nhấp đúp **`.agents\bo-cai\cap-nhat-vault.bat`** (hoặc chạy `git pull`).

## Tra cứu nhanh bằng dòng lệnh

```bash
# Tra cứu quy định pháp lý theo lĩnh vực và ngày ký
python .agents/skills/tra-cuu-phap-ly/scripts/obsidian_legal_search.py "thời hạn bảo hành công trình cấp III" --linh-vuc "Xây dựng" --as-of 2026-12-15 --follow-links

# Tra cứu mã định mức (tự động áp dụng TT 38 trước 15/01/2027 và TT 85 từ 15/01/2027)
python .agents/skills/tra-cuu-phap-ly/scripts/obsidian_legal_search.py --get-norm "AL.61110" --as-of 2026-12-15
python .agents/skills/tra-cuu-phap-ly/scripts/obsidian_legal_search.py --get-norm "AL.61110" --as-of 2027-01-15

# Xuất dòng "Căn cứ..." chuẩn Nghị định 30/2020/NĐ-CP
python .agents/skills/tra-cuu-phap-ly/scripts/obsidian_legal_search.py --format-citation "85/2026/TT-BXD"

# Kiểm định sức khỏe toàn bộ Vault
python .agents/skills/tra-cuu-phap-ly/scripts/vault_doctor.py
```

## Cấu trúc chính

- `00_Home.md`, `*.base`, `*.canvas`: Trang chủ, ma trận hiệu lực 2026–2027 và sơ đồ quy trình Obsidian.
- `00_Obsidian/02_Van_ban_phap_ly/`: 11 thư mục văn bản pháp lý đã làm sạch kèm Block ID & bảng Markdown.
- `wiki/`: Các trang tổng hợp chủ đề (`topics/`) và chuỗi liên kết chéo (`cross-links/`).
- `.agents/skills/tra-cuu-phap-ly/`: Bộ máy tra cứu, CSDL định mức `data/norms.sqlite`, script bảo trì & bộ kiểm thử `evals/`.

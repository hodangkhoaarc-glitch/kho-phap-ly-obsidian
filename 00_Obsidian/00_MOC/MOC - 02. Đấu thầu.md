---
title: "MOC - 02. Đấu thầu"
loai_ghi_chu: moc
linh_vuc: "Đấu thầu"
so_luong_van_ban: 5
tags:
  - phap-ly
  - moc
  - phap-ly/dau-thau
---

# 02. Đấu thầu

> [!abstract] Điều hướng theo cây phân cấp
> - **Trang chủ:** [[00_Home|Thư viện pháp lý]]
> - **Tổng số văn bản PDF:** 5 văn bản (phân cấp 4 tầng: Luật → Nghị định → Thông tư/QCVN/QĐ → Phụ lục/Sửa đổi)

## Cẩm nang & Danh mục áp dụng

- [[02. Danh mục áp dụng – Đấu thầu (06-12-2026)]]
- [[10. Sổ tay QLDA ĐTC 2026-2027 – 14 Quy trình LCNT & 49 Mẫu biểu chuẩn]]
- [[11. Cẩm nang 122 Tình huống Đấu thầu (Cập nhật 2026-2027) – Mục lục]] *(đủ 06 tập: [[11A. Tình huống Đấu thầu 2026-2027 (Câu 001 – 020)|11A]] · [[11B. Tình huống Đấu thầu 2026-2027 (Câu 021 – 040)|11B]] · [[11C. Tình huống Đấu thầu 2026-2027 (Câu 041 – 060)|11C]] · [[11D. Tình huống Đấu thầu 2026-2027 (Câu 061 – 080)|11D]] · [[11E. Tình huống Đấu thầu 2026-2027 (Câu 081 – 100)|11E]] · [[11F. Tình huống Đấu thầu 2026-2027 (Câu 101 – 122)|11F]])*

## Tầng 1 · Luật / Văn bản hợp nhất Luật gốc

- **[[74-VBHN-VPQH-Luat-Dau-thau|74/VBHN-VPQH-Luat-Dau-thau — 74-VBHN-VPQH-Luat-Dau-thau]]** (1 văn bản cấp 2 hướng dẫn)

## Toàn bộ văn bản phân cấp trong lĩnh vực (Bảng lọc tự động)

```base
filters:
  and:
    - 'loai_ghi_chu == "van-ban-phap-ly"'
    - 'linh_vuc == "Đấu thầu"'
views:
  - type: table
    name: "Phân cấp Luật – NĐ – TT"
    groupBy:
      property: cap_bac
      direction: ASC
    sort:
      - property: nam
        direction: DESC
      - property: so_hieu
        direction: ASC
    order:
      - file.name
      - so_hieu
      - loai_van_ban
      - van_ban_cap_tren
      - nam
      - trang_thai
```

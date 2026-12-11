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

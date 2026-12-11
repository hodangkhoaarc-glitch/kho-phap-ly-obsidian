---
title: "MOC - 05. Tài sản công và bàn giao công trình"
loai_ghi_chu: moc
linh_vuc: "Tài sản công và bàn giao công trình"
so_luong_van_ban: 8
tags:
  - phap-ly
  - moc
  - phap-ly/tai-san-cong
---

# 05. Tài sản công và bàn giao công trình

> [!abstract] Điều hướng theo cây phân cấp
> - **Trang chủ:** [[00_Home|Thư viện pháp lý]]
> - **Tổng số văn bản PDF:** 8 văn bản (phân cấp 4 tầng: Luật → Nghị định → Thông tư/QCVN/QĐ → Phụ lục/Sửa đổi)

## Cẩm nang & Danh mục áp dụng

- [[05. Cẩm nang – Tài sản công và bàn giao công trình tại Tân An Hội]]

## Tầng 1 · Luật / Văn bản hợp nhất Luật gốc

- **[[97-VBHN-VPQH-Luat-Quan-ly-su-dung-tai-san-cong|97/VBHN-VPQH-Luat-Quan-ly-su-dung-tai-san-cong — 97-VBHN-VPQH-Luat-Quan-ly-su-dung-tai-san-cong]]** (4 văn bản cấp 2 hướng dẫn)

## Toàn bộ văn bản phân cấp trong lĩnh vực (Bảng lọc tự động)

```base
filters:
  and:
    - 'loai_ghi_chu == "van-ban-phap-ly"'
    - 'linh_vuc == "Tài sản công và bàn giao công trình"'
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

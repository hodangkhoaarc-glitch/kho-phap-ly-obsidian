---
title: "MOC - 06. PCCC và cứu nạn, cứu hộ"
loai_ghi_chu: moc
linh_vuc: "PCCC và cứu nạn, cứu hộ"
so_luong_van_ban: 8
tags:
  - phap-ly
  - moc
  - phap-ly/pccc-cnch
---

# 06. PCCC và cứu nạn, cứu hộ

> [!abstract] Điều hướng theo cây phân cấp
> - **Trang chủ:** [[00_Home|Thư viện pháp lý]]
> - **Tổng số văn bản PDF:** 8 văn bản (phân cấp 4 tầng: Luật → Nghị định → Thông tư/QCVN/QĐ → Phụ lục/Sửa đổi)

## Cẩm nang & Danh mục áp dụng

- [[06. Tra nhanh – PCCC và CNCH trường học và công trình công]]

## Tầng 1 · Luật / Văn bản hợp nhất Luật gốc

- **[[58-VBHN-VPQH-Luat-PCCC-CNCH|58/VBHN-VPQH-Luat-PCCC-CNCH — 58-VBHN-VPQH-Luat-PCCC-CNCH]]** (3 văn bản cấp 2 hướng dẫn)

## Toàn bộ văn bản phân cấp trong lĩnh vực (Bảng lọc tự động)

```base
filters:
  and:
    - 'loai_ghi_chu == "van-ban-phap-ly"'
    - 'linh_vuc == "PCCC và cứu nạn, cứu hộ"'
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

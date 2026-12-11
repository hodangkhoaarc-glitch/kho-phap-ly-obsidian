---
title: "MOC - 07. Môi trường công trình"
loai_ghi_chu: moc
linh_vuc: "Môi trường công trình"
so_luong_van_ban: 6
tags:
  - phap-ly
  - moc
  - phap-ly/moi-truong
---

# 07. Môi trường công trình

> [!abstract] Điều hướng theo cây phân cấp
> - **Trang chủ:** [[00_Home|Thư viện pháp lý]]
> - **Tổng số văn bản PDF:** 6 văn bản (phân cấp 4 tầng: Luật → Nghị định → Thông tư/QCVN/QĐ → Phụ lục/Sửa đổi)

## Cẩm nang & Danh mục áp dụng

- [[07. Tra nhanh – Môi trường cho dự án trường học, công viên và sửa chữa]]

## Tầng 1 · Luật / Văn bản hợp nhất Luật gốc

- **[[98-VBHN-VPQH - Luật Bảo vệ môi trường - bản Công báo số 254|98/VBHN-VPQH — 98-VBHN-VPQH - Luật Bảo vệ môi trường - bản Công báo số 254]]** (2 văn bản cấp 2 hướng dẫn)

## Toàn bộ văn bản phân cấp trong lĩnh vực (Bảng lọc tự động)

```base
filters:
  and:
    - 'loai_ghi_chu == "van-ban-phap-ly"'
    - 'linh_vuc == "Môi trường công trình"'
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

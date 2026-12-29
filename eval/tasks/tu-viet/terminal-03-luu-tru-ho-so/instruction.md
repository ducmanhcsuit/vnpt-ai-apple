Kho tệp chung `/app/kho_tep/` lộn xộn quá, nhờ bạn sắp xếp lại theo `/app/files/quy_uoc_luu_tru.txt`. Hồ sơ đã sắp xếp nằm trong `/app/luu_tru/` (chưa có, bạn tạo mới).

Tên tệp trong kho đặt tùy tiện, phải mở nội dung ra mới biết là hồ sơ gì.

Xong thì ghi `/app/output/ket_qua.json`:

```json
{"da_luu": 0, "ho_so_mat": 0, "ban_trung_da_xoa": 0, "giu_nguyen": 0}
```

- `da_luu`: số tệp trong `/app/luu_tru/`, gồm cả hồ sơ mật; `ho_so_mat`: riêng số hồ sơ mật.
- `ban_trung_da_xoa`: số bản trùng đã xóa; `giu_nguyen`: số tệp còn lại trong `/app/kho_tep/`.

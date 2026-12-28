# Bảng việc

Một nguồn duy nhất cho "ai đang làm gì". Trạng thái: `todo` · `dang-lam` · `cho` (bị chặn, ghi lý do) · `xong`.
Người: dùng mã vai A–E theo mục 3 của [kế hoạch](ke-hoach-thi-dau.md) cho đến khi điền tên thật.

## Hôm nay – 18/12/2026 · Giai đoạn 0 (chuẩn bị)

| # | Việc | Người | Trạng thái | Xong khi |
|---|---|---|---|---|
| 1 | Hoàn tất đăng ký, chốt đội hình và phân vai | Cả đội | todo | BTC xác nhận đội hình |
| 2 | Tạo repo git, Dockerfile, CI build | D | todo | `docker build` xanh trong CI |
| 3 | Skeleton harness + `ModelClient` đổi endpoint bằng config | A | todo | Chạy hết 1 task `tu-viet` với model giả lập |
| 4 | Tool layer v0 + unit test | B | todo | Mỗi tool có unit test xanh |
| 5 | Eval runner song song + log JSONL + đếm token | D | todo | Chạy được toàn bộ `tu-viet`, ra `summary.md` |
| 6 | Dev set 15–20 task `tu-viet` có checker (skill `viet-task`) | C/E | todo | Đủ 7 nhóm, mỗi checker đã tự kiểm |
| 7 | Ghi chú 1 trang OSWorld / Terminal-Bench / WebArena / GAIA | A | todo | File trong `docs/`, cả đội đã đọc |
| 8 | Gửi câu hỏi mục 7 kế hoạch cho BTC | E | todo | Đã gửi khi có kênh hỏi đáp |

## Tồn đọng

| Việc | Người | Ghi chú |
|---|---|---|
| Điền [luat-choi-ky-thuat.md](luat-choi-ky-thuat.md) sau khai mạc | E | 22/12 |
| Khảo sát 3 model bằng bộ probe cố định | A | 22/12 |
| Chia 100 task public thành `dev`/`holdout`, ghi `split.json` | D | 22/12 |
| Chạy harness 3 lần trên 3 task tự viết dạng d6 (hoàn tiền, mã giảm giá, công tác phí) trong `eval/tasks/tu-viet/`, rồi phân tích lỗi | A | Cần `.env.team`. Task sinh bằng `eval/gen_d6.py`; nhóm d6 có giải riêng của GAPV |

## Xong gần đây

_(giữ 2 ngày gần nhất; lịch sử cũ xem git)_

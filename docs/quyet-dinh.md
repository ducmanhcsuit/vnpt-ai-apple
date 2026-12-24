# Nhật ký quyết định

Ghi mỗi lựa chọn thiết kế đã chốt **và** mỗi hướng đã thử mà không hiệu quả, để không ai thử lại lần hai. Mục mới thêm ở cuối, đánh số tăng dần.

## Mẫu

```markdown
### QD-NNN · dd/mm · <tiêu đề ngắn>
- **Trạng thái**: chốt | đã thử, bỏ | thay bởi QD-MMM
- **Bối cảnh**: vấn đề gì, mã lỗi nào, run nào
- **Quyết định / Kết quả**: làm gì; điểm trước → sau (Run ID)
- **Lý do**: vì sao chọn hoặc vì sao bỏ
```

## Các quyết định

### QD-001 · 24/12 · Điều nhịp gọi gateway: hồi nhanh sau mỗi đợt 429
- **Trạng thái**: tạm giữ, chờ đo trên gateway thật
- **Bối cảnh**: E7/E8, `b0003`: mỗi bài dev chờ nhịp 148 giây, 90% do harness tự hãm ([phân tích](../eval/runs/b0003/phan-tich.md))
- **Quyết định / Kết quả**: `Pace` hạ nhịp một lần mỗi đợt nghẽn, nới một nấc mỗi 45 giây (trước là 180), nghỉ tối thiểu 6 giây và gấp đôi khi bị từ chối liên tiếp. Mô phỏng gateway lúc rảnh lúc bận: 4,2 → 5,4 request/phút, chờ 16 → 10 giây mỗi lần gọi. Hạn mức ổn định: vẫn 9/phút, nhưng tỉ lệ bị từ chối tăng từ 4% lên 12%
- **Lý do**: một lần 429 chỉ mất vài giây, còn nhịp đặt thấp thì mọi lần gọi sau đều phải chờ
- **Đã thử, bỏ**: nới 30 giây (bị từ chối 17%); "hồi nhanh tới mức cũ, dò chậm lên cao hơn" (phức tạp hơn mà không nhanh hơn)

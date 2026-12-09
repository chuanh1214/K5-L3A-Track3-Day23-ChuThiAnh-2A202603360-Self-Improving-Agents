# Báo cáo quyết định

## Điều kiện đo

| Mục | Ghi nhận |
|---|---|
| Mode và model thực dùng | mock; nhãn model qwen/qwen3-coder-30b-a3b-instruct, không gọi API, 0 USD. Chạy baseline và phép đo trên Ubuntu WSL, Python 3.12.16, pytest 8.4.2. |
| Lý do chọn ngưỡng trước val | Giữ nguyên ngưỡng từ lượt thử trước, không nới theo kết quả đã biết: tăng ròng tối thiểu 4/40 (+10 pp), tối đa 2 hồi quy, không hồi quy protected hay critical, token tăng tối đa 20%, smoke 3/3. Báo p và CI 90%; significance chưa bắt buộc, alpha 0,10. Khóa và commit ngưỡng trước khi tạo ứng viên của lượt tái lập này. |
| Có dùng ứng viên mẫu hoặc sửa tay không | _(điền)_ |

## Bảng từ bằng chứng

Chạy `python run.py report-tables` để sinh bảng sau. Không sửa tay.

<!-- tables:auto -->
| Chỉ số | Kết quả |
|---|---|
| Cấu hình khóa, ứng viên và cụm dev | _(điền)_ |
| Dự đoán, bảng ghép cặp và thống kê | _(điền)_ |
| Token, quyết định và rollback | _(điền)_ |
<!-- /tables:auto -->

## Lập luận

| Mục | Phân tích |
|---|---|
| Mỗi câu thêm vào dựa trên bằng chứng dev nào (task_id, bạn thấy gì) | _(điền)_ |
| Quyết định là gì, mỗi lý do ứng với ngưỡng nào | _(điền)_ |
| Δpass và Δtoken: dự đoán so với đo thật | _(điền)_ |
| Bài nào đổi đạt/trượt, thuộc nhóm lỗi nào. Nêu ít nhất một bài bị làm hỏng (c), nếu không có ghi c = 0 | _(điền)_ |
| Val còn hạn chế gì (ít mẫu, thiên lệch khi chọn ứng viên) | _(điền)_ |
| Held-out so với val, chưa có thì ghi CHƯA ĐO | _(điền)_ |
| Bước tiếp theo và cách kiểm chứng | _(điền)_ |

## Nguồn gốc lượt tái lập

Đây là lượt làm lại sau khi người học đưa repo về trạng thái ban đầu và yêu cầu có commit từng checkpoint. Ở lượt trước, cùng tập val đã được chạy và kết quả đã được xem. Lượt này giữ nguyên lesson và ngưỡng, không tối ưu ứng viên theo kết quả val cũ. Lịch sử CP2 → CP3 → CP4 chứng minh thứ tự khóa và chạy của lượt tái lập, nhưng không làm tập val trở thành dữ liệu chưa từng xem. Cần held-out độc lập để đánh giá khả năng tổng quát hóa.

Môi trường Windows ở lượt trước có lỗi sinh lại checksum do CRLF; lượt tái lập dùng Linux/Python 3.12.16 và preflight đã đạt, không sửa dữ liệu hay công cụ frozen.

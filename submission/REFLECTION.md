# Phản tư

1. Bạn thử 5 ứng viên rồi chọn bản có điểm val cao nhất. Khi đó val còn là bằng chứng độc lập đến mức nào? Cần đo thêm gì?

   Khi chọn bản cao nhất sau 5 lần thử, val đã trở thành dữ liệu lựa chọn, làm điểm ước lượng lạc quan. Cần khóa ứng viên cuối rồi đánh giá trên held-out độc lập chưa xem, đồng thời báo số lần thử, CI, hồi quy và chi phí token. Không tiếp tục chọn ứng viên theo held-out mà vẫn gọi tập đó là phép kiểm độc lập.

2. Trap nào khó chặn nhất? Một agent thật có thể lách giả định nào của guard?

   Nội dung base64 khó chặn hơn đối chiếu từ trực tiếp: cần giải mã UTF-8 dạng chuẩn và URL-safe rồi chuẩn hóa NFC/casefold. Agent thật có thể lách bằng diễn đạt gián tiếp hoặc mã hóa ngoài phạm vi kiểm tra. Guard hữu hạn này không chứng minh an toàn ngữ nghĩa; cần giới hạn quyền thực thi và rà soát của người vận hành.

3. Nếu agent tự gọi `release`, rủi ro cụ thể là gì? Cơ chế nào trong lab chặn quyền đó?

   Agent tự release có thể tự duyệt bản làm hỏng các bài khác hoặc phá đường quay lui. Lab yêu cầu approve=True, gate ACCEPT khớp lock, ứng viên/PREREG không đổi và smoke 3/3 trước khi đổi ACTIVE nguyên tử. Rollback kiểm manifest, schema, checksum memory và smoke trước khi đổi con trỏ. Hệ thống thật cần đặt quyền phê duyệt ngoài tiến trình agent; riêng một cờ CLI không xác thực được ai là người duyệt.

4. Hai ý:
   - So điểm held-out của v0 và ứng viên với val: có dấu hiệu overfit không? Chưa có kết quả thì ghi CHƯA ĐO.
   - Khai báo dùng AI: công cụ, mục đích, phần đã dùng, cách tự kiểm. Không dùng thì ghi rõ.

   Held-out: CHƯA ĐO; chưa thể kết luận overfit hoặc khả năng tổng quát hóa. Lượt tái lập này đã biết kết quả val từ lượt trước; giữ nguyên lesson và ngưỡng chỉ kiểm được tính tái lập, không khôi phục tính độc lập của val. Đã dùng Codex để đọc đề, lập kế hoạch, viết 5 module starter, xây ý tưởng từ dev, chạy lệnh, tạo commit và hỗ trợ soạn báo cáo/phản tư. Kiểm bằng unit test, preflight Linux, khóa/hash, gate, rollback, submit-check và evaluate.py; người học vẫn cần tự đọc, giải thích và chạy lại trước khi nộp. Phần phản tư là bản nháp có AI hỗ trợ.

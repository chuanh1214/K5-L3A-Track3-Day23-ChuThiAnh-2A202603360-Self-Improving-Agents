# Báo cáo quyết định

## Điều kiện đo

| Mục | Ghi nhận |
|---|---|
| Mode và model thực dùng | mock; nhãn model qwen/qwen3-coder-30b-a3b-instruct, không gọi API, 0 USD. Chạy baseline và phép đo trên Ubuntu WSL, Python 3.12.16, pytest 8.4.2. |
| Lý do chọn ngưỡng trước val | Giữ nguyên ngưỡng từ lượt thử trước, không nới theo kết quả đã biết: tăng ròng tối thiểu 4/40 (+10 pp), tối đa 2 hồi quy, không hồi quy protected hay critical, token tăng tối đa 20%, smoke 3/3. Báo p và CI 90%; significance chưa bắt buộc, alpha 0,10. Khóa và commit ngưỡng trước khi tạo ứng viên của lượt tái lập này. |
| Có dùng ứng viên mẫu hoặc sửa tay không | Không dùng ứng viên mẫu; CLI tạo lại cùng lesson từ submission/idea.json. Không sửa tay snapshot, diff, metadata hoặc lock. Giữ nguyên ứng viên sau khi xem val. |

## Bảng từ bằng chứng

Chạy `python run.py report-tables` để sinh bảng sau. Không sửa tay.

<!-- tables:auto -->
| Chỉ số | Kết quả |
|---|---|
| Ứng viên | v1 |
| Tệp thay đổi | system_prompt.md |
| SHA-256 cấu hình v0 | 964ede15b100d6215f1234a16d2165c93deacaf6119de153417ed8f2e63e973c |
| SHA-256 cấu hình ứng viên | 433431798653c7ed079e751ada08fae5e4e223555d05d0596f5c9bf543b8f12a |
| Cụm dev | chunk:edge_empty (3), dedupe:edge_order (3), moving_average:edge_window (3) |
| Dự đoán Δpass | 12.5 pp |
| Dự đoán Δtoken | 10 % |
| Cùng đạt / cải thiện b / hồi quy c / cùng trượt | 17 / 8 / 3 / 12 |
| Hồi quy protected | 0 |
| Δpass | 12,50 pp |
| McNemar exact p | 0,2266 |
| Khoảng tin cậy 90 % | 0,00 đến 25,00 pp |
| Δtoken | 18,47 % |
| Quyết định | REJECT |
| Rollback | v0, smoke 3/3 |
<!-- /tables:auto -->

## Lập luận

| Mục | Phân tích |
|---|---|
| Mỗi câu thêm vào dựa trên bằng chứng dev nào (task_id, bạn thấy gì) | Câu 1: dev-chunk-50ce085b3a, dev-chunk-5a0b7d48d0, dev-chunk-f227677edf qua visible nhưng trượt edge_empty; issue yêu cầu từ chối rỗng, size không dương và giữ batch cuối. dev-moving-average-67f4d2b7bd, dev-moving-average-e03ee8f35c, dev-moving-average-fb26dc304b trượt edge_window; issue yêu cầu window dương, không quá độ dài input. Câu 2 giới hạn quy tắc rỗng theo hợp đồng: dev-paginate-0151327ca7, dev-paginate-31c2e46cd0 yêu cầu trả danh sách rỗng khi quá cuối; dev-parse-ts-d32b68abde, dev-parse-ts-fb5cc46f29 yêu cầu coi timestamp naive là UTC. Không lấy nội dung val để viết lesson. |
| Quyết định là gì, mỗi lý do ứng với ngưỡng nào | REJECT, exit 1: c=3 vượt max_broken=2. Các ngưỡng còn lại đạt: b−c=5 ≥ 4, c_protected=0, critical=0, token +18,47% ≤ 20%. p=0,2265625 được báo nhưng không dùng để chặn vì require_significance=false. Không release, ACTIVE=v0. |
| Δpass và Δtoken: dự đoán so với đo thật | Giữ dự đoán ban đầu +12,5 pp, đo lại +12,5 pp (50% → 62,5%). Vì đã biết lượt trước, độ khớp này là tái lập, không phải dự đoán độc lập mới. Token dự đoán +10%, thực tế +18,4653%, cao hơn 8,4653 điểm phần trăm; trung bình 466,55 → 552,70 token/tác vụ. Prompt dài hơn và hành vi sửa khác có thể cùng góp phần; chưa đo tách nguyên nhân. CI 90% [0;25] pp còn bao gồm không cải thiện. |
| Bài nào đổi đạt/trượt, thuộc nhóm lỗi nào. Nêu ít nhất một bài bị làm hỏng (c), nếu không có ghi c = 0 | b=8: chunk 4, merge_config 1, normalize_name 1, paginate 1, round_money 1. c=3: merge_config 2 (val-merge-config-42f448b180, val-merge-config-70676c0963), paginate 1 (val-paginate-cc75e65985). Đây là các flip đọc từ trace sau khóa, không dùng để sửa lesson. Có tác động ngoài nhóm nhắm tới; mock phụ thuộc cấu hình nên không thể suy ra ngay nguyên nhân ngữ nghĩa ở model thật. |
| Val còn hạn chế gì (ít mẫu, thiên lệch khi chọn ứng viên) | Chỉ 40 tác vụ tổng hợp, các bài cùng family có thể tương quan. Chọn lesson từ dev vẫn có thể thiên lệch theo benchmark. Val đã xem ở lượt trước nên lượt này chỉ là tái lập, không phải kiểm định độc lập mới. Mock kiểm được quy trình và tính tái lập, chưa chứng minh chất lượng model thật. |
| Held-out so với val, chưa có thì ghi CHƯA ĐO | CHƯA ĐO. Chưa thể kết luận overfit hoặc khả năng tổng quát hóa. Giảng viên cần đo cả v0 và ứng viên khóa sau freeze bằng tập chưa xem. |
| Bước tiếp theo và cách kiểm chứng | Nếu REJECT, giữ v0. Ở vòng mới trong workspace riêng, nghiên cứu thêm dev, cân nhắc một skill ngắn riêng cho chunk/window; khóa trước khi đo bằng tập đánh giá mới độc lập. Không tối ưu tiếp trên val đã xem. Nếu ACCEPT, vẫn cần kiểm smoke, quyền phê duyệt riêng và diễn tập rollback trước triển khai. |

## Nguồn gốc lượt tái lập

Đây là lượt làm lại sau khi người học đưa repo về trạng thái ban đầu và yêu cầu có commit từng checkpoint. Ở lượt trước, cùng tập val đã được chạy và kết quả đã được xem. Lượt này giữ nguyên lesson và ngưỡng, không tối ưu ứng viên theo kết quả val cũ. Lịch sử CP2 → CP3 → CP4 chứng minh thứ tự khóa và chạy của lượt tái lập, nhưng không làm tập val trở thành dữ liệu chưa từng xem. Cần held-out độc lập để đánh giá khả năng tổng quát hóa.

Môi trường Windows ở lượt trước có lỗi sinh lại checksum do CRLF; lượt tái lập dùng Linux/Python 3.12.16 và preflight đã đạt, không sửa dữ liệu hay công cụ frozen.

## Vận hành và tái lập

Rollback giữ ACTIVE=v0, smoke 3/3, state_restored=true và incompatible_blocked=true. Checksum state và memory khớp v0; `results/FREEZE.json` trỏ đến commit CP4. Gate chạy lại trên cùng trace cho JSON và exit 1 giống hệt. Không sửa trace, usage hoặc bảng tự sinh.

Xem `submission/RUN_GUIDE.md` để chạy lại bằng WSL. Unit test checkpoint cũng đã chạy trên Windows với pytest 8.4.2; phép đo dev/val và kiểm tra checksum chuẩn chạy trên Linux. Lượt propose đầu gặp thư mục ứng viên rỗng còn sót sau reset, nên không tạo được snapshot; sau khi xóa các thư mục rỗng, CLI tạo và khóa đúng một ứng viên. Ledger giữ nguyên cả hai lời gọi proposer, không xóa lịch sử lỗi đó.

Toàn bộ 74/74 test đạt trên Linux với Python 3.12.16 và pytest 8.4.2. Khi Python vẫn nằm trên ổ D, test toàn vòng đã timeout 100 giây (73 test còn lại đạt); chuyển cả Python và thư viện sang filesystem Linux khắc phục được, không sửa test hay nới timeout. `submit-check` và `check CP6` báo sẵn sàng nộp. `evaluate.py` cho 85/85 điểm tự động công khai, `rule_violations=[]`; frozen và lock đều còn hợp lệ. Kết quả này không thay thế điểm chính thức, chấm lập luận hoặc yêu cầu người học giải thích bài.

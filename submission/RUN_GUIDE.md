# Chạy lại và xem kết quả

Mở terminal Ubuntu WSL tại thư mục gốc dự án. Môi trường chuẩn của lượt tái lập là Python 3.12.16, pytest 8.4.2; mode mock không cần API key.

```bash
source /home/anhdev/.cache/t3d23/venv/bin/activate
python run.py preflight --json
python -m pytest -q
python run.py submit-check
python evaluate.py
```

Từ PowerShell tại gốc dự án, có thể gọi từng lệnh như sau:

```powershell
wsl -d Ubuntu -- /home/anhdev/.cache/t3d23/venv/bin/python run.py preflight --json
wsl -d Ubuntu -- /home/anhdev/.cache/t3d23/venv/bin/python run.py submit-check
wsl -d Ubuntu -- /home/anhdev/.cache/t3d23/venv/bin/python evaluate.py
```

Python và thư viện của môi trường nhanh nằm trong cache Linux `/home/anhdev/.cache/t3d23/`; môi trường và cache không được commit. Khi clone ở máy khác, tạo môi trường riêng theo `docs/SETUP.md`, dùng Python 3.12 trên Linux và cài `requirements.lock` có kiểm hash. `.venv-linux/` là môi trường Linux dự phòng trong workspace; `.venv/` là môi trường Windows. Công cụ sinh lại checksum dữ liệu có khác biệt LF/CRLF trên Windows, nên dùng Linux để chạy preflight và toàn bộ kiểm thử. Chạy Python/thư viện từ ổ Windows có thể làm test toàn vòng vượt timeout 100 giây; đặt môi trường trên filesystem Linux để tránh chi phí đọc qua mount.

Xem `submission/REPORT.md` và `submission/REFLECTION.md` để đọc lập luận; `results/score_public.json` là điểm công khai, `results/gate_report.json` là quyết định và thống kê, `results/rollback.json` là bằng chứng khôi phục state.

Không sửa PREREG, ý tưởng, ứng viên hay lock sau khi xem val. Lệnh `gate` trả mã 1 khi REJECT là kết quả bình thường; mã 2 mới là lỗi bằng chứng. Không cần chạy lại val chỉ để đọc kết quả.

Trước khi nộp, người học cần đọc và giải thích mã/phản tư, kiểm hạn nộp, kiểm fork và chạy lại các lệnh kiểm tra. Sau đó push các commit và nộp URL fork cùng SHA đầy đủ. Việc từng xem val ở lượt trước đã được khai báo trong báo cáo; lịch sử mới chứng minh thứ tự của lượt tái lập, không xóa giới hạn đó.

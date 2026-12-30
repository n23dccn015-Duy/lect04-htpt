# Chương 04 · Tiến trình, luồng và điều phối

**Khoa Công nghệ Thông tin 2**<br>
Học viện Công nghệ Bưu chính Viễn thông - Thành phố Hồ Chí Minh<br>
**Học phần** INT1405 Hệ thống Phân tán<br>
**Sinh viên** Nguyễn Ngọc Duy · **Mã SV** N23DCCN015<br>
**Email trường** n23dccn015@student.ptithcm.edu.vn

## Lab 04 · Bầu chọn điều phối viên bằng thuật toán Bully

Triển khai Bully hoặc Ring trên năm tiến trình P1–P5 giao tiếp qua socket. Giả lập sự cố bằng cách dừng P5, phát hiện timeout và tự bầu P4. Nộp mã nguồn, log bầu chọn và báo cáo kiến trúc hai trang có phân tích độ phức tạp thông điệp và trường hợp biên.

[Mã nguồn](Lab04/code/) · [Nhật ký chạy](Lab04/console_trace.txt) · [Bài tập và lời giải](B%C3%A0i%20T%E1%BA%ADp.pdf) · [Báo cáo thiết kế](B%C3%A1o%20C%C3%A1o.pdf)

## Cài đặt và chạy

1. Cài Python 3.9 trở lên và kiểm tra bằng `python --version`. Chương trình dùng thư viện chuẩn của Python.
2. Mở PowerShell tại thư mục `lect04-htpt` và chạy `.\Lab04\run.bat`. Bạn cũng có thể nhấp đúp vào [run.bat](Lab04/run.bat) trong File Explorer.
3. Khi kịch bản kết thúc, nhấn phím bất kỳ để đóng cửa sổ.

### Giải thích lệnh chạy

`run.bat` chạy `code\main.py` để tạo năm tiến trình P1–P5. Mỗi tiến trình có cổng TCP và luồng bầu chọn riêng. Chương trình tự dừng P5 để kiểm tra thuật toán Bully.

### Chạy trực tiếp bằng Python

```powershell
python -X utf8 -u .\Lab04\code\main.py
```

Cờ `-X utf8` bật chế độ UTF-8 và `-u` hiển thị log ngay khi chương trình ghi ra.

## Tình huống demo

1. **Khởi động.** Đối chiếu năm PID và cổng TCP trong log. P5 là điều phối viên ban đầu và gửi heartbeat đến các nút còn lại.
2. **Mất điều phối viên.** Sau dòng `P5 process stopped`, P2 hết thời gian chờ và gửi `ELECTION` tới P3, P4, P5. P3 và P4 trả `OK`.
3. **Bầu lại.** P4 chờ P5, hết hạn rồi gửi `COORDINATOR` cho P1–P3. Xem bốn dòng trạng thái cuối để xác nhận P1–P4 cùng chọn P4.

## Kết quả chạy

Lần chạy mẫu kết thúc với `DEMO COMPLETE: remaining nodes agree on new leader P4`. PID, cổng TCP và thứ tự phản hồi có thể thay đổi. Với N nút, trường hợp xấu nhất có O(N²) thông điệp.

## Ảnh chụp màn hình

![P1 đến P4 thống nhất chọn P4](screenshots/demo.png)

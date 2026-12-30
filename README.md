# Chương 04 · Tiến trình, luồng và điều phối

**Khoa Công nghệ Thông tin 2**<br>
Học viện Công nghệ Bưu chính Viễn thông - Phân viện Thành phố Hồ Chí Minh<br>
**Học phần** INT1405 Hệ thống Phân tán<br>
**Sinh viên** Nguyễn Ngọc Duy · **Mã SV** N23DCCN015<br>
**Email trường** n23dccn015@student.ptithcm.edu.vn

## Lab 04 · Bầu chọn điều phối viên bằng thuật toán Bully

Triển khai Bully hoặc Ring trên năm tiến trình P1–P5 giao tiếp qua socket. Giả lập sự cố bằng cách dừng P5, phát hiện timeout và tự bầu P4. Nộp mã nguồn, log bầu chọn và báo cáo kiến trúc hai trang có phân tích độ phức tạp thông điệp và trường hợp biên.

[Mã nguồn](Lab04/code/) · [Nhật ký chạy](Lab04/console_trace.txt) · [Bài tập và lời giải](B%C3%A0i%20T%E1%BA%ADp.docx) · [Báo cáo thiết kế](B%C3%A1o%20C%C3%A1o.docx)

<details>
<summary>Đề bài gốc và tiêu chí chấm · Nhóm 2, dòng 5 trong bảng giao bài</summary>

**Distributed Leader Election Simulator**<br>
Python, Java, or Go (Multi-threaded Sockets)

5 socket processes (P1..P5) implementing Bully or Ring election with coordinator crash injection (P5 terminated).

Executable simulator code, console election trace log, 2-page architectural design report.

- Election Protocol Logic (40%): Correct Bully Algorithm or Ring Election message state machine.
- Automated Failure Detection (30%): Timeout detection upon coordinator P5 crash and automatic re-election of P4.
- Execution Trace Output (20%): Clear console trace showing ELECTION, OK, and COORDINATOR messages.
- Design Report (10%): 2-page architectural design report covering message complexity and edge cases.

</details>

Nội dung thực hành theo tài liệu Lecture 04, trang 36–37 của tệp PDF.

## Cài đặt và chạy

1. Cài Python 3.9 trở lên và kiểm tra bằng `python --version`. Chương trình dùng thư viện chuẩn của Python.
2. Mở PowerShell tại thư mục `lect04-htpt` và chạy `.\Lab04\run.bat`. Bạn cũng có thể nhấp đúp vào [run.bat](Lab04/run.bat) trong File Explorer.
3. Đọc kết quả trong cửa sổ lệnh. Khi kịch bản hoàn tất, nhấn phím bất kỳ để đóng cửa sổ.

Để chạy trực tiếp từ `lect04-htpt`, dùng lệnh sau.

```powershell
python -X utf8 -u .\Lab04\code\main.py
```

## Kết quả chạy

Chương trình dùng Bully. Mỗi tiến trình có một luồng bầu chọn và cổng TCP riêng. Sau khi P5 dừng, P2 hết thời gian chờ heartbeat và gửi `ELECTION` tới P3, P4, P5. P3 và P4 trả `OK`. P4 chờ P5, hết hạn rồi gửi `COORDINATOR` tới P1–P3. Truy vấn trạng thái qua TCP xác nhận cả bốn tiến trình còn lại đều chọn P4.

Với N nút, trường hợp xấu nhất có O(N²) thông điệp. PID, cổng TCP và thứ tự phản hồi thay đổi theo lần chạy.

## Ảnh chụp màn hình

![P1 đến P4 thống nhất chọn P4](screenshots/demo.png)

# Tin gửi Bi'S MART — link app Nutritie bản tra cứu cho LMS (soạn lại 10/12/2026 chiều, theo anh Đức)

> Chào bên mình,
>
> Bên em gửi thông tin để gắn app tư vấn Nutritie vào hệ thống đào tạo (LMS) của mình:
>
> **1. Link dùng:**
> **https://tuvan-nutritie.vercel.app/?mode=tuvan**
>
> **2. Cách gắn:** đặt một nút hoặc đường link trong LMS trỏ tới link trên, **mở trong cùng tab** (không cần nhúng iframe).
> Nhân viên bấm vào là dùng được ngay: **không cần đăng nhập, không cần mã, không cần cài đặt gì.**
>
> **3. Nút quay lại:** khi mở trong cùng tab, trong menu của app sẽ có nút **"Quay lại <tên miền LMS của mình>"** — bấm là về
> đúng trang LMS lúc nãy. Nếu bên mình mở ở tab mới thì nhân viên chỉ cần đóng tab là về LMS.
> Bên mình **không cần gửi tên miền, không cần chữ ký HMAC** cho phần này.
>
> **4. Phạm vi:** bản này chỉ có 4 mục tra cứu:
> - **Tư vấn:** hỏi nhanh vài câu để gợi ý sản phẩm Nutritie phù hợp;
> - **Sản phẩm:** thông tin, thành phần theo nhãn, hồ sơ công bố;
> - **Hỏi-Đáp;**
> - **Tài liệu đào tạo** sản phẩm và kiến thức dinh dưỡng.
>
> Không có phần lên đơn, quản lý khách hàng hay trợ lý AI. App **không lưu và không gửi thông tin khách** nào khi mở bằng link này.
>
> **5. Về các mục bên mình hỏi:**
> - *Định danh / đăng nhập tự động:* bản tra cứu không có đăng nhập nên **chưa cần**. Nếu sau này bên mình muốn thống kê nhân viên
>   nào dùng bao nhiêu thì hai bên bàn thêm (lúc đó mới cần định danh + chữ ký).
> - *Trợ lý AI:* bản dành cho đối tác **không có** trợ lý AI, bên mình không cần cấu hình gì.
> - *200 nhân sự dùng cùng lúc:* không vấn đề, app chỉ tải trang tra cứu.
>
> Bên mình gắn thử, có gì vướng báo bên em hỗ trợ ạ.

## Ghi chú nội bộ (không gửi)

- Chế độ đối tác chỉ GIỚI HẠN GIAO DIỆN: bỏ `?mode=tuvan` là ra app đầy đủ (bản đầy đủ vốn đã công khai; phần ghi dữ liệu có mã PG /
  PIN quản trị riêng). Không ghi câu này vào tin gửi đối tác cho đỡ rối, nhưng nếu họ hỏi "có khoá được không" thì trả lời thật.
- 10/12 chiều (anh Đức "ok làm đi"): ở chế độ đối tác ĐÃ ẨN nút "Hướng dẫn chốt sale (cho tư vấn viên)" (màn kết quả + thẻ SP),
  nhóm "Kỹ năng chốt sale" trong Tài liệu, ô "Tồn kho tại quầy". Giá: đã kiểm — thẻ sản phẩm KHÔNG hiện giá (báo cáo trước ghi nhầm).
- Nút Quay lại: lùi lịch sử trình duyệt về trang LMS (bỏ `back=` + danh sách tên miền). Phép thử `tests/test_che_do_doi_tac.py`.
- Thẻ Baby A+ / BioA+ vẫn hiện "Lợi ích sản phẩm" theo quyết định của khách ngày 16/10 và luôn có câu "Sữa mẹ là thức ăn tốt nhất…".

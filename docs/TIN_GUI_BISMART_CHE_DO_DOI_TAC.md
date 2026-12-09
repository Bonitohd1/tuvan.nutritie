# Tin gửi Bi'S MART — link app Nutritie bản tra cứu cho LMS (soạn 10/12/2026, anh Đức duyệt trước khi gửi)

> Gửi bên Bi'S MART:
>
> Bên em gửi link app Nutritie bản dành cho đối tác để gắn vào hệ thống đào tạo của mình:
>
> **https://tuvan-nutritie.vercel.app/?mode=tuvan**
>
> **Phạm vi:** bản này chỉ có 4 mục tra cứu: **Tư vấn** (hỏi nhanh để gợi ý sản phẩm phù hợp), **Sản phẩm** (thông tin, bảng
> thành phần theo nhãn, hồ sơ công bố), **Hỏi-Đáp**, **Tài liệu đào tạo**. Không có phần lên đơn, quản lý khách hàng, hồ sơ bé,
> trợ lý AI hay quản trị. App **không lưu và không gửi** thông tin khách nào về hệ thống Isopharma khi mở bằng link này.
>
> **Lưu ý:** đây là bản rút gọn giao diện, không phải tài khoản phân quyền. Nhân viên chỉ cần mở đúng link trên, không cần đăng nhập.
>
> **Để làm nút "Quay lại hệ thống đào tạo" trong app, nhờ bên mình gửi:**
> 1. Tên miền chính xác của LMS (dạng `https://….pages.dev`). Bên em chỉ cho quay lại đúng tên miền này.
> 2. Cách gắn địa chỉ quay lại: bên mình thêm `&back=<địa chỉ trang LMS>` vào link. Ví dụ:
>    `https://tuvan-nutritie.vercel.app/?mode=tuvan&back=https://ten-cua-ban.pages.dev/khoa-hoc/1`
> 3. Nếu muốn kèm chữ ký HMAC: gửi cách tính chữ ký (chuỗi nào được ký, thuật toán). Khoá bí mật phải trao riêng, **không gửi
>    qua nhóm chat**. Lưu ý: khoá này chỉ kiểm được ở máy chủ, nên bên em cần thêm một bước làm phía máy chủ trước khi bật.
>
> Có gì vướng khi gắn link, bên mình báo bên em hỗ trợ ạ.

## Ghi chú nội bộ (không gửi)

- Chế độ đối tác chỉ GIỚI HẠN GIAO DIỆN. Bỏ `?mode=tuvan` là ra app đầy đủ. Bản đầy đủ vốn đã công khai, các phần ghi dữ liệu có
  mã PG / PIN quản trị riêng.
- Nút Quay lại: danh sách cho phép `NT_BACK_ALLOW` trong `index.html` đang RỖNG, nên nút chưa hiện. Có tên miền LMS thì thêm vào.
- **Chờ anh Đức quyết** (chưa đổi gì): ở chế độ đối tác, nhân viên Bi'S MART vẫn thấy
  (1) nút **"Hướng dẫn chốt sale (cho tư vấn viên)"**, là tài liệu nội bộ của Isopharma, có cả Baby A+ / BioA+ (trẻ dưới 24 tháng);
  (2) **giá** trên thẻ sản phẩm;
  (3) ô "Tồn kho tại quầy", là số lưu trên máy, vô nghĩa với đối tác.
  Thẻ Baby A+ / BioA+ vẫn hiện "Lợi ích sản phẩm" theo quyết định của khách ngày 16/10 (mở đầy đủ trong Trình khách) và luôn có câu
  "Sữa mẹ là thức ăn tốt nhất…" (đã có phép thử).

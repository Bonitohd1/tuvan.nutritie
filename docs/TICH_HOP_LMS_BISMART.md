# Tích hợp app tư vấn Nutritie vào LMS của Bi'S MART — phân tích (25/11/2026)

> Tài liệu NỘI BỘ (không gửi nguyên văn cho đối tác — có chi tiết bảo mật). Thư mục `docs/` đã đưa vào `.vercelignore`.
> Nguồn yêu cầu: nhóm Zalo "ISO - Bi'S MART App&Live" (anh Nam, phụ trách app Bi'S MART). Phối hợp Antigravity:
> `test app/QA_FEEDBACK.md` mục "Case tích hợp Bi'S MART LMS".

## 1. Yêu cầu của Bi'S MART

- Bi'S MART có hệ thống **LMS nội bộ** (đào tạo + hỗ trợ bán hàng), muốn đưa web-app tư vấn Nutritie vào hệ sinh thái đó.
- Hỏi 4 câu: (1) backend / database / cơ chế đăng nhập; (2) có nhận định danh **External User ID** (mã nhân viên, mã shop)
  không; (3) app lưu dữ liệu theo từng người hay chỉ là công cụ tra cứu / tư vấn; (4) có API / Webhook để đồng bộ với hệ thống
  bên thứ ba không — có thì xin API Documentation + Data Schema.
- Giai đoạn đầu ưu tiên: **truy cập, đăng nhập nhân viên, nút trở lại LMS** từ app của mình.
- Làm rõ qua tin nhắn riêng: nhu cầu **CHỈ là tra cứu thông tin sản phẩm Nutritie** (không lên đơn, không giao hàng).

## 2. Hiện trạng app (đã soi mã nguồn 25/11/2026 — trả lời 4 câu)

| Câu hỏi | Thực tế |
|---|---|
| Backend / DB | Giao diện là **1 trang tĩnh** (`index.html`, PWA, chạy được khi mất mạng) trên Vercel (`tuvan-nutritie.vercel.app`) + vài hàm serverless (`/api/health`, `/api/catalog` để trống; `/api/orders`, `/api/stock` đã tắt 410). Nghiệp vụ có máy chủ đi qua **máy chủ Isopharma** (FastAPI + PostgreSQL, `api.wintop.vn`): gửi đơn, phiên tư vấn về Data Hub (SĐT chỉ khi khách đồng ý), hồ sơ tăng trưởng bé (cần mã NPP + dấu đồng ý), trợ lý AI, bảng xếp hạng PG. |
| Đăng nhập | **Không có tài khoản người dùng.** PG tự khai tên / mã trên máy; hồ sơ bé dùng **mã NPP** (`?token=` cất vào máy); khu quản trị chỉ là PIN trên chính máy (bản băm). Có 1 khoá chung nằm sẵn trong mã trang (không phải bí mật). |
| External User ID | **Chưa có.** Bổ sung được (mục 4). |
| Lưu theo người? | Chủ yếu **trên máy** (localStorage). Máy chủ chỉ giữ: đơn, phiên tư vấn (đã đồng ý), hồ sơ bé (đã đồng ý), điểm XP. **Phần tra cứu sản phẩm không lưu gì theo người.** |
| API / Webhook | **Chưa có API công khai cho bên thứ ba** — các đường hiện có chỉ phục vụ chính app, không tài liệu, không cấp khoá riêng. Không nên mở các đường đó cho đối tác (có dữ liệu khách). |

Màn liên quan đã có trong app: `sp` (sản phẩm), `docs` (tài liệu: hồ sơ công bố HSCB, kiểm nghiệm, chứng nhận nhà máy), `tuvan` (tư vấn
theo BMI / Z-score WHO), `quiz` (đố vui), trợ lý AI.

## 3. Phương án (khuyến nghị: A cho giai đoạn 1)

| | A. Mở app ở **chế độ Tra cứu** từ LMS (khuyến nghị) | B. API danh mục sản phẩm CHỈ ĐỌC | C. Tích hợp đầy đủ (đơn, khách, hồ sơ bé) |
|---|---|---|---|
| Bi'S MART làm | Nút trong LMS mở đường dẫn (webview / tab mới) kèm mã nhân viên + mã shop + đường quay lại | Tự dựng giao diện tra cứu trong LMS, gọi API của mình | Đăng nhập liên thông thật, đồng bộ dữ liệu 2 chiều |
| Mình làm | Chế độ tra cứu (ẩn bán hàng / đơn / hồ sơ khách / quản trị), nút "Quay lại LMS", ghi lượt dùng ẩn danh theo shop | Tài liệu API + khoá riêng đối tác + giới hạn tần suất + phiên bản dữ liệu | Hệ tài khoản, phân quyền, ký hợp đồng xử lý dữ liệu cá nhân |
| Ưu | Nhanh, nội dung luôn mới nhất (sửa 1 chỗ), không đụng dữ liệu khách | LMS tự chủ giao diện | — |
| Nhược | Giao diện là của Nutritie trong khung LMS | Bi'S MART phải dựng màn; phải giữ API ổn định lâu dài; ảnh / HSCB phải đồng bộ | Không đúng nhu cầu (chỉ tra cứu); rủi ro dữ liệu khách (Luật 91/2025) |

### Hợp đồng đường dẫn đề xuất (phương án A)

`https://tuvan-nutritie.vercel.app/?mode=tracuu&partner=bismart&uid=<mã NV>&shop=<mã shop>&ts=<giờ>&sig=<chữ ký>&back=<địa chỉ quay lại>`

- `mode=tracuu`: chỉ hiện Sản phẩm + Tài liệu (+ Tư vấn theo chỉ số nếu Bi'S MART muốn — chốt ở câu hỏi Q3); KHÔNG hiện lên đơn,
  tồn kho, hồ sơ bé, khách hàng, quản trị, xếp hạng PG, khuyến mãi.
- `uid`, `shop`: chỉ để **đếm lượt dùng theo shop / nhân viên** (báo cáo cho Bi'S MART). Giai đoạn 1 KHÔNG mở dữ liệu nào theo
  danh tính → không cần đăng nhập lần 2 trong app (nhân viên đã đăng nhập LMS).
- `sig` = HMAC-SHA256(khoá chung 2 bên, `partner|uid|shop|ts`), hạn 10 phút — **kiểm ở máy chủ** (hàm serverless `/api/partner-check`
  hoặc máy chủ Isopharma), khoá KHÔNG nằm trong mã trang. Lý do: tránh người ngoài giả mã nhân viên làm sai báo cáo. Nếu Bi'S MART
  không ký được thì giai đoạn 1 vẫn chạy, chỉ coi số liệu theo nhân viên là "không xác thực".
- `back`: chỉ nhận địa chỉ trong **danh sách cho phép** (tên miền LMS / lược đồ app Bi'S MART) — chống chuyển hướng mở (open redirect).
  Nút "Quay lại LMS" cố định ở đầu màn; trong webview app thì dùng lược đồ / deep link Bi'S MART cung cấp.
- Cất tham số vào bộ nhớ phiên rồi **xoá khỏi thanh địa chỉ** (như `?token=` hiện nay) — URL hay bị chụp / chia sẻ.

## 4. Bảo mật & kỹ thuật cần lưu ý

- **Hiện app KHÔNG có header chặn nhúng** (đo 25/11: không `X-Frame-Options`, không CSP `frame-ancestors`) → trang nào cũng nhúng
  được (rủi ro clickjacking khu quản trị). Khi tích hợp: thêm CSP `frame-ancestors 'self' <tên miền LMS Bi'S MART>` ở `vercel.json`.
- **Nhúng iframe khác tên miền**: Safari / iOS chặn hoặc tách bộ nhớ của trang bị nhúng (localStorage, service worker) → app vẫn chạy
  nhưng không nhớ gì giữa các lần; chế độ tra cứu không cần nhớ nên chấp nhận được. Nếu LMS là **app điện thoại** thì mở bằng webview /
  trình duyệt trong app (không phải iframe) là ổn nhất. Cần Bi'S MART trả lời Q1.
- Trang nặng ~800 KB (ảnh nhúng sẵn) — lần đầu trên 4G vài giây, sau đó có bộ nhớ đệm. Có thể làm bản tra cứu nhẹ hơn nếu cần.
- Trợ lý AI dùng hạn mức AI của Isopharma — mở cho nhân viên Bi'S MART là chi phí phát sinh → mặc định TẮT ở chế độ tra cứu (Q5).
- Không mở các đường máy chủ hiện có (đơn, Data Hub, hồ sơ bé) cho đối tác — có SĐT / dữ liệu sức khoẻ trẻ.

## 5. Tuân thủ

- **NĐ 100/2014**: danh mục Nutritie có SP cho trẻ dưới 24 tháng (vd Baby). Tài liệu tra cứu cho NHÂN VIÊN bán hàng là thông tin sản
  phẩm, nhưng ở chế độ tra cứu phải: không khuyến mãi / ưu đãi / so sánh cho SP dưới 24 tháng, giữ câu khuyến cáo bắt buộc, nội dung
  bám HSCB. **Pháp chế xác nhận** trước khi mở cho đối tác bán lẻ (khác PG nội bộ: Bi'S MART tự quyết cách nhân viên dùng với khách).
- **Luật 91/2025 (dữ liệu cá nhân)**: phương án A chỉ nhận mã nhân viên / mã shop (dữ liệu của Bi'S MART) để đếm lượt → nên ghi rõ
  mục đích trong thoả thuận; KHÔNG nhận tên / SĐT nhân viên.
- **Thương mại**: đây là việc **phát sinh ngoài hợp đồng hiện có** (tích hợp cho đối tác thứ ba) — chốt với khách Isopharma ai chịu
  chi phí, thương hiệu hiển thị (Nutritie / đồng thương hiệu), thời hạn cho dùng.

## 6. Câu hỏi cần Bi'S MART trả lời (gửi sau khi anh duyệt)

1. LMS là **web** (tên miền nào?) hay **app điện thoại** (iOS / Android, mở link bằng webview hay trình duyệt)? Có nhúng iframe không?
2. Cần định danh nhân viên để làm gì: chỉ báo cáo lượt dùng, hay ghi nhận **hoàn thành bài học** trong LMS (SCORM / xAPI / LTI)?
3. "Tra cứu" gồm gì: thông tin SP + tài liệu HSCB; có cần màn tư vấn theo chỉ số BMI / tăng trưởng của bé không? Đủ cả dòng trẻ dưới
   24 tháng hay chỉ một số SP?
4. Địa chỉ / deep link để **quay lại LMS**; có ký được chữ ký HMAC theo mục 3 không (bên mình gửi mẫu mã)?
5. Có cần trợ lý AI hỏi đáp sản phẩm không (chi phí AI)?
6. Bao nhiêu nhân viên / shop dùng; cần báo cáo lượt dùng định kỳ không?

## 7. Việc phía mình (sau khi Bi'S MART trả lời — ước lượng thô, chốt lại sau)

- Chế độ `mode=tracuu` + nút "Quay lại LMS" + xoá tham số khỏi URL + phép thử Playwright (mở từ trang LMS giả trong iframe + tab mới).
- Hàm kiểm chữ ký `sig` + đếm lượt theo `partner/shop` (không lưu tên / SĐT).
- CSP `frame-ancestors` danh sách cho phép.
- Tài liệu tích hợp 1–2 trang gửi Bi'S MART (chỉ hợp đồng đường dẫn + cách ký + danh sách tham số; KHÔNG kèm đường máy chủ nội bộ).
- Chỉ khi chọn B: API danh mục chỉ đọc + khoá đối tác + giới hạn tần suất + tài liệu OpenAPI.

## 8. Bi'S MART trả lời (anh Đức chuyển 10/12/2026) — đối chiếu với 6 câu ở mục 6

| Câu | Bi'S MART trả lời | Hệ quả / còn phải hỏi |
|---|---|---|
| Q1 LMS web hay app, iframe? | Webapp: DB + backend Supabase, giao diện + triển khai Cloudflare Pages, tên miền `*.pages.dev`; **không nhúng iframe** | Mở bằng LINK (tab mới / cùng tab) → không vướng Safari tách bộ nhớ. Bên mình chặn nhúng hoàn toàn (`frame-ancestors 'none'`). CẦN tên miền CHÍNH XÁC: `*.pages.dev` ai cũng đăng ký được → chỉ cho quay lại đúng 1 tên (và tên miền riêng nếu sau này có), không cho cả `*.pages.dev`. |
| Q2 Định danh để làm gì? | "Định danh để đăng nhập tự động vào web của Nutritie" | Hiểu lầm nhẹ: app KHÔNG có tài khoản → không có gì để đăng nhập. Mã NV + mã shop qua link = vào thẳng chế độ tra cứu, chỉ dùng đếm lượt. Không cần SCORM / xAPI. |
| Q3 Tra cứu gồm gì? | "Tra cứu các thông tin đang có trong app" | Chưa đủ: chốt danh sách tab (đề xuất Sản phẩm + Tài liệu; Tư vấn BMI chạy trên máy, không gửi phiên?). SP dưới 24 tháng (Baby A+, BioA+) có hiện cho chuỗi bán lẻ không → **anh Đức / Bên A quyết** (Iso không có Pháp chế). |
| Q4 Quay lại + HMAC | "Chữ ký HMAC em cung cấp chủ yếu là 1 nút quay lại về web app của em" | Gộp 2 việc khác nhau: (a) địa chỉ quay lại — họ cung cấp; (b) chữ ký — LMS tạo MỖI LẦN mở link, bằng khoá bí mật 2 bên, PHẢI ký ở máy chủ (Supabase Edge Function), KHÔNG đặt khoá trong mã Cloudflare. Bên mình gửi mẫu mã ký. |
| Q5 Trợ lý AI | "Chưa hiểu lắm" | Giải thích: khung chat hỏi đáp SP trong app, mỗi câu tốn phí AI của Isopharma. Đề xuất giai đoạn 1 TẮT. |
| Q6 Số người | 200 nhân sự đang dùng app | Quy mô nhỏ, không lo tải. Còn hỏi: có cần báo cáo lượt dùng theo shop định kỳ không. |

Trạng thái 10/12: CHƯA code dòng nào (đúng kế hoạch — chờ trả lời). Antigravity CHƯA trả lời mục 5–6 QA_FEEDBACK. Chưa chốt ai chịu chi phí
(phát sinh ngoài hợp đồng). Việc phía mình ước lượng: chế độ `mode=tracuu` + nút quay lại theo danh sách cho phép + kiểm chữ ký trên hàm
serverless + chặn nhúng + phép thử Playwright (chặn mọi lời gọi tới máy chủ thật) ≈ 1–1,5 ngày; tài liệu 1–2 trang gửi Bi'S MART.

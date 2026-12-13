# Mảng B: Tài trợ, dự án, thiết bị
Người viết: Nguyễn Anh Điệp. Phần thiết bị, mượn trả và người trong dự án do Hiếu bổ sung (13/12).

## 1. Mô tả
Mảng tài trợ nghiên cứu quản lý các nguồn kinh phí phục vụ hoạt động nghiên cứu của trường.
Một dự án nghiên cứu có thể nhận tài trợ từ nhiều nhà tài trợ khác nhau.
Cán bộ quản lý nghiên cứu dùng dữ liệu này để theo dõi nguồn kinh phí, giá trị tài trợ và thời gian cấp kinh phí.
Thông tin tài trợ còn được sử dụng để mua thiết bị phòng thí nghiệm và hóa chất.
Mảng này cũng quản lý thiết bị (mua bằng khoản tài trợ nào, đặt ở phòng lab nào), việc mượn trả thiết bị, và chủ nhiệm, thành viên của từng dự án.
Mảng này cung cấp dữ liệu cho việc thống kê và kiểm toán tài chính nghiên cứu.

## 2. Yêu cầu người dùng
- Cán bộ quản lý cần biết một dự án đang được tài trợ bởi những đơn vị nào.
- Cán bộ tài chính cần xem tổng kinh phí tài trợ của từng dự án.
- Giảng viên chủ nhiệm cần biết tình trạng tài trợ của đề tài mình phụ trách.
- Nhà trường cần xem lịch sử tài trợ của một nhà tài trợ.
- Nhà trường cần thống kê các nguồn tài trợ theo năm.
- Quản lý lab cần biết một thiết bị đang ở phòng nào, đang có ai mượn và khi nào phải trả.
- Cán bộ quản lý cần biết những thiết bị nào được mua bằng một khoản tài trợ.
- Giảng viên chủ nhiệm cần xem danh sách thành viên dự án của mình.

## 3. Yêu cầu chức năng (hệ thống phải làm gì với dữ liệu)
- FR-B01: Hệ thống phải cho phép thêm, sửa thông tin nhà tài trợ.
- FR-B02: Hệ thống phải cho phép tạo một dự án nghiên cứu.
- FR-B03: Hệ thống phải ghi nhận một khoản tài trợ cho dự án nghiên cứu.
- FR-B04: Hệ thống phải lưu ngày cấp và giá trị của từng khoản tài trợ.
- FR-B05: Hệ thống phải liệt kê toàn bộ nhà tài trợ của một dự án.
- FR-B06: Hệ thống phải thống kê tổng kinh phí tài trợ của một dự án.
- FR-B07: Hệ thống phải xem lịch sử tài trợ của một nhà tài trợ.
- FR-B08: Hệ thống phải lập báo cáo các khoản tài trợ theo khoảng thời gian.
- FR-B09: Hệ thống phải cho phép thêm, sửa thông tin thiết bị và phòng lab đặt thiết bị.
- FR-B10: Hệ thống phải cho phép ghi nhận một lượt mượn và lượt trả thiết bị.
- FR-B11: Hệ thống phải liệt kê các thiết bị đang được mượn và các lượt mượn quá hạn.
- FR-B12: Hệ thống phải liệt kê các thiết bị mua bằng một khoản tài trợ.
- FR-B13: Hệ thống phải cho phép gán chủ nhiệm và thành viên cho một dự án.

## 4. Yêu cầu phi chức năng (1–2 dòng)
- NFR-B01: Tra cứu thông tin tài trợ của một dự án trả kết quả dưới 1 giây.
- NFR-B02: Dữ liệu tài trợ phải được lưu vết và không được mất khi cập nhật.

## 5. Thực thể và thuộc tính
| Thực thể | Thuộc tính | Khóa | Ghi chú |
|---|---|---|---|
| Nhà tài trợ | mã nhà tài trợ, tên, địa chỉ, email, số điện thoại | mã nhà tài trợ | |
| Dự án nghiên cứu | mã dự án, tên dự án, ngày bắt đầu, ngày kết thúc, kinh phí dự kiến | mã dự án | |
| Khoản tài trợ | mã tài trợ, số tiền, ngày tài trợ, nội dung tài trợ | mã tài trợ | |
| Cơ quan tài trợ | mã cơ quan, quốc gia | (kế thừa mã nhà tài trợ) | Lớp con của Nhà tài trợ. Mã cơ quan cũng duy nhất |
| Cá nhân tài trợ | CCCD, nghề nghiệp | (kế thừa mã nhà tài trợ) | Lớp con của Nhà tài trợ. CCCD cũng duy nhất. Họ tên lưu ở "tên" của lớp cha |
| Thiết bị | mã thiết bị, tên thiết bị, loại thiết bị, số serial, ngày mua, giá mua, tình trạng | mã thiết bị | Tình trạng: tốt, hỏng, thanh lý. "Đang được mượn" tính từ Lượt mượn chưa trả, không lưu riêng. Số serial cũng duy nhất |
| Lượt mượn | mã lượt mượn, thời điểm mượn, hạn trả, thời điểm trả | mã lượt mượn | Thời điểm trả trống = thiết bị chưa trả |

**Phân lớp:** Nhà tài trợ → {Cơ quan tài trợ, Cá nhân tài trợ}, **không chồng lấn**, **toàn phần**.
- Chồng lấn: không có, một nhà tài trợ chỉ thuộc một trong hai loại con.
- Toàn phần: mọi nhà tài trợ đều thuộc một trong hai loại con.

## 6. Mối liên kết
| Liên kết | Giữa | Tỉ lệ | Tham gia | Ghi chú |
|---|---|---|---|---|
| nhận | Dự án nghiên cứu – Khoản tài trợ | 1:N | Dự án: một phần; Khoản tài trợ: toàn phần | Mỗi khoản tài trợ thuộc một dự án |
| cấp | Nhà tài trợ – Khoản tài trợ | 1:N | Nhà tài trợ: một phần; Khoản tài trợ: toàn phần | Mỗi khoản tài trợ do một nhà tài trợ cấp |
| tài trợ | Nhà tài trợ – Dự án nghiên cứu | M:N | Cả hai: một phần | Liên kết suy diễn từ dữ liệu khoản tài trợ |
| mua bằng | Thiết bị – Khoản tài trợ | N:1 | Thiết bị: một phần; Khoản tài trợ: một phần | Thiết bị mua bằng ngân sách trường thì để trống (giống Lô hóa chất của mảng C) |
| đặt tại | Thiết bị – Phòng lab (mảng C) | N:1 | Thiết bị: toàn phần; Phòng lab: một phần | |
| mượn | Người (mảng A) – Lượt mượn | 1:N | Người: một phần; Lượt mượn: toàn phần | Người mượn thiết bị |
| của | Lượt mượn – Thiết bị | N:1 | Lượt mượn: toàn phần; Thiết bị: một phần | Mỗi lượt mượn đúng một thiết bị |
| chủ nhiệm | Giảng viên (mảng A) – Dự án nghiên cứu | 1:N | Giảng viên: một phần; Dự án: toàn phần | Mỗi dự án có đúng một chủ nhiệm |
| tham gia | Người (mảng A) – Dự án nghiên cứu | M:N | Cả hai: một phần | Thành viên dự án. Thuộc tính của liên kết: vai trò trong dự án |

## 7. Quy tắc nghiệp vụ
- BR-B01: Giá trị khoản tài trợ phải lớn hơn 0.
- BR-B02: Một khoản tài trợ phải thuộc đúng một dự án nghiên cứu.
- BR-B03: Một khoản tài trợ phải do đúng một nhà tài trợ cấp.
- BR-B04: Ngày tài trợ phải nằm trong thời gian thực hiện dự án.
- BR-B05: Mỗi dự án có thể nhận nhiều khoản tài trợ.
- BR-B06: Một nhà tài trợ có thể tài trợ cho nhiều dự án khác nhau.
- BR-B07: Một thiết bị không được có hai lượt mượn chưa trả cùng lúc.
- BR-B08: Hạn trả và thời điểm trả phải sau thời điểm mượn.
- BR-B09: Thiết bị đang hỏng hoặc đã thanh lý thì không được cho mượn.

## 8. Câu hỏi / giả định
- Giả định: Mỗi khoản tài trợ chỉ được phân bổ cho một dự án nghiên cứu.
- Câu hỏi: Nếu một khoản kinh phí được chia cho nhiều dự án thì cần mô hình thêm thực thể phân bổ kinh phí hay sử dụng liên kết M:N giữa khoản tài trợ và dự án?
- Phạm vi: không quản lý bảo trì thiết bị và chi tiêu chi tiết; giá mua lưu trực tiếp trên Thiết bị.
- Giả định: Lượt mượn là thực thể, không phải liên kết M:N Người – Thiết bị, vì một người có thể mượn cùng một thiết bị nhiều lần (giống Phiếu xuất của mảng C).
- Trả lời Bươc: liên kết "mua bằng" Lô hóa chất – Khoản tài trợ ổn. Mảng B không làm chi tiêu riêng.

## Góp ý (người đọc lại ghi vào đây)

Người đọc: Hiếu

Phần tài trợ rõ, phân lớp nhà tài trợ hợp lý. Cần bổ sung 2 phần trước khi vẽ EER:
1. Thiết bị và mượn trả (theo kế hoạch nhóm, mảng B gồm cả thiết bị).
2. Liên kết dự án với người: chủ nhiệm (Giảng viên – Dự án) và thành viên (Người – Dự án).

Thêm một điểm nhỏ: lớp con dùng khóa của lớp cha (mã nhà tài trợ), không cần khóa riêng.

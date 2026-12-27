---
title: #4. Hệ thống theo dõi tài sản nghiên cứu & phòng thí nghiệm đại học
members: Nguyễn Trung Hiếu | hieunt.b25cn040@stu.ptit.edu.vn ; Nguyễn Anh Điệp | diepna.b25dtcn050@stu.ptit.edu.vn ; Y Bươc ÊBan | ebanyb.b25cn041@stu.ptit.edu.vn
date:
version: v3
---
<!-- Nội dung báo cáo. Mỗi "@@ <mục>" thay đoạn giữ chỗ tương ứng trong file mẫu.
Dựng file Word: python3 report/build_report.py   (xem đầu file build_report.py) -->

@@ tom-tat
Tài liệu này xây dựng cơ sở dữ liệu cho hệ thống theo dõi tài sản nghiên cứu và phòng thí nghiệm đại học (đề tài #4). Hệ thống quản lý bốn nhóm dữ liệu: khoản tài trợ nghiên cứu, thiết bị phòng thí nghiệm, kho hóa chất theo từng lô, và nhật ký ra vào phòng lab của sinh viên, giảng viên, nhân viên. Ràng buộc trọng tâm là chỉ người có chứng chỉ an toàn còn hạn, đúng loại nguy hiểm, mới được nhận hóa chất nguy hiểm; ràng buộc này được kiểm tra trong cơ sở dữ liệu bằng trigger.

Phần 1 trình bày bối cảnh, phạm vi, mục tiêu, yêu cầu người dùng, yêu cầu chức năng và phi chức năng theo ISO/IEC/IEEE 29148, cùng các quy tắc nghiệp vụ và cách dự kiến bảo đảm từng quy tắc. Yêu cầu được đánh mã theo ba mảng: A (con người, chứng chỉ, ra vào lab), B (tài trợ, dự án, thiết bị) và C (phòng lab, hóa chất, tồn kho). Phần 2 trình bày mô hình khái niệm theo ký hiệu EER của Elmasri (16 kiểu thực thể, 17 kiểu liên kết, hai phân lớp), ánh xạ sang 19 bảng quan hệ kèm sơ đồ Crow's Foot, và chứng minh các bảng đạt BCNF. Phần 3 là từ điển dữ liệu của 19 bảng. Phần 4 cài đặt cơ sở dữ liệu trên PostgreSQL (bảng, trigger, view, index, 12 truy vấn phức tạp, bài đo hiệu năng), và phần 5 trình bày 21 bài kiểm tra ràng buộc cùng phân quyền theo vai trò.

@@ 1
Nhiều phòng thí nghiệm của trường đang quản lý người ra vào, hóa chất và thiết bị bằng sổ tay hoặc bảng tính rời. Cách làm này khó trả lời nhanh những câu hỏi quan trọng: ai đang ở trong phòng khi có cháy hoặc rò rỉ hóa chất, ai đã lấy một hóa chất nguy hiểm và người đó có chứng chỉ phù hợp không, lô hóa chất nào sắp hết hạn, thiết bị nào được mua bằng khoản tài trợ nào. Hệ thống trong đồ án gom các dữ liệu đó vào một cơ sở dữ liệu quan hệ, và đặt các ràng buộc an toàn ngay trong cơ sở dữ liệu.

Phần này được tổ chức theo ISO/IEC/IEEE 29148: yêu cầu người dùng tách riêng khỏi yêu cầu hệ thống (chức năng và phi chức năng), và các quy tắc nghiệp vụ được liệt kê riêng. Mỗi yêu cầu có mã theo mảng phụ trách: A là con người, chứng chỉ an toàn, ra vào lab (Nguyễn Trung Hiếu); B là tài trợ, dự án, thiết bị (Nguyễn Anh Điệp); C là phòng lab, hóa chất, tồn kho (Y Bươc ÊBan).

Trong phạm vi:
– Người của trường (sinh viên, giảng viên, nhân viên), chứng chỉ an toàn và nhật ký ra vào phòng lab.
– Nhà tài trợ, dự án nghiên cứu, khoản tài trợ, thiết bị mua bằng khoản tài trợ và nơi đặt thiết bị.
– Phòng lab, loại nguy hiểm, danh mục hóa chất, lô hóa chất và phiếu xuất hóa chất.

Ngoài phạm vi:
– Khách tham quan, khoa, giảng viên hướng dẫn, khóa huấn luyện cấp chứng chỉ.
– Mượn trả và bảo trì thiết bị, thành viên dự án, chi tiêu chi tiết, nhà cung cấp.
– Định mức và cảnh báo tồn kho tự động, chuyển lô giữa các phòng, tiêu hủy hóa chất.

@@ 1.1
Hệ thống hướng tới bốn mục tiêu:
– MT1 – An toàn: chỉ người có chứng chỉ còn hạn, cho phép tiếp cận đúng loại nguy hiểm, mới được nhận hóa chất nguy hiểm. Việc kiểm tra nằm trong cơ sở dữ liệu nên mọi cách ghi dữ liệu đều bị chặn.
– MT2 – Truy vết: biết ai đang ở trong từng phòng lab, xem lại lịch sử ra vào và lịch sử xuất hóa chất khi điều tra sự cố.
– MT3 – Tồn kho: biết lượng còn lại của từng hóa chất theo phòng và theo lô, phát hiện lô sắp hết hạn.
– MT4 – Tài chính nghiên cứu: theo dõi khoản tài trợ theo dự án và nhà tài trợ, và biết thiết bị nào được mua bằng khoản tài trợ nào.

Người dùng: nhân viên phòng lab (kỹ thuật viên, quản lý lab), giảng viên (chủ nhiệm dự án), sinh viên, cán bộ quản lý nghiên cứu và tài chính.

Yêu cầu người dùng:
– Nhân viên cần biết ai đang ở trong phòng lúc này, nhất là khi có cháy hoặc rò rỉ hóa chất; cần kiểm tra một người có chứng chỉ còn hạn trước khi cho vào phòng nguy hiểm; cần ghi lại giờ vào, giờ ra. (A)
– Sinh viên cần biết mình còn thiếu chứng chỉ gì để vào phòng lab cần làm; quản lý lab cần xem lại lịch sử ra vào khi điều tra sự cố. (A)
– Cán bộ quản lý cần biết một dự án được những nhà tài trợ nào tài trợ, tổng kinh phí của từng dự án, lịch sử tài trợ của một nhà tài trợ và thống kê theo năm. (B)
– Quản lý lab cần biết thiết bị đang ở phòng nào, còn dùng được không, và được mua bằng khoản tài trợ nào. (B)
– Quản lý lab cần biết tồn kho của từng hóa chất theo phòng, lô nào sắp hết hạn và lô nào đã hết hạn mà còn hàng. (C)
– Kỹ thuật viên khi cấp hóa chất cần hệ thống tự kiểm tra chứng chỉ của người nhận; khi có sự cố cần biết ai đã lấy hóa chất gì, bao nhiêu, lúc nào. (C)

Yêu cầu chức năng (hệ thống phải làm gì với dữ liệu):

FR-A01: Thêm, sửa thông tin một người và gán vai trò (sinh viên, giảng viên, nhân viên); một người có thể có nhiều vai trò.
FR-A02: Ghi nhận một chứng chỉ cấp cho một người: số chứng chỉ, loại nguy hiểm được phép tiếp cận, ngày cấp, ngày hết hạn.
FR-A03: Liệt kê các chứng chỉ sẽ hết hạn trong 30 ngày tới.
FR-A04: Ghi nhận lượt vào và lượt ra của một người tại một phòng lab.
FR-A05: Liệt kê những người đang ở trong một phòng lab (lượt vào chưa có giờ ra).
FR-A06: Xem lịch sử ra vào kèm trạng thái chứng chỉ của người đó tại thời điểm vào.
FR-B01: Thêm, sửa thông tin nhà tài trợ.
FR-B02: Tạo một dự án nghiên cứu.
FR-B03: Ghi nhận một khoản tài trợ cho một dự án nghiên cứu.
FR-B04: Lưu ngày cấp và giá trị của từng khoản tài trợ.
FR-B05: Liệt kê toàn bộ nhà tài trợ của một dự án.
FR-B06: Thống kê tổng kinh phí tài trợ của một dự án.
FR-B07: Xem lịch sử tài trợ của một nhà tài trợ.
FR-B08: Lập báo cáo các khoản tài trợ theo khoảng thời gian.
FR-B09: Thêm, sửa thông tin thiết bị và phòng lab đặt thiết bị.
FR-B10: Liệt kê các thiết bị mua bằng một khoản tài trợ.
FR-B11: Gán giảng viên chủ nhiệm cho một dự án.
FR-C01: Thêm, sửa thông tin phòng lab và gán nhân viên phụ trách phòng.
FR-C02: Khai báo các loại nguy hiểm của một phòng lab.
FR-C03: Thêm, sửa danh mục hóa chất; đánh dấu hóa chất nguy hiểm và các loại nguy hiểm của nó.
FR-C04: Ghi nhận nhập một lô hóa chất vào một phòng: số lượng, ngày nhập, hạn sử dụng.
FR-C05: Lập phiếu xuất hóa chất, và tự động từ chối phiếu vi phạm BR-C03 đến BR-C06.
FR-C06: Xem tồn kho hiện tại của từng hóa chất theo phòng lab.
FR-C07: Liệt kê các lô sẽ hết hạn trong 30 ngày tới và các lô đã hết hạn còn hàng.
FR-C08: Xem lịch sử xuất hóa chất theo người nhận, theo hóa chất và theo dự án.
FR-C09: Thống kê lượng hóa chất đã xuất cho từng dự án nghiên cứu.

Yêu cầu phi chức năng:

NFR-A01: Hiệu năng: danh sách người đang ở trong một phòng lab trả kết quả dưới 1 giây (dùng khi sơ tán).
NFR-A02: Bảo mật: số CCCD và số điện thoại chỉ nhân viên quản lý xem được; số CCCD được mã hóa khi lưu trữ.
NFR-B01: Hiệu năng: tra cứu thông tin tài trợ của một dự án trả kết quả dưới 1 giây.
NFR-B02: Toàn vẹn: dữ liệu tài trợ được lưu vết và không bị mất khi cập nhật.
NFR-C01: Toàn vẹn: việc kiểm tra chứng chỉ khi xuất hóa chất nguy hiểm nằm trong cơ sở dữ liệu (trigger), không chỉ ở giao diện.
NFR-C02: Toàn vẹn: phiếu xuất không được sửa hay xóa sau khi lập, để giữ lịch sử phục vụ điều tra sự cố.

@@ 1.2
Các quy tắc được đánh mã theo mảng. Cuối mỗi quy tắc ghi cách nhóm dự kiến bảo đảm quy tắc ở phần cài đặt: ràng buộc CHECK, tỉ lệ và tham gia của liên kết (thể hiện bằng khóa ngoại NOT NULL), trigger, hoặc kiểm tra ở ứng dụng.

BR-A01: Thời điểm ra phải sau thời điểm vào. (Bảo đảm bằng: CHECK.)
BR-A02: Một người không được có hai lượt vào chưa có giờ ra cùng lúc. (Bảo đảm bằng: Chỉ mục duy nhất có điều kiện.)
BR-A03: Khi lab đóng cửa (22h00), nhân viên đóng các lượt chưa có giờ ra và ghi cách kết thúc là "quên đăng xuất". (Bảo đảm bằng: Thao tác của nhân viên (ứng dụng).)
BR-A04: Một người (kể cả nhân viên) chỉ được vào một phòng lab khi có chứng chỉ còn hạn cho phép tiếp cận mọi loại nguy hiểm của phòng đó. (Bảo đảm bằng: Ứng dụng kiểm tra trước khi ghi lượt vào.)
BR-A05: Ngày hết hạn của chứng chỉ phải sau ngày cấp. (Bảo đảm bằng: CHECK.)
BR-A06: Cách kết thúc trống khi và chỉ khi thời điểm ra trống (lượt vào chưa kết thúc). (Bảo đảm bằng: CHECK.)
BR-B01: Giá trị khoản tài trợ phải lớn hơn 0. (Bảo đảm bằng: CHECK.)
BR-B02: Một khoản tài trợ phải thuộc đúng một dự án nghiên cứu. (Bảo đảm bằng: Tỉ lệ và tham gia của liên kết NHẬN.)
BR-B03: Một khoản tài trợ phải do đúng một nhà tài trợ cấp. (Bảo đảm bằng: Tỉ lệ và tham gia của liên kết CẤP.)
BR-B04: Ngày tài trợ phải nằm trong thời gian thực hiện dự án. (Bảo đảm bằng: Ứng dụng.)
BR-B05: Mỗi dự án có thể nhận nhiều khoản tài trợ. (Bảo đảm bằng: Tỉ lệ 1:N của liên kết NHẬN.)
BR-B06: Một nhà tài trợ có thể tài trợ cho nhiều dự án khác nhau. (Bảo đảm bằng: Suy ra từ các khoản tài trợ.)
BR-C01: Hạn sử dụng của lô phải sau ngày nhập. (Bảo đảm bằng: CHECK.)
BR-C02: Số lượng nhập, số lượng xuất phải lớn hơn 0. (Bảo đảm bằng: CHECK.)
BR-C03: Tổng số lượng xuất của một lô không được vượt số lượng nhập của lô đó. (Bảo đảm bằng: Trigger kiểm tra phiếu xuất.)
BR-C04: Không được xuất từ lô đã quá hạn sử dụng; thời điểm xuất không được trước ngày nhập lô. (Bảo đảm bằng: Trigger kiểm tra phiếu xuất.)
BR-C05: Khi xuất từ lô của một hóa chất nguy hiểm, với mỗi loại nguy hiểm của hóa chất đó, người nhận phải có ít nhất một chứng chỉ còn hạn vào thời điểm xuất cho phép tiếp cận loại nguy hiểm đó; nếu không, phiếu bị từ chối. (Bảo đảm bằng: Trigger kiểm tra phiếu xuất.)
BR-C06: Số lượng xuất một lần của hóa chất nguy hiểm không vượt lượng xuất tối đa mỗi lần của hóa chất đó. (Bảo đảm bằng: Trigger kiểm tra phiếu xuất.)
BR-C07: Hóa chất nguy hiểm có loại nguy hiểm X chỉ được cất tại phòng có khai báo loại nguy hiểm X. (Bảo đảm bằng: Ứng dụng.)

BR-C03 đến BR-C06 cùng được kiểm tra trong một trigger trước khi thêm phiếu xuất. Đây là ràng buộc trọng tâm của đề tài: chỉ nhân sự có chứng chỉ mới được tiếp cận vật liệu nguy hiểm.

@@ 2
Thiết kế khái niệm dùng ký hiệu EER của Elmasri và Navathe (chương 3 và 4), vì đề bài yêu cầu dùng phân lớp và tổng quát hóa. Theo hướng dẫn về tiêu chuẩn tài liệu của môn học, khi dùng ký hiệu Elmasri nhóm kèm Phụ lục Ánh xạ chuyển sơ đồ EER sang sơ đồ các bảng theo ký hiệu IE Crow's Foot; phụ lục này nằm trong mục 2.2.

@@ 2.1
Mô hình gồm 16 kiểu thực thể (trong đó Nhật ký ra vào là thực thể yếu), 17 kiểu liên kết và hai phân lớp. Hình 1 là sơ đồ EER của toàn hệ thống. Để sơ đồ đọc được trên một trang, hình chỉ vẽ thuộc tính khóa; thuộc tính đầy đủ của từng thực thể được liệt kê ngay sau hình. Ảnh gốc độ phân giải cao nằm ở 02-design/eer-v2.png trong kho mã của nhóm.

![Hình 1. Sơ đồ EER của hệ thống (ký hiệu Elmasri, chỉ vẽ thuộc tính khóa)](../02-design/eer-v2.png)

Ký hiệu trong hình: hình chữ nhật là kiểu thực thể, khung đôi là thực thể yếu; hình thoi là kiểu liên kết, hình thoi đôi là liên kết xác định; hình bầu dục gạch chân là khóa, gạch chân đứt là khóa riêng phần; nét đôi là tham gia toàn phần; 1, N, M là tỉ lệ liên kết; vòng tròn "o" là phân lớp chồng lấn, ký hiệu tập con trên đường nối chỉ hướng từ lớp con về lớp cha.

Các kiểu thực thể và thuộc tính ({…} là thuộc tính đa trị):

– Người: số CCCD, họ tên, ngày sinh, email, {số điện thoại}. Khóa: số CCCD. Lớp cha của phân lớp.
– Sinh viên: mã sinh viên, lớp, ngành. Khóa: kế thừa số CCCD. Lớp con của Người; mã sinh viên cũng duy nhất.
– Giảng viên: mã giảng viên, học vị. Khóa: kế thừa số CCCD. Lớp con của Người.
– Nhân viên: mã nhân viên, chức vụ. Khóa: kế thừa số CCCD. Lớp con của Người; chức vụ: kỹ thuật viên, quản lý lab.
– Chứng chỉ: số chứng chỉ, ngày cấp, ngày hết hạn, còn hạn. Khóa: số chứng chỉ. Cho phép tiếp cận đúng một loại nguy hiểm; "còn hạn" là thuộc tính dẫn xuất.
– Nhật ký ra vào: thời điểm vào, thời điểm ra, cách kết thúc. Khóa: khóa riêng phần: thời điểm vào. Thực thể yếu, chủ là Người; thời điểm ra trống nghĩa là người đó còn trong lab.
– Nhà tài trợ: mã nhà tài trợ, tên, loại nhà tài trợ, địa chỉ, email, số điện thoại. Khóa: mã nhà tài trợ. Loại: cơ quan hoặc cá nhân.
– Dự án nghiên cứu: mã dự án, tên dự án, ngày bắt đầu, ngày kết thúc, kinh phí dự kiến. Khóa: mã dự án.
– Khoản tài trợ: mã tài trợ, số tiền, ngày tài trợ, nội dung. Khóa: mã tài trợ.
– Thiết bị: mã thiết bị, tên, loại thiết bị, số serial, ngày mua, giá mua, tình trạng. Khóa: mã thiết bị. Tình trạng: tốt, hỏng, thanh lý; số serial cũng duy nhất.
– Phòng lab: mã phòng, tên phòng, tòa nhà, tầng, sức chứa. Khóa: mã phòng.
– Loại nguy hiểm: mã loại nguy hiểm, tên loại, mức độ, mô tả. Khóa: mã loại nguy hiểm. Theo nhóm nguy hiểm GHS; mức độ từ 1 (cao nhất) đến 4.
– Hóa chất: mã hóa chất, tên hóa chất, công thức, số CAS, trạng thái vật lý, đơn vị tính. Khóa: mã hóa chất. Danh mục: mỗi loại hóa chất một dòng.
– Hóa chất nguy hiểm: số UN, điều kiện bảo quản, lượng xuất tối đa mỗi lần. Khóa: kế thừa mã hóa chất. Lớp con của Hóa chất.
– Lô hóa chất: mã lô, ngày nhập, hạn sử dụng, số lượng nhập, số lượng còn lại. Khóa: mã lô. Một chai, can hoặc thùng cụ thể; "số lượng còn lại" là thuộc tính dẫn xuất.
– Phiếu xuất hóa chất: số phiếu, thời điểm xuất, số lượng xuất, mục đích. Khóa: số phiếu. Mỗi phiếu xuất từ đúng một lô.

Phân lớp:
– Người → {Sinh viên, Giảng viên, Nhân viên}: chồng lấn, toàn phần. Một người có thể có nhiều vai trò, ví dụ học viên cao học làm bán thời gian ở lab. Mọi người trong hệ thống đều có ít nhất một vai trò, vì khách tham quan nằm ngoài phạm vi. Cách làm này giống ví dụ PERSON → {EMPLOYEE, ALUMNUS, STUDENT} trong Hình 4.7 của Elmasri và Navathe. Các liên kết chung (sở hữu chứng chỉ, có lượt vào, lấy hóa chất) đặt ở lớp cha nên chỉ khai báo một lần.
– Hóa chất → {Hóa chất nguy hiểm}: một phần, do người dùng xác định. Phần lớn hóa chất không nguy hiểm. Chỉ lớp con mới có số UN, lượng xuất tối đa và liên kết với Loại nguy hiểm, và trigger chặn xuất chỉ áp dụng cho lớp con này. Có một lớp con nên không cần chọn tách biệt hay chồng lấn.

Các kiểu liên kết:

– SỞ HỮU: Người – Chứng chỉ, tỉ lệ 1:N, Chứng chỉ tham gia toàn phần.
– CHO PHÉP TIẾP CẬN: Chứng chỉ – Loại nguy hiểm, tỉ lệ N:1, Chứng chỉ tham gia toàn phần.
– CÓ LƯỢT VÀO (xác định): Người – Nhật ký ra vào, tỉ lệ 1:N, Nhật ký ra vào tham gia toàn phần.
– TẠI: Nhật ký ra vào – Phòng lab, tỉ lệ N:1, Nhật ký ra vào tham gia toàn phần.
– NHẬN: Dự án nghiên cứu – Khoản tài trợ, tỉ lệ 1:N, Khoản tài trợ tham gia toàn phần.
– CẤP: Nhà tài trợ – Khoản tài trợ, tỉ lệ 1:N, Khoản tài trợ tham gia toàn phần.
– MUA BẰNG: Thiết bị – Khoản tài trợ, tỉ lệ N:1, không bên nào tham gia toàn phần.
– ĐẶT TẠI: Thiết bị – Phòng lab, tỉ lệ N:1, Thiết bị tham gia toàn phần.
– CHỦ NHIỆM: Giảng viên – Dự án nghiên cứu, tỉ lệ 1:N, Dự án nghiên cứu tham gia toàn phần.
– PHỤ TRÁCH: Nhân viên – Phòng lab, tỉ lệ 1:N, Phòng lab tham gia toàn phần.
– PHÒNG CÓ NGUY CƠ: Phòng lab – Loại nguy hiểm, tỉ lệ M:N, không bên nào tham gia toàn phần.
– HÓA CHẤT CÓ NGUY CƠ: Hóa chất nguy hiểm – Loại nguy hiểm, tỉ lệ M:N, Hóa chất nguy hiểm tham gia toàn phần.
– CỦA: Lô hóa chất – Hóa chất, tỉ lệ N:1, Lô hóa chất tham gia toàn phần.
– CẤT TẠI: Lô hóa chất – Phòng lab, tỉ lệ N:1, Lô hóa chất tham gia toàn phần.
– XUẤT TỪ: Phiếu xuất – Lô hóa chất, tỉ lệ N:1, Phiếu xuất tham gia toàn phần.
– LẤY: Người – Phiếu xuất, tỉ lệ 1:N, Phiếu xuất tham gia toàn phần.
– DÙNG CHO: Phiếu xuất – Dự án nghiên cứu, tỉ lệ N:1, không bên nào tham gia toàn phần.

Giả định và lựa chọn thiết kế:
– Khóa của Người là số CCCD vì một người có thể có nhiều vai trò. Khi ánh xạ ở mục 2.2, nhóm sẽ thêm mã người làm khóa chính thay thế; số CCCD giữ ràng buộc duy nhất và được mã hóa (NFR-A02).
– Nhật ký ra vào là thực thể yếu, không phải liên kết M:N Người – Phòng lab, vì một người có thể vào cùng một phòng nhiều lần, trong khi một cặp thực thể chỉ có một thể hiện liên kết. Thời điểm vào phân biệt các lượt của cùng một người. Phiếu xuất hóa chất là thực thể (không phải liên kết M:N Người – Lô) vì cùng lý do.
– Mỗi chứng chỉ cho phép tiếp cận đúng một loại nguy hiểm; người cần tiếp cận nhiều loại thì có nhiều chứng chỉ. Ngày hết hạn lưu trên từng chứng chỉ vì thời hạn có thể khác nhau giữa các người.
– Tồn kho không phải thực thể riêng: tồn kho của một hóa chất tại một phòng là tổng "số lượng còn lại" của các lô cất tại phòng đó, tính từ Lô hóa chất và Phiếu xuất. Lưu riêng sẽ dư thừa và dễ lệch.
– Liên kết M:N "tài trợ" giữa Nhà tài trợ và Dự án nghiên cứu suy ra được từ Khoản tài trợ nên không vẽ trên sơ đồ.
– Nhà tài trợ không phân lớp: cơ quan và cá nhân tài trợ gần như cùng thuộc tính, nên dùng thuộc tính "loại nhà tài trợ".
– Mỗi khoản tài trợ thuộc một dự án; một lô cất cố định tại một phòng; một phiếu xuất lấy từ đúng một lô.

@@ 2.2
Sơ đồ EER ở mục 2.1 được chuyển thành 19 bảng theo các bước ánh xạ của Elmasri và Navathe (chương 9). Tên bảng và tên cột dùng tiếng Anh, dạng snake_case; kiểu dữ liệu theo PostgreSQL. Trong danh sách dưới đây, khóa chính ghi "PK", khóa ngoại ghi "→ bảng được tham chiếu".

Các bước ánh xạ đã dùng:
– Bước 1 (thực thể thường): mỗi thực thể thành một bảng. Người có thêm khóa thay thế person_id; số CCCD giữ ràng buộc duy nhất để có thể mã hóa và không bị chép sang các bảng khác (NFR-A02).
– Bước 2 (thực thể yếu): Nhật ký ra vào thành access_log, khóa chính gồm khóa của chủ (person_id) và khóa riêng phần (entered_at).
– Bước 4 (liên kết 1:N): khóa ngoại đặt ở bảng bên N. Khóa ngoại NOT NULL khi bên N tham gia toàn phần, cho phép NULL khi không (equipment.grant_id, chemical_issue.project_id).
– Bước 5 (liên kết M:N): hai bảng nối lab_hazard và chemical_hazard, khóa chính là cặp hai khóa ngoại.
– Bước 6 (thuộc tính đa trị): số điện thoại của Người thành bảng person_phone.
– Bước 8A (phân lớp): một bảng cho lớp cha và một bảng cho mỗi lớp con; khóa chính của lớp con đồng thời là khóa ngoại tới lớp cha. Chọn 8A vì các lớp con có thuộc tính và liên kết riêng (giảng viên chủ nhiệm dự án, nhân viên phụ trách phòng, hóa chất nguy hiểm có loại nguy hiểm), và vì phân lớp của Người là chồng lấn còn của Hóa chất là một phần.
– Liên kết suy diễn "tài trợ" giữa Nhà tài trợ và Dự án không thành bảng, vì lấy được qua funding_grant.

Lược đồ quan hệ:
– Mảng A: person (person_id PK, cccd, full_name, birth_date, email); person_phone (person_id PK → person, phone PK); student (person_id PK → person, student_code, class_name, major); lecturer (person_id PK → person, lecturer_code, academic_degree); staff (person_id PK → person, staff_code, position); certificate (certificate_no PK, person_id → person, hazard_type_id → hazard_type, issued_on, expires_on); access_log (person_id PK → person, entered_at PK, lab_id → lab, exited_at, exit_mode).
– Mảng B: sponsor (sponsor_id PK, name, sponsor_kind, address, email, phone); project (project_id PK, title, start_date, end_date, planned_budget, lead_lecturer_id → lecturer); funding_grant (grant_id PK, project_id → project, sponsor_id → sponsor, amount, granted_on, description); equipment (equipment_id PK, name, equipment_type, serial_no, purchased_on, purchase_price, status, grant_id → funding_grant, lab_id → lab).
– Mảng C: lab (lab_id PK, name, building, floor, capacity, manager_id → staff); hazard_type (hazard_type_id PK, name, severity_level, description); lab_hazard (lab_id PK → lab, hazard_type_id PK → hazard_type); chemical (chemical_id PK, name, formula, cas_no, physical_state, unit); hazardous_chemical (chemical_id PK → chemical, un_number, storage_condition, max_issue_qty); chemical_hazard (chemical_id PK → hazardous_chemical, hazard_type_id PK → hazard_type); chemical_lot (lot_id PK, chemical_id → chemical, lab_id → lab, received_on, expires_on, quantity_in); chemical_issue (issue_no PK, lot_id → chemical_lot, person_id → person, project_id → project, issued_at, quantity, purpose).

Phụ lục Ánh xạ: Hình 2 là sơ đồ các bảng theo ký hiệu IE Crow's Foot. Mỗi đường nối là một khóa ngoại; đầu "chân gà" ở bảng chứa khóa ngoại, vòng tròn là "không bắt buộc", vạch là "bắt buộc".

![Hình 2. Phụ lục Ánh xạ: sơ đồ các bảng theo ký hiệu IE Crow's Foot](../02-design/phu-luc-anh-xa.png)

Một số ràng buộc của mô hình EER không thể hiện được bằng cấu trúc bảng, nên sẽ cài đặt riêng: phân lớp toàn phần của Người (ứng dụng thêm người và vai trò trong cùng một giao dịch); hóa chất nguy hiểm phải có ít nhất một loại nguy hiểm (ứng dụng); một người không có hai lượt vào chưa ra (chỉ mục duy nhất có điều kiện); BR-C03 đến BR-C06 (trigger trên chemical_issue).

@@ 2.3
Phần này liệt kê các phụ thuộc hàm không tầm thường của từng bảng và chứng minh mọi bảng đạt BCNF (do đó đạt 3NF).

Phụ thuộc hàm:
– person: person_id → cccd, full_name, birth_date, email; cccd → person_id (cccd là khóa ứng viên).
– student, lecturer, staff: person_id → các thuộc tính còn lại; mã sinh viên, mã giảng viên, mã nhân viên là khóa ứng viên.
– certificate: certificate_no → person_id, hazard_type_id, issued_on, expires_on.
– access_log: (person_id, entered_at) → lab_id, exited_at, exit_mode.
– sponsor, project, funding_grant, equipment, lab, hazard_type, chemical, hazardous_chemical, chemical_lot, chemical_issue: khóa chính một cột → mọi thuộc tính còn lại; equipment.serial_no và chemical.cas_no là khóa ứng viên khi có giá trị.
– person_phone, lab_hazard, chemical_hazard: không có phụ thuộc hàm không tầm thường, vì mọi thuộc tính đều thuộc khóa.

1NF: mọi thuộc tính đều nguyên tố. Thuộc tính đa trị duy nhất (số điện thoại) đã tách sang person_phone; không có thuộc tính phức hợp.

2NF: các bảng có khóa nhiều cột là person_phone, lab_hazard, chemical_hazard và access_log. Ba bảng đầu không có thuộc tính ngoài khóa. Ở access_log, lab_id, exited_at và exit_mode phụ thuộc vào cả cặp (person_id, entered_at): một người có nhiều lượt vào ở nhiều phòng, và nhiều người có thể vào cùng một thời điểm, nên không phần nào của khóa tự xác định được các thuộc tính này.

3NF và BCNF: trong mọi phụ thuộc hàm ở trên, vế trái là siêu khóa (khóa chính hoặc khóa ứng viên). Không có phụ thuộc bắc cầu qua thuộc tính ngoài khóa, nên mọi bảng đạt BCNF.

Những chỗ thiết kế cố ý tránh để không vi phạm 3NF:
– chemical_issue không lưu chemical_id hay lab_id; hai giá trị này lấy qua lô (lot_id → chemical_id, lab_id). Lưu thêm sẽ tạo phụ thuộc bắc cầu issue_no → lot_id → chemical_id.
– chemical_lot không lưu đơn vị tính, vì đơn vị thuộc hóa chất (chemical_id → unit).
– equipment không lưu project_id, vì dự án lấy qua khoản tài trợ (grant_id → project_id).
– Các thuộc tính dẫn xuất không lưu: "còn hạn" của chứng chỉ (phụ thuộc vào ngày hôm nay), "số lượng còn lại" của lô và tồn kho theo phòng (tính từ chemical_lot và chemical_issue).
– Quy tắc BR-A06 (exited_at và exit_mode cùng trống hoặc cùng có giá trị) là ràng buộc CHECK, không phải phụ thuộc hàm.

@@ 3
Từ điển dữ liệu mô tả 19 bảng theo các nguyên tắc của ISO/IEC 11179: mỗi bảng có một bảng mô tả với các cột Tên thuộc tính, Kiểu dữ liệu, Loại khóa, Cho phép NULL?, Giá trị mặc định, Quy tắc nghiệp vụ / Ràng buộc. Loại khóa: PK là khóa chính, FK là khóa ngoại (kèm bảng được tham chiếu), UQ là khóa ứng viên (ràng buộc UNIQUE). Kiểu dữ liệu theo PostgreSQL. Từ điển này được sinh từ cùng một định nghĩa với sơ đồ Crow's Foot (02-design/schema.py), nên tên, khóa và kiểu dữ liệu khớp nhau.

%% tu-dien

@@ 4
Cơ sở dữ liệu được cài đặt trên PostgreSQL (bản 14 trở lên). Mã SQL theo SQLStyle.guide: từ khóa viết hoa, tên bảng và tên cột dạng snake_case, thụt lề rõ cho JOIN và truy vấn con. Toàn bộ script nằm trong thư mục 03-sql của kho mã nhóm và chạy theo thứ tự: 01-tao-bang (bảng), 02-trigger, 03-du-lieu-mau, 04-view, 05-truy-van, 06-phan-quyen, 07-kiem-tra, 08-hieu-nang. Lệnh tạo bảng được sinh tự động từ cùng định nghĩa với từ điển dữ liệu ở phần 3 (02-design/schema.py), nên tên, khóa và kiểu dữ liệu ở hai nơi luôn khớp nhau.

@@ 4.1
Bảng (01-tao-bang.sql). Script tạo 19 bảng theo thứ tự khóa ngoại (bảng được tham chiếu tạo trước), mỗi bảng có khóa chính, khóa ngoại, ràng buộc UNIQUE cho khóa ứng viên và ràng buộc CHECK cho các quy tắc nghiệp vụ. Ví dụ bảng chứng chỉ:
CREATE TABLE certificate (certificate_no VARCHAR(20) NOT NULL, person_id INTEGER NOT NULL, hazard_type_id VARCHAR(10) NOT NULL, issued_on DATE NOT NULL, expires_on DATE NOT NULL, PRIMARY KEY (certificate_no), FOREIGN KEY (person_id) REFERENCES person, FOREIGN KEY (hazard_type_id) REFERENCES hazard_type, CHECK (expires_on > issued_on));

Lựa chọn kiểu dữ liệu:
– Khóa thay thế dùng INTEGER GENERATED ALWAYS AS IDENTITY (tự tăng); mã có ý nghĩa ngoài đời giữ dạng chuỗi (số chứng chỉ, mã phòng, mã loại nguy hiểm theo GHS).
– Tiền dùng NUMERIC(15,2) và số lượng hóa chất dùng NUMERIC(10,3), vì kiểu số thực (REAL, FLOAT) làm tròn sai.
– Ngày dùng DATE, thời điểm vào, ra, xuất dùng TIMESTAMP; số CCCD dùng CHAR(12) kèm CHECK chỉ gồm 12 chữ số.
– Các giá trị liệt kê (chức vụ, cách kết thúc lượt vào, loại nhà tài trợ, tình trạng thiết bị, trạng thái vật lý) dùng VARCHAR kèm CHECK ... IN (...).

Ràng buộc đặc biệt:
– BR-A06 dùng CHECK trên hai cột: (exited_at IS NULL) = (exit_mode IS NULL).
– BR-A02 (một người không có hai lượt vào chưa ra) dùng chỉ mục duy nhất có điều kiện, điều mà UNIQUE thông thường không làm được: CREATE UNIQUE INDEX one_open_visit ON access_log (person_id) WHERE exited_at IS NULL;
– Khóa ngoại giữ hành vi mặc định là chặn xóa dòng đang được tham chiếu, để không mất dấu vết khi xóa người hay nhà tài trợ.

Trigger (02-trigger.sql). Hàm check_chemical_issue chạy BEFORE INSERT trên chemical_issue, cho từng dòng, và hủy lệnh bằng RAISE EXCEPTION khi phiếu vi phạm. Các bước kiểm tra:
– Khóa dòng lô (SELECT ... FOR UPDATE) để hai phiếu xuất cùng lúc không cùng vượt lượng còn lại.
– BR-C03: tổng lượng đã xuất của lô cộng lượng xin xuất không vượt lượng nhập.
– BR-C04: thời điểm xuất nằm trong khoảng từ ngày nhập đến hạn sử dụng của lô.
– Nếu hóa chất là hóa chất nguy hiểm: BR-C06 kiểm tra lượng xuất tối đa mỗi lần; BR-C05 tìm loại nguy hiểm của hóa chất mà người nhận không có chứng chỉ còn hạn vào thời điểm xuất (truy vấn NOT EXISTS trên certificate). Nếu có, phiếu bị từ chối và thông báo nêu rõ loại nguy hiểm còn thiếu.
Hàm khai báo SECURITY DEFINER với search_path cố định, để người chỉ có quyền INSERT vào chemical_issue (kỹ thuật viên) vẫn qua được các bước kiểm tra cần đọc chứng chỉ và lô. Vì kiểm tra nằm trong cơ sở dữ liệu, mọi cách ghi dữ liệu đều bị chặn như nhau (NFR-C01).

View (04-view.sql):
– v_budget_by_grant: mỗi khoản tài trợ, tổng giá mua thiết bị đã mua bằng khoản đó và số tiền còn lại.
– v_access_history (FR-A06): lịch sử ra vào kèm danh sách loại nguy hiểm của phòng mà người đó không có chứng chỉ còn hạn tại thời điểm vào; trống nghĩa là lượt vào đúng BR-A04.
– v_lot_stock: lượng còn lại của từng lô, tính từ lượng nhập trừ tổng các phiếu xuất (thuộc tính dẫn xuất, không lưu).

Index: ngoài index tự có của khóa chính và UNIQUE, nhóm thêm index cho các cột trigger và truy vấn hay dùng: certificate (person_id, hazard_type_id), chemical_issue (lot_id), và chỉ mục duy nhất có điều kiện one_open_visit. Index (lab_id, entered_at) trên access_log được đánh giá riêng ở mục 4.2.

Dữ liệu mẫu (03-du-lieu-mau.sql) gồm 20 người (hai người có hai vai trò), 36 chứng chỉ, 4 phòng, 25 lượt ra vào (4 người đang ở trong phòng), 5 nhà tài trợ, 5 dự án, 8 khoản tài trợ, 12 thiết bị, 11 hóa chất trong 14 lô và 26 phiếu xuất. Mọi phiếu xuất được chèn sau khi đã có trigger, nên đều thỏa các quy tắc; khi soạn dữ liệu, trigger đã bắt được một phiếu sai (người nhận thiếu chứng chỉ GHS08).

@@ 4.2
Truy vấn nâng cao (05-truy-van.sql). Nhóm viết 12 truy vấn, mỗi mảng 4 truy vấn, mỗi truy vấn trả lời một yêu cầu của người dùng và dùng bảng của mảng khác. Kết quả dưới đây chạy trên dữ liệu mẫu.
– Q1 (FR-A05): mỗi phòng có bao nhiêu người đang ở trong, so với sức chứa, và ai quản lý. LEFT JOIN, COUNT, GROUP BY.
– Q2 (FR-A03): chứng chỉ sẽ hết hạn trong 30 ngày tới, kèm số lần người đó đã nhận hóa chất thuộc loại nguy hiểm tương ứng. Truy vấn con tương quan có COUNT.
– Q3 (BR-A04): ai có chứng chỉ còn hạn cho mọi loại nguy hiểm của phòng A2-301. Phép chia bằng hai lớp NOT EXISTS; kết quả 3 người.
– Q4 (FR-A06): những lượt vào sai quy định, đếm theo người, kèm vai trò. NOT EXISTS lồng trong EXISTS, COUNT, CASE; tìm ra đúng hai người cố ý vi phạm trong dữ liệu mẫu.
– Q5 (FR-B05, FR-B06): mỗi dự án: chủ nhiệm, số nhà tài trợ, kinh phí đã nhận so với dự kiến. LEFT JOIN, COUNT(DISTINCT), SUM; dự án chưa có tài trợ vẫn hiện với 0.
– Q6 (FR-B10): thiết bị mua bằng tài trợ theo phòng, tổng giá trị trên 100 triệu, kèm người quản lý phòng. JOIN, SUM, HAVING.
– Q7: chủ nhiệm dự án không có chứng chỉ an toàn còn hạn nào. NOT EXISTS, GROUP BY.
– Q8 (FR-B07, FR-B08): tổng tiền mỗi nhà tài trợ theo năm và phần trăm trên tổng của năm. SUM, GROUP BY, hàm cửa sổ SUM(...) OVER (PARTITION BY năm).
– Q9 (FR-C06, FR-C07): lô đã hết hạn còn hàng hoặc sắp hết hạn trong 30 ngày, kèm quản lý phòng. Truy vấn con tổng hợp trong FROM để tránh đếm trùng.
– Q10 (FR-C08): lượng hóa chất nguy hiểm mỗi người đã nhận, theo hóa chất, kèm vai trò. JOIN với bảng lớp con, SUM, GROUP BY.
– Q11 (FR-C09): lượng hóa chất xuất cho từng dự án, kèm chủ nhiệm và kinh phí đã nhận. LEFT JOIN, COUNT, truy vấn con vô hướng (tránh nhân đôi khi JOIN hai quan hệ 1:N).
– Q12 (BR-C05): với mỗi hóa chất nguy hiểm, số người hôm nay đủ chứng chỉ để nhận. Phép chia lồng trong truy vấn con có COUNT.

Bài đo hiệu năng (08-hieu-nang.sql). Script sinh 300.000 lượt ra vào (20 người, 4 phòng, khoảng 3 năm), rồi đo truy vấn "lịch sử ra vào của phòng A2-302 trong tháng 6/2024" (dùng khi điều tra sự cố) bằng EXPLAIN ANALYZE, trước và sau khi tạo index (lab_id, entered_at). Script chạy trong giao dịch và hủy ở cuối, nên dữ liệu không đổi.
– Không có index: PostgreSQL quét toàn bảng song song (Parallel Seq Scan), thời gian thực thi khoảng 24 đến 32 ms.
– Có index: PostgreSQL dùng Bitmap Index Scan trên idx_access_log_lab_time, thời gian thực thi khoảng 0,5 đến 0,6 ms.
– Cả hai lần trả về cùng 2.055 dòng; với index, truy vấn nhanh hơn khoảng 40 đến 50 lần (đo 3 lần). Đổi lại, mỗi lượt vào mới phải cập nhật thêm một index, nên nhóm chỉ thêm index cho các truy vấn thường dùng.

@@ 5
Phần này kiểm tra rằng các ràng buộc và trigger thật sự chặn được dữ liệu sai, và thiết lập quyền truy cập theo vai trò người dùng. Hai script 07-kiem-tra.sql và 06-phan-quyen.sql chạy được nhiều lần; bài kiểm tra chạy trong giao dịch và hủy ở cuối.

@@ 5.1
Mỗi bài kiểm tra chạy một lệnh cố tình sai qua một hàm hỗ trợ: hàm chạy lệnh, bắt lỗi, và so mã lỗi SQLSTATE (ví dụ 23514 là vi phạm CHECK) hoặc nội dung thông báo với lỗi mong đợi. Đúng lỗi thì in PASS, lệnh lọt qua hoặc lỗi khác thì dừng với FAIL. Kết quả: 21/21 bài PASS.
– Mảng A: chứng chỉ có ngày hết hạn trước ngày cấp (BR-A05); giờ ra trước giờ vào (BR-A01); có cách kết thúc mà chưa có giờ ra (BR-A06); mở lượt vào thứ hai khi lượt đầu chưa ra (BR-A02, bị chỉ mục one_open_visit chặn); CCCD sai định dạng; CCCD trùng.
– Mảng B: khoản tài trợ bằng 0 (BR-B01); khoản tài trợ cho dự án không tồn tại (khóa ngoại, BR-B02); khoản tài trợ thiếu nhà tài trợ (NOT NULL, BR-B03); tình trạng thiết bị không hợp lệ; xóa nhà tài trợ đang có khoản tài trợ (khóa ngoại chặn xóa).
– Mảng C, các quy tắc của trigger: xuất quá lượng còn lại của lô (BR-C03); xuất từ lô đã hết hạn (BR-C04); người nhận thiếu chứng chỉ (BR-C05, thông báo nêu rõ thiếu loại GHS05); vượt lượng xuất tối đa (BR-C06); lô có hạn sử dụng trước ngày nhập (BR-C01).
– Bài đối chứng: một phiếu xuất hợp lệ phải được ghi.
– Phân quyền: kỹ thuật viên đọc số CCCD; quản lý lab sửa hoặc xóa phiếu xuất; sinh viên đọc nhật ký ra vào. Cả bốn đều nhận lỗi permission denied.

@@ 5.2
Quyền được gán cho vai trò, và người dùng thật được gán vào vai trò (GRANT g4_lab_technician TO <tên đăng nhập>), nên đổi người không phải sửa quyền. Mỗi vai trò chỉ có quyền cần dùng (quyền tối thiểu); trước hết thu hồi mọi quyền mặc định: REVOKE ALL ON ALL TABLES IN SCHEMA public FROM PUBLIC. Vai trò trong PostgreSQL dùng chung cho cả máy chủ nên có tiền tố g4_.
– g4_lab_manager (quản lý lab): xem mọi bảng; thêm, sửa người, chứng chỉ, phòng, hóa chất, lô, lượt ra vào; lập phiếu xuất.
– g4_lab_technician (kỹ thuật viên): xem danh mục, chứng chỉ, lô, nhật ký; ghi lượt vào, nhập lô, lập phiếu xuất; chỉ được sửa hai cột exited_at, exit_mode của access_log để đóng lượt vào.
– g4_research_office (cán bộ quản lý nghiên cứu, tài chính): thêm, sửa nhà tài trợ, dự án, khoản tài trợ, thiết bị; xem v_budget_by_grant.
– g4_lecturer (giảng viên): xem dự án, ngân sách, lịch sử ra vào, tồn kho.
– g4_student (sinh viên): chỉ xem danh mục phòng, loại nguy hiểm, hóa chất.
– g4_auditor (kiểm toán, điều tra sự cố): đọc mọi bảng trừ số CCCD.

Hai yêu cầu phi chức năng được bảo đảm bằng phân quyền:
– NFR-A02: chỉ quản lý lab xem được số CCCD. Các vai trò khác được cấp quyền theo cột, ví dụ: GRANT SELECT (person_id, full_name, birth_date, email) ON person TO g4_lab_technician; Mã hóa số CCCD khi lưu trữ chưa cài đặt trong phiên bản này.
– NFR-C02: phiếu xuất không sửa, không xóa. Không vai trò nào có UPDATE hoặc DELETE trên chemical_issue: REVOKE UPDATE, DELETE ON chemical_issue FROM ...;
Các thiết lập này được kiểm chứng bằng bốn bài kiểm tra phân quyền ở mục 5.1 (dùng SET ROLE để chạy lệnh dưới từng vai trò).

@@ tai-lieu
Elmasri, R., & Navathe, S. B. (2016). *Fundamentals of database systems* (7th ed.). Pearson.
International Organization for Standardization. (2018). *Systems and software engineering — Life cycle processes — Requirements engineering* (ISO/IEC/IEEE Standard No. 29148:2018).
United Nations. (2023). *Globally harmonized system of classification and labelling of chemicals (GHS)* (10th rev. ed.).

# Mảng A: Con người, chứng chỉ an toàn, ra vào lab
Người viết: Nguyễn Trung Hiếu

## 1. Mô tả
Mảng con người quản lý những người làm việc trong phòng thí nghiệm của trường: sinh viên, giảng viên, nhân viên, và khoa của họ.
Mảng này lưu chứng chỉ an toàn của từng người.
Mỗi lần một người vào và ra phòng lab, nhân viên ghi lại vào nhật ký ra vào.
Nhân viên dùng dữ liệu này để quyết định ai được vào phòng nguy hiểm và biết ai đang ở trong phòng.
Chứng chỉ của mảng này cũng là căn cứ cho trigger chặn lấy hóa chất nguy hiểm (mảng C).

## 2. Yêu cầu người dùng
- Nhân viên cần biết ai đang ở trong phòng lúc này, nhất là khi có cháy hoặc rò rỉ hóa chất.
- Nhân viên cần kiểm tra một người có chứng chỉ còn hạn trước khi cho vào phòng nguy hiểm.
- Nhân viên cần ghi lại giờ vào, giờ ra của sinh viên, giảng viên và nhân viên khác.
- Giảng viên cần biết sinh viên mình hướng dẫn đã có chứng chỉ nào, chứng chỉ nào sắp hết hạn.
- Sinh viên cần biết mình còn thiếu chứng chỉ gì để được vào phòng lab cần làm.
- Quản lý lab cần xem lại lịch sử ra vào khi điều tra một sự cố.

## 3. Yêu cầu chức năng (hệ thống phải làm gì với dữ liệu)
- FR-A01: Hệ thống phải cho phép thêm, sửa thông tin một người và gán vai trò (sinh viên, giảng viên, nhân viên); một người có thể có nhiều vai trò.
- FR-A02: Hệ thống phải cho phép thêm, sửa danh sách khoa.
- FR-A03: Hệ thống phải cho phép gán giảng viên hướng dẫn cho sinh viên.
- FR-A04: Hệ thống phải cho phép ghi nhận một chứng chỉ được cấp cho một người (số chứng chỉ, loại, ngày cấp, ngày hết hạn).
- FR-A05: Hệ thống phải liệt kê các chứng chỉ sẽ hết hạn trong 30 ngày tới.
- FR-A06: Hệ thống phải cho phép nhân viên ghi nhận lượt vào và lượt ra của một người tại một phòng lab.
- FR-A07: Hệ thống phải liệt kê những người đang ở trong một phòng lab (lượt vào chưa có giờ ra).
- FR-A08: Hệ thống phải cho xem lịch sử ra vào kèm trạng thái chứng chỉ của người đó tại thời điểm vào.

## 4. Yêu cầu phi chức năng (1–2 dòng)
- NFR-A01: Danh sách người đang ở trong một phòng lab trả kết quả dưới 1 giây (dùng khi sơ tán).
- NFR-A02: Số CCCD và số điện thoại chỉ nhân viên quản lý xem được; số CCCD được mã hóa khi lưu trữ.

## 5. Thực thể và thuộc tính
| Thực thể | Thuộc tính | Khóa | Ghi chú |
|---|---|---|---|
| Người | số CCCD, họ tên, ngày sinh, email, các số điện thoại | số CCCD | Lớp cha của phân lớp. "các số điện thoại" là thuộc tính đa trị |
| Sinh viên | mã sinh viên, lớp, ngành | (kế thừa số CCCD) | Lớp con của Người. Mã sinh viên cũng duy nhất |
| Giảng viên | mã giảng viên, học vị | (kế thừa số CCCD) | Lớp con của Người |
| Nhân viên | mã nhân viên, chức vụ | (kế thừa số CCCD) | Lớp con của Người. Chức vụ: kỹ thuật viên, quản lý lab, … |
| Khoa | mã khoa, tên khoa | mã khoa | |
| Loại chứng chỉ | mã loại, tên loại, mô tả | mã loại | Ví dụ: "An toàn hóa chất cấp 1" |
| Chứng chỉ | số chứng chỉ, ngày cấp, ngày hết hạn, còn hạn | số chứng chỉ | Bản chứng chỉ cấp cho một người. "còn hạn" là thuộc tính dẫn xuất (so ngày hết hạn với hôm nay). Trạng thái tại thời điểm vào (FR-A08) thì so ngày cấp, ngày hết hạn với thời điểm vào, không dùng "còn hạn" |
| Nhật ký ra vào | thời điểm vào, thời điểm ra, cách kết thúc | khóa riêng phần: thời điểm vào | **Thực thể yếu**, chủ là Người. Thời điểm ra trống = người đó còn trong lab. Cách kết thúc: "bình thường" hoặc "quên đăng xuất" |

**Phân lớp:** Người → {Sinh viên, Giảng viên, Nhân viên}, **chồng lấn (o)**, **toàn phần**.
- Chồng lấn: một người có thể vừa là sinh viên vừa là nhân viên (ví dụ học viên cao học làm bán thời gian ở lab).
- Toàn phần: mọi người trong hệ thống đều thuộc ít nhất một lớp con (khách tham quan nằm ngoài phạm vi).

## 6. Mối liên kết
| Liên kết | Giữa | Tỉ lệ | Tham gia | Ghi chú |
|---|---|---|---|---|
| thuộc | Người – Khoa | N:1 | Người: một phần; Khoa: một phần | Nhân viên phòng lab trung tâm có thể không thuộc khoa nào |
| hướng dẫn | Giảng viên – Sinh viên | 1:N | Giảng viên: một phần; Sinh viên: một phần | Mỗi sinh viên có tối đa một giảng viên hướng dẫn |
| sở hữu | Người – Chứng chỉ | 1:N | Người: một phần; Chứng chỉ: toàn phần | Liên kết đặt ở lớp cha vì cả ba lớp con đều cần chứng chỉ |
| thuộc loại | Chứng chỉ – Loại chứng chỉ | N:1 | Chứng chỉ: toàn phần; Loại chứng chỉ: một phần | |
| có lượt vào | Người – Nhật ký ra vào | 1:N | Người: một phần; Nhật ký: toàn phần | **Liên kết xác định** của thực thể yếu (hình thoi kép) |
| tại | Nhật ký ra vào – Phòng lab (mảng C) | N:1 | Nhật ký: toàn phần; Phòng lab: một phần | Phòng lab do Bươc định nghĩa |
| ghi nhận | Nhân viên – Nhật ký ra vào | 1:N | Nhân viên: một phần; Nhật ký: toàn phần | Chỉ lưu nhân viên ghi nhận lượt vào (xem giả định ở mục 8) |
| cho phép tiếp cận | Loại chứng chỉ – Loại nguy hiểm (mảng C) | M:N | Loại chứng chỉ: một phần; Loại nguy hiểm: một phần | Dùng cho BR-A04 và trigger chặn lấy hóa chất |

## 7. Quy tắc nghiệp vụ
- BR-A01: Thời điểm ra phải sau thời điểm vào.
- BR-A02: Một người không được có hai lượt vào chưa có giờ ra cùng lúc.
- BR-A03: Khi lab đóng cửa (22h00), nhân viên đóng các lượt chưa có giờ ra và ghi cách kết thúc là "quên đăng xuất".
- BR-A04: Một người (kể cả nhân viên) chỉ được vào một phòng lab khi có chứng chỉ còn hạn cho phép tiếp cận **mọi** loại nguy hiểm của phòng đó.
- BR-A05: Sinh viên chỉ được vào lab nguy hiểm khi giảng viên hướng dẫn của mình đang ở trong lab đó.
- BR-A06: Mỗi sinh viên có tối đa một giảng viên hướng dẫn.
- BR-A07: Ngày hết hạn của chứng chỉ phải sau ngày cấp.
- BR-A08: Cách kết thúc trống khi và chỉ khi thời điểm ra trống (lượt vào chưa kết thúc).

## 8. Câu hỏi / giả định
- Phạm vi: không quản lý khóa huấn luyện; chỉ lưu người có chứng chỉ nào, còn hạn hay không.
- Mở rộng có thể làm sau: cảnh báo hoặc tạm khóa quyền vào lab với người quên đăng xuất nhiều lần.
- Giả định: chỉ quản lý người của trường; khách tham quan nằm ngoài phạm vi, nên phân lớp là toàn phần.
- Giả định: một người có thể có nhiều vai trò (chồng lấn). Vì vậy khóa của Người là số CCCD, không dùng mã sinh viên hay mã nhân viên. Khi ánh xạ (tuần 3) sẽ thêm mã người làm khóa chính, CCCD giữ duy nhất và được mã hóa (NFR-A02).
- Giả định: mỗi sinh viên có tối đa một giảng viên hướng dẫn (1:N).
- Giả định: thời hạn chứng chỉ có thể khác nhau giữa sinh viên và giảng viên, nên ngày hết hạn được lưu trên từng chứng chỉ, không tính từ loại chứng chỉ.
- Giả định: nhân viên cũng cần chứng chỉ khi vào phòng nguy hiểm.
- Giả định: lab đóng cửa lúc 22h00.
- Giả định: chỉ lưu nhân viên ghi nhận lượt vào; lượt ra (kể cả lượt đóng lúc 22h00) không lưu người ghi.
- Giả định: sinh viên chưa có giảng viên hướng dẫn thì không được vào phòng lab nguy hiểm. BR-A05 chỉ kiểm tra lúc vào.
- Giả định: mỗi người chỉ thuộc một khoa, kể cả khi có nhiều vai trò.
- Thực tế có nơi chỉ cần một giảng viên bất kỳ có mặt; nhóm chọn quy tắc chặt hơn (BR-A05: giảng viên hướng dẫn của chính sinh viên).
- Nhật ký ra vào không lưu tên người (lấy qua chủ là Người), không lưu trạng thái chứng chỉ (tính được từ bảng chứng chỉ và thời điểm vào), không lưu hóa chất (thuộc phiếu xuất hóa chất của mảng C).
- Câu hỏi cho Điệp: quyền vào lab hiện không phụ thuộc khoản tài trợ. Có cần thêm quy tắc "chỉ thành viên dự án mới được vào lab của dự án" không?
- Đã trả lời (Bươc): Phòng lab – Loại nguy hiểm là M:N, nên BR-A04 yêu cầu chứng chỉ cho mọi loại nguy hiểm của phòng.
- Ghi chú cho trigger chặn lấy hóa chất nguy hiểm (Bươc viết, Hiếu duyệt): dùng ngày hết hạn của Chứng chỉ và liên kết "cho phép tiếp cận".

## Góp ý (người đọc lại ghi vào đây)

**Bươc góp ý (07/12)**

Nên sửa:
1. **Khóa của Người là số CCCD, nhưng NFR-A02 lại yêu cầu mã hóa CCCD và chỉ quản lý được xem.** Khóa chính sẽ thành khóa ngoại ở nhiều bảng (Chứng chỉ, Nhật ký ra vào, Phiếu xuất hóa chất của mảng C, …), nên CCCD sẽ lộ ở khắp nơi và khó mã hóa. Đề nghị thêm "mã người" làm khóa; CCCD vẫn là thuộc tính duy nhất (khóa ứng viên), mã hóa riêng. Lý do chọn khóa ở mục 8 (một người nhiều vai trò) vẫn đúng với mã người.
2. **FR-A08 cần "trạng thái chứng chỉ tại thời điểm vào", nhưng thuộc tính dẫn xuất "còn hạn" so với hôm nay.** View lịch sử ra vào phải so ngày cấp, ngày hết hạn với thời điểm vào, không dùng "còn hạn". Nên ghi rõ ở ghi chú của Chứng chỉ để tuần 4 viết view không nhầm. Trigger xuất hóa chất của mảng C cũng so với thời điểm xuất.
3. **BR-A04: phòng có nhiều loại nguy hiểm thì sao?** Trả lời câu hỏi của bạn: Phòng lab – Loại nguy hiểm là M:N (xem mục 6 file mảng C). Đề nghị sửa BR-A04 thành "phải có chứng chỉ còn hạn cho **mọi** loại nguy hiểm của phòng", giống BR-C05 khi xuất hóa chất.
4. **Liên kết "ghi nhận" Nhân viên – Nhật ký chỉ lưu được một nhân viên**, trong khi lượt vào và lượt ra có thể do hai người khác nhau ghi (nhất là BR-A03, nhân viên ca tối đóng lượt). Nên tách thành "ghi nhận vào" (Nhật ký: toàn phần) và "ghi nhận ra" (Nhật ký: một phần), hoặc ghi rõ giả định chỉ lưu người ghi lượt vào.

Gợi ý:
5. BR-A05 với sinh viên chưa có giảng viên hướng dẫn (liên kết "hướng dẫn" là một phần): sinh viên đó không bao giờ vào được lab nguy hiểm. Nếu đúng ý thì nên ghi thành giả định. Quy tắc cũng chỉ kiểm tra lúc vào; giảng viên ra trước thì sinh viên vẫn ở lại, có cần xử lý không?
6. Chứng chỉ có thể bị thu hồi trước ngày hết hạn (vi phạm an toàn) không? Nếu có, cần thêm "ngày thu hồi" (có thể trống), và "còn hạn" phải tính cả nó.
7. "các công trình công bố" của Giảng viên chưa có yêu cầu nào dùng tới. Nên bỏ, hoặc thêm yêu cầu dùng nó, để khi bảo vệ không bị hỏi "lưu để làm gì".
8. BR-A06 trùng với tỉ lệ 1:N của liên kết "hướng dẫn" (sơ đồ đã thể hiện). Giữ cũng được, nhưng ghi "thể hiện bằng tỉ lệ liên kết" để người đọc biết không cần trigger.
9. "thuộc" Người – Khoa: một người vừa là sinh viên khoa X vừa là nhân viên khoa Y thì chỉ lưu được một khoa. Ít gặp, có thể ghi thành giả định.

Đã khớp với mảng C: "cho phép tiếp cận" Loại chứng chỉ – Loại nguy hiểm, Nhật ký "tại" Phòng lab, Nhân viên phụ trách phòng (chức vụ quản lý lab). Mảng C dùng thêm Người (người nhận) và Nhân viên (người cấp phát) cho Phiếu xuất hóa chất.

**Hiếu trả lời (08/12):** đã sửa 2, 3, 7; điểm 1, 4, 5, 9 ghi thành giả định ở mục 8; bỏ qua 6 và 8 cho đơn giản.

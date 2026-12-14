# Mảng C: Phòng lab, hóa chất, tồn kho
Người viết: Y Bươc ÊBan

## 1. Mô tả
Mảng phòng lab quản lý các phòng thí nghiệm của trường, các loại nguy hiểm có trong từng phòng, danh mục hóa chất và từng lô hóa chất đang cất trong phòng.
Mỗi lần có người lấy hóa chất, nhân viên lập phiếu xuất hóa chất ghi ai lấy, lấy từ lô nào, bao nhiêu, lúc nào.
Quản lý lab dùng dữ liệu này để biết tồn kho, hóa chất nào sắp hết hoặc sắp hết hạn, và truy lại ai đã lấy hóa chất gì khi có sự cố.
Mảng này chứa trigger chặn xuất hóa chất nguy hiểm cho người không có chứng chỉ còn hạn (dùng chứng chỉ của mảng A).

## 2. Yêu cầu người dùng
- Quản lý lab cần biết phòng mình còn bao nhiêu của mỗi hóa chất, hóa chất nào sắp hết.
- Quản lý lab cần biết lô nào sắp hết hạn để dùng trước, và lô nào đã hết hạn mà vẫn còn hàng.
- Kỹ thuật viên khi cấp hóa chất cần hệ thống tự kiểm tra người nhận có đủ chứng chỉ không, không phải tự tra.
- Nhân viên cần biết một phòng có những loại nguy hiểm nào (để kiểm tra chứng chỉ khi cho vào phòng, BR-A04).
- Khi có sự cố, quản lý lab cần biết ai đã lấy hóa chất gì, bao nhiêu, lúc nào.
- Chủ nhiệm dự án cần biết dự án của mình đã dùng bao nhiêu hóa chất.

## 3. Yêu cầu chức năng (hệ thống phải làm gì với dữ liệu)
- FR-C01: Hệ thống phải cho phép thêm, sửa thông tin phòng lab và gán nhân viên phụ trách phòng.
- FR-C02: Hệ thống phải cho phép khai báo các loại nguy hiểm của một phòng lab.
- FR-C03: Hệ thống phải cho phép thêm, sửa danh mục hóa chất; đánh dấu hóa chất nguy hiểm và các loại nguy hiểm của nó.
- FR-C04: Hệ thống phải cho phép ghi nhận nhập một lô hóa chất vào một phòng (số lượng, ngày nhập, hạn sử dụng).
- FR-C05: Hệ thống phải cho phép nhân viên lập phiếu xuất hóa chất, và tự động từ chối phiếu vi phạm BR-C03 đến BR-C06.
- FR-C06: Hệ thống phải cho xem tồn kho hiện tại của từng hóa chất theo phòng lab.
- FR-C07: Hệ thống phải liệt kê các lô sẽ hết hạn trong 30 ngày tới và các lô đã hết hạn còn hàng.
- FR-C08: Hệ thống phải cho xem lịch sử xuất hóa chất theo người nhận, theo hóa chất và theo dự án.
- FR-C09: Hệ thống phải thống kê lượng hóa chất đã xuất cho từng dự án nghiên cứu (mảng B).

## 4. Yêu cầu phi chức năng (1–2 dòng)
- NFR-C01: Việc kiểm tra chứng chỉ khi xuất hóa chất nguy hiểm phải nằm trong CSDL (trigger), không chỉ ở giao diện, để mọi cách ghi dữ liệu đều bị chặn.
- NFR-C02: Phiếu xuất không được sửa hay xóa sau khi lập, để giữ lịch sử phục vụ điều tra sự cố.

## 5. Thực thể và thuộc tính
| Thực thể | Thuộc tính | Khóa | Ghi chú |
|---|---|---|---|
| Phòng lab | mã phòng, tên phòng, tòa nhà, tầng, sức chứa | mã phòng | Sức chứa: số người tối đa cùng lúc |
| Loại nguy hiểm | mã loại nguy hiểm, tên loại, mức độ, mô tả | mã loại nguy hiểm | Theo nhóm nguy hiểm GHS, ví dụ: dễ cháy, ăn mòn, độc cấp tính, oxy hóa. Mức độ từ 1 (cao nhất) đến 4 |
| Hóa chất | mã hóa chất, tên hóa chất, công thức, số CAS, trạng thái vật lý, đơn vị tính | mã hóa chất | Danh mục: mỗi loại hóa chất một dòng, không phải từng chai. Số CAS duy nhất nếu có (hỗn hợp tự pha có thể không có) |
| Hóa chất nguy hiểm | số UN, điều kiện bảo quản, lượng xuất tối đa mỗi lần | (kế thừa mã hóa chất) | Lớp con của Hóa chất |
| Lô hóa chất | mã lô, ngày nhập, hạn sử dụng, số lượng nhập, số lượng còn lại | mã lô | Một chai, can hoặc thùng cụ thể. "số lượng còn lại" là thuộc tính dẫn xuất (số lượng nhập trừ tổng số lượng các phiếu xuất của lô) |
| Phiếu xuất hóa chất | số phiếu, thời điểm xuất, số lượng xuất, mục đích | số phiếu | Mỗi phiếu xuất từ đúng một lô |

**Phân lớp:** Hóa chất → {Hóa chất nguy hiểm}, **một phần**, do người dùng xác định.
- Một phần: phần lớn hóa chất (nước cất, muối ăn, …) không phải hóa chất nguy hiểm, nên không thuộc lớp con nào.
- Chỉ có một lớp con, nên không cần chọn tách biệt hay chồng lấn.
- Do người dùng xác định: quản lý lab đánh dấu dựa trên phiếu an toàn hóa chất (SDS), không có thuộc tính nào tự quyết định.
- Lý do tách lớp con: chỉ hóa chất nguy hiểm mới có số UN, lượng xuất tối đa, và tham gia liên kết "có nguy cơ" với Loại nguy hiểm. Trigger chặn xuất chỉ áp dụng cho lớp con này.

**Tồn kho không phải thực thể riêng.** Tồn kho của hóa chất H tại phòng P là tổng "số lượng còn lại" của các lô H cất tại P, tính được từ Lô và Phiếu xuất. Lưu riêng sẽ dư thừa và dễ lệch.

## 6. Mối liên kết
| Liên kết | Giữa | Tỉ lệ | Tham gia | Ghi chú |
|---|---|---|---|---|
| phụ trách | Nhân viên (mảng A) – Phòng lab | 1:N | Nhân viên: một phần; Phòng lab: toàn phần | Mỗi phòng có đúng một nhân viên phụ trách |
| phòng có nguy cơ | Phòng lab – Loại nguy hiểm | M:N | Cả hai: một phần | Trả lời câu hỏi của Hiếu: một phòng có thể có nhiều loại nguy hiểm. Dùng cho BR-A04 |
| hóa chất có nguy cơ | Hóa chất nguy hiểm – Loại nguy hiểm | M:N | Hóa chất nguy hiểm: toàn phần; Loại nguy hiểm: một phần | Ví dụ axit sulfuric: ăn mòn và độc |
| của | Lô hóa chất – Hóa chất | N:1 | Lô: toàn phần; Hóa chất: một phần | |
| cất tại | Lô hóa chất – Phòng lab | N:1 | Lô: toàn phần; Phòng lab: một phần | |
| xuất từ | Phiếu xuất – Lô hóa chất | N:1 | Phiếu: toàn phần; Lô: một phần | |
| lấy | Người (mảng A) – Phiếu xuất | 1:N | Người: một phần; Phiếu: toàn phần | Người nhận hóa chất. Đặt tên "lấy" để khác liên kết "nhận" (Dự án – Khoản tài trợ) của mảng B |
| dùng cho | Phiếu xuất – Dự án nghiên cứu (mảng B) | N:1 | Phiếu: một phần; Dự án: một phần | Xuất cho giờ thực hành của môn học thì để trống |

## 7. Quy tắc nghiệp vụ
- BR-C01: Hạn sử dụng của lô phải sau ngày nhập.
- BR-C02: Số lượng nhập, số lượng xuất phải lớn hơn 0.
- BR-C03: Tổng số lượng xuất của một lô không được vượt số lượng nhập của lô đó (không xuất quá lượng còn lại).
- BR-C04: Không được xuất từ lô đã quá hạn sử dụng, và thời điểm xuất không được trước ngày nhập lô.
- BR-C05 (trigger): Khi xuất từ lô của một hóa chất nguy hiểm, với **mỗi** loại nguy hiểm của hóa chất đó, người nhận phải có ít nhất một chứng chỉ còn hạn vào thời điểm xuất, "cho phép tiếp cận" loại nguy hiểm đó (mảng A). Nếu không, phiếu bị từ chối.
- BR-C06: Số lượng xuất một lần của hóa chất nguy hiểm không vượt lượng xuất tối đa mỗi lần của hóa chất đó.
- BR-C07: Hóa chất nguy hiểm có loại nguy hiểm X chỉ được cất tại phòng có khai báo loại nguy hiểm X.

## 8. Câu hỏi / giả định
- Trả lời Hiếu: Phòng lab – Loại nguy hiểm là M:N. Đề nghị BR-A04 thống nhất với BR-C05: vào phòng phải có chứng chỉ cho **mọi** loại nguy hiểm của phòng.
- Giả định: một lô cất cố định tại một phòng. Chuyển lô giữa các phòng nằm ngoài phạm vi.
- Giả định: mỗi hóa chất có một đơn vị tính (g, ml, …); số lượng của lô và phiếu xuất đều theo đơn vị đó.
- Giả định: một phiếu xuất lấy từ đúng một lô. Cần lấy từ hai lô thì lập hai phiếu.
- Phiếu xuất là thực thể, không phải liên kết M:N Người – Lô, vì một người có thể lấy cùng một lô nhiều lần (đúng câu hỏi gợi ý trong mẫu).
- Tuần 3 có thể lưu "số lượng còn lại" trên bảng lô để truy vấn nhanh, khi đó trigger phải cập nhật nó sau mỗi phiếu xuất. Nếu làm vậy cần ghi rõ lý do khi chứng minh chuẩn hóa.
- Ngoài phạm vi: nhà cung cấp, giá mua, tiêu hủy hóa chất hết hạn, chất thải.
- Rút gọn 13/12 (bám sát đề): bỏ Cảnh báo tồn kho và định mức (trigger thứ hai), khoa của phòng, nhân viên cấp phát trên phiếu, "mua bằng" của lô, "các tên gọi khác" của hóa chất.
- Câu hỏi cho Hiếu: có cần bắt buộc người nhận đang có mặt trong phòng (có lượt vào chưa có giờ ra) lúc xuất không? Đề nghị không, để trigger đơn giản.
- Câu hỏi cho Hiếu: có muốn thêm quy tắc chặn lượt vào khi số người trong phòng đã bằng sức chứa không?
- Trả lời (Hiếu, 14/12): 1. Không, trigger chỉ kiểm tra chứng chỉ. 2. Không, sức chứa chỉ dùng cho truy vấn.
- Đã trả lời (13/12): bỏ "mua bằng" của lô; Thiết bị đã có "đặt tại" Phòng lab (N:1); không làm thành viên dự án.

## Góp ý (người đọc lại ghi vào đây)

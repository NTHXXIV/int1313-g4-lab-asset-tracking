# Kế hoạch Nhóm 4 – Đồ án #4

Chốt ngày 28/11/2026 (đã gửi nhóm qua Zalo).

**Mục tiêu cuối cùng: cả 3 người nắm vững môn Cơ sở Dữ liệu.** Nộp đủ bài là điều kiện cần, chưa phải mục tiêu.

## 1. Phân công

Mỗi người lo một mảng từ đầu đến cuối, thêm một việc chung.

| Thành viên | Mảng | Việc chung |
|---|---|---|
| Nguyễn Trung Hiếu | Con người, chứng chỉ an toàn, ra vào lab | Ghép báo cáo, viết báo cáo tiến độ tuần |
| Nguyễn Anh Điệp | Tài trợ, dự án, thiết bị | Vẽ sơ đồ, làm từ điển dữ liệu |
| Y Bươc ÊBan | Phòng lab, hóa chất, tồn kho | Dữ liệu mẫu, chạy thử toàn bộ SQL |

**Thực thể của từng mảng** (chốt 13/12, rút gọn bám sát đề: 16 thực thể)
- Con người: người (sinh viên, giảng viên, nhân viên), chứng chỉ, nhật ký ra vào.
- Tài trợ: nhà tài trợ, khoản tài trợ, dự án, thiết bị.
- Phòng lab: phòng thí nghiệm, loại nguy hiểm, hóa chất (hóa chất nguy hiểm), lô hóa chất, phiếu xuất hóa chất.
- Đã bỏ: khoa, loại chứng chỉ, giảng viên hướng dẫn, mượn trả, thành viên dự án, phân lớp nhà tài trợ, cảnh báo tồn kho, định mức. Mỗi thực thể kéo theo bảng, từ điển dữ liệu, dữ liệu mẫu và màn hình ở các tuần sau, nên chỉ giữ phần đề bài cần.

## 2. Lịch 5 tuần

Thiết kế khái niệm chiếm tuần 1–2, sau đó mỗi tuần một giai đoạn. Ai làm phần mảng nấy. Tuần chạy từ Chủ nhật đến Thứ Bảy.

| Tuần | Thời gian | Giai đoạn | Phiên bản báo cáo |
|---|---|---|---|
| 0 | 28/11 | Chốt phân công | – |
| 1 | 29/11–05/12 | Viết file mảng: cần lưu gì, ràng buộc gì | – |
| 2 | 06/12–12/12 | Góp ý chéo, sửa file mảng, vẽ sơ đồ EER | v1 + v2.1 |
| 3 | 13/12–19/12 | Chuyển sơ đồ thành bảng, chuẩn hóa | v2.2 |
| 4 | 20/12–26/12 | Viết SQL (dữ liệu mẫu, truy vấn, trigger, view) | v3 |
| 5 | 27/12–02/01 | Làm giao diện, tập bảo vệ, hoàn thiện bản cuối | Bản cuối |

> Dời lịch 1 tuần (chốt 05/12): tuần 1 chỉ kịp viết file mảng, phần còn lại sang tuần 2, các tuần sau lùi theo.
> Nếu giảng viên cho hạn cuối sớm hơn 02/01, cả nhóm dồn lịch lại.

**Trong tuần:** làm xong phần nào đẩy lên phần đó, hạn chót **23h59 Thứ Bảy**. **Chủ nhật** để bù, ai trễ thì người rảnh làm giúp.

## 3. Chi tiết từng tuần (đối chiếu yêu cầu giảng viên)

### Tuần 1–2 – Thiết kế khái niệm (báo cáo mục 1, 2.1)
- Tuần 1, mỗi người: yêu cầu chức năng, phi chức năng và quy tắc nghiệp vụ cho mảng của mình (đánh số theo mảng: `BR-A01`, `BR-B01`, `BR-C01`, …).
- Tuần 2, mỗi người: góp ý file mảng của một bạn, sửa file mảng của mình theo góp ý (trước tối Thứ Tư).
- Tuần 2, Điệp: vẽ sơ đồ EER chung, có phân lớp / tổng quát hóa (xong tối Thứ Sáu).
- Tuần 2, Bươc: xem lại sơ đồ EER của Điệp (Thứ Bảy).
- Tuần 2, Hiếu: ghép mục 1 và 2.1, viết giới thiệu tóm tắt, ra báo cáo v1 + v2.1.

### Tuần 3 – Thiết kế logic & chuẩn hóa (mục 2.2, 2.3, 3)
- Mỗi người: ánh xạ bảng của mảng mình theo quy tắc Elmasri, khóa chính, khóa ngoại, phụ thuộc hàm, chứng minh 3NF/BCNF.
- Điệp: từ điển dữ liệu chung, Phụ lục Ánh xạ (EER → sơ đồ Crow's Foot).
- Bươc: cài PostgreSQL, viết hướng dẫn cài cho cả nhóm (dùng từ tuần 4).
- Hiếu: ghép báo cáo v2.2.

### Tuần 4 – Cài đặt & truy vấn (mục 4, 5)
- Mỗi người: lệnh tạo bảng của mảng mình, ít nhất 4 truy vấn phức tạp (Join, Subquery, hàm tổng hợp) có dùng bảng của mảng khác → cả nhóm ≥ 12 truy vấn.
- Trigger và view (giảng viên yêu cầu "2 Trigger/View", nhóm làm 1 trigger + 2 view):
  - Trigger chặn lấy hóa chất nguy hiểm khi không có chứng chỉ còn hạn: Bươc viết, Hiếu duyệt.
  - View ngân sách theo khoản tài trợ: Điệp.
  - View lịch sử ra vào kèm trạng thái chứng chỉ: Hiếu.
- Bươc: dữ liệu mẫu chung (làm đầu tuần), chạy thử toàn bộ script, bài kiểm tra ràng buộc (mục 5.1).
- Hiếu: phân quyền GRANT/REVOKE (mục 5.2), bài kiểm tra hiệu năng có/không có index (mục 4.2), ghép báo cáo v3.

### Tuần 5 – Tích hợp & bảo vệ
- Mỗi người: màn hình xem / thêm / sửa dữ liệu cho mảng của mình.
- Hiếu: khung ứng dụng và kết nối CSDL (dựng sớm, từ tuần 4), ghép bản cuối.
- Bươc: chạy thử toàn bộ lần cuối.
- Cả nhóm: tập bảo vệ (mỗi người giải thích và viết truy vấn trên bảng của người khác), đánh giá chéo.

## 4. Quy tắc

- Phần của ai thì người đó phải giải thích được, vì lúc bảo vệ sẽ bị hỏi riêng từng người.
- Mỗi người tự đẩy phần của mình lên GitHub (để có lịch sử ai làm gì).
- Được dùng AI để học: tự làm nháp trước, không nộp thứ mình không tự giải thích được.

**Cách giao việc** (khi viết nhiệm vụ tuần): chỉ nói rõ 4 thứ: **ai làm, làm ra cái gì, để ở đâu, hạn khi nào**, cộng với yêu cầu bắt buộc từ giảng viên. Còn làm thế nào thì để người làm tự quyết.

## 5. Báo cáo tiến độ hằng tuần (giảng viên yêu cầu)

Hiếu viết `progress/tuan-N.md` sau mỗi hạn chót tuần, ngắn gọn: tiến độ chung, và bảng các sản phẩm của tuần (người làm, % hoàn thành).
Đây cũng là bằng chứng cho đánh giá chéo (15%), vì giảng viên xét phần đóng góp của từng người vào điểm nhóm.

## 6. Việc còn mở

- [ ] Chọn backend (Python/Flask, Node.js hoặc Java), trước tuần 4.

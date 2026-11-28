# Kế hoạch Nhóm 4 – Đồ án #4

Chốt ngày 28/11/2026 (đã gửi nhóm qua Zalo).

**Mục tiêu cuối cùng: cả 3 người nắm vững môn Cơ sở Dữ liệu.** Nộp đủ bài là điều kiện cần, chưa phải mục tiêu.

## 1. Phân công

Mỗi người lo một mảng từ đầu đến cuối, thêm một việc chung.

| Thành viên | Mảng | Việc chung |
|---|---|---|
| Nguyễn Trung Hiếu | Con người, chứng chỉ an toàn, ra vào lab | Ghép bài, nộp, viết báo cáo tiến độ tuần |
| Nguyễn Anh Điệp | Tài trợ, dự án, thiết bị | Vẽ sơ đồ, làm từ điển dữ liệu |
| Y Bươc ÊBan | Phòng lab, hóa chất, tồn kho | Dữ liệu mẫu, chạy thử toàn bộ SQL |

MSSV và email không lưu trong repo; Hiếu giữ bản riêng để điền bìa báo cáo.

**Bảng dự kiến của từng mảng** (chốt lại sau tuần 1)
- Con người: người (sinh viên, giảng viên, nhân viên), khoa, chứng chỉ, khóa huấn luyện, nhật ký ra vào.
- Tài trợ: nguồn tài trợ, khoản tài trợ, dự án, thành viên dự án, chi tiêu, thiết bị, mượn trả, bảo trì.
- Phòng lab: phòng thí nghiệm, loại nguy hiểm, hóa chất, tồn kho, phiếu xuất hóa chất.

## 2. Lịch 4 tuần

Mỗi tuần một giai đoạn, ai làm phần mảng nấy. Tuần chạy từ Chủ nhật đến Thứ Bảy.

| Tuần | Thời gian | Giai đoạn | Phiên bản nộp |
|---|---|---|---|
| 0 | 28/11 | Chốt phân công, gửi câu hỏi cho giảng viên | – |
| 1 | 29/11–05/12 | Xác định cần lưu gì, ràng buộc gì, rồi vẽ sơ đồ EER | v1 + v2.1 |
| 2 | 06/12–12/12 | Chuyển sơ đồ thành bảng, chuẩn hóa | v2.2 |
| 3 | 13/12–19/12 | Viết SQL (dữ liệu mẫu, truy vấn, trigger, view) | v3 |
| 4 | 20/12–26/12 | Làm giao diện, tập bảo vệ, nộp bản cuối | Bản cuối |

> Nếu giảng viên cho hạn cuối sớm hơn 26/12, cả nhóm dồn lịch lại.

**Trong tuần:** làm xong phần nào đẩy lên phần đó, hạn chót **23h59 Thứ Bảy**. **Chủ nhật** để bù, ai trễ thì người rảnh làm giúp.

## 3. Chi tiết từng tuần (đối chiếu yêu cầu giảng viên)

### Tuần 1 – Thiết kế khái niệm (báo cáo mục 1, 2.1)
- Mỗi người: yêu cầu chức năng, phi chức năng và quy tắc nghiệp vụ cho mảng của mình (đánh số theo mảng: `BR-A01`, `BR-B01`, `BR-C01`, …).
- Điệp: vẽ sơ đồ EER chung, có phân lớp / tổng quát hóa.
- Hiếu: ghép mục 1 và 2.1, viết giới thiệu tóm tắt, nộp v1 + v2.1.

### Tuần 2 – Thiết kế logic & chuẩn hóa (mục 2.2, 2.3, 3)
- Mỗi người: ánh xạ bảng của mảng mình theo quy tắc Elmasri, khóa chính, khóa ngoại, phụ thuộc hàm, chứng minh 3NF/BCNF.
- Điệp: từ điển dữ liệu chung, Phụ lục Ánh xạ (EER → sơ đồ Crow's Foot).
- Hiếu: ghép, nộp v2.2.

### Tuần 3 – Cài đặt & truy vấn (mục 4, 5)
- Mỗi người: lệnh tạo bảng của mảng mình, ít nhất 4 truy vấn phức tạp (Join, Subquery, hàm tổng hợp) có dùng bảng của mảng khác → cả nhóm ≥ 12 truy vấn.
- Trigger và view (giảng viên yêu cầu "2 Trigger/View", nhóm làm 2 + 2 cho chắc):
  - Trigger chặn lấy hóa chất nguy hiểm khi không có chứng chỉ còn hạn: Bươc viết, Hiếu duyệt.
  - Trigger cảnh báo tồn kho hóa chất dưới mức tối thiểu: Bươc.
  - View ngân sách theo khoản tài trợ: Điệp.
  - View lịch sử ra vào kèm trạng thái chứng chỉ: Hiếu.
- Bươc: dữ liệu mẫu chung (làm đầu tuần), chạy thử toàn bộ script, bài kiểm tra ràng buộc (mục 5.1).
- Hiếu: phân quyền GRANT/REVOKE (mục 5.2), bài kiểm tra hiệu năng có/không có index (mục 4.2), ghép, nộp v3.

### Tuần 4 – Tích hợp & bảo vệ
- Mỗi người: màn hình xem / thêm / sửa dữ liệu cho mảng của mình.
- Hiếu: khung ứng dụng và kết nối CSDL (dựng sớm, từ tuần 3), ghép, nộp bản cuối.
- Bươc: chạy thử toàn bộ lần cuối.
- Cả nhóm: tập bảo vệ (mỗi người giải thích và viết truy vấn trên bảng của người khác), đánh giá chéo.

## 4. Quy tắc

- Phần của ai thì người đó phải giải thích được, vì lúc bảo vệ sẽ bị hỏi riêng từng người.
- Mỗi người tự đẩy phần của mình lên GitHub (để có lịch sử ai làm gì).
- Được dùng AI để học: tự làm nháp trước, không nộp thứ mình không tự giải thích được.

**Cách giao việc** (khi viết nhiệm vụ tuần): chỉ nói rõ 4 thứ: **ai làm, làm ra cái gì, để ở đâu, hạn khi nào**, cộng với yêu cầu bắt buộc từ giảng viên. Còn làm thế nào thì để người làm tự quyết.

## 5. Báo cáo tiến độ hằng tuần (giảng viên yêu cầu)

Hiếu viết `progress/tuan-N.md` sau mỗi hạn nộp: đã xong, chưa xong, ai làm phần nào, ai làm giúp ai, phần nào có dùng AI.
Đây cũng là bằng chứng cho đánh giá chéo (15%), vì giảng viên xét phần đóng góp của từng người vào điểm nhóm.

## 6. Việc còn mở

- [ ] Gửi câu hỏi cho giảng viên (`01-requirements/quy-dinh-do-an.md`, mục 7), quan trọng nhất là hạn cuối.
- [ ] Điệp, Bươc gửi tên tài khoản GitHub để vào repo.
- [ ] Xác nhận lại email và lớp của từng người (Hiếu kiểm tra với bản riêng).
- [ ] Chọn backend (Python/Flask, Node.js hoặc Java), trước tuần 3.
- [ ] Hiếu: công cụ ghép báo cáo từ Markdown sang mẫu Word (`tools/`), xong trước khi nộp v1. Dự phòng: điền tay vào bản sao mẫu.

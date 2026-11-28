# Kế hoạch Nhóm G4 – Đồ án #4

> Bản nháp, cần cả nhóm thống nhất.

**Mục tiêu cuối cùng: cả 3 người nắm vững môn Cơ sở Dữ liệu.** Nộp đủ bài là điều kiện cần, chưa phải mục tiêu. Mọi cách chia việc và cách dùng AI bên dưới đều phục vụ mục tiêu này.

## 1. Thành viên

Lớp D25TXCN04-B, nhóm G4, đề tài #4.

| Mã | Họ tên | Phụ trách nghiệp vụ |
|---|---|---|
| TV1 | Nguyễn Trung Hiếu | Khu A – Con người, chứng chỉ, ra vào phòng |
| TV2 | Nguyễn Anh Điệp | Khu B – Tài trợ & dự án nghiên cứu |
| TV3 | Y Bươc ÊBan | Khu C – Phòng thí nghiệm, thiết bị, hóa chất |

MSSV và email không lưu trong repo. TV1 giữ bản riêng để điền bìa báo cáo.

## 2. Cách chia việc

Chia theo **hai chiều**:

1. **Theo khu nghiệp vụ (cố định cả 4 tuần).** Mỗi người làm khu của mình từ yêu cầu → EER → bảng → SQL → giao diện. Nhờ vậy mỗi người hiểu sâu một khu từ đầu đến cuối.
2. **Trưởng tuần (xoay vòng).** Mỗi tuần một người làm trưởng tuần: ghép phần của cả nhóm, giữ tính nhất quán, nộp phiên bản báo cáo, viết báo cáo tiến độ tuần.

**Khu nghiệp vụ**
- **Khu A – Con người & an toàn:** người dùng (sinh viên, giảng viên, nhân viên), chứng chỉ an toàn và hạn hiệu lực, khóa huấn luyện, nhật ký ra vào phòng thí nghiệm.
- **Khu B – Tài trợ & dự án:** nguồn tài trợ, khoản tài trợ, dự án nghiên cứu, thành viên dự án, ngân sách và chi tiêu.
- **Khu C – Tài sản phòng thí nghiệm:** phòng thí nghiệm, thiết bị (mượn/trả, bảo trì), kho hóa chất, mức độ nguy hiểm, tồn kho.
- **Phần giao nhau** (cả nhóm cùng thiết kế ở tuần 1): "chỉ người có chứng chỉ còn hạn mới được lấy hóa chất nguy hiểm" (A + C); "thiết bị mua bằng khoản tài trợ nào" (B + C); "thành viên dự án là ai" (A + B).

**Ứng viên EER**
- Người (Person) → Sinh viên / Giảng viên / Nhân viên – có thể **chồng lấn** (nghiên cứu sinh vừa học vừa dạy).
- Tài sản (Asset) → Thiết bị / Hóa chất – **tách biệt**.

## 3. Lịch 4 tuần

Mỗi tuần chạy từ Chủ nhật đến Thứ Bảy. Hạn mỗi tuần: **Thứ Bảy 23:59**. Kiểm tra giữa chừng: **Thứ Năm 21:00**.

| Tuần | Thời gian | Giai đoạn | Trưởng tuần | Phiên bản báo cáo |
|---|---|---|---|---|
| 0 | 28/11 | Chuẩn bị: đọc quy định, chốt kế hoạch, hỏi giảng viên | TV1 | – |
| 1 | 29/11–05/12 | Thiết kế khái niệm | TV1 | v1 + v2.1 |
| 2 | 06/12–12/12 | Thiết kế logic & chuẩn hóa | TV2 | v2.2 |
| 3 | 13/12–19/12 | Cài đặt & truy vấn | TV3 | v3 |
| 4 | 20/12–26/12 | Tích hợp ứng dụng & bảo vệ | TV1 | Bản cuối |

> Nếu giảng viên cho hạn cuối sớm hơn 26/12, cả nhóm họp lại để dồn lịch.

## 4. Việc từng tuần

### Tuần 1 – Thiết kế khái niệm (mục 1, 2.1)
- **Mỗi người (khu của mình):**
  - Yêu cầu chức năng và phi chức năng theo ISO 29148.
  - Quy tắc nghiệp vụ, đánh số theo khu: `BR-A01`, `BR-B01`, `BR-C01`, …
  - Danh sách thực thể, thuộc tính, mối liên kết, ràng buộc lượng (cardinality).
- **Cả nhóm:** họp thiết kế phần giao nhau và cây phân lớp EER.
- **Trưởng tuần:** vẽ sơ đồ EER chung, viết mục 1 và 2.1, viết giới thiệu tóm tắt, nộp v1 + v2.1.

### Tuần 2 – Thiết kế logic & chuẩn hóa (mục 2.2, 2.3, 3)
- **Mỗi người (khu của mình):**
  - Ánh xạ thực thể sang bảng theo quy tắc Elmasri, xác định khóa chính và khóa ngoại.
  - Liệt kê phụ thuộc hàm, chứng minh 1NF → 3NF/BCNF.
  - Từ điển dữ liệu cho các bảng của mình.
- **Trưởng tuần:** ánh xạ phân lớp EER (chọn phương án 8A/8B/8C/8D của Elmasri, có lý do), Phụ lục Ánh xạ sang Crow's Foot, kiểm tra tên bảng/cột thống nhất, nộp v2.2.

### Tuần 3 – Cài đặt & truy vấn (mục 4, 5)
- **Mỗi người (khu của mình):**
  - DDL các bảng của mình (kiểu dữ liệu, CHECK, khóa ngoại, index).
  - Dữ liệu mẫu đủ để truy vấn có kết quả ý nghĩa.
  - **Ít nhất 4 truy vấn phức tạp** (Join, Subquery, hàm tổng hợp) → cả nhóm có 12.
  - Bài kiểm tra chứng minh ràng buộc chặn được dữ liệu sai (mục 5.1).
- **Trigger và view (chia đều):**
  - Trigger 1 – chặn lấy hóa chất nguy hiểm khi không có chứng chỉ còn hạn: TV1 + TV3.
  - Trigger 2 – cảnh báo tồn kho hóa chất dưới mức tối thiểu: TV3.
  - View 1 – tình hình ngân sách theo khoản tài trợ: TV2.
  - View 2 – lịch sử ra vào phòng thí nghiệm kèm trạng thái chứng chỉ: TV1.
- **Trưởng tuần:** script chạy toàn bộ theo thứ tự, phân quyền RBAC (GRANT/REVOKE, mục 5.2), bài kiểm tra hiệu năng (mục 4.2), nộp v3.

### Tuần 4 – Tích hợp & bảo vệ
- **Mỗi người:** làm các màn hình cho khu của mình (xem, thêm, sửa dữ liệu).
- **Trưởng tuần:** dựng khung ứng dụng, kết nối CSDL, ghép các màn hình, chạy thử demo.
- **Cả nhóm:**
  - Tập bảo vệ: mỗi người giải thích truy vấn của **người khác**, và viết một truy vấn mới tại chỗ do bạn khác ra đề.
  - Hoàn thiện báo cáo cuối, kiểm tra định dạng so với mẫu.
  - Đánh giá chéo.

## 5. Quy tắc nhóm

1. **Mọi phần đều có người duyệt.** Mỗi phần phải được một thành viên khác đọc và duyệt trước khi ghép vào báo cáo.
2. **Kiểm tra Thứ Năm 21:00.** Mỗi người báo trạng thái việc của mình: xong / đang làm (ước lượng %) / bị kẹt.
3. **Quy tắc nhận thay.** Nếu đến Thứ Năm một việc dưới khoảng 70%, hoặc người phụ trách không trả lời:
   - Trưởng tuần giao việc đó cho thành viên đang ít việc nhất.
   - Ghi lại vào báo cáo tiến độ tuần (ai giao, ai nhận, lý do).
   - Người phụ trách ban đầu vẫn phải hiểu phần đó, vì ai cũng có thể bị hỏi khi bảo vệ.
4. **Báo cáo tiến độ.** Trưởng tuần viết `progress/tuan-N.md` mỗi Thứ Bảy: đã xong, chưa xong, việc nhận thay, kế hoạch tuần sau.
5. **Không sửa file mẫu.** Báo cáo luôn làm trên bản sao trong `report/`, đặt tên theo phiên bản.
6. **SQL theo chuẩn.** Tên `snake_case` tiếng Anh, từ khóa viết HOA, thụt lề rõ ràng.

## 6. Dùng AI để học, không để thay mình học

Được dùng AI, nhưng phải giúp mình **hiểu** môn học. Lý do thực tế: 15% điểm là bảo vệ SQL tại chỗ, không có AI bên cạnh.

1. **Tự làm trước, hỏi AI sau.** Tự viết bản nháp đầu tiên (thực thể, ánh xạ, truy vấn), dù sai. Sau đó mới nhờ AI soát lỗi, giải thích chỗ sai, gợi ý cách khác.
2. **Hỏi "tại sao", không chỉ hỏi "đáp án".** Khi AI đưa ra lời giải, hỏi tiếp vì sao làm vậy, và tìm lại quy tắc tương ứng trong sách Elmasri (ER/EER: chương 3–4; SQL: chương 6–7; ánh xạ: chương 9; chuẩn hóa: chương 14–15).
3. **Không nộp thứ mình không giải thích được.** Mọi dòng trong báo cáo và mọi câu SQL, người phụ trách phải tự giải thích được mà không cần mở AI.
4. **Tự kiểm chứng.** SQL do AI gợi ý phải chạy thật trên PostgreSQL, với dữ liệu mẫu, trước khi đưa vào báo cáo.
5. **Ghi lại.** Trong báo cáo tiến độ tuần, ghi ngắn gọn phần nào có dùng AI và dùng để làm gì.
6. **Buổi kiểm tra hiểu bài (Thứ Bảy).** Mỗi người giải thích một phần **của người khác** trong 3–5 phút. Ai giải thích chưa được thì tuần sau ôn lại phần đó.

## 7. Việc cần chốt (Tuần 0)

- [ ] Xác nhận lại email và lớp của từng người (TV1 kiểm tra với bản riêng).
- [ ] Cả nhóm đồng ý cách chia khu và lịch trưởng tuần.
- [x] Nơi lưu trữ chung: GitHub, repo `int1313-g4-lab-asset-tracking`.
- [ ] Chọn backend (Python/Flask, Node.js hoặc Java).
- [ ] Mỗi người tạo tài khoản GitHub (nếu chưa có) và gửi tên tài khoản cho TV1.
- [ ] TV1: làm công cụ ghép và kiểm tra định dạng báo cáo (`tools/`) cho mẫu đồ án, xong trước khi ghép v1. Cả nhóm đều dùng được.
- [ ] Gửi câu hỏi cho giảng viên (`01-requirements/quy-dinh-do-an.md`, mục 7).

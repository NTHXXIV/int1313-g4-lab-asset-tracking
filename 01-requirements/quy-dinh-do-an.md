# Quy định Đồ án INT1313 – Tóm tắt

Nguồn: 4 file gốc trong `00-course-docs/`. File này chỉ tóm tắt; khi có tranh chấp, file gốc là chuẩn.

## 1. Thông tin chung

- Nhóm 3 sinh viên (nhóm **G4**, lớp D25TXCN04-B). Đề tài của nhóm: **#4. Hệ thống theo dõi tài sản nghiên cứu & phòng thí nghiệm đại học**.
- Bối cảnh: theo dõi các khoản tài trợ nghiên cứu, thiết bị phòng thí nghiệm, kho hóa chất và nhật ký ra vào của sinh viên/giảng viên.
- Khó khăn chính: ràng buộc toàn vẹn nghiêm ngặt bằng SQL Trigger (ví dụ: chỉ nhân sự có chứng chỉ mới được tiếp cận vật liệu nguy hiểm).
- Yêu cầu chung:
  - Khảo sát, phân tích, lập bản xác lập yêu cầu CSDL (Database Requirement Specification).
  - Dùng ER và EER, cụ thể là **phân lớp (specialization)** và **tổng quát hóa (generalization)** (Chương 4).
  - Tuân thủ mẫu báo cáo và các tiêu chuẩn tài liệu ngành (mục 4).
  - **Báo cáo tiến độ hằng tuần.**
  - Không để "một sinh viên làm tất cả mọi việc".

## 2. Sản phẩm theo giai đoạn

Lịch gốc là 12 tuần. Nhóm bắt đầu trễ nên rút còn **1 giai đoạn / 1 tuần** (xem `progress/ke-hoach-nhom.md`).

| Giai đoạn | Tuần gốc | Sản phẩm phải nộp | Tiêu chí | Trọng số |
|---|---|---|---|---|
| 1. Thiết kế khái niệm | 3–4 | Phát biểu vấn đề, quy tắc nghiệp vụ, sơ đồ ER/EER đầy đủ | Thiết kế | 20% |
| 2. Thiết kế logic & chuẩn hóa | 5–8 | Ánh xạ lược đồ quan hệ, khóa ngoại, chứng minh chuẩn hóa 3NF/BCNF | Phân tích | 20% |
| 3. Cài đặt & truy vấn | 9–10 | Script DDL, dữ liệu mẫu (DML), **10+ truy vấn phức tạp** (Join, Subquery, hàm tổng hợp), **2 Trigger/View** | Cài đặt | 30% |
| 4. Tích hợp & bảo vệ | 11–12 | Giao diện + backend đơn giản (Python/Flask, Node.js hoặc Java), thuyết trình trực tiếp, đánh giá chéo | Làm việc nhóm | 30% |

## 3. Chấm điểm

**Điểm nhóm – 70%**
- Độ chính xác mô hình hóa dữ liệu (25%): ER/EER thể hiện đủ quy tắc nghiệp vụ; ánh xạ sang mô hình quan hệ đúng quy tắc của Elmasri.
- Chuẩn hóa & tối ưu (15%): giảm dư thừa; đạt 3NF/BCNF có lý giải.
- Kỹ thuật SQL (20%): kiểu dữ liệu tối ưu; trigger, index, constraint chạy ổn định, không lỗi.
- Chức năng hệ thống (10%): giao diện thật sự kết nối và thao tác được với CSDL khi demo trực tiếp.

**Điểm cá nhân – 30%**
- Bảo vệ SQL cá nhân (15%): mỗi người phải viết hoặc giải thích một truy vấn phức tạp / thao tác sửa dữ liệu **ngay tại chỗ**.
- Đánh giá chéo (15%): đánh giá phần đóng góp của từng người. Bản tiếng Anh ghi rõ hơn: đánh giá "phần của cá nhân trong điểm nhóm", tức có thể ảnh hưởng cả phần điểm nhóm của người đó.

> ⚠️ Hai cách tính điểm không khớp nhau (bảng giai đoạn 20/20/30/30 và phần đánh giá 70/30). Cần hỏi giảng viên (mục 7).

## 4. Tiêu chuẩn tài liệu ngành

1. **Yêu cầu hệ thống – ISO/IEC/IEEE 29148** (thay IEEE 830) → mục 1 của báo cáo.
   - Tách yêu cầu người dùng khỏi năng lực hệ thống; liệt kê rõ các quy tắc nghiệp vụ.
   - Yêu cầu chức năng: hành động trên dữ liệu (ví dụ: "Hệ thống phải cho phép Quản lý phòng thí nghiệm cập nhật số lượng hóa chất tồn kho").
   - Yêu cầu phi chức năng: bảo mật (mã hóa khi lưu trữ), tính sẵn sàng, hiệu năng (ví dụ: "Truy vấn tìm kiếm trả kết quả dưới 200 ms").
2. **Mô hình khái niệm & logic – UML (ISO/IEC 19505) hoặc IE Crow's Foot** → mục 2.
   - Crow's Foot cho mô hình quan hệ thông thường; UML Class nếu gắn với backend hướng đối tượng.
   - Nếu dùng ký hiệu EER của Elmasri: **bắt buộc có Phụ lục Ánh xạ** chuyển sang sơ đồ vật lý theo chuẩn ngành.
3. **Từ điển dữ liệu – ISO/IEC 11179** → mục 3.
   - Mỗi bảng trong lược đồ có một bảng mô tả với các cột: Tên thuộc tính | Kiểu dữ liệu | Loại khóa | Cho phép NULL? | Giá trị mặc định | Quy tắc nghiệp vụ / Ràng buộc.
4. **Chất lượng mã SQL – SQLStyle.guide hoặc Google SQL Style Guide** → mục 4.
   - Tên định danh viết thường, dạng `snake_case` (ví dụ `chemical_stock`, không dùng `tblChem` hay `ChemicalStock`).
   - Từ khóa SQL viết HOA (`SELECT`, `INSERT`, `JOIN`, `WHERE`).
   - Thụt lề rõ ràng cho JOIN và truy vấn con.

## 5. Định dạng báo cáo

File mẫu: `00-course-docs/INT1313_TX_mẫu Báo cáo Đồ án Môn học.docx`. **Không sửa file mẫu**; luôn làm trên bản sao trong `report/`.

**Quy định ghi trong mẫu**
- Chỉ điền nội dung vào khung có sẵn. **Không thay đổi định dạng, font, cỡ chữ.**
- Giới thiệu tóm tắt khoảng **200 từ**.
- Điền dần theo tiến độ và nộp theo phiên bản:
  - v1: Khảo sát và Xác lập Yêu cầu (mục 1)
  - v2.1: Thiết kế CSDL – Mô hình khái niệm (mục 2.1)
  - v2.2: Thiết kế CSDL – Chuyển đổi lược đồ logic (mục 2.2, 2.3)
  - … Phiên bản cuối là báo cáo tổng hợp.
- Tài liệu tham khảo theo **APA Style 7th Edition**.

**Định dạng đo được từ file mẫu** (để kiểm tra khi ghép báo cáo)
- Khổ giấy Letter, lề 1 inch (2,54 cm) bốn phía, số trang ở chân trang.
- Khối tiêu đề: Arial 17pt, căn giữa. Dòng thành viên / ngày nộp / phiên bản: Times New Roman 10,5pt, căn giữa.
- Thân bài: Times New Roman 12pt, căn đều hai bên.
- Tiêu đề mục (1., 2., …) và mục con (1.1, 1.2, …): chữ **đậm**, là đoạn văn thường (không phải Heading của Word) → không chèn mục lục tự động.
- Lời giới thiệu của mục thụt lề 0,5 cm; nội dung mục con thụt lề 1 cm.
- Giới thiệu tóm tắt: in nghiêng, 11pt, thụt lề hai bên.
- Bìa ghi: Họ tên (email) của 3 thành viên, ngày nộp, mã phiên bản.

**Cấu trúc mục**
1. Giới thiệu Đồ án và Phạm vi (1.1 Mục tiêu hệ thống; 1.2 Quy tắc và ràng buộc nghiệp vụ)
2. Thiết kế CSDL (2.1 Mô hình khái niệm; 2.2 Ánh xạ lược đồ logic; 2.3 Kiểm tra chuẩn hóa)
3. Từ điển dữ liệu
4. Cài đặt CSDL (4.1 DDL: bảng, view, index, trigger; 4.2 Truy vấn nâng cao và kiểm tra hiệu năng)
5. Kiểm tra và An toàn (5.1 Kiểm tra ràng buộc chặn dữ liệu sai; 5.2 Phân quyền RBAC bằng GRANT/REVOKE)
- Tài liệu tham khảo

**Lưu ý**
- Mẫu không có bảng và hình, nhưng báo cáo bắt buộc cần (từ điển dữ liệu, sơ đồ EER). Chỉ thêm bảng đơn giản và hình căn giữa, không thêm style mới.
- Mẫu **không có** mục cho phần giao diện/backend (giai đoạn 4) và Phụ lục Ánh xạ → hỏi giảng viên (mục 7).

## 6. Quyết định của nhóm

| Việc | Quyết định |
|---|---|
| Hệ quản trị CSDL | PostgreSQL |
| Ngôn ngữ | Mã nguồn, tên bảng/cột, chú thích code: tiếng Anh. Báo cáo và ghi chú làm việc: tiếng Việt, đúng mẫu. |
| Trigger/View | Làm **2 trigger và 2 view** (phòng khi "2 Trigger/Views" nghĩa là mỗi loại 2) |
| Backend | Chưa chốt (Python/Flask, Node.js hoặc Java) |
| Ký hiệu sơ đồ | EER (Elmasri) cho mô hình khái niệm + Phụ lục Ánh xạ sang Crow's Foot |

## 7. Câu hỏi cần hỏi giảng viên

1. Hạn nộp cuối và ngày thuyết trình/bảo vệ là ngày nào?
2. Dùng cách tính điểm nào: 20/20/30/30 hay 70% nhóm + 30% cá nhân?
3. Phụ lục Ánh xạ (EER → sơ đồ vật lý) đặt ở đâu, khi mẫu không có mục phụ lục?
4. Phần giao diện/backend có cần viết vào báo cáo không? Nếu có thì ở mục nào?
5. "2 Trigger/Views" là tổng cộng 2, hay mỗi loại 2?
6. Báo cáo tiến độ hằng tuần nộp ở đâu, theo mẫu nào?
7. Nhóm bắt đầu trễ: có được nộp gộp nhiều phiên bản (ví dụ v1 và v2.1) cùng lúc không?
8. Có được dùng PostgreSQL không, hay bắt buộc một hệ quản trị cụ thể?
9. Có được dùng công cụ AI không? Nếu được, có cần ghi rõ phần nào dùng AI trong báo cáo không?

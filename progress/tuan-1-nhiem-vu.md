# Tuần 1 (29/11 – 05/12): Nhiệm vụ

Giai đoạn: **Thiết kế khái niệm** – xác định cần lưu gì, ràng buộc gì, rồi vẽ sơ đồ EER.
Sản phẩm nộp: báo cáo **v1 + v2.1** (mục 1.1, 1.2, 2.1 và giới thiệu tóm tắt). Hạn chót 23h59 Thứ Bảy 05/12.

## Ai cũng làm

1. **Đọc chương 3–4 sách Elmasri** (mô hình ER và EER). Đọc trước khi viết, không cần thuộc.
2. **Viết file mảng của mình** theo mẫu ở cuối trang:
   - Hiếu: `01-requirements/mang-a-con-nguoi.md`
   - Điệp: `01-requirements/mang-b-tai-tro.md`
   - Bươc: `01-requirements/mang-c-phong-lab.md`
3. **Đọc lại file của một bạn khác** và ghi góp ý ngay dưới file đó (mục "Góp ý"):
   - Hiếu đọc của Điệp, Điệp đọc của Bươc, Bươc đọc của Hiếu.

> Nên đẩy file mảng lên **trước tối Thứ Tư 02/12**, vì Điệp cần đủ 3 file mới vẽ được sơ đồ chung.

## Việc chung

| Người | Việc | Để ở đâu |
|---|---|---|
| Điệp | Vẽ sơ đồ EER chung từ 3 file mảng, bằng draw.io, ký hiệu Elmasri (chữ nhật = thực thể, hình thoi = mối liên kết, vòng tròn `d`/`o` = phân lớp tách biệt / chồng lấn) | `02-design/eer.drawio` và ảnh `02-design/eer.png` |
| Bươc | Cài PostgreSQL trên máy mình, viết hướng dẫn cài ngắn cho cả nhóm (dùng từ tuần 2–3) | `03-sql/HUONG-DAN-CAI-DAT.md` |
| Hiếu | Ghép vào báo cáo mẫu (mục 1.1, 1.2, 2.1, tóm tắt 200 từ), nộp v1 + v2.1, viết `progress/tuan-1.md`, gửi câu hỏi cho giảng viên | `report/`, `progress/` |

**Hai câu hỏi cả nhóm cần chốt khi vẽ sơ đồ** (trả lời trong Zalo, có lý do):
- Một người có thể vừa là sinh viên vừa là giảng viên không? → phân lớp Người là **chồng lấn** hay **tách biệt**?
- Thiết bị và hóa chất có nên gộp chung thành "Tài sản" không? Nếu có thì là **tổng quát hóa** gì?

## Chưa dùng git?

Không cần cài gì: vào repo trên GitHub → mở thư mục → **Add file → Upload files** (hoặc **Create new file**) → **Commit changes**.

---

## Mẫu file mảng

Ví dụ trong mẫu lấy từ đề tài **thư viện** (không phải đề của nhóm) để minh họa cách viết.

```markdown
# Mảng <A/B/C>: <tên mảng>
Người viết: <tên>

## 1. Mô tả
3–5 câu: mảng này quản lý gì, ai dùng, dùng để làm gì.
Ví dụ: "Mảng mượn sách quản lý việc độc giả mượn và trả sách. Thủ thư dùng để ghi nhận mượn trả và tính tiền phạt quá hạn."

## 2. Yêu cầu người dùng
Ai cần làm gì, nói bằng lời của người dùng.
- Thủ thư cần biết một cuốn sách đang ở kho hay đang có người mượn.

## 3. Yêu cầu chức năng (hệ thống phải làm gì với dữ liệu)
- FR-<A/B/C>01: Hệ thống phải cho phép thủ thư ghi nhận một lượt mượn sách.
- FR-<A/B/C>02: ...

## 4. Yêu cầu phi chức năng (1–2 dòng)
- NFR-<A/B/C>01: Tra cứu sách theo tên trả kết quả dưới 1 giây.

## 5. Thực thể và thuộc tính
| Thực thể | Thuộc tính | Khóa | Ghi chú |
|---|---|---|---|
| Sách | mã sách, tên, năm xuất bản, các tác giả | mã sách | "các tác giả" là thuộc tính đa trị |
| Độc giả | mã thẻ, họ tên, ngày sinh, tuổi | mã thẻ | "tuổi" là thuộc tính dẫn xuất (tính từ ngày sinh) |

## 6. Mối liên kết
| Liên kết | Giữa | Tỉ lệ | Tham gia | Ghi chú |
|---|---|---|---|---|
| mượn | Độc giả – Sách | M:N | Độc giả: một phần; Sách: một phần | thuộc tính của liên kết: ngày mượn, hạn trả, ngày trả (có thể trống) |

## 7. Quy tắc nghiệp vụ
- BR-<A/B/C>01: Một độc giả không được mượn quá 5 cuốn cùng lúc.
- BR-<A/B/C>02: ...

## 8. Câu hỏi / giả định
- Giả định: một cuốn sách chỉ có một bản. (Cần hỏi lại nhóm.)
- Câu hỏi: nếu một độc giả mượn lại cùng một cuốn nhiều lần thì liên kết M:N "mượn" có còn đủ không? (Gợi ý: Elmasri chương 3, một cặp thực thể chỉ có một thể hiện liên kết.)

## Góp ý (người đọc lại ghi vào đây)
```

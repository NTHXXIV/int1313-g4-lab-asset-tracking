# Tuần 1 (29/11 – 05/12): Nhiệm vụ

Giai đoạn: **Thiết kế khái niệm**, phần 1 – xác định cần lưu gì, ràng buộc gì. Hạn chót 23h59 Thứ Bảy 05/12.

> **Đã dời (05/12):** tuần 1 chỉ còn viết file mảng. Góp ý chéo, sơ đồ EER và báo cáo v1 + v2.1 chuyển sang [tuần 2](tuan-2-nhiem-vu.md), cài PostgreSQL sang tuần 3. Các tuần sau lùi 1 tuần (xem `ke-hoach-nhom.md`).

## Ai cũng làm

1. **Đọc chương 3–4 sách Elmasri** (mô hình ER và EER). Đọc trước khi viết, không cần thuộc.
2. **Viết file mảng của mình** theo mẫu ở cuối trang:
   - Hiếu: `01-requirements/mang-a-con-nguoi.md` (con người, chứng chỉ an toàn, ra vào lab)
   - Điệp: `01-requirements/mang-b-tai-tro.md` (tài trợ, dự án, thiết bị)
   - Bươc: `01-requirements/mang-c-phong-lab.md` (phòng lab, hóa chất, tồn kho)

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

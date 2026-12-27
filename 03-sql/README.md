# Script SQL của nhóm

Cài PostgreSQL và tạo database `lab_assets` theo [HUONG-DAN-CAI-DAT.md](HUONG-DAN-CAI-DAT.md). Sau đó chạy các script theo đúng thứ tự:

```bash
for f in 01-tao-bang 02-trigger 03-du-lieu-mau 04-view 06-phan-quyen; do
  psql -d lab_assets -v ON_ERROR_STOP=1 -f 03-sql/$f.sql || break
done
psql -d lab_assets -f 03-sql/05-truy-van.sql                       # xem kết quả 12 truy vấn
psql -d lab_assets -v ON_ERROR_STOP=1 -f 03-sql/07-kiem-tra.sql    # phải in 21 dòng PASS
psql -d lab_assets -f 03-sql/08-hieu-nang.sql                      # đo có/không có index
```

| File | Nội dung | Mục báo cáo |
|---|---|---|
| `01-tao-bang.sql` | Tạo 19 bảng, khóa, CHECK, index. Sinh từ `02-design/schema.py`, không sửa tay | 4.1 |
| `02-trigger.sql` | Trigger kiểm tra phiếu xuất hóa chất (BR-C03 đến BR-C06) | 4.1 |
| `03-du-lieu-mau.sql` | Dữ liệu mẫu chung | — |
| `04-view.sql` | View ngân sách, lịch sử ra vào, tồn kho theo lô | 4.1 |
| `05-truy-van.sql` | 12 truy vấn phức tạp, mỗi mảng 4 | 4.2 |
| `06-phan-quyen.sql` | 6 vai trò, GRANT/REVOKE | 5.2 |
| `07-kiem-tra.sql` | 21 bài kiểm tra ràng buộc và phân quyền | 5.1 |
| `08-hieu-nang.sql` | Bài đo có/không có index | 4.2 |

- `01-tao-bang.sql` xóa và tạo lại toàn bộ bảng, nên chạy lại từ đầu là có CSDL sạch.
- `07-kiem-tra.sql` và `08-hieu-nang.sql` chạy trong giao dịch rồi hủy, không làm đổi dữ liệu.
- Các truy vấn dùng `CURRENT_DATE`, nên kết quả đổi theo ngày chạy.

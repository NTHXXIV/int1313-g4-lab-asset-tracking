# Hướng dẫn cài PostgreSQL cho nhóm

Cả nhóm dùng **PostgreSQL 16** (bản 14 trở lên cũng chạy được các script của nhóm). Mỗi người cài trên máy mình, tạo cùng một tên database để script chạy giống nhau.

| Mục | Giá trị chung |
|---|---|
| Database | `lab_assets` |
| Người dùng | tên đăng nhập máy của bạn (macOS, Linux) hoặc `postgres` (Windows) |
| Cổng | 5432 (mặc định) |

## 1. Cài đặt

**Windows**
1. Tải bộ cài tại https://www.postgresql.org/download/windows/ (nút "Download the installer", chọn bản 16).
2. Chạy bộ cài, giữ các lựa chọn mặc định. Ghi nhớ **mật khẩu của người dùng `postgres`** mà bộ cài yêu cầu.
3. Bộ cài có kèm pgAdmin (giao diện đồ họa) và SQL Shell (`psql`).

**macOS** (cần Homebrew, xem https://brew.sh)
```bash
brew install postgresql@16
brew services start postgresql@16
echo 'export PATH="/opt/homebrew/opt/postgresql@16/bin:$PATH"' >> ~/.zshrc && source ~/.zshrc
```

**Ubuntu / Debian**
```bash
sudo apt update && sudo apt install postgresql
sudo -u postgres createuser --superuser "$USER"
```

## 2. Tạo database của nhóm

```bash
createdb lab_assets
psql -d lab_assets -c "SELECT version();"
```
Trên Windows, mở **SQL Shell (psql)**, đăng nhập bằng `postgres` và mật khẩu đã đặt, rồi gõ:
```sql
CREATE DATABASE lab_assets;
```

## 3. Chạy một script SQL

```bash
psql -d lab_assets -v ON_ERROR_STOP=1 -f 03-sql/<ten-file>.sql
```
`ON_ERROR_STOP=1` dừng ngay ở lỗi đầu tiên, để không bỏ sót lỗi. Trong pgAdmin: chuột phải vào `lab_assets` → Query Tool → mở file → bấm chạy.

## 4. Mật khẩu và kết nối

- **Không commit mật khẩu.** Ghi thông tin kết nối vào file `.env` ở gốc repo (đã có trong `.gitignore`), ví dụ:
  ```
  DATABASE_URL=postgresql://postgres:<mat-khau>@localhost:5432/lab_assets
  ```
- Ứng dụng ở tuần 5 sẽ đọc `DATABASE_URL` từ file này.

## 5. Lỗi hay gặp

| Lỗi | Cách sửa |
|---|---|
| `command not found: psql` | Chưa thêm PostgreSQL vào PATH (macOS: lệnh `echo 'export PATH…'` ở trên; Windows: dùng SQL Shell trong menu Start) |
| `connection refused` | Dịch vụ chưa chạy: `brew services start postgresql@16` (macOS) hoặc mở Services và bật "postgresql-x64-16" (Windows) |
| `database "lab_assets" does not exist` | Chưa chạy bước 2 |
| `role "…" does not exist` (Linux) | Chạy lại lệnh `createuser` ở bước 1 |

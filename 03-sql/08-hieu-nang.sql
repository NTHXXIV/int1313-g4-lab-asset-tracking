-- 08-hieu-nang.sql: bài đo hiệu năng có và không có index (mục 4.2).
-- Sinh 300.000 lượt ra vào (khoảng 3 năm của 20 người, 4 phòng), rồi đo cùng một truy vấn
-- trước và sau khi tạo index bằng EXPLAIN ANALYZE. Chạy trong giao dịch rồi ROLLBACK, nên dữ liệu không đổi.
-- Chạy sau 01 đến 03: psql -d lab_assets -f 03-sql/08-hieu-nang.sql
-- Ghi lại: phép quét (Seq Scan hay Index Scan / Bitmap Index Scan) và "Execution Time" của hai lần.

BEGIN;

INSERT INTO access_log (person_id, entered_at, lab_id, exited_at, exit_mode)
SELECT 1 + (g % 20),
       TIMESTAMP '2023-01-01 07:00' + (g / 20) * INTERVAL '105 minutes',
       (ARRAY['A2-301', 'A2-302', 'B1-105', 'C3-210'])[1 + (g % 4)],
       TIMESTAMP '2023-01-01 07:00' + (g / 20) * INTERVAL '105 minutes' + INTERVAL '90 minutes',
       'bình thường'
FROM generate_series(1, 300000) AS g;
ANALYZE access_log;

-- Truy vấn đo: lịch sử ra vào của một phòng trong một tháng (FR-A06, dùng khi điều tra sự cố).
\echo '===== 1. KHÔNG có index trên (lab_id, entered_at) ====='
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY ON)
SELECT person_id, entered_at, exited_at
FROM access_log
WHERE lab_id = 'A2-302'
  AND entered_at >= '2024-06-01' AND entered_at < '2024-07-01';

CREATE INDEX idx_access_log_lab_time ON access_log (lab_id, entered_at);
ANALYZE access_log;

\echo '===== 2. CÓ index idx_access_log_lab_time ====='
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY ON)
SELECT person_id, entered_at, exited_at
FROM access_log
WHERE lab_id = 'A2-302'
  AND entered_at >= '2024-06-01' AND entered_at < '2024-07-01';

ROLLBACK;

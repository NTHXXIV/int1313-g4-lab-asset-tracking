-- 07-kiem-tra.sql: bài kiểm tra ràng buộc và phân quyền (mục 5.1).
-- Mỗi bài chạy một lệnh cố tình sai và kiểm tra CSDL chặn đúng lỗi mong đợi: in "PASS", hoặc dừng với "FAIL".
-- Chạy sau 01 đến 06: psql -d lab_assets -v ON_ERROR_STOP=1 -f 03-sql/07-kiem-tra.sql
-- Cả file chạy trong một giao dịch và ROLLBACK ở cuối, nên dữ liệu không đổi.

BEGIN;

-- expect_error(nhãn, lệnh, lỗi mong đợi, vai trò): chạy lệnh (nếu có vai trò thì chạy dưới vai trò đó);
-- lỗi mong đợi là mã SQLSTATE (ví dụ 23514 = vi phạm CHECK) hoặc mẫu của thông báo (ví dụ 'BR-C05%').
CREATE FUNCTION pg_temp.expect_error(label TEXT, stmt TEXT, expected TEXT, run_as TEXT DEFAULT NULL)
RETURNS VOID LANGUAGE plpgsql AS $$
BEGIN
    IF run_as IS NOT NULL THEN
        EXECUTE format('SET LOCAL ROLE %I', run_as);
    END IF;
    EXECUTE stmt;
    RAISE EXCEPTION 'FAIL %: lệnh không bị chặn', label;
EXCEPTION WHEN OTHERS THEN
    IF SQLERRM LIKE 'FAIL %' THEN
        RAISE;
    ELSIF SQLSTATE = expected OR SQLERRM LIKE expected THEN
        RAISE NOTICE 'PASS %: %', label, SQLERRM;
    ELSE
        RAISE EXCEPTION 'FAIL %: lỗi khác mong đợi: % (%)', label, SQLERRM, SQLSTATE;
    END IF;
END $$;

-- ---------- Mảng A ----------
SELECT pg_temp.expect_error('T01 BR-A05 ngày hết hạn trước ngày cấp',
    $q$INSERT INTO certificate VALUES ('CC-T01', 9, 'GHS03', '2026-12-01', '2026-11-01')$q$, '23514');
SELECT pg_temp.expect_error('T02 BR-A01 giờ ra trước giờ vào',
    $q$INSERT INTO access_log VALUES (14, '2026-12-20 10:00', 'C3-210', '2026-12-20 09:00', 'bình thường')$q$, '23514');
SELECT pg_temp.expect_error('T03 BR-A06 có cách kết thúc mà chưa có giờ ra',
    $q$INSERT INTO access_log VALUES (14, '2026-12-20 10:00', 'C3-210', NULL, 'bình thường')$q$, '23514');
SELECT pg_temp.expect_error('T04 BR-A02 hai lượt vào chưa ra cùng lúc',
    $q$INSERT INTO access_log VALUES (9, '2026-12-27 13:00', 'C3-210', NULL, NULL)$q$, '23505');
SELECT pg_temp.expect_error('T05 CCCD sai định dạng',
    $q$INSERT INTO person (cccd, full_name, birth_date) VALUES ('12345', 'Sai CCCD', '2000-01-01')$q$, '23514');
SELECT pg_temp.expect_error('T06 CCCD trùng',
    $q$INSERT INTO person (cccd, full_name, birth_date) VALUES ('079085001234', 'Trùng CCCD', '2000-01-01')$q$, '23505');

-- ---------- Mảng B ----------
SELECT pg_temp.expect_error('T07 BR-B01 khoản tài trợ bằng 0',
    $q$INSERT INTO funding_grant (project_id, sponsor_id, amount, granted_on) VALUES (1, 1, 0, '2026-12-01')$q$, '23514');
SELECT pg_temp.expect_error('T08 BR-B02 dự án không tồn tại',
    $q$INSERT INTO funding_grant (project_id, sponsor_id, amount, granted_on) VALUES (99, 1, 1000, '2026-12-01')$q$, '23503');
SELECT pg_temp.expect_error('T09 BR-B03 thiếu nhà tài trợ',
    $q$INSERT INTO funding_grant (project_id, amount, granted_on) VALUES (1, 1000, '2026-12-01')$q$, '23502');
SELECT pg_temp.expect_error('T10 tình trạng thiết bị không hợp lệ',
    $q$UPDATE equipment SET status = 'mất' WHERE equipment_id = 1$q$, '23514');
SELECT pg_temp.expect_error('T11 xóa nhà tài trợ đang có khoản tài trợ',
    $q$DELETE FROM sponsor WHERE sponsor_id = 1$q$, '23503');

-- ---------- Mảng C: các quy tắc của trigger ----------
SELECT pg_temp.expect_error('T12 BR-C03 xuất quá lượng còn lại của lô',
    $q$INSERT INTO chemical_issue (lot_id, person_id, quantity) VALUES (9, 20, 90)$q$, 'BR-C03%');
SELECT pg_temp.expect_error('T13 BR-C04 xuất từ lô đã hết hạn',
    $q$INSERT INTO chemical_issue (lot_id, person_id, quantity) VALUES (2, 20, 10)$q$, 'BR-C04%');
SELECT pg_temp.expect_error('T14 BR-C05 người nhận thiếu chứng chỉ',
    $q$INSERT INTO chemical_issue (lot_id, person_id, quantity) VALUES (1, 13, 10)$q$, 'BR-C05%');
SELECT pg_temp.expect_error('T15 BR-C06 vượt lượng xuất tối đa mỗi lần',
    $q$INSERT INTO chemical_issue (lot_id, person_id, quantity) VALUES (1, 20, 600)$q$, 'BR-C06%');
SELECT pg_temp.expect_error('T16 BR-C01 hạn sử dụng trước ngày nhập',
    $q$INSERT INTO chemical_lot (chemical_id, lab_id, received_on, expires_on, quantity_in) VALUES (8, 'C3-210', '2026-12-01', '2026-11-01', 100)$q$, '23514');

-- Bài đối chứng: phiếu hợp lệ phải được ghi.
DO $$
BEGIN
    INSERT INTO chemical_issue (lot_id, person_id, quantity, purpose) VALUES (1, 20, 100, 'Bài kiểm tra hợp lệ');
    RAISE NOTICE 'PASS T17 phiếu xuất hợp lệ được ghi';
END $$;

-- ---------- Phân quyền (cần chạy 06-phan-quyen.sql trước) ----------
SELECT pg_temp.expect_error('T18 NFR-A02 kỹ thuật viên đọc số CCCD',
    $q$SELECT cccd FROM person$q$, '42501', 'g4_lab_technician');
SELECT pg_temp.expect_error('T19 NFR-C02 sửa phiếu xuất',
    $q$UPDATE chemical_issue SET quantity = 1 WHERE issue_no = 1$q$, '42501', 'g4_lab_manager');
SELECT pg_temp.expect_error('T20 NFR-C02 xóa phiếu xuất',
    $q$DELETE FROM chemical_issue WHERE issue_no = 1$q$, '42501', 'g4_lab_manager');
SELECT pg_temp.expect_error('T21 sinh viên đọc nhật ký ra vào',
    $q$SELECT * FROM access_log$q$, '42501', 'g4_student');

ROLLBACK;

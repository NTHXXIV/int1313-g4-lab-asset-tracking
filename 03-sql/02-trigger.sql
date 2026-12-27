-- 02-trigger.sql: trigger kiểm tra phiếu xuất hóa chất (BR-C03 đến BR-C06).
-- Đây là ràng buộc trọng tâm của đề: chỉ người có chứng chỉ còn hạn mới được nhận hóa chất nguy hiểm.
-- Chạy sau 01-tao-bang.sql: psql -d lab_assets -v ON_ERROR_STOP=1 -f 03-sql/02-trigger.sql

-- SECURITY DEFINER: hàm chạy bằng quyền của người tạo hàm, nên kỹ thuật viên chỉ cần quyền INSERT vào
-- chemical_issue mà trigger vẫn đọc được chứng chỉ, lô và khóa được dòng lô (xem 06-phan-quyen.sql).
-- search_path cố định để không ai chèn bảng giả vào đường tìm kiếm.
CREATE OR REPLACE FUNCTION check_chemical_issue() RETURNS trigger
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = public, pg_temp
AS $$
DECLARE
    lot      chemical_lot%ROWTYPE;
    issued   NUMERIC;
    max_qty  NUMERIC;
    missing  VARCHAR;
BEGIN
    -- Khóa dòng lô để hai phiếu xuất cùng lúc không cùng vượt lượng còn lại.
    SELECT * INTO lot FROM chemical_lot WHERE lot_id = NEW.lot_id FOR UPDATE;

    -- BR-C03: tổng lượng xuất của lô không vượt lượng nhập.
    SELECT COALESCE(SUM(quantity), 0) INTO issued
    FROM chemical_issue
    WHERE lot_id = NEW.lot_id;
    IF issued + NEW.quantity > lot.quantity_in THEN
        RAISE EXCEPTION 'BR-C03: lô % chỉ còn %', NEW.lot_id, lot.quantity_in - issued;
    END IF;

    -- BR-C04: không xuất từ lô đã hết hạn, và không xuất trước ngày nhập lô.
    IF NEW.issued_at::date > lot.expires_on OR NEW.issued_at::date < lot.received_on THEN
        RAISE EXCEPTION 'BR-C04: lô % đã hết hạn hoặc chưa nhập vào thời điểm xuất', NEW.lot_id;
    END IF;

    -- Hai quy tắc sau chỉ áp dụng cho hóa chất nguy hiểm (lớp con hazardous_chemical).
    SELECT max_issue_qty INTO max_qty
    FROM hazardous_chemical
    WHERE chemical_id = lot.chemical_id;
    IF FOUND THEN
        -- BR-C06: lượng xuất một lần không vượt lượng xuất tối đa.
        IF NEW.quantity > max_qty THEN
            RAISE EXCEPTION 'BR-C06: hóa chất này xuất tối đa % mỗi lần', max_qty;
        END IF;

        -- BR-C05: với mỗi loại nguy hiểm của hóa chất, người nhận phải có chứng chỉ
        -- còn hạn vào thời điểm xuất cho loại nguy hiểm đó.
        SELECT ch.hazard_type_id INTO missing
        FROM chemical_hazard AS ch
        WHERE ch.chemical_id = lot.chemical_id
          AND NOT EXISTS (
                SELECT 1
                FROM certificate AS c
                WHERE c.person_id = NEW.person_id
                  AND c.hazard_type_id = ch.hazard_type_id
                  AND NEW.issued_at::date BETWEEN c.issued_on AND c.expires_on
              )
        LIMIT 1;
        IF missing IS NOT NULL THEN
            RAISE EXCEPTION 'BR-C05: người % không có chứng chỉ còn hạn cho loại nguy hiểm %',
                NEW.person_id, missing;
        END IF;
    END IF;

    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_check_chemical_issue ON chemical_issue;
CREATE TRIGGER trg_check_chemical_issue
    BEFORE INSERT ON chemical_issue
    FOR EACH ROW
    EXECUTE FUNCTION check_chemical_issue();

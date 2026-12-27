-- 04-view.sql: các view của hệ thống.
-- Chạy sau 01-tao-bang.sql: psql -d lab_assets -v ON_ERROR_STOP=1 -f 03-sql/04-view.sql

-- View 1 (mảng B): ngân sách theo khoản tài trợ. Đã chi = tổng giá mua của thiết bị mua bằng khoản đó.
CREATE OR REPLACE VIEW v_budget_by_grant AS
SELECT g.grant_id,
       s.name                                          AS sponsor,
       pr.title                                        AS project,
       g.granted_on,
       g.amount,
       COALESCE(SUM(e.purchase_price), 0)              AS spent_on_equipment,
       g.amount - COALESCE(SUM(e.purchase_price), 0)   AS remaining
FROM funding_grant AS g
JOIN sponsor AS s USING (sponsor_id)
JOIN project AS pr USING (project_id)
LEFT JOIN equipment AS e USING (grant_id)
GROUP BY g.grant_id, s.name, pr.title, g.granted_on, g.amount;

-- View 2 (mảng A): lịch sử ra vào kèm trạng thái chứng chỉ của người đó TẠI THỜI ĐIỂM VÀO (FR-A06).
-- missing_hazards liệt kê các loại nguy hiểm của phòng mà người đó không có chứng chỉ còn hạn lúc vào;
-- trống nghĩa là lượt vào đúng BR-A04.
CREATE OR REPLACE VIEW v_access_history AS
SELECT a.person_id,
       p.full_name,
       a.lab_id,
       l.name                     AS lab_name,
       a.entered_at,
       a.exited_at,
       a.exit_mode,
       m.missing_hazards,
       m.missing_hazards IS NULL  AS certificates_ok
FROM access_log AS a
JOIN person AS p USING (person_id)
JOIN lab AS l USING (lab_id)
LEFT JOIN LATERAL (
    SELECT string_agg(lh.hazard_type_id, ', ' ORDER BY lh.hazard_type_id) AS missing_hazards
    FROM lab_hazard AS lh
    WHERE lh.lab_id = a.lab_id
      AND NOT EXISTS (
            SELECT 1
            FROM certificate AS c
            WHERE c.person_id = a.person_id
              AND c.hazard_type_id = lh.hazard_type_id
              AND a.entered_at::date BETWEEN c.issued_on AND c.expires_on
          )
) AS m ON TRUE;

-- View 3 (mảng C): lượng còn lại của từng lô (thuộc tính dẫn xuất "số lượng còn lại", không lưu trong bảng).
CREATE OR REPLACE VIEW v_lot_stock AS
SELECT l.lot_id,
       l.chemical_id,
       c.name                                  AS chemical,
       c.unit,
       l.lab_id,
       l.received_on,
       l.expires_on,
       l.quantity_in,
       COALESCE(i.issued, 0)                   AS issued,
       l.quantity_in - COALESCE(i.issued, 0)   AS remaining
FROM chemical_lot AS l
JOIN chemical AS c USING (chemical_id)
LEFT JOIN (
    SELECT lot_id, SUM(quantity) AS issued
    FROM chemical_issue
    GROUP BY lot_id
) AS i USING (lot_id);

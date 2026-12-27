-- 05-truy-van.sql: 12 truy vấn phức tạp (mỗi mảng 4 truy vấn, đều dùng bảng của mảng khác).
-- Mỗi truy vấn ghi: câu hỏi của người dùng (FR), các bảng dùng, kỹ thuật (JOIN, truy vấn con, hàm tổng hợp).
-- Chạy sau 01 đến 04: psql -d lab_assets -f 03-sql/05-truy-van.sql
-- Các truy vấn dùng CURRENT_DATE nên kết quả đổi theo ngày chạy (dữ liệu mẫu tính cho cuối 12/2026 – đầu 1/2027).

-- ============================== Mảng A: con người, chứng chỉ, ra vào lab ==============================

-- Q1 (FR-A05, NFR-A01). Mỗi phòng lab lúc này có bao nhiêu người, so với sức chứa, ai quản lý phòng?
-- Bảng: lab, staff, person (C, A), access_log. Kỹ thuật: LEFT JOIN, COUNT, GROUP BY.
SELECT l.lab_id,
       l.name                      AS lab_name,
       mgr.full_name               AS manager,
       COUNT(a.person_id)          AS people_inside,
       l.capacity,
       l.capacity - COUNT(a.person_id) AS free_places
FROM lab AS l
JOIN person AS mgr ON mgr.person_id = l.manager_id
LEFT JOIN access_log AS a
       ON a.lab_id = l.lab_id
      AND a.exited_at IS NULL
GROUP BY l.lab_id, l.name, mgr.full_name, l.capacity
ORDER BY people_inside DESC, l.lab_id;

-- Q2 (FR-A03). Chứng chỉ sẽ hết hạn trong 30 ngày tới, kèm loại nguy hiểm và số lần người đó đã nhận
-- hóa chất thuộc loại nguy hiểm này (để ưu tiên gia hạn cho người dùng nhiều).
-- Bảng: certificate, person, hazard_type, chemical_issue, chemical_lot, chemical_hazard (A, C).
-- Kỹ thuật: JOIN, truy vấn con tương quan có COUNT.
SELECT c.certificate_no,
       p.full_name,
       h.name               AS hazard,
       c.expires_on,
       c.expires_on - CURRENT_DATE AS days_left,
       (SELECT COUNT(*)
        FROM chemical_issue AS i
        JOIN chemical_lot AS l USING (lot_id)
        JOIN chemical_hazard AS ch USING (chemical_id)
        WHERE i.person_id = c.person_id
          AND ch.hazard_type_id = c.hazard_type_id) AS times_used
FROM certificate AS c
JOIN person AS p USING (person_id)
JOIN hazard_type AS h USING (hazard_type_id)
WHERE c.expires_on BETWEEN CURRENT_DATE AND CURRENT_DATE + 30
ORDER BY c.expires_on;

-- Q3 (BR-A04). Ai đủ điều kiện vào phòng A2-301 hôm nay: có chứng chỉ còn hạn cho MỌI loại nguy hiểm của phòng?
-- Bảng: person, certificate (A), lab_hazard (C). Kỹ thuật: phép chia bằng hai lớp NOT EXISTS.
SELECT p.person_id, p.full_name
FROM person AS p
WHERE NOT EXISTS (
        SELECT 1
        FROM lab_hazard AS lh
        WHERE lh.lab_id = 'A2-301'
          AND NOT EXISTS (
                SELECT 1
                FROM certificate AS c
                WHERE c.person_id = p.person_id
                  AND c.hazard_type_id = lh.hazard_type_id
                  AND CURRENT_DATE BETWEEN c.issued_on AND c.expires_on
              )
      )
ORDER BY p.person_id;

-- Q4 (FR-A06, BR-A04). Kiểm tra: những lượt vào phòng sai quy định (thiếu chứng chỉ cho ít nhất một loại
-- nguy hiểm của phòng tại thời điểm vào), đếm theo người, kèm vai trò của người đó.
-- Bảng: access_log, person, student, lecturer, staff (A), lab_hazard (C), certificate (A).
-- Kỹ thuật: NOT EXISTS lồng trong EXISTS, COUNT, GROUP BY, CASE với EXISTS để lấy vai trò.
SELECT p.full_name,
       CONCAT_WS(', ',
           CASE WHEN EXISTS (SELECT 1 FROM student  s WHERE s.person_id = p.person_id) THEN 'sinh viên' END,
           CASE WHEN EXISTS (SELECT 1 FROM lecturer g WHERE g.person_id = p.person_id) THEN 'giảng viên' END,
           CASE WHEN EXISTS (SELECT 1 FROM staff    n WHERE n.person_id = p.person_id) THEN 'nhân viên' END
       ) AS roles,
       COUNT(*)            AS bad_visits,
       MAX(a.entered_at)   AS last_bad_visit
FROM access_log AS a
JOIN person AS p USING (person_id)
WHERE EXISTS (
        SELECT 1
        FROM lab_hazard AS lh
        WHERE lh.lab_id = a.lab_id
          AND NOT EXISTS (
                SELECT 1 FROM certificate AS c
                WHERE c.person_id = a.person_id
                  AND c.hazard_type_id = lh.hazard_type_id
                  AND a.entered_at::date BETWEEN c.issued_on AND c.expires_on
              )
      )
GROUP BY p.person_id, p.full_name
ORDER BY bad_visits DESC;

-- ============================== Mảng B: tài trợ, dự án, thiết bị ==============================

-- Q5 (FR-B05, FR-B06). Mỗi dự án: chủ nhiệm, số nhà tài trợ, tổng kinh phí đã nhận, so với kinh phí dự kiến.
-- Bảng: project, funding_grant (B), lecturer, person (A). Kỹ thuật: LEFT JOIN, COUNT(DISTINCT), SUM, COALESCE.
SELECT pr.project_id,
       pr.title,
       p.full_name                              AS lead_lecturer,
       COUNT(DISTINCT g.sponsor_id)             AS sponsors,
       COALESCE(SUM(g.amount), 0)               AS received,
       pr.planned_budget,
       pr.planned_budget - COALESCE(SUM(g.amount), 0) AS still_needed
FROM project AS pr
JOIN person AS p ON p.person_id = pr.lead_lecturer_id
LEFT JOIN funding_grant AS g USING (project_id)
GROUP BY pr.project_id, pr.title, p.full_name, pr.planned_budget
ORDER BY received DESC;

-- Q6 (FR-B10, FR-B09). Thiết bị mua bằng tài trợ, theo phòng đặt: tổng giá trị và người quản lý phòng cần liên hệ.
-- Bảng: equipment, funding_grant (B), lab (C), person (A). Kỹ thuật: JOIN, SUM, COUNT, HAVING.
SELECT l.lab_id,
       mgr.full_name             AS manager,
       COUNT(*)                  AS funded_items,
       SUM(e.purchase_price)     AS total_value,
       STRING_AGG(e.name, '; ' ORDER BY e.name) AS items
FROM equipment AS e
JOIN funding_grant AS g USING (grant_id)
JOIN lab AS l ON l.lab_id = e.lab_id
JOIN person AS mgr ON mgr.person_id = l.manager_id
WHERE e.status <> 'thanh lý'
GROUP BY l.lab_id, mgr.full_name
HAVING SUM(e.purchase_price) > 100000000
ORDER BY total_value DESC;

-- Q7. Chủ nhiệm dự án nào hiện không có chứng chỉ an toàn còn hạn nào (cần nhắc trước khi vào lab)?
-- Bảng: project (B), lecturer, person, certificate (A). Kỹ thuật: NOT EXISTS, COUNT, GROUP BY.
SELECT p.full_name,
       COUNT(pr.project_id)                          AS projects_led,
       STRING_AGG(pr.title, '; ' ORDER BY pr.title)  AS projects
FROM project AS pr
JOIN person AS p ON p.person_id = pr.lead_lecturer_id
WHERE NOT EXISTS (
        SELECT 1 FROM certificate AS c
        WHERE c.person_id = pr.lead_lecturer_id
          AND CURRENT_DATE BETWEEN c.issued_on AND c.expires_on
      )
GROUP BY p.person_id, p.full_name;

-- Q8 (FR-B07, FR-B08). Mỗi nhà tài trợ: tổng tiền theo năm, và tỉ lệ phần trăm trên tổng của năm đó.
-- Bảng: sponsor, funding_grant, project (B), person (A, chủ nhiệm). Kỹ thuật: JOIN, SUM, GROUP BY, hàm cửa sổ
-- SUM(...) OVER (PARTITION BY năm) để lấy tổng của cả năm trên từng dòng.
SELECT EXTRACT(YEAR FROM g.granted_on)::int     AS year,
       s.name                                   AS sponsor,
       COUNT(*)                                 AS grants,
       SUM(g.amount)                            AS total,
       ROUND(100.0 * SUM(g.amount)
             / SUM(SUM(g.amount)) OVER (PARTITION BY EXTRACT(YEAR FROM g.granted_on)), 1) AS percent_of_year,
       STRING_AGG(DISTINCT p.full_name, ', ')   AS lead_lecturers
FROM funding_grant AS g
JOIN sponsor AS s USING (sponsor_id)
JOIN project AS pr USING (project_id)
JOIN person AS p ON p.person_id = pr.lead_lecturer_id
GROUP BY EXTRACT(YEAR FROM g.granted_on), s.sponsor_id, s.name
ORDER BY year, total DESC;

-- ============================== Mảng C: phòng lab, hóa chất, tồn kho ==============================

-- Q9 (FR-C06, FR-C07). Lô đã hết hạn mà còn hàng, hoặc sẽ hết hạn trong 30 ngày, kèm người quản lý phòng để xử lý.
-- Bảng: chemical_lot, chemical, chemical_issue, lab (C), person (A). Kỹ thuật: truy vấn con tổng hợp trong FROM, JOIN, CASE.
SELECT l.lot_id,
       c.name                                   AS chemical,
       l.lab_id,
       mgr.full_name                            AS manager,
       l.expires_on,
       l.quantity_in - COALESCE(i.issued, 0)    AS remaining,
       c.unit,
       CASE WHEN l.expires_on < CURRENT_DATE THEN 'đã hết hạn' ELSE 'sắp hết hạn' END AS state
FROM chemical_lot AS l
JOIN chemical AS c USING (chemical_id)
JOIN lab AS lb ON lb.lab_id = l.lab_id
JOIN person AS mgr ON mgr.person_id = lb.manager_id
LEFT JOIN (SELECT lot_id, SUM(quantity) AS issued
           FROM chemical_issue GROUP BY lot_id) AS i USING (lot_id)
WHERE l.expires_on <= CURRENT_DATE + 30
  AND l.quantity_in - COALESCE(i.issued, 0) > 0
ORDER BY l.expires_on;

-- Q10 (FR-C08). Lượng hóa chất nguy hiểm mỗi người đã nhận, theo hóa chất, kèm vai trò của người nhận.
-- Bảng: chemical_issue, chemical_lot, chemical, hazardous_chemical (C), person, student, staff (A).
-- Kỹ thuật: JOIN với bảng lớp con, SUM, COUNT, GROUP BY, CASE với EXISTS.
SELECT p.full_name,
       CASE WHEN EXISTS (SELECT 1 FROM staff n WHERE n.person_id = p.person_id) THEN 'nhân viên'
            WHEN EXISTS (SELECT 1 FROM lecturer g WHERE g.person_id = p.person_id) THEN 'giảng viên'
            ELSE 'sinh viên' END                 AS main_role,
       c.name                                    AS chemical,
       COUNT(*)                                  AS issues,
       SUM(i.quantity)                           AS total_quantity,
       c.unit
FROM chemical_issue AS i
JOIN chemical_lot AS l USING (lot_id)
JOIN hazardous_chemical AS hc USING (chemical_id)
JOIN chemical AS c USING (chemical_id)
JOIN person AS p ON p.person_id = i.person_id
GROUP BY p.person_id, p.full_name, c.chemical_id, c.name, c.unit
ORDER BY p.full_name, total_quantity DESC;

-- Q11 (FR-C09). Lượng hóa chất đã xuất cho từng dự án, số lần xuất, chủ nhiệm, và kinh phí dự án đã nhận.
-- Bảng: chemical_issue, chemical_lot, chemical (C), project, funding_grant (B), person (A).
-- Kỹ thuật: JOIN, COUNT, truy vấn con vô hướng tương quan cho kinh phí (tránh đếm trùng khi JOIN hai quan hệ 1:N).
SELECT pr.title,
       p.full_name                          AS lead_lecturer,
       COUNT(i.issue_no)                    AS issues,
       COUNT(DISTINCT l.chemical_id)        AS distinct_chemicals,
       (SELECT COALESCE(SUM(g.amount), 0) FROM funding_grant AS g
        WHERE g.project_id = pr.project_id) AS funding_received
FROM project AS pr
JOIN person AS p ON p.person_id = pr.lead_lecturer_id
LEFT JOIN chemical_issue AS i ON i.project_id = pr.project_id
LEFT JOIN chemical_lot AS l USING (lot_id)
GROUP BY pr.project_id, pr.title, p.full_name
ORDER BY issues DESC;

-- Q12 (BR-C05). Với mỗi hóa chất nguy hiểm, hôm nay có bao nhiêu người đủ chứng chỉ để nhận nó?
-- Hóa chất có 0 người đủ điều kiện là rủi ro: không ai lấy được dù trong kho còn hàng.
-- Bảng: hazardous_chemical, chemical, chemical_hazard (C), person, certificate (A).
-- Kỹ thuật: phép chia (NOT EXISTS lồng) bên trong truy vấn con tương quan có COUNT.
SELECT c.name                                         AS chemical,
       STRING_AGG(ch.hazard_type_id, ', ' ORDER BY ch.hazard_type_id) AS hazards,
       (SELECT COUNT(*)
        FROM person AS p
        WHERE NOT EXISTS (
                SELECT 1 FROM chemical_hazard AS ch2
                WHERE ch2.chemical_id = hc.chemical_id
                  AND NOT EXISTS (
                        SELECT 1 FROM certificate AS cert
                        WHERE cert.person_id = p.person_id
                          AND cert.hazard_type_id = ch2.hazard_type_id
                          AND CURRENT_DATE BETWEEN cert.issued_on AND cert.expires_on
                      )
              )) AS qualified_people
FROM hazardous_chemical AS hc
JOIN chemical AS c USING (chemical_id)
JOIN chemical_hazard AS ch USING (chemical_id)
GROUP BY hc.chemical_id, c.name
ORDER BY qualified_people, c.name;

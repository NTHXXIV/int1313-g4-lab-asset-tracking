-- 06-phan-quyen.sql: phân quyền theo vai trò (RBAC) bằng GRANT/REVOKE.
-- Chạy sau 01 đến 04 bằng tài khoản chủ CSDL: psql -d lab_assets -v ON_ERROR_STOP=1 -f 03-sql/06-phan-quyen.sql
--
-- Nguyên tắc: quyền gán cho vai trò, người dùng thật được gán vào vai trò (GRANT g4_... TO <tên đăng nhập>);
-- mỗi vai trò chỉ có đúng quyền cần dùng (quyền tối thiểu). Vai trò trong PostgreSQL dùng chung cho cả
-- máy chủ, nên có tiền tố g4_ để không trùng với CSDL khác. Script chạy lại được nhiều lần.
--
-- | Vai trò              | Ai                               | Được làm                                               |
-- |----------------------|----------------------------------|--------------------------------------------------------|
-- | g4_lab_manager       | Quản lý lab                      | Quản lý người, chứng chỉ, phòng, hóa chất, lô; xem mọi thứ |
-- | g4_lab_technician    | Kỹ thuật viên                    | Ghi lượt ra vào, nhập lô, lập phiếu xuất; xem danh mục   |
-- | g4_research_office   | Cán bộ quản lý nghiên cứu, tài chính | Quản lý nhà tài trợ, dự án, khoản tài trợ, thiết bị  |
-- | g4_lecturer          | Giảng viên                       | Xem dự án, ngân sách, lịch sử ra vào, tồn kho           |
-- | g4_student           | Sinh viên                        | Chỉ xem danh mục phòng, loại nguy hiểm, hóa chất        |
-- | g4_auditor           | Kiểm toán, điều tra sự cố        | Chỉ đọc mọi bảng, trừ số CCCD                            |

DO $$
DECLARE
    r TEXT;
BEGIN
    FOREACH r IN ARRAY ARRAY['g4_lab_manager', 'g4_lab_technician', 'g4_research_office',
                             'g4_lecturer', 'g4_student', 'g4_auditor'] LOOP
        IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = r) THEN
            EXECUTE format('CREATE ROLE %I NOLOGIN', r);
        END IF;
        EXECUTE format('REVOKE ALL ON ALL TABLES IN SCHEMA public FROM %I', r);
    END LOOP;
END $$;

-- Không ai có quyền mặc định (PUBLIC) trên các bảng.
REVOKE ALL ON ALL TABLES IN SCHEMA public FROM PUBLIC;
GRANT USAGE ON SCHEMA public TO g4_lab_manager, g4_lab_technician, g4_research_office,
                                g4_lecturer, g4_student, g4_auditor;

-- Cột của person được phép xem: mọi cột trừ cccd (NFR-A02: chỉ quản lý lab xem số CCCD).
-- Quản lý lab
GRANT SELECT ON ALL TABLES IN SCHEMA public TO g4_lab_manager;
GRANT INSERT, UPDATE ON person, person_phone, student, lecturer, staff, certificate,
                        lab, hazard_type, lab_hazard, chemical, hazardous_chemical, chemical_hazard,
                        chemical_lot, access_log
      TO g4_lab_manager;
GRANT DELETE ON person_phone, lab_hazard, chemical_hazard TO g4_lab_manager;
GRANT INSERT ON chemical_issue TO g4_lab_manager;

-- Kỹ thuật viên
GRANT SELECT (person_id, full_name, birth_date, email) ON person TO g4_lab_technician;
GRANT SELECT ON student, lecturer, staff, certificate, lab, hazard_type, lab_hazard,
                chemical, hazardous_chemical, chemical_hazard, chemical_lot, chemical_issue,
                access_log, v_lot_stock, v_access_history
      TO g4_lab_technician;
GRANT INSERT ON access_log, chemical_lot, chemical_issue TO g4_lab_technician;
GRANT UPDATE (exited_at, exit_mode) ON access_log TO g4_lab_technician;   -- chỉ được đóng lượt vào

-- Cán bộ quản lý nghiên cứu, tài chính
GRANT SELECT ON sponsor, project, funding_grant, equipment, lab, v_budget_by_grant TO g4_research_office;
GRANT SELECT (person_id, full_name, email) ON person TO g4_research_office;
GRANT SELECT ON lecturer TO g4_research_office;
GRANT INSERT, UPDATE ON sponsor, project, funding_grant, equipment TO g4_research_office;

-- Giảng viên
GRANT SELECT (person_id, full_name, email) ON person TO g4_lecturer;
GRANT SELECT ON project, funding_grant, sponsor, equipment, lab, hazard_type, lab_hazard, chemical,
                v_budget_by_grant, v_access_history, v_lot_stock
      TO g4_lecturer;

-- Sinh viên
GRANT SELECT ON lab, hazard_type, lab_hazard, chemical, hazardous_chemical, chemical_hazard TO g4_student;

-- Kiểm toán, điều tra sự cố: đọc mọi bảng trừ cccd
GRANT SELECT ON ALL TABLES IN SCHEMA public TO g4_auditor;
REVOKE SELECT ON person FROM g4_auditor;
GRANT SELECT (person_id, full_name, birth_date, email) ON person TO g4_auditor;

-- NFR-C02: phiếu xuất không sửa, không xóa. Không vai trò nào có UPDATE hoặc DELETE trên chemical_issue,
-- và không ai có DELETE trên access_log (giữ dấu vết điều tra).
REVOKE UPDATE, DELETE ON chemical_issue FROM g4_lab_manager, g4_lab_technician, g4_research_office,
                                             g4_lecturer, g4_student, g4_auditor;

-- Ví dụ gán người dùng thật vào vai trò (mật khẩu không ghi trong repo):
--   CREATE ROLE hoa_pt LOGIN PASSWORD '...';
--   GRANT g4_lab_technician TO hoa_pt;

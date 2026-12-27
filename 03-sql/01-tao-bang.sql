-- 01-tao-bang.sql: tạo 19 bảng của hệ thống (PostgreSQL 14+).
-- Sinh tự động từ 02-design/schema.py (python3 02-design/schema.py ddl). Sửa ở schema.py, không sửa file này.
-- Chạy: psql -d lab_assets -v ON_ERROR_STOP=1 -f 03-sql/01-tao-bang.sql

SET client_min_messages = warning;  -- ẩn NOTICE "does not exist, skipping" ở lần chạy đầu
DROP TABLE IF EXISTS chemical_issue, chemical_lot, chemical_hazard, hazardous_chemical, chemical, lab_hazard, equipment, funding_grant, project, sponsor, access_log, lab, certificate, hazard_type, staff, lecturer, student, person_phone, person CASCADE;

-- Người (mảng A)
CREATE TABLE person (
    person_id INTEGER GENERATED ALWAYS AS IDENTITY NOT NULL,
    cccd CHAR(12) NOT NULL CHECK (cccd ~ '^[0-9]{12}$'),
    full_name VARCHAR(100) NOT NULL,
    birth_date DATE NOT NULL,
    email VARCHAR(255),
    PRIMARY KEY (person_id),
    UNIQUE (cccd)
);

-- Người: số điện thoại (đa trị) (mảng A)
CREATE TABLE person_phone (
    person_id INTEGER NOT NULL,
    phone VARCHAR(15) NOT NULL CHECK (phone ~ '^[+]?[0-9]{8,14}$'),
    PRIMARY KEY (person_id, phone),
    FOREIGN KEY (person_id) REFERENCES person
);

-- Sinh viên (mảng A)
CREATE TABLE student (
    person_id INTEGER NOT NULL,
    student_code VARCHAR(12) NOT NULL,
    class_name VARCHAR(20) NOT NULL,
    major VARCHAR(100) NOT NULL,
    PRIMARY KEY (person_id),
    UNIQUE (student_code),
    FOREIGN KEY (person_id) REFERENCES person
);

-- Giảng viên (mảng A)
CREATE TABLE lecturer (
    person_id INTEGER NOT NULL,
    lecturer_code VARCHAR(12) NOT NULL,
    academic_degree VARCHAR(30) NOT NULL,
    PRIMARY KEY (person_id),
    UNIQUE (lecturer_code),
    FOREIGN KEY (person_id) REFERENCES person
);

-- Nhân viên (mảng A)
CREATE TABLE staff (
    person_id INTEGER NOT NULL,
    staff_code VARCHAR(12) NOT NULL,
    position VARCHAR(30) NOT NULL CHECK (position IN ('kỹ thuật viên', 'quản lý lab')),
    PRIMARY KEY (person_id),
    UNIQUE (staff_code),
    FOREIGN KEY (person_id) REFERENCES person
);

-- Loại nguy hiểm (mảng C)
CREATE TABLE hazard_type (
    hazard_type_id VARCHAR(10) NOT NULL,
    name VARCHAR(100) NOT NULL,
    severity_level SMALLINT NOT NULL CHECK (severity_level BETWEEN 1 AND 4),
    description VARCHAR(255),
    PRIMARY KEY (hazard_type_id)
);

-- Chứng chỉ (mảng A)
CREATE TABLE certificate (
    certificate_no VARCHAR(20) NOT NULL,
    person_id INTEGER NOT NULL,
    hazard_type_id VARCHAR(10) NOT NULL,
    issued_on DATE NOT NULL,
    expires_on DATE NOT NULL,
    PRIMARY KEY (certificate_no),
    FOREIGN KEY (person_id) REFERENCES person,
    FOREIGN KEY (hazard_type_id) REFERENCES hazard_type,
    CHECK (expires_on > issued_on)
);
CREATE INDEX idx_certificate_person ON certificate (person_id, hazard_type_id);

-- Phòng lab (mảng C)
CREATE TABLE lab (
    lab_id VARCHAR(10) NOT NULL,
    name VARCHAR(100) NOT NULL,
    building VARCHAR(20) NOT NULL,
    floor SMALLINT NOT NULL,
    capacity SMALLINT NOT NULL CHECK (capacity > 0),
    manager_id INTEGER NOT NULL,
    PRIMARY KEY (lab_id),
    FOREIGN KEY (manager_id) REFERENCES staff
);

-- Nhật ký ra vào (thực thể yếu) (mảng A)
CREATE TABLE access_log (
    person_id INTEGER NOT NULL,
    entered_at TIMESTAMP NOT NULL,
    lab_id VARCHAR(10) NOT NULL,
    exited_at TIMESTAMP,
    exit_mode VARCHAR(20) CHECK (exit_mode IN ('bình thường', 'quên đăng xuất')),
    PRIMARY KEY (person_id, entered_at),
    FOREIGN KEY (person_id) REFERENCES person,
    FOREIGN KEY (lab_id) REFERENCES lab,
    CHECK (exited_at > entered_at),
    CHECK ((exited_at IS NULL) = (exit_mode IS NULL))
);
CREATE UNIQUE INDEX one_open_visit ON access_log (person_id) WHERE exited_at IS NULL;

-- Nhà tài trợ (mảng B)
CREATE TABLE sponsor (
    sponsor_id INTEGER GENERATED ALWAYS AS IDENTITY NOT NULL,
    name VARCHAR(200) NOT NULL,
    sponsor_kind VARCHAR(10) NOT NULL CHECK (sponsor_kind IN ('cơ quan', 'cá nhân')),
    address VARCHAR(255),
    email VARCHAR(255),
    phone VARCHAR(15),
    PRIMARY KEY (sponsor_id)
);

-- Dự án nghiên cứu (mảng B)
CREATE TABLE project (
    project_id INTEGER GENERATED ALWAYS AS IDENTITY NOT NULL,
    title VARCHAR(255) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE,
    planned_budget NUMERIC(15,2) CHECK (planned_budget >= 0),
    lead_lecturer_id INTEGER NOT NULL,
    PRIMARY KEY (project_id),
    FOREIGN KEY (lead_lecturer_id) REFERENCES lecturer,
    CHECK (end_date > start_date)
);

-- Khoản tài trợ (mảng B)
CREATE TABLE funding_grant (
    grant_id INTEGER GENERATED ALWAYS AS IDENTITY NOT NULL,
    project_id INTEGER NOT NULL,
    sponsor_id INTEGER NOT NULL,
    amount NUMERIC(15,2) NOT NULL CHECK (amount > 0),
    granted_on DATE NOT NULL,
    description VARCHAR(255),
    PRIMARY KEY (grant_id),
    FOREIGN KEY (project_id) REFERENCES project,
    FOREIGN KEY (sponsor_id) REFERENCES sponsor
);

-- Thiết bị (mảng B)
CREATE TABLE equipment (
    equipment_id INTEGER GENERATED ALWAYS AS IDENTITY NOT NULL,
    name VARCHAR(200) NOT NULL,
    equipment_type VARCHAR(50) NOT NULL,
    serial_no VARCHAR(50),
    purchased_on DATE,
    purchase_price NUMERIC(15,2) CHECK (purchase_price >= 0),
    status VARCHAR(10) DEFAULT 'tốt' NOT NULL CHECK (status IN ('tốt', 'hỏng', 'thanh lý')),
    grant_id INTEGER,
    lab_id VARCHAR(10) NOT NULL,
    PRIMARY KEY (equipment_id),
    UNIQUE (serial_no),
    FOREIGN KEY (grant_id) REFERENCES funding_grant,
    FOREIGN KEY (lab_id) REFERENCES lab
);

-- PHÒNG CÓ NGUY CƠ (M:N) (mảng C)
CREATE TABLE lab_hazard (
    lab_id VARCHAR(10) NOT NULL,
    hazard_type_id VARCHAR(10) NOT NULL,
    PRIMARY KEY (lab_id, hazard_type_id),
    FOREIGN KEY (lab_id) REFERENCES lab,
    FOREIGN KEY (hazard_type_id) REFERENCES hazard_type
);

-- Hóa chất (mảng C)
CREATE TABLE chemical (
    chemical_id INTEGER GENERATED ALWAYS AS IDENTITY NOT NULL,
    name VARCHAR(200) NOT NULL,
    formula VARCHAR(50),
    cas_no VARCHAR(12),
    physical_state VARCHAR(5) NOT NULL CHECK (physical_state IN ('rắn', 'lỏng', 'khí')),
    unit VARCHAR(10) NOT NULL,
    PRIMARY KEY (chemical_id),
    UNIQUE (cas_no)
);

-- Hóa chất nguy hiểm (mảng C)
CREATE TABLE hazardous_chemical (
    chemical_id INTEGER NOT NULL,
    un_number VARCHAR(6) NOT NULL,
    storage_condition VARCHAR(255) NOT NULL,
    max_issue_qty NUMERIC(10,3) NOT NULL CHECK (max_issue_qty > 0),
    PRIMARY KEY (chemical_id),
    FOREIGN KEY (chemical_id) REFERENCES chemical
);

-- HÓA CHẤT CÓ NGUY CƠ (M:N) (mảng C)
CREATE TABLE chemical_hazard (
    chemical_id INTEGER NOT NULL,
    hazard_type_id VARCHAR(10) NOT NULL,
    PRIMARY KEY (chemical_id, hazard_type_id),
    FOREIGN KEY (chemical_id) REFERENCES hazardous_chemical,
    FOREIGN KEY (hazard_type_id) REFERENCES hazard_type
);

-- Lô hóa chất (mảng C)
CREATE TABLE chemical_lot (
    lot_id INTEGER GENERATED ALWAYS AS IDENTITY NOT NULL,
    chemical_id INTEGER NOT NULL,
    lab_id VARCHAR(10) NOT NULL,
    received_on DATE NOT NULL,
    expires_on DATE NOT NULL,
    quantity_in NUMERIC(10,3) NOT NULL CHECK (quantity_in > 0),
    PRIMARY KEY (lot_id),
    FOREIGN KEY (chemical_id) REFERENCES chemical,
    FOREIGN KEY (lab_id) REFERENCES lab,
    CHECK (expires_on > received_on)
);

-- Phiếu xuất hóa chất (mảng C)
CREATE TABLE chemical_issue (
    issue_no INTEGER GENERATED ALWAYS AS IDENTITY NOT NULL,
    lot_id INTEGER NOT NULL,
    person_id INTEGER NOT NULL,
    project_id INTEGER,
    issued_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    quantity NUMERIC(10,3) NOT NULL CHECK (quantity > 0),
    purpose VARCHAR(255),
    PRIMARY KEY (issue_no),
    FOREIGN KEY (lot_id) REFERENCES chemical_lot,
    FOREIGN KEY (person_id) REFERENCES person,
    FOREIGN KEY (project_id) REFERENCES project
);
CREATE INDEX idx_chemical_issue_lot ON chemical_issue (lot_id);

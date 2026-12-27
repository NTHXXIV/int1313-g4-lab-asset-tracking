#!/usr/bin/env python3
"""Relational schema of the whole system: the result of mapping the EER (eer-v2.png) to tables.

One definition, used for everything that must agree:
  python3 02-design/schema.py dict    -> 02-design/tu-dien-du-lieu.md   (data dictionary, ISO/IEC 11179 columns)
  python3 02-design/schema.py diagram -> 02-design/phu-luc-anh-xa.dot/.png (Crow's Foot diagram, needs Graphviz)
  python3 02-design/schema.py ddl     -> 03-sql/01-tao-bang.sql         (CREATE TABLE script, PostgreSQL)
  python3 02-design/schema.py         -> all three

Names follow the repo convention: English, snake_case. Types are PostgreSQL.
The mapping steps and the normalization proofs are in anh-xa-mang-a/b/c.md.
"""
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent


@dataclass
class Col:
    name: str
    type: str
    key: str = ""            # "PK", "FK", "PK, FK", "UQ" (candidate key)
    null: bool = False
    default: str = ""
    rule: str = ""
    ref: str = ""            # "table" this FK points to (its primary key)
    check: str = ""          # SQL CHECK expression on this column


@dataclass
class Table:
    name: str
    vi: str                  # entity / relationship it comes from
    area: str
    cols: list
    note: str = ""
    many: dict = field(default_factory=dict)  # FK column -> "one_many" when the referenced side participates totally
    checks: list = field(default_factory=list)   # table-level CHECK expressions
    indexes: list = field(default_factory=list)  # extra CREATE INDEX statements


ID = "INTEGER"
AUTO = "tự tăng (IDENTITY)"
MONEY = "NUMERIC(15,2)"
QTY = "NUMERIC(10,3)"

TABLES = [
    # ---------------- Area A: people, certificates, lab access (Hiếu)
    Table("person", "Người", "A", [
        Col("person_id", ID, "PK", default=AUTO, rule="Khóa thay thế"),
        Col("cccd", "CHAR(12)", "UQ", check="cccd ~ '^[0-9]{12}$'", rule="Số CCCD, 12 chữ số, duy nhất; mã hóa khi lưu (NFR-A02)"),
        Col("full_name", "VARCHAR(100)", rule="Họ tên"),
        Col("birth_date", "DATE", rule="Ngày sinh"),
        Col("email", "VARCHAR(255)", null=True, rule="Email"),
    ], note="Lớp cha của phân lớp chồng lấn, toàn phần"),
    Table("person_phone", "Người: số điện thoại (đa trị)", "A", [
        Col("person_id", ID, "PK, FK", ref="person"),
        Col("phone", "VARCHAR(15)", "PK", check="phone ~ '^[+]?[0-9]{8,14}$'", rule="Chỉ chữ số, có thể bắt đầu bằng +"),
    ]),
    Table("student", "Sinh viên", "A", [
        Col("person_id", ID, "PK, FK", ref="person", rule="Lớp con của Người"),
        Col("student_code", "VARCHAR(12)", "UQ", rule="Mã sinh viên"),
        Col("class_name", "VARCHAR(20)", rule="Lớp"),
        Col("major", "VARCHAR(100)", rule="Ngành"),
    ]),
    Table("lecturer", "Giảng viên", "A", [
        Col("person_id", ID, "PK, FK", ref="person", rule="Lớp con của Người"),
        Col("lecturer_code", "VARCHAR(12)", "UQ", rule="Mã giảng viên"),
        Col("academic_degree", "VARCHAR(30)", rule="Học vị"),
    ]),
    Table("staff", "Nhân viên", "A", [
        Col("person_id", ID, "PK, FK", ref="person", rule="Lớp con của Người"),
        Col("staff_code", "VARCHAR(12)", "UQ", rule="Mã nhân viên"),
        Col("position", "VARCHAR(30)", check="position IN ('kỹ thuật viên', 'quản lý lab')", rule="Chức vụ: 'kỹ thuật viên', 'quản lý lab'"),
    ]),
    Table("certificate", "Chứng chỉ", "A", [
        Col("certificate_no", "VARCHAR(20)", "PK", rule="Số chứng chỉ"),
        Col("person_id", ID, "FK", ref="person", rule="Người sở hữu (liên kết SỞ HỮU)"),
        Col("hazard_type_id", "VARCHAR(10)", "FK", ref="hazard_type", rule="Loại nguy hiểm được phép tiếp cận (CHO PHÉP TIẾP CẬN)"),
        Col("issued_on", "DATE", rule="Ngày cấp"),
        Col("expires_on", "DATE", rule="CHECK expires_on > issued_on (BR-A05)"),
    ], note="\"Còn hạn\" là thuộc tính dẫn xuất, không lưu",
       checks=["expires_on > issued_on"],
       indexes=["CREATE INDEX idx_certificate_person ON certificate (person_id, hazard_type_id);"]),
    Table("access_log", "Nhật ký ra vào (thực thể yếu)", "A", [
        Col("person_id", ID, "PK, FK", ref="person", rule="Chủ của thực thể yếu (CÓ LƯỢT VÀO)"),
        Col("entered_at", "TIMESTAMP", "PK", rule="Khóa riêng phần: thời điểm vào"),
        Col("lab_id", "VARCHAR(10)", "FK", ref="lab", rule="Phòng (liên kết TẠI)"),
        Col("exited_at", "TIMESTAMP", null=True, rule="CHECK exited_at > entered_at (BR-A01); trống = còn trong phòng"),
        Col("exit_mode", "VARCHAR(20)", null=True, check="exit_mode IN ('bình thường', 'quên đăng xuất')",
            rule="'bình thường' hoặc 'quên đăng xuất'; trống khi và chỉ khi exited_at trống (BR-A06)"),
    ], note="Một người không có hai lượt chưa ra cùng lúc (BR-A02): chỉ mục duy nhất trên person_id WHERE exited_at IS NULL",
       checks=["exited_at > entered_at", "(exited_at IS NULL) = (exit_mode IS NULL)"],
       indexes=["CREATE UNIQUE INDEX one_open_visit ON access_log (person_id) WHERE exited_at IS NULL;"]),

    # ---------------- Area B: funding, projects, equipment (Điệp)
    Table("sponsor", "Nhà tài trợ", "B", [
        Col("sponsor_id", ID, "PK", default=AUTO, rule="Mã nhà tài trợ"),
        Col("name", "VARCHAR(200)", rule="Tên"),
        Col("sponsor_kind", "VARCHAR(10)", check="sponsor_kind IN ('cơ quan', 'cá nhân')", rule="'cơ quan' hoặc 'cá nhân'"),
        Col("address", "VARCHAR(255)", null=True, rule="Địa chỉ"),
        Col("email", "VARCHAR(255)", null=True, rule="Email"),
        Col("phone", "VARCHAR(15)", null=True, rule="Số điện thoại"),
    ]),
    Table("project", "Dự án nghiên cứu", "B", [
        Col("project_id", ID, "PK", default=AUTO, rule="Mã dự án"),
        Col("title", "VARCHAR(255)", rule="Tên dự án"),
        Col("start_date", "DATE", rule="Ngày bắt đầu"),
        Col("end_date", "DATE", null=True, rule="CHECK end_date > start_date"),
        Col("planned_budget", MONEY, null=True, check="planned_budget >= 0", rule="Kinh phí dự kiến, CHECK >= 0"),
        Col("lead_lecturer_id", ID, "FK", ref="lecturer", rule="Giảng viên chủ nhiệm (CHỦ NHIỆM)"),
    ], checks=["end_date > start_date"]),
    Table("funding_grant", "Khoản tài trợ", "B", [
        Col("grant_id", ID, "PK", default=AUTO, rule="Mã tài trợ"),
        Col("project_id", ID, "FK", ref="project", rule="Dự án nhận (NHẬN, BR-B02)"),
        Col("sponsor_id", ID, "FK", ref="sponsor", rule="Nhà tài trợ cấp (CẤP, BR-B03)"),
        Col("amount", MONEY, check="amount > 0", rule="CHECK amount > 0 (BR-B01)"),
        Col("granted_on", "DATE", rule="Ngày tài trợ; nằm trong thời gian dự án (BR-B04, ứng dụng)"),
        Col("description", "VARCHAR(255)", null=True, rule="Nội dung tài trợ"),
    ], note="Tên bảng không dùng \"grant\" vì đó là từ khóa SQL"),
    Table("equipment", "Thiết bị", "B", [
        Col("equipment_id", ID, "PK", default=AUTO, rule="Mã thiết bị"),
        Col("name", "VARCHAR(200)", rule="Tên thiết bị"),
        Col("equipment_type", "VARCHAR(50)", rule="Loại thiết bị"),
        Col("serial_no", "VARCHAR(50)", "UQ", null=True, rule="Số serial"),
        Col("purchased_on", "DATE", null=True, rule="Ngày mua"),
        Col("purchase_price", MONEY, null=True, check="purchase_price >= 0", rule="Giá mua, CHECK >= 0"),
        Col("status", "VARCHAR(10)", default="'tốt'", check="status IN ('tốt', 'hỏng', 'thanh lý')", rule="'tốt', 'hỏng' hoặc 'thanh lý'"),
        Col("grant_id", ID, "FK", ref="funding_grant", null=True, rule="Khoản tài trợ đã mua (MUA BẰNG); trống = ngân sách trường"),
        Col("lab_id", "VARCHAR(10)", "FK", ref="lab", rule="Phòng đặt thiết bị (ĐẶT TẠI)"),
    ]),

    # ---------------- Area C: labs, chemicals, stock (Bươc)
    Table("lab", "Phòng lab", "C", [
        Col("lab_id", "VARCHAR(10)", "PK", rule="Mã phòng, ví dụ 'A2-301'"),
        Col("name", "VARCHAR(100)", rule="Tên phòng"),
        Col("building", "VARCHAR(20)", rule="Tòa nhà"),
        Col("floor", "SMALLINT", rule="Tầng"),
        Col("capacity", "SMALLINT", check="capacity > 0", rule="Sức chứa, CHECK capacity > 0"),
        Col("manager_id", ID, "FK", ref="staff", rule="Nhân viên phụ trách (PHỤ TRÁCH)"),
    ]),
    Table("hazard_type", "Loại nguy hiểm", "C", [
        Col("hazard_type_id", "VARCHAR(10)", "PK", rule="Mã loại nguy hiểm theo GHS, ví dụ 'GHS02'"),
        Col("name", "VARCHAR(100)", rule="Tên loại, ví dụ 'Dễ cháy'"),
        Col("severity_level", "SMALLINT", check="severity_level BETWEEN 1 AND 4", rule="CHECK severity_level BETWEEN 1 AND 4 (1 = cao nhất)"),
        Col("description", "VARCHAR(255)", null=True, rule="Mô tả"),
    ]),
    Table("lab_hazard", "PHÒNG CÓ NGUY CƠ (M:N)", "C", [
        Col("lab_id", "VARCHAR(10)", "PK, FK", ref="lab"),
        Col("hazard_type_id", "VARCHAR(10)", "PK, FK", ref="hazard_type"),
    ]),
    Table("chemical", "Hóa chất", "C", [
        Col("chemical_id", ID, "PK", default=AUTO, rule="Mã hóa chất"),
        Col("name", "VARCHAR(200)", rule="Tên hóa chất"),
        Col("formula", "VARCHAR(50)", null=True, rule="Công thức"),
        Col("cas_no", "VARCHAR(12)", "UQ", null=True, rule="Số CAS; hỗn hợp tự pha có thể không có"),
        Col("physical_state", "VARCHAR(5)", check="physical_state IN ('rắn', 'lỏng', 'khí')", rule="'rắn', 'lỏng' hoặc 'khí'"),
        Col("unit", "VARCHAR(10)", rule="Đơn vị tính (g, ml, …) cho lô và phiếu xuất"),
    ], note="Lớp cha của phân lớp một phần"),
    Table("hazardous_chemical", "Hóa chất nguy hiểm", "C", [
        Col("chemical_id", ID, "PK, FK", ref="chemical", rule="Lớp con của Hóa chất"),
        Col("un_number", "VARCHAR(6)", rule="Số UN, ví dụ 'UN1830'"),
        Col("storage_condition", "VARCHAR(255)", rule="Điều kiện bảo quản"),
        Col("max_issue_qty", QTY, check="max_issue_qty > 0", rule="Lượng xuất tối đa mỗi lần, CHECK > 0 (BR-C06)"),
    ]),
    Table("chemical_hazard", "HÓA CHẤT CÓ NGUY CƠ (M:N)", "C", [
        Col("chemical_id", ID, "PK, FK", ref="hazardous_chemical"),
        Col("hazard_type_id", "VARCHAR(10)", "PK, FK", ref="hazard_type"),
    ], many={"chemical_id": "one_many"}),
    Table("chemical_lot", "Lô hóa chất", "C", [
        Col("lot_id", ID, "PK", default=AUTO, rule="Mã lô"),
        Col("chemical_id", ID, "FK", ref="chemical", rule="Hóa chất của lô (CỦA)"),
        Col("lab_id", "VARCHAR(10)", "FK", ref="lab", rule="Phòng cất lô (CẤT TẠI)"),
        Col("received_on", "DATE", rule="Ngày nhập"),
        Col("expires_on", "DATE", rule="CHECK expires_on > received_on (BR-C01)"),
        Col("quantity_in", QTY, check="quantity_in > 0", rule="Số lượng nhập, CHECK > 0 (BR-C02)"),
    ], note="\"Số lượng còn lại\" là thuộc tính dẫn xuất, tính từ chemical_issue",
       checks=["expires_on > received_on"]),
    Table("chemical_issue", "Phiếu xuất hóa chất", "C", [
        Col("issue_no", ID, "PK", default=AUTO, rule="Số phiếu"),
        Col("lot_id", ID, "FK", ref="chemical_lot", rule="Lô xuất (XUẤT TỪ)"),
        Col("person_id", ID, "FK", ref="person", rule="Người nhận (LẤY)"),
        Col("project_id", ID, "FK", ref="project", null=True, rule="Dự án dùng (DÙNG CHO); trống = thực hành môn học"),
        Col("issued_at", "TIMESTAMP", default="CURRENT_TIMESTAMP", rule="Thời điểm xuất"),
        Col("quantity", QTY, check="quantity > 0", rule="CHECK quantity > 0 (BR-C02); BR-C03 đến BR-C06 kiểm tra bằng trigger"),
        Col("purpose", "VARCHAR(255)", null=True, rule="Mục đích"),
    ], note="Không sửa hay xóa sau khi lập (NFR-C02)",
       indexes=["CREATE INDEX idx_chemical_issue_lot ON chemical_issue (lot_id);"]),
]

BY_NAME = {t.name: t for t in TABLES}
AREA_NAME = {"A": "Mảng A – con người, chứng chỉ, ra vào lab",
             "B": "Mảng B – tài trợ, dự án, thiết bị",
             "C": "Mảng C – phòng lab, hóa chất, tồn kho"}


def check():
    for t in TABLES:
        assert any("PK" in c.key for c in t.cols), t.name
        for c in t.cols:
            if "FK" in c.key:
                assert c.ref in BY_NAME, (t.name, c.name, c.ref)
                pk = [p for p in BY_NAME[c.ref].cols if "PK" in p.key]
                assert len(pk) == 1 and pk[0].type == c.type, (t.name, c.name, "type differs from referenced key")


def dictionary():
    out = ["# Từ điển dữ liệu",
           "",
           "Sinh tự động từ `02-design/schema.py` (`python3 02-design/schema.py dict`). Sửa ở schema.py, không sửa file này.",
           "",
           f"{len(TABLES)} bảng. Cột theo ISO/IEC 11179 như giảng viên yêu cầu. Loại khóa: PK = khóa chính, "
           "FK = khóa ngoại, UQ = khóa ứng viên (UNIQUE).",
           ""]
    for area in "ABC":
        out += [f"## {AREA_NAME[area]}", ""]
        for t in (t for t in TABLES if t.area == area):
            out += [f"### `{t.name}` ({t.vi})", ""]
            if t.note:
                out += [t.note + ".", ""]
            out += ["| Tên thuộc tính | Kiểu dữ liệu | Loại khóa | Cho phép NULL? | Giá trị mặc định | Quy tắc nghiệp vụ / Ràng buộc |",
                    "|---|---|---|---|---|---|"]
            for c in t.cols:
                key = c.key + (f" → `{c.ref}`" if c.ref else "")
                out.append(f"| `{c.name}` | {c.type} | {key} | {'Có' if c.null else 'Không'} | {c.default} | {c.rule} |")
            out.append("")
    (HERE / "tu-dien-du-lieu.md").write_text("\n".join(out), encoding="utf-8")
    print("wrote 02-design/tu-dien-du-lieu.md")


def ddl():
    """CREATE TABLE script in foreign-key order (a referenced table is created before the tables that use it)."""
    order, seen = [], set()

    def visit(t):
        if t.name in seen:
            return
        seen.add(t.name)
        for c in t.cols:
            if c.ref:
                visit(BY_NAME[c.ref])
        order.append(t)

    for t in TABLES:
        visit(t)
    out = ["-- 01-tao-bang.sql: tạo 19 bảng của hệ thống (PostgreSQL 14+).",
           "-- Sinh tự động từ 02-design/schema.py (python3 02-design/schema.py ddl). Sửa ở schema.py, không sửa file này.",
           "-- Chạy: psql -d lab_assets -v ON_ERROR_STOP=1 -f 03-sql/01-tao-bang.sql",
           "",
           "SET client_min_messages = warning;  -- ẩn NOTICE \"does not exist, skipping\" ở lần chạy đầu",
           "DROP TABLE IF EXISTS " + ", ".join(t.name for t in reversed(order)) + " CASCADE;",
           ""]
    for t in order:
        lines = []
        for c in t.cols:
            d = f"    {c.name} {c.type}"
            if c.default == AUTO:
                d += " GENERATED ALWAYS AS IDENTITY"
            elif c.default:
                d += f" DEFAULT {c.default}"
            if not c.null:
                d += " NOT NULL"
            if c.check:
                d += f" CHECK ({c.check})"
            lines.append(d)
        pk = [c.name for c in t.cols if "PK" in c.key]
        lines.append(f"    PRIMARY KEY ({', '.join(pk)})")
        lines += [f"    UNIQUE ({c.name})" for c in t.cols if c.key == "UQ"]
        lines += [f"    FOREIGN KEY ({c.name}) REFERENCES {c.ref}" for c in t.cols if c.ref]
        lines += [f"    CHECK ({e})" for e in t.checks]
        out += [f"-- {t.vi} (mảng {t.area})", f"CREATE TABLE {t.name} (", ",\n".join(lines), ");"]
        out += t.indexes + [""]
    path = HERE.parent / "03-sql" / "01-tao-bang.sql"
    path.write_text("\n".join(out), encoding="utf-8")
    print("wrote 03-sql/01-tao-bang.sql")


def diagram():
    """Crow's Foot (IE) diagram: one box per table, one line per foreign key."""
    fill = {"A": "#dbeafe", "B": "#fef3c7", "C": "#dcfce7"}
    lines = ['digraph G {', '  graph [rankdir=LR, splines=ortho, nodesep=0.6, ranksep=1.4, fontname="Helvetica", '
             'label="Sơ đồ quan hệ, ký hiệu IE Crow\'s Foot. PK = khóa chính, FK = khóa ngoại, UQ = duy nhất. '
             'Màu: xanh dương = mảng A, vàng = mảng B, xanh lá = mảng C.", labelloc=b, fontsize=16];',
             '  node [shape=plain, fontname="Helvetica", fontsize=13];',
             '  edge [dir=both, penwidth=1.3, arrowsize=1.3];']
    for t in TABLES:
        rows = "".join(
            f'<TR><TD ALIGN="LEFT">{"<U>" + c.name + "</U>" if "PK" in c.key else c.name}</TD>'
            f'<TD ALIGN="LEFT"><FONT COLOR="#555555">{c.type}</FONT></TD>'
            f'<TD ALIGN="LEFT">{c.key}</TD></TR>' for c in t.cols)
        lines.append(f'  "{t.name}" [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="4">'
                     f'<TR><TD COLSPAN="3" BGCOLOR="{fill[t.area]}"><B>{t.name}</B></TD></TR>{rows}</TABLE>>];')
    for t in TABLES:
        for c in t.cols:
            if "FK" in c.key:
                parent_end = "teeodot" if c.null else "teetee"          # zero-or-one / exactly one
                child_end = "crowtee" if t.many.get(c.name) == "one_many" else "crowodot"  # one-or-many / zero-or-many
                if [k.name for k in t.cols if "PK" in k.key] == [c.name]:
                    child_end = "teeodot"                                   # subclass table: 1:1 with its superclass
                lines.append(f'  "{t.name}" -> "{c.ref}" [arrowtail={child_end}, arrowhead={parent_end}];')
    lines.append("}")
    dot = HERE / "phu-luc-anh-xa.dot"
    dot.write_text("\n".join(lines) + "\n", encoding="utf-8")
    subprocess.run(["dot", "-Tpng", "-Gdpi=170", str(dot), "-o", str(HERE / "phu-luc-anh-xa.png")], check=True)
    print("wrote 02-design/phu-luc-anh-xa.dot and .png")


if __name__ == "__main__":
    check()
    what = sys.argv[1:] or ["dict", "diagram", "ddl"]
    if "dict" in what:
        dictionary()
    if "diagram" in what:
        diagram()
    if "ddl" in what:
        ddl()

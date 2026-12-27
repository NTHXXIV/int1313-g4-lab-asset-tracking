#!/usr/bin/env python3
"""Build the group report (.docx) from report/noi-dung.md, reusing the template's own XML.

  python3 report/build_report.py            # -> report/G4_Bao-cao_<version>.docx

The template (00-course-docs/INT1313_TX_mẫu Báo cáo Đồ án Môn học.docx) is only read.
Every new paragraph is a copy of the template placeholder it replaces ("Giới thiệu phần 1.",
"Nội dung phần 1.1.", the summary paragraph, "[1] Tài liệu tham khảo 1", ...), so font, size,
indent and alignment stay the template's. No new styles. The only additions are one picture
per "![caption](path)" line, *italic* runs in references (the template's [4] already uses an
italic title), and the data dictionary tables of section 3, which the lecturer's documentation
standard requires (one table per database table, ISO/IEC 11179 columns).

noi-dung.md
  front matter: title, members ("Name | email ; ..."), date (may be empty), version
  "@@ <key>" starts a section; keys: tom-tat, 1, 1.1, 1.2, 2, 2.1, tai-lieu
  each non-empty line = one paragraph; an empty line = one empty paragraph
  lines starting with "<!--" are skipped
  "%% tu-dien" inserts the data dictionary from 02-design/schema.py (a title line + a table per table)
After building, the script checks that every paragraph's formatting exists in the template.
"""
import copy
import re
import struct
import sys
import zipfile
from pathlib import Path

from lxml import etree

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "00-course-docs" / "INT1313_TX_mẫu Báo cáo Đồ án Môn học.docx"
CONTENT = ROOT / "report" / "noi-dung.md"
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS = {"w": W}
q = lambda tag: f"{{{W}}}{tag}"
TEXT_WIDTH_IN = (12240 - 2 * 1440) / 1440      # Letter, 1 inch margins (template sectPr)
PLACEHOLDER = {                                 # section key -> template placeholder text
    "1": "Giới thiệu phần 1.", "1.1": "Nội dung phần 1.1.", "1.2": "Nội dung phần 1.2.",
    "2": "Giới thiệu phần 2.", "2.1": "Nội dung phần 2.1.",
    "2.2": "Nội dung phần 2.2.", "2.3": "Nội dung phần 2.3.", "3": "Giới thiệu phần 3",
    "4": "Giới thiệu phần 4.", "4.1": "Nội dung phần 4.1.", "4.2": "Nội dung phần 4.2.",
    "5": "Giới thiệu phần 5.", "5.1": "Nội dung phần 5.1.", "5.2": "Nội dung phần 5.2.",
}
HINT_AFTER = {                                  # template guidance lines removed once a section is filled
    "1": ["(– tham khảo tài liệu tiêu chuẩn ISO/IEC/IEEE 29148)"],
    "2": ["(– tham khảo tài liệu tiêu chuẩn ISO/IEC 19505 / IE Standards)"],
    "2.1": ["(– Mô tả chi tiết, kèm các sơ đồ ER/EER)"],
    "2.2": ["(– Chuyển đổi lược đồ ER/EER thành lược đồ quan hệ)"],
    "2.3": ["(– Chứng minh mức độ đạt chuẩn 1NF →  3NF/BCNF cho các lược đồ quan hệ)"],
    "3": [" [Cung cấp chi tiết siêu dữ liệu mô tả cấu trúc các bảng và các thuộc tính]",
          "– tham khảo tài liệu ISO/IEC 11179)"],
    "4.2": ["(Advanced Queries & Performance Test Cases)"],
}
HINT_BEFORE = {                                 # guidance lines that sit just above the placeholder
    "5.1": "(Mô tả các bài kiểm tra và cách thực hiện cho thấy các ràng buộc đã ngăn chặn được thao tác chèn dữ liệu không hợp lệ)",
    "5.2": "(Role-Based Access Control (RBAC) – các lệnh GRANT/REVOKE)",
}


def text(p):
    return "".join(t.text or "" for t in p.iter(q("t")))


def parse(md):
    fm = re.match(r"---\n(.*?)\n---\n", md, re.S)
    meta = {k.strip(): v.strip() for k, v in (l.split(":", 1) for l in fm.group(1).splitlines() if ":" in l)}
    sections, key = {}, None
    for line in md[fm.end():].splitlines():
        if line.startswith("<!--") or (key is None and not line.startswith("@@")):
            continue
        if line.startswith("@@ "):
            key = line[3:].strip()
            sections[key] = []
        else:
            sections[key].append(line.strip())
    for k in sections:                           # drop blank lines at both ends
        while sections[k] and not sections[k][-1]:
            sections[k].pop()
        while sections[k] and not sections[k][0]:
            sections[k].pop(0)
    return meta, sections


class Builder:
    def __init__(self):
        z = zipfile.ZipFile(TEMPLATE)
        self.parts = {n: z.read(n) for n in z.namelist() if not n.endswith("/")}
        self.root = etree.fromstring(self.parts["word/document.xml"])
        self.body = self.root.find("w:body", NS)
        self.rels = etree.fromstring(self.parts["word/_rels/document.xml.rels"])
        self.ctypes = etree.fromstring(self.parts["[Content_Types].xml"])
        self.images = 0

    def find(self, startswith):
        for p in self.body.iter(q("p")):
            if text(p).startswith(startswith):
                return p
        sys.exit(f"template paragraph not found: {startswith!r}")

    # ---------- paragraphs cloned from a template paragraph ----------
    def clone(self, proto, line, italic_rpr=None):
        p = copy.deepcopy(proto)
        rpr = copy.deepcopy(proto.find("w:r/w:rPr", NS))
        for r in p.findall("w:r", NS):
            p.remove(r)
        for k, part in enumerate(re.split(r"\*", line) if italic_rpr is not None else [line]):
            if part:
                p.append(self.run(part, italic_rpr if k % 2 else rpr))
        return p

    def run(self, s, rpr):
        r = etree.Element(q("r"))
        r.append(copy.deepcopy(rpr))
        t = etree.SubElement(r, q("t"))
        t.text = s
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        return r

    def picture(self, proto, path, indent_in):
        data = Path(path).read_bytes()
        wpx, hpx = struct.unpack(">II", data[16:24])
        w_in = TEXT_WIDTH_IN - indent_in
        cx, cy = int(w_in * 914400), int(w_in * hpx / wpx * 914400)
        self.images += 1
        n = self.images
        name, rid = f"image{n}.png", f"rIdImg{n}"
        self.parts[f"word/media/{name}"] = data
        rel = etree.SubElement(self.rels, "{http://schemas.openxmlformats.org/package/2006/relationships}Relationship")
        rel.set("Id", rid)
        rel.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image")
        rel.set("Target", f"media/{name}")
        drawing = etree.fromstring(f'''<w:drawing xmlns:w="{W}" xmlns:r="{R}"
 xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
 xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
 xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">
<wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/>
<wp:effectExtent l="0" t="0" r="0" b="0"/><wp:docPr id="{1000 + n}" name="Picture {n}"/>
<wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr>
<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">
<pic:pic><pic:nvPicPr><pic:cNvPr id="{1000 + n}" name="{name}"/><pic:cNvPicPr/></pic:nvPicPr>
<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>
<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>
</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing>''')
        p = self.clone(proto, "")
        r = self.run("", proto.find("w:r/w:rPr", NS))
        r.remove(r.find("w:t", NS))
        r.append(drawing)
        p.append(r)
        return p

    def table(self, proto, rows, indent_in):
        """A plain bordered table; every cell paragraph is the template paragraph without its indent."""
        width = int((TEXT_WIDTH_IN - indent_in) * 1440)
        # each column fits its longest word (12 pt Times New Roman, in dxa); the spare width goes to the
        # columns with long text, in proportion to how much they would need on one line
        span = lambda t: sum(175 if ch.isupper() else 140 if ch in "_()0123456789" else 120 for ch in t) + 300
        ncol = len(rows[0])
        minw = [max(span(w) for r in rows for w in (r[c].split() or [""])) for c in range(ncol)]
        want = [max(span(r[c]) for r in rows) for c in range(ncol)]
        spare = width - sum(minw)
        extra = [max(w - m, 0) for w, m in zip(want, minw)]
        widths = [int(m + spare * e / (sum(extra) or 1)) for m, e in zip(minw, extra)] if spare > 0 \
            else [int(width * m / sum(minw)) for m in minw]
        tbl = etree.Element(q("tbl"))
        pr = etree.SubElement(tbl, q("tblPr"))
        for tag, attrs in (("tblW", {"w": str(width), "type": "dxa"}),
                           ("tblInd", {"w": str(int(indent_in * 1440)), "type": "dxa"})):
            el = etree.SubElement(pr, q(tag))
            for k, v in attrs.items():
                el.set(q(k), v)
        borders = etree.SubElement(pr, q("tblBorders"))
        for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
            b = etree.SubElement(borders, q(side))
            for k, v in (("val", "single"), ("sz", "4"), ("space", "0"), ("color", "auto")):
                b.set(q(k), v)
        etree.SubElement(pr, q("tblLayout")).set(q("type"), "fixed")
        grid = etree.SubElement(tbl, q("tblGrid"))
        for w in widths:
            etree.SubElement(grid, q("gridCol")).set(q("w"), str(w))
        cell_proto = copy.deepcopy(proto)
        ppr = cell_proto.find("w:pPr", NS)
        for tag in ("ind", "jc"):
            el = ppr.find(f"w:{tag}", NS)
            if el is not None:
                ppr.remove(el)
        for k, row in enumerate(rows):
            tr = etree.SubElement(tbl, q("tr"))
            if k == 0:
                etree.SubElement(etree.SubElement(tr, q("trPr")), q("tblHeader"))
            for c, cell in enumerate(row):
                tc = etree.SubElement(tr, q("tc"))
                tcw = etree.SubElement(etree.SubElement(tc, q("tcPr")), q("tcW"))
                tcw.set(q("w"), str(widths[c])), tcw.set(q("type"), "dxa")
                tc.append(self.clone(cell_proto, cell))
        return tbl

    def dictionary(self, proto, indent_in):
        sys.path.insert(0, str(ROOT / "02-design"))
        from schema import TABLES
        area = {"A": "mảng A", "B": "mảng B", "C": "mảng C"}
        head = ["Tên thuộc tính", "Kiểu dữ liệu", "Loại khóa", "Cho phép NULL?", "Giá trị mặc định",
                "Quy tắc nghiệp vụ / Ràng buộc"]
        out = []
        for t in TABLES:
            note = f" {t.note}." if t.note else ""
            out.append(self.clone(proto, f"Bảng {t.name} ({t.vi}, {area[t.area]}).{note}"))
            shown = {"tự tăng (IDENTITY)": "tự tăng", "CURRENT_TIMESTAMP": "thời điểm hiện tại"}
            rows = [head] + [[c.name, c.type, c.key + (f" → {c.ref}" if c.ref else ""), "Có" if c.null else "Không",
                              shown.get(c.default, c.default), c.rule] for c in t.cols]
            out.append(self.table(proto, rows, indent_in))
            out.append(self.clone(proto, ""))
        return out[:-1]

    def fill(self, proto, lines, italic=False):
        """Replace `proto` with one cloned paragraph per line; returns the last inserted element."""
        ital = None
        if italic:
            ital = copy.deepcopy(proto.find("w:r/w:rPr", NS))
            lang = ital.find("w:lang", NS)
            for tag in ("i", "iCs"):
                (lang.addprevious(etree.Element(q(tag))) if lang is not None else ital.append(etree.Element(q(tag))))
        ind = proto.find("w:pPr/w:ind", NS)
        indent_in = int(ind.get(q("left"), "0")) / 1440 if ind is not None else 0
        anchor = proto
        for line in lines:
            m = re.fullmatch(r"!\[(.*)\]\((.+)\)", line)
            if line == "%% tu-dien":
                new = self.dictionary(proto, indent_in)
            elif m:
                new = [self.picture(proto, CONTENT.parent / m.group(2), indent_in), self.clone(proto, m.group(1))]
            else:
                new = [self.clone(proto, line, ital)]
            for e in new:
                anchor.addnext(e)
                anchor = e
        self.body.remove(proto)
        return anchor

    # ---------- cover ----------
    def cover(self, meta):
        title = self.find("<Mã đồ án và tên đồ án>")
        rs = title.findall("w:r", NS)
        rs[0].find("w:t", NS).text = meta["title"]
        for r in rs[1:]:
            title.remove(r)
        self.body.remove(self.find("(ví dụ: #1."))
        members = [m.split("|") for m in meta["members"].split(";")]
        segs = [f"{members[0][0].strip()} ({members[0][1].strip()}"] + \
               [f"), {n.strip()} ({e.strip()}" for n, e in members[1:]] + [")"]
        p = self.find("<Họ tên thành viên 1>")
        ts = [r.find("w:t", NS) for r in p.findall("w:r", NS) if r.find("w:t", NS) is not None]
        assert len(ts) == len(segs), (len(ts), len(segs))
        for t, s in zip(ts, segs):
            t.text = s
            t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        for start, value in (("Ngày nộp:", f"Ngày nộp: {meta['date']}".rstrip()),
                             ("Phiên bản:", f"Phiên bản: {meta['version']}")):
            p = self.find(start)
            rs = p.findall("w:r", NS)
            rs[0].find("w:t", NS).text = value
            for r in rs[1:]:
                p.remove(r)

    def build(self, out):
        meta, sections = parse(CONTENT.read_text(encoding="utf-8"))
        self.cover(meta)
        if "tom-tat" in sections:
            self.fill(self.find("Nhóm tóm tắt nội dung tài liệu"), sections["tom-tat"])
        for key, placeholder in PLACEHOLDER.items():
            if key in sections:
                proto = self.find(placeholder)
                if key in HINT_BEFORE:
                    hint = proto.getprevious()
                    assert text(hint) == HINT_BEFORE[key], text(hint)
                    self.body.remove(hint)
                last = self.fill(proto, sections[key])
                for expected in HINT_AFTER.get(key, []):
                    hint = last.getnext()
                    assert text(hint) == expected, text(hint)
                    self.body.remove(hint)
        if "tai-lieu" in sections:
            refs = [p for p in self.body.iter(q("p")) if re.match(r"\[\d\] (Tài liệu tham khảo \d|…)$", text(p))]
            for p in refs[1:]:
                self.body.remove(p)
            self.fill(refs[0], [f"[{k}] {l}" for k, l in enumerate(sections["tai-lieu"], 1)], italic=True)
            four = self.find("[4] Victoria University")
            first = four.find("w:r/w:t", NS)
            first.text = first.text.replace("[4]", f"[{len(sections['tai-lieu']) + 1}]")
        if self.images and not any(d.get("Extension") == "png" for d in self.ctypes):
            d = etree.SubElement(self.ctypes, "{http://schemas.openxmlformats.org/package/2006/content-types}Default")
            d.set("Extension", "png"), d.set("ContentType", "image/png")
        self.parts["word/document.xml"] = etree.tostring(self.root, xml_declaration=True, encoding="UTF-8", standalone=True)
        self.parts["word/_rels/document.xml.rels"] = etree.tostring(self.rels, xml_declaration=True, encoding="UTF-8", standalone=True)
        self.parts["[Content_Types].xml"] = etree.tostring(self.ctypes, xml_declaration=True, encoding="UTF-8", standalone=True)
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            for name in ["[Content_Types].xml"] + [n for n in self.parts if n != "[Content_Types].xml"]:
                z.writestr(name, self.parts[name])
        return out


def signature(p):
    """Paragraph + run formatting, ignoring revision ids, text and pictures."""
    ppr = p.find("w:pPr", NS)
    sig = [etree.tostring(ppr) if ppr is not None else b""]
    sig += sorted({etree.tostring(r.find("w:rPr", NS)) for r in p.findall("w:r", NS) if r.find("w:rPr", NS) is not None})
    return tuple(re.sub(rb' w:rsid\w*="[^"]*"', b"", s) for s in sig)


def check(out):
    """Every paragraph's formatting must already exist in the template; every heading must remain."""
    tmpl = etree.fromstring(zipfile.ZipFile(TEMPLATE).read("word/document.xml"))
    outx = etree.fromstring(zipfile.ZipFile(out).read("word/document.xml"))
    known = {signature(p) for p in tmpl.iter(q("p"))}
    known_ppr = {s[0] for s in known}
    known_rpr = {r for s in known for r in s[1:]}
    in_table = lambda p: any(a.tag == q("tc") for a in p.iterancestors())
    bad = [text(p)[:60] for p in outx.iter(q("p")) if not in_table(p)
           and (signature(p)[0] not in known_ppr or not set(signature(p)[1:]) <= known_rpr)]
    heads = [text(p) for p in tmpl.iter(q("p")) if re.match(r"\s*(\d\.(\d )?|Tài liệu tham khảo|Giới thiệu tóm tắt)", text(p))]
    outt = {text(p) for p in outx.iter(q("p"))}
    missing = [h for h in heads if h not in outt]
    print(f"format check: {len(bad)} paragraph(s) with formatting not in the template; {len(missing)} heading(s) missing")
    for b in bad[:10]:
        print("  format:", b)
    for m in missing:
        print("  missing heading:", m)
    return not bad and not missing


if __name__ == "__main__":
    meta, _ = parse(CONTENT.read_text(encoding="utf-8"))
    out = ROOT / "report" / f"G4_Bao-cao_{meta['version']}.docx"
    Builder().build(out)
    print(f"wrote {out.relative_to(ROOT)}")
    sys.exit(0 if check(out) else 1)

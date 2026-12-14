#!/usr/bin/env python3
"""EER diagram of the whole system (Elmasri notation), built from the three area files in
01-requirements/ (scope trimmed on 13/12: 16 entities).
Run: python3 02-design/make_eer.py  ->  02-design/eer-v2.dot + eer-v2.png
(eer.drawio / eer.png are Điệp's first version, drawn for the earlier 22-entity scope.)
Needs Graphviz (brew install graphviz / apt install graphviz).

Only key attributes are drawn; the full attribute lists live in the area files and the report.
Entities sit on a grid (GRID, found by a small crossing-minimizing search);
each relationship diamond sits halfway between its two entities unless MID moves it.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from chen import ER  # noqa: E402

S = 3.0  # inches per grid step
GRID = {  # entity (or specialization circle "o:" + superclass) -> grid position (x, y)
    "CHỨNG CHỈ": (2, 4),
    "LOẠI NGUY HIỂM": (5, 4),
    "NGƯỜI": (0, 3),
    "NHÂN VIÊN": (1, 3),
    "PHÒNG LAB": (4, 3),
    "o:NGƯỜI": (0, 2),
    "GIẢNG VIÊN": (1, 2),
    "LÔ HÓA CHẤT": (3, 2),
    "HÓA CHẤT NGUY HIỂM": (6, 2),
    "SINH VIÊN": (0, 1),
    "DỰ ÁN": (3, 1),
    "NHẬT KÝ RA VÀO": (4, 1),
    "HÓA CHẤT": (5, 1),
    "THIẾT BỊ": (6, 1),
    "PHIẾU XUẤT": (1, 0),
    "NHÀ TÀI TRỢ": (3, 0),
    "KHOẢN TÀI TRỢ": (5, 0)
}
ATTR = {  # attribute name -> grid position, when the automatic spot is too tight
    "Thời điểm vào": (4, 0.72),
    "Mã hóa chất": (5, 0.72),
}
MID = {  # relationship id -> grid position, to move a diamond off the midpoint
    "c.cua": (4.42, 1.45),   # off the TẠI line
    "b.nhan": (4.2, 0.3),    # leave room for the keys under NHẬT KÝ RA VÀO
}


def build():
    d = ER("eer", pinned=True, labelloc="b", fontsize="16",
           label="Chỉ vẽ thuộc tính khóa. Thuộc tính đầy đủ của từng thực thể ở mục 5 của ba file mảng (và bảng thực thể trong báo cáo).")
    P = {k: (x * S, y * S) for k, (x, y) in GRID.items()}
    segs = []  # drawn lines, used to place attributes where there is room

    for name in GRID:
        if ":" not in name:
            d.entity(name, weak=(name == "NHẬT KÝ RA VÀO"), pos=P[name])

    def R(nid, label, *ends, identifying=False):
        a, b = P[ends[0][0]], P[ends[1][0]]
        pos = tuple(c * S for c in MID[nid]) if nid in MID else ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        d.rel(label, *ends, identifying=identifying, nid=nid, pos=pos)
        P[nid] = pos
        segs.extend([(pos, a), (pos, b)])

    def spec(sup, subs, kind="", total=False):
        if kind:
            c = P[f"{kind}:{sup}"]
            d.spec(sup, subs, kind, total=total, pos=c, nid=f"{kind}:{sup}")
            segs.append((P[sup], c))
            segs.extend((c, P[s]) for s in subs)
        else:
            d.spec(sup, subs)
            segs.extend((P[sup], P[s]) for s in subs)

    def size(nid):
        """Rough half-width / half-height (inches) of a node, to keep attributes off other shapes."""
        label = nid.split(".")[-1]
        if nid in GRID and ":" in nid:
            return 0.21, 0.21
        if nid in GRID:
            return len(nid) * 0.062 + 0.2, 0.27
        if nid in attrs:
            return len(label) * 0.055 + 0.15, 0.2
        return 0.85, 0.37  # diamond

    def clearance(p, hw, hh, owner):
        """Distance from a box at p to the nearest drawn line or other node (0 when touching)."""
        best = 9
        ox, oy = P[owner]
        w, h = size(owner)
        for a, b in segs:
            for t in range(25):
                q = (a[0] + (b[0] - a[0]) * t / 24, a[1] + (b[1] - a[1]) * t / 24)
                if abs(q[0] - ox) < w + 0.1 and abs(q[1] - oy) < h + 0.1:
                    continue  # the owner's own lines start inside its box
                best = min(best, math.hypot(max(abs(q[0] - p[0]) - hw, 0), max(abs(q[1] - p[1]) - hh, 0)))
        for k, q in P.items():
            if k == owner:
                continue
            w, h = size(k)
            best = min(best, math.hypot(max(abs(q[0] - p[0]) - hw - w, 0), max(abs(q[1] - p[1]) - hh - h, 0)))
        return best

    attrs = set()

    def K(owner, name, kind="key"):
        ox, oy = P[owner]
        w, h = size(owner)
        aw, ah = len(name) * 0.055 + 0.15, 0.2
        cands = [(0, h + ah + 0.25), (0, -(h + ah + 0.25)), (w + aw + 0.2, 0), (-(w + aw + 0.2), 0)]
        cands += [(sx * (w * 0.7), sy * (h + ah + 0.3)) for sx in (1, -1) for sy in (1, -1)]
        cands += [(sx * (w + aw + 0.1), sy * (h + ah + 0.2)) for sx in (1, -1) for sy in (1, -1)]
        if name in ATTR:
            pos = tuple(c * S for c in ATTR[name])
        else:
            pos = max(((ox + dx, oy + dy) for dx, dy in cands), key=lambda q: clearance(q, aw, ah, owner))
        nid = d.attr(owner, name, kind, pos=(round(pos[0], 3), round(pos[1], 3)))
        attrs.add(nid)
        P[nid] = pos
        segs.append((P[owner], pos))

    spec("NGƯỜI", ["SINH VIÊN", "GIẢNG VIÊN", "NHÂN VIÊN"], "o", total=True)
    spec("HÓA CHẤT", ["HÓA CHẤT NGUY HIỂM"])

    T = True
    # Area A: people, certificates, lab access (Hiếu)
    R("a.sohuu", "SỞ HỮU", ("NGƯỜI", "1"), ("CHỨNG CHỈ", "N", T))
    R("a.chophep", "CHO PHÉP\\nTIẾP CẬN", ("CHỨNG CHỈ", "N", T), ("LOẠI NGUY HIỂM", "1"))
    R("a.coluotvao", "CÓ LƯỢT VÀO", ("NGƯỜI", "1"), ("NHẬT KÝ RA VÀO", "N", T), identifying=True)
    R("a.tai", "TẠI", ("NHẬT KÝ RA VÀO", "N", T), ("PHÒNG LAB", "1"))
    # Area B: funding, projects, equipment (Điệp). The derived M:N "tài trợ" is not drawn.
    R("b.nhan", "NHẬN", ("DỰ ÁN", "1"), ("KHOẢN TÀI TRỢ", "N", T))
    R("b.cap", "CẤP", ("NHÀ TÀI TRỢ", "1"), ("KHOẢN TÀI TRỢ", "N", T))
    R("b.muabang", "MUA BẰNG", ("THIẾT BỊ", "N"), ("KHOẢN TÀI TRỢ", "1"))
    R("b.dattai", "ĐẶT TẠI", ("THIẾT BỊ", "N", T), ("PHÒNG LAB", "1"))
    R("b.chunhiem", "CHỦ NHIỆM", ("GIẢNG VIÊN", "1"), ("DỰ ÁN", "N", T))
    # Area C: labs, chemicals, stock (Bươc)
    R("c.phutrach", "PHỤ TRÁCH", ("NHÂN VIÊN", "1"), ("PHÒNG LAB", "N", T))
    R("c.phongnguyco", "PHÒNG CÓ\\nNGUY CƠ", ("PHÒNG LAB", "M"), ("LOẠI NGUY HIỂM", "N"))
    R("c.hcnguyco", "HÓA CHẤT\\nCÓ NGUY CƠ", ("HÓA CHẤT NGUY HIỂM", "M", T), ("LOẠI NGUY HIỂM", "N"))
    R("c.cua", "CỦA", ("LÔ HÓA CHẤT", "N", T), ("HÓA CHẤT", "1"))
    R("c.cattai", "CẤT TẠI", ("LÔ HÓA CHẤT", "N", T), ("PHÒNG LAB", "1"))
    R("c.xuattu", "XUẤT TỪ", ("PHIẾU XUẤT", "N", T), ("LÔ HÓA CHẤT", "1"))
    R("c.lay", "LẤY", ("NGƯỜI", "1"), ("PHIẾU XUẤT", "N", T))
    R("c.dungcho", "DÙNG CHO", ("PHIẾU XUẤT", "N"), ("DỰ ÁN", "1"))

    # Key attributes (subclasses inherit the superclass key)
    for owner, key in (("NGƯỜI", "Số CCCD"), ("CHỨNG CHỈ", "Số chứng chỉ"), ("NHÀ TÀI TRỢ", "Mã nhà tài trợ"),
                       ("DỰ ÁN", "Mã dự án"), ("KHOẢN TÀI TRỢ", "Mã tài trợ"), ("THIẾT BỊ", "Mã thiết bị"),
                       ("PHÒNG LAB", "Mã phòng"), ("LOẠI NGUY HIỂM", "Mã loại nguy hiểm"), ("HÓA CHẤT", "Mã hóa chất"),
                       ("LÔ HÓA CHẤT", "Mã lô"), ("PHIẾU XUẤT", "Số phiếu")):
        K(owner, key)
    K("NHẬT KÝ RA VÀO", "Thời điểm vào", "partial")
    return d


def _segdist(p, a, b):
    (px, py), (ax, ay), (bx, by) = p, a, b
    dx, dy = bx - ax, by - ay
    t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy or 1)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def _angdiff(a, b):
    return abs((a - b + 180) % 360 - 180)


if __name__ == "__main__":
    print(build().render(HERE / "eer-v2"))

"""Draw ER diagrams in Chen notation (the textbook's notation) with Graphviz.

    from chen import ER
    d = ER("3.32")
    d.entity("CUSTOMER")
    d.attr("CUSTOMER", "Cno", "key")
    d.attr("CUSTOMER", "Name"); d.attr("CUSTOMER.Name", "Fname")     # composite: attach to attribute
    d.rel("PLACES", ("CUSTOMER", "1"), ("ORDER", "N", True))          # True = total participation
    d.render("diagrams/3.32")                                         # writes 3.32.dot and 3.32.png

Notation: entity = box, weak entity = double box, relationship = diamond,
identifying relationship = double diamond, key = underlined, partial key = dashed underline,
multivalued = double ellipse, derived = dashed ellipse, total participation = double line.
pos=(x, y) pins a node (inches) when the automatic layout is messy. With ER(..., pinned=True)
every node gets a position and lines are straight; attr(..., angle=deg) places an attribute
around its (pinned) owner, like the book's figures.
"""
import math
import subprocess
from pathlib import Path

FONT = "Helvetica"
FILL = "#e8e8e8"


def _esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class ER:
    def __init__(self, name, engine="neato", size=None, minmax=False, pinned=False, **graph_attrs):
        """minmax=True puts (min,max) labels next to the entity, like the book does."""
        self.name, self.engine, self.minmax = name, engine, minmax
        self.nodes, self.edges, self.pos = [], [], {}
        self.graph = {"overlap": "false", "splines": "true", "sep": "+6", "esep": "+3",
                      "fontname": FONT, "pad": "0.15", "outputorder": "edgesfirst"}
        if pinned:
            self.graph.update(overlap="true", splines="false")
        if size:
            self.graph["size"] = size
        self.graph.update(graph_attrs)

    def _node(self, nid, label, pos=None, **a):
        a.setdefault("fontname", FONT)
        a.setdefault("fontsize", "15")
        if pos:
            a["pos"] = f"{pos[0]},{pos[1]}!"
            self.pos[nid] = pos
        attrs = " ".join(f'{k}="{v}"' for k, v in a.items() if k != "html")
        lab = f"label=<{label}>" if a.get("html") else f'label="{label}"'
        self.nodes.append(f'"{nid}" [{lab} {attrs}];')
        return nid

    def entity(self, name, weak=False, pos=None):
        return self._node(name, name, pos, shape="box", style="filled", fillcolor=FILL,
                          peripheries="2" if weak else "1", margin="0.12,0.06")

    def attr(self, owner, name, kind="", pos=None, length=0.65, angle=None, r=0.75):
        """kind: '' | key | partial | multi | derived. Owner may be an entity, relationship or attribute id.
        angle (degrees, 0 = right, 90 = up) and r (inches) place it around a pinned owner."""
        nid = f"{owner}.{name}"
        if angle is not None:
            ox, oy = self.pos[owner]
            pos = (round(ox + r * math.cos(math.radians(angle)), 3), round(oy + r * math.sin(math.radians(angle)), 3))
        label, html, a = _esc(name), False, {}
        if kind == "key":
            label, html = f"<U>{_esc(name)}</U>", True
        elif kind == "partial":
            label, html = (f'<TABLE BORDER="0" CELLBORDER="1" CELLSPACING="0" CELLPADDING="1">'
                           f'<TR><TD SIDES="B" STYLE="dashed">{_esc(name)}</TD></TR></TABLE>'), True
        elif kind == "multi":
            a["peripheries"] = "2"
        elif kind == "derived":
            a["style"] = "dashed"
        self._node(nid, label, pos, shape="ellipse", html=html, margin="0.04,0.02", height="0.4", **a)
        self.edges.append(f'"{owner}" -- "{nid}" [len={length}];')
        return nid

    def rel(self, name, *ends, identifying=False, pos=None, length=1.15, nid=None):
        """ends: (entity, label) or (entity, label, total) or (entity, label, total, role)."""
        nid = nid or name
        self._node(nid, name.replace("_", "_\\n") if len(name) > 11 else name, pos, shape="diamond",
                   style="filled", fillcolor=FILL, peripheries="2" if identifying else "1",
                   margin="0.02,0.02", height="0.7")
        for end in ends:
            ent, lab = end[0], end[1]
            total = len(end) > 2 and end[2]
            role = end[3] if len(end) > 3 else ""
            text = f"{lab}\\n{role}" if role else lab
            color = "black:invis:black" if total else "black"
            where = (f'headlabel="{text}" labeldistance="2.3" labelangle="25"' if self.minmax
                     else f'label="{text}"')
            self.edges.append(f'"{nid}" -- "{ent}" [len={length} color="{color}" {where} '
                              f'fontname="{FONT}" fontsize="14"];')
        return nid

    def edge(self, a, b, **attrs):
        attrs = " ".join(f'{k}="{v}"' for k, v in attrs.items())
        self.edges.append(f'"{a}" -- "{b}" [{attrs}];')

    def raw(self, line):
        self.nodes.append(line)

    def dot(self):
        g = " ".join(f'{k}="{v}"' for k, v in self.graph.items())
        return "graph G {\n  graph [" + g + "];\n  " + "\n  ".join(self.nodes + self.edges) + "\n}\n"

    def render(self, out_base, dpi=200):
        out = Path(out_base)                      # "diagrams/3.32": keep ".32", don't treat it as a suffix
        out.parent.mkdir(parents=True, exist_ok=True)
        dot, png = out.parent / f"{out.name}.dot", out.parent / f"{out.name}.png"
        dot.write_text(self.dot())
        subprocess.run([self.engine, "-Tpng", f"-Gdpi={dpi}", str(dot), "-o", str(png)], check=True)
        return png

    def spec(self, sup, subs, kind="", total=False, pos=None, nid=None, length=0.9):
        """EER specialization (Elmasri ch. 4). kind: 'd' (disjoint) | 'o' (overlapping);
        '' with one subclass draws a direct line, no circle. total = double line from the superclass.
        Each subclass line carries the subset mark."""
        color = "black:invis:black" if total else "black"

        def mark(sub, toward):
            # subset symbol with its open side facing the superclass (or circle) it points to
            dx, dy = (self.pos[toward][0] - self.pos[sub][0], self.pos[toward][1] - self.pos[sub][1]) \
                if sub in self.pos and toward in self.pos else (0, 1)
            sym = ("⊂" if dx > 0 else "⊃") if abs(dx) > abs(dy) else ("∪" if dy > 0 else "∩")
            return f'label="{sym}" fontname="{FONT}" fontsize="20"'

        if not kind:
            for s in subs:
                self.edges.append(f'"{sup}" -- "{s}" [len={length} color="{color}" {mark(s, sup)}];')
            return None
        nid = nid or f"{sup}.{kind}"
        self._node(nid, kind, pos, shape="circle", width="0.42", fixedsize="true", fontsize="16")
        self.edges.append(f'"{sup}" -- "{nid}" [len={length} color="{color}"];')
        for s in subs:
            self.edges.append(f'"{nid}" -- "{s}" [len={length} {mark(s, nid)}];')
        return nid

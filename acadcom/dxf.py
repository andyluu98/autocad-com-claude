# -*- coding: utf-8 -*-
"""Ve ban ve ra file DXF bang ezdxf, khong can AutoCAD: dung tren macOS, Linux (hoac Windows khong mo AutoCAD).

Cung ham voi lop Acad (COM), nen script dung ban ve chay duoc ca hai noi:
    from acadcom import connect
    cad = connect()                  # Windows co AutoCAD dang mo: COM; con lai: DXF
    cad.new_drawing()
    cad.line(0, 0, 1000, 0)
    print(cad.finish("nha.dxf"))     # DXF: luu file; COM: zoom het, khong luu

Khac voi COM:
  - Khong thay hinh hien dan; mo file DXF bang AutoCAD for Mac sau khi chay xong.
  - ezdxf khong tao duoc bang ACAD_TABLE that: cad.table(...) ve bang bang duong ke va chu.
"""
from __future__ import annotations

import math
from pathlib import Path

import ezdxf
from ezdxf import zoom as ezoom
from ezdxf.enums import TextEntityAlignment


class DxfCad:
    """Mot ban ve DXF trong bo nho; finish(path) ghi ra file."""

    def __init__(self, path: str | Path | None = None):
        self.path = Path(path) if path else None
        self.doc = None
        self.msp = None
        self.ox = 0.0
        self.oy = 0.0
        self.count = 0
        self._layer = "0"

    # ---------- ban ve ----------
    def new_drawing(self, path: str | Path | None = None):
        self.doc = ezdxf.new("R2018", setup=True)  # setup: co san kieu net CENTER, DASHED..., kieu mui ten
        self.doc.units = 4  # mm
        self.msp = self.doc.modelspace()
        self._layer = "0"
        self.count = 0
        if path:
            self.path = Path(path)
        return self.doc

    @property
    def name(self) -> str:
        return self.path.name if self.path else "(chua luu)"

    def setvar(self, name: str, value):
        """Bien he thong: ghi vao header DXF; bien DIM* ghi them vao kieu kich thuoc Standard."""
        name = name.upper()
        try:
            self.doc.header[f"${name}"] = value
        except Exception:
            pass  # bien khong co trong header DXF (vd bien chi co trong phien AutoCAD)
        if name.startswith("DIM"):
            ds = self.doc.dimstyles.get("Standard")
            if name == "DIMBLK":
                ds.set_arrows(blk=value)
            else:
                ds.dxf.set(name.lower(), value)

    def text_font(self, font: str = "Arial"):
        """Font TrueType de hien dung tieng Viet co dau."""
        self.doc.styles.get("Standard").dxf.font = font.lower() + ".ttf"

    # ---------- lop ----------
    def layer(self, name: str, color: int = 7, linetype: str = "Continuous", lineweight: int | None = None):
        if name not in self.doc.layers:
            if linetype not in self.doc.linetypes:
                linetype = "Continuous"
            self.doc.layers.add(name, color=color, linetype=linetype, lineweight=lineweight or -3)
        self._layer = name
        return self.doc.layers.get(name)

    def load_linetype(self, name: str):
        pass  # ezdxf.new(setup=True) da nap cac kieu net chuan

    # ---------- ve ----------
    def _a(self, **kw):
        kw.setdefault("layer", self._layer)
        return kw

    def _p(self, x, y):
        return (x + self.ox, y + self.oy)

    def _done(self, e):
        self.count += 1
        return e

    def line(self, x1, y1, x2, y2):
        return self._done(self.msp.add_line(self._p(x1, y1), self._p(x2, y2), dxfattribs=self._a()))

    def pline(self, pts, closed=False):
        return self._done(self.msp.add_lwpolyline([self._p(x, y) for x, y in pts], close=closed, dxfattribs=self._a()))

    def rect(self, x0, y0, x1, y1):
        return self.pline([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], closed=True)

    def circle(self, x, y, r):
        return self._done(self.msp.add_circle(self._p(x, y), r, dxfattribs=self._a()))

    def arc(self, x, y, r, a0, a1):
        """Cung tron, goc bang radian (giong COM), ve nguoc chieu kim dong ho tu a0 toi a1."""
        return self._done(self.msp.add_arc(self._p(x, y), r, math.degrees(a0), math.degrees(a1), dxfattribs=self._a()))

    def ellipse(self, x, y, major_x, major_y, ratio):
        return self._done(self.msp.add_ellipse(self._p(x, y), (major_x, major_y, 0), ratio, dxfattribs=self._a()))

    def text(self, s, x, y, h=250, rot=0.0, center=True):
        t = self.msp.add_text(s, height=h, rotation=math.degrees(rot), dxfattribs=self._a())
        t.set_placement(self._p(x, y), align=TextEntityAlignment.MIDDLE_CENTER if center else TextEntityAlignment.LEFT)
        return self._done(t)

    def dim(self, x1, y1, x2, y2, tx, ty):
        """Kich thuoc thang hang tu (x1, y1) toi (x2, y2), duong kich thuoc di qua (tx, ty)."""
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy) or 1.0
        dist = (dx * (ty - y1) - dy * (tx - x1)) / L  # khoang cach co dau, ben trai huong p1 -> p2 la duong
        d = self.msp.add_aligned_dim(p1=self._p(x1, y1), p2=self._p(x2, y2), distance=dist, dxfattribs=self._a())
        d.render()
        return self._done(d.dimension)

    def solid_hatch(self, loops):
        """To dac mot vung: loops[0] la bien ngoai, cac loop sau la lo. Moi loop la list (x, y)."""
        h = self.msp.add_hatch(color=256, dxfattribs=self._a())
        h.set_solid_fill(color=256, style=0)
        for i, l in enumerate(loops):
            flags = ezdxf.const.BOUNDARY_PATH_EXTERNAL if i == 0 else ezdxf.const.BOUNDARY_PATH_DEFAULT
            h.paths.add_polyline_path([self._p(x, y) for x, y in l], is_closed=True, flags=flags)
        return self._done(h)

    def hatch(self, bien, mau="ANSI31", ty_le=20):
        """To vat lieu theo mau ben trong duong khep kin bien (ket qua cua rect, pline kin, circle)."""
        h = self.msp.add_hatch(color=256, dxfattribs=self._a())
        if mau == "SOLID":
            h.set_solid_fill(color=256)
        else:
            h.set_pattern_fill(mau, color=256, scale=ty_le)
        if bien.dxftype() == "CIRCLE":
            h.paths.add_edge_path().add_arc(bien.dxf.center, bien.dxf.radius, 0, 360)
        else:
            h.paths.add_polyline_path([(x, y, b) for x, y, b in bien.get_points("xyb")], is_closed=True)
        return self._done(h)

    def arrow(self, pts, head=200):
        """Duong mui ten, dau mui o diem cuoi."""
        self.pline(pts)
        (xa, ya), (xb, yb) = pts[-2], pts[-1]
        L = math.hypot(xb - xa, yb - ya)
        ux, uy = (xb - xa) / L, (yb - ya) / L
        x0, y0 = self._p(xb - ux * head * 1.6, yb - uy * head * 1.6)
        x1, y1 = self._p(xb, yb)
        self._done(self.msp.add_lwpolyline([(x0, y0, head, 0, 0), (x1, y1, 0, 0, 0)], format="xyseb", dxfattribs=self._a()))

    def zoom(self, x0, y0, x1, y1):
        ezoom.window(self.msp, (x0, y0), (x1, y1))

    def zoom_all(self):
        ezoom.extents(self.msp)

    def show(self):
        pass  # khong co man hinh de ve lai

    def table(self, x, y, rows, widths, row_h=450):
        """Ve bang bang duong ke va chu tai (x, y) (goc tren trai).

        O co chu ma cac o ben phai trong thi gop sang cac o do (vd dong tieu de, dong "Tong");
        chu tu thu nho cho vua o.
        """
        W = sum(widths)
        H = row_h * len(rows)
        xs = [x]
        for w in widths:
            xs.append(xs[-1] + w)
        self.rect(x, y - H, x + W, y)
        for r in range(1, len(rows)):
            self.line(x, y - r * row_h, x + W, y - r * row_h)
        for r, row in enumerate(rows):
            y0, y1, cy = y - r * row_h, y - (r + 1) * row_h, y - (r + 0.5) * row_h
            c = 0
            while c < len(widths):
                v = row[c] if c < len(row) else ""
                e = c + 1
                if v != "":
                    while e < len(widths) and (e >= len(row) or row[e] == ""):
                        e += 1  # gop cac o trong ben phai
                    w = xs[e] - xs[c]
                    h = min(row_h * 0.4, 0.9 * w / (0.8 * len(v)))  # 0.8: be rong trung binh chu Arial so voi chieu cao, co du phong
                    self.text(v, (xs[c] + xs[e]) / 2, cy, h)
                if e < len(widths):
                    self.line(xs[e], y0, xs[e], y1)
                c = e

    def finish(self, path: str | Path | None = None) -> str:
        """Zoom het ban ve roi luu DXF (path, hoac duong dan dua luc tao). Tra ve duong dan file."""
        p = Path(path) if path else self.path
        if p is None:
            raise ValueError("Can duong dan file .dxf de luu, vd cad.finish('nha.dxf')")
        self.zoom_all()
        p.parent.mkdir(parents=True, exist_ok=True)
        self.doc.saveas(p)
        self.path = p
        return str(p)

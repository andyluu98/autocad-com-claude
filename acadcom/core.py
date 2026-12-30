# -*- coding: utf-8 -*-
"""Ket noi AutoCAD qua COM, tu thu lai khi AutoCAD ban, ham ve co ban.

Dung:
    from acadcom import Acad
    cad = Acad()                     # noi vao AutoCAD dang mo
    cad.new_drawing()                # hoac cad.find("ten-file") / cad.active
    cad.line(0, 0, 1000, 0)
"""
from __future__ import annotations

import atexit
import math
import os
import time
import weakref

import pythoncom
import pywintypes
import win32com.client as wc

from . import gom as G

# AutoCAD tra cac ma nay khi dang ban (dang chay lenh, dang ve lai man hinh)
_BUSY = (-2147418111, -2147417846)  # RPC_E_CALL_REJECTED, RPC_E_SERVERCALL_RETRYLATER


_PHIEN = weakref.WeakSet()  # cac phien Acad dang gom net


def ve_het():
    """Ve het cac lo dang cho cua moi phien, de ben doc thay du doi tuong."""
    for c in list(_PHIEN):
        c.ve_lo()


def retry(fn, tries: int = 100, wait: float = 0.1, attr_tries: int = 20):
    """Goi fn(); AutoCAD ban thi cho roi thu lai, loi khac thi nem ra ngay.

    win32com (dispatch dong) doi loi "AutoCAD ban" luc tra ten thuoc tinh thanh AttributeError,
    vd "AddHatch.Evaluate", nen AttributeError cung duoc thu lai, toi da attr_tries lan roi moi nem ra.
    """
    attr_err = 0
    for _ in range(tries):
        try:
            return fn()
        except pywintypes.com_error as e:
            if e.hresult in _BUSY:
                time.sleep(wait)
                continue
            raise
        except AttributeError:
            attr_err += 1
            if attr_err >= attr_tries:
                raise
            time.sleep(wait)
    raise TimeoutError("AutoCAD ban qua lau, thu lai sau")


def vec(*c) -> wc.VARIANT:
    """Mang so thuc kieu VARIANT ma COM cua AutoCAD can cho toa do."""
    return wc.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [float(x) for x in c])


def objs(items) -> wc.VARIANT:
    """Mang doi tuong COM (dung cho bien hatch)."""
    return wc.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, list(items))


class DoiTuong:
    """Doi tuong vua ve. Chi tao vo win32com (ton 1 den 3 ms) khi nguoi dung that su doc, ghi thuoc tinh."""

    __slots__ = ("_oleobj_", "_vo")

    def __init__(self, raw):
        object.__setattr__(self, "_oleobj_", raw)
        object.__setattr__(self, "_vo", None)

    def _day_du(self):
        if self._vo is None:
            object.__setattr__(self, "_vo", retry(lambda: wc.Dispatch(self._oleobj_)))
        return self._vo

    def __getattr__(self, ten):
        return getattr(self._day_du(), ten)

    def __setattr__(self, ten, v):
        setattr(self._day_du(), ten, v)


class DoiTuongGom:
    """Doi tuong con nam trong lo cho ve. Doc hoac sua thuoc tinh thi ca lo duoc ve ngay roi moi lay doi tuong that."""

    __slots__ = ("_cad", "_vi_tri", "_that")

    def __init__(self, cad, vi_tri):
        for k, v in (("_cad", cad), ("_vi_tri", vi_tri), ("_that", None)):
            object.__setattr__(self, k, v)

    def _lay(self):
        if self._that is None:
            ms = self._cad.ms  # .ms tu ve het lo dang cho
            object.__setattr__(self, "_that", retry(lambda: ms.Item(self._vi_tri)))
        return self._that

    @property
    def _oleobj_(self):
        return self._lay()._oleobj_

    def __getattr__(self, ten):
        return getattr(self._lay(), ten)

    def __setattr__(self, ten, v):
        setattr(self._lay(), ten, v)


class LopGom(DoiTuongGom):
    """Lop se duoc tao cung lo net ve; chi lay doi tuong lop that khi can."""

    __slots__ = ()

    def _lay(self):
        if self._that is None:
            d = self._cad.doc
            object.__setattr__(self, "_that", retry(lambda: d.Layers.Item(self._vi_tri)))
        return self._that


class Acad:
    """Mot phien lam viec voi AutoCAD dang mo.

    Mac dinh cac net ve duoc gom lai va AutoCAD ve mot luot khi goi finish() (hoac khi script doc lai
    ban ve, doi bien he thong, ket thuc). Day la cach nhanh nhat; ca lo la mot buoc Undo.

    cham > 0: ve tung net, nghi cham giay sau moi doi tuong, de trinh dien. Khong ton them token.
    gom=False: goi COM cho tung doi tuong; live=True thi hinh hien dan va tu zoom moi refresh giay.
    """

    LO = 5000  # so net toi da trong mot lo

    def __init__(self, live: bool = True, refresh: float = 0.4, cham: float = 0.0, gom: bool = True):
        try:
            self.app = wc.GetActiveObject("AutoCAD.Application")
        except pywintypes.com_error:
            raise RuntimeError("Chua mo AutoCAD. Mo AutoCAD truoc roi chay lai.") from None
        self._doc = None
        self._cho = []         # cac dong du lieu dang cho ve
        self._dau = None       # so doi tuong trong Model Space truoc lo dang cho
        self._them = 0         # so doi tuong lo dang cho se tao
        # open(..., "utf8") cua AutoLISP co tu AutoCAD 2021 (phien ban 24)
        self.gom = gom and cham <= 0 and float(retry(lambda: self.app.Version).split()[0].rstrip("s")) >= 24
        if self.gom:
            atexit.register(self._ve_not)
            _PHIEN.add(self)
        self.ox = 0.0  # goc dich chuyen, tien ve nhieu hinh canh nhau
        self.oy = 0.0
        self.count = 0
        self._layer = None
        self.live, self.refresh, self.cham = live or cham > 0, 0.0 if cham > 0 else refresh, cham
        self._ms = None        # (ban ve, ModelSpace) da lay, khoi hoi lai AutoCAD o moi doi tuong
        self._lop = (None, {})  # (ban ve, {ten: lop}) da dung
        self._ma = {}          # ma so (DISPID) cua ham va thuoc tinh, khoi tra lai o moi loi goi
        self._reset_view()

    def _reset_view(self):
        self._bbox = None      # khung bao cac diem da ve (toa do that)
        self._view = None      # khung dang zoom
        self._t_refresh = time.perf_counter()

    # ---------- gom net ve ----------
    @property
    def doc(self):
        """Ban ve dang lam viec. Lay ra thi lo dang cho duoc ve truoc, de so lieu doc duoc luon du."""
        self.ve_lo()
        return self._doc

    @doc.setter
    def doc(self, d):
        if self._doc is not None:
            self.ve_lo()
        self._doc = d

    def _xep(self, dong: str) -> DoiTuongGom:
        if self._dau is None:
            self._dau = retry(lambda: self._ms_that().Count)
        e = DoiTuongGom(self, self._dau + self._them)
        self._cho.append(dong)
        self._them += 1
        self.count += 1
        if len(self._cho) >= self.LO:
            self.ve_lo()
        return e

    def ve_lo(self):
        """Giao lo dang cho cho AutoCAD ve. Bao loi neu co net khong ve duoc."""
        if not self._cho:
            return
        dong, dau, them = self._cho, self._dau, self._them
        self._cho, self._dau, self._them = [], None, 0
        tep = G.ghi_tep(dong)
        d = self._doc
        try:
            retry(lambda: d.Activate())
            retry(lambda: d.SendCommand(G.lenh(tep)))
            kq = ""
            han = time.perf_counter() + 120
            while time.perf_counter() < han:
                kq = retry(lambda: d.GetVariable("USERS5"))
                if kq:
                    break
                time.sleep(0.02)
        finally:
            try:
                os.unlink(tep)
            except OSError:
                pass
        ok, loi, chu = (kq.split(";", 2) + ["", ""])[:3] if kq else ("0", "?", "AutoCAD khong tra loi")
        retry(lambda: d.SetVariable("USERS5", ""))
        if loi != "0" or int(ok) != len(dong):
            raise RuntimeError(f"AutoCAD ve duoc {ok}/{len(dong)} dong, {loi} loi. Loi dau tien: {chu}")
        n = retry(lambda: self._ms_that().Count) - (dau if dau is not None else 0)
        if dau is not None and n != them:
            raise RuntimeError(f"Can {them} doi tuong moi nhung ban ve them {n}")

    def _ve_not(self):
        try:
            self.ve_lo()
        except pywintypes.com_error:
            pass  # AutoCAD da dong

    def _ms_that(self):
        if self._ms is None or self._ms[0] is not self._doc:
            self._ms = (self._doc, retry(lambda: self._doc.ModelSpace))
        return self._ms[1]

    @property
    def name(self) -> str:
        return retry(lambda: self.doc.Name)

    # ---------- chon ban ve ----------
    @property
    def active(self):
        self.doc = retry(lambda: self.app.ActiveDocument)
        return self.doc

    def drawings(self) -> list[str]:
        n = retry(lambda: self.app.Documents.Count)
        return [retry(lambda: self.app.Documents.Item(i).Name) for i in range(n)]

    def find(self, name_part: str):
        """Lay ban ve dang mo co ten chua name_part (khong phan biet hoa thuong)."""
        n = retry(lambda: self.app.Documents.Count)
        for i in range(n):
            d = retry(lambda: self.app.Documents.Item(i))
            if name_part.lower() in d.Name.lower():
                self.doc = d
                return d
        raise LookupError(f"Khong thay ban ve nao ten chua '{name_part}'. Dang mo: {self.drawings()}")

    def new_drawing(self):
        self.doc = retry(lambda: self.app.Documents.Add())
        time.sleep(1)
        self._layer = None
        self._reset_view()
        self.setvar("INSUNITS", 4)  # mm
        return self.doc

    @property
    def ms(self):
        self.ve_lo()
        return self._ms_that()

    def setvar(self, name, value):
        retry(lambda: self.doc.SetVariable(name, value))

    def text_font(self, font: str = "Arial"):
        """Font TrueType de hien dung tieng Viet co dau."""
        retry(lambda: self.doc.ActiveTextStyle.SetFont(font, False, False, 0, 0))

    # ---------- lop ----------
    def layer(self, name: str, color: int = 7, linetype: str = "Continuous", lineweight: int | None = None):
        """Tao (neu chua co) va dat lop hien hanh. lineweight theo 1/100 mm: 25, 40, 50..."""
        if self._lop[0] is not self._doc:
            self._lop = (self._doc, {})
        if self.gom:
            if self._layer != name:
                if name in self._lop[1]:
                    self._cho.append(f"(\"K\" {G.chuoi(name)})")
                else:
                    self._cho.append(f'("Y" {G.chuoi(name)} {color} {G.chuoi(linetype)} {lineweight or "nil"})')
                self._layer = name
            return self._lop[1].setdefault(name, LopGom(self, name))
        L = self._lop[1].get(name)
        if L is None:
            layers = retry(lambda: self._doc.Layers)
            try:
                L = retry(lambda: layers.Item(name))
            except pywintypes.com_error:
                L = retry(lambda: layers.Add(name))
                retry(lambda: setattr(L, "color", color))
                if linetype != "Continuous":
                    self.load_linetype(linetype)
                    retry(lambda: setattr(L, "Linetype", linetype))
                if lineweight:
                    retry(lambda: setattr(L, "Lineweight", lineweight))
            self._lop[1][name] = L
        if self._layer != name:
            retry(lambda: setattr(self._doc, "ActiveLayer", L))
            self._layer = name
        return L

    def load_linetype(self, name: str):
        try:
            retry(lambda: self._doc.Linetypes.Load(name, "acadiso.lin"))
        except pywintypes.com_error:
            pass  # da co san

    # ---------- goi COM truc tiep ----------
    def _id(self, raw, loai, ten):
        if (loai, ten) not in self._ma:
            self._ma[loai, ten] = retry(lambda: raw.GetIDsOfNames(0, ten))
        return self._ma[loai, ten]

    def _add(self, ham, *a):
        """Goi ModelSpace.<ham>(*a) khong qua lop vo win32com."""
        raw = self.ms._oleobj_
        ma = self._id(raw, "ms", ham)
        return DoiTuong(retry(lambda: raw.Invoke(ma, 0, pythoncom.DISPATCH_METHOD, True, *a)))

    def _dat(self, e, loai, ten, v):
        ma = self._id(e._oleobj_, loai, ten)
        retry(lambda: e._oleobj_.Invoke(ma, 0, pythoncom.DISPATCH_PROPERTYPUT, False, v))

    # ---------- ve ----------
    def _p(self, x, y):
        return vec(x + self.ox, y + self.oy, 0)

    def _track(self, *pts, r: float = 0.0, ry: float | None = None):
        """Ghi nhan diem vua ve (toa do chua cong ox, oy) vao khung bao; r, ry la nua be rong, nua chieu cao quanh diem."""
        ry = r if ry is None else ry
        for x, y in pts:
            x, y = x + self.ox, y + self.oy
            b = (x - r, y - ry, x + r, y + ry)
            self._bbox = b if self._bbox is None else (min(self._bbox[0], b[0]), min(self._bbox[1], b[1]),
                                                       max(self._bbox[2], b[2]), max(self._bbox[3], b[3]))

    def _done(self, e):
        self.count += 1
        if self.live and time.perf_counter() - self._t_refresh >= self.refresh:
            self.show()
            if self.cham:
                time.sleep(self.cham)
        return e

    def show(self):
        """Zoom theo phan da ve neu hinh vuot khoi khung nhin, roi ve lai man hinh."""
        self.ve_lo()
        self._t_refresh = time.perf_counter()
        b, v = self._bbox, self._view
        if b and (v is None or b[0] < v[0] or b[1] < v[1] or b[2] > v[2] or b[3] > v[3]):
            w, h = max(b[2] - b[0], 1.0), max(b[3] - b[1], 1.0)
            m = 0.25 * max(w, h)   # chua le rong de khong phai zoom lai lien tuc
            self._view = (b[0] - m, b[1] - m, b[2] + m, b[3] + m)
            retry(lambda: self.app.ZoomWindow(vec(*self._view[:2], 0), vec(*self._view[2:], 0)))
        retry(lambda: self.app.Update())

    @staticmethod
    def _dong(k, *a):
        return f'("{k}" {" ".join(map(G.so, a))})'

    def line(self, x1, y1, x2, y2):
        self._track((x1, y1), (x2, y2))
        if self.gom:
            return self._xep(self._dong("L", x1 + self.ox, y1 + self.oy, x2 + self.ox, y2 + self.oy))
        return self._done(self._add("AddLine", self._p(x1, y1), self._p(x2, y2)))

    def pline(self, pts, closed=False):
        flat = []
        self._track(*pts)
        for x, y in pts:
            flat += [x + self.ox, y + self.oy]
        if self.gom:
            return self._xep(f'("P" {int(bool(closed))} nil {" ".join(map(G.so, flat))})')
        p = self._add("AddLightWeightPolyline", vec(*flat))
        if closed:
            self._dat(p, "pline", "Closed", True)
        return self._done(p)

    def rect(self, x0, y0, x1, y1):
        return self.pline([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], closed=True)

    def circle(self, x, y, r):
        self._track((x, y), r=r)
        if self.gom:
            return self._xep(self._dong("C", x + self.ox, y + self.oy, r))
        return self._done(self._add("AddCircle", self._p(x, y), r))

    def arc(self, x, y, r, a0, a1):
        """Cung tron, goc bang radian, ve nguoc chieu kim dong ho tu a0 toi a1."""
        self._track((x, y), r=r)
        if self.gom:
            return self._xep(self._dong("A", x + self.ox, y + self.oy, r, a0, a1))
        return self._done(self._add("AddArc", self._p(x, y), r, a0, a1))

    def ellipse(self, x, y, major_x, major_y, ratio):
        self._track((x, y), r=math.hypot(major_x, major_y))
        if self.gom:
            return self._xep(self._dong("E", x + self.ox, y + self.oy, major_x, major_y, ratio))
        return self._done(self._add("AddEllipse", self._p(x, y), vec(major_x, major_y, 0), ratio))

    def text(self, s, x, y, h=250, rot=0.0, center=True):
        half = 0.35 * h * max(len(s), 1)  # nua be rong dong chu (uoc luong, chu Arial)
        self._track((x, y), r=half if not rot else max(half, h), ry=h if not rot else max(half, h))
        if self.gom:
            return self._xep(f'("T" {G.chuoi(s)} {G.so(x + self.ox)} {G.so(y + self.oy)} {G.so(h)} {G.so(rot)} {int(bool(center))})')
        t = self._add("AddText", s, self._p(x, y), h)
        if center:
            self._dat(t, "text", "Alignment", 10)  # giua
            self._dat(t, "text", "TextAlignmentPoint", self._p(x, y))
        if rot:
            self._dat(t, "text", "Rotation", rot)
        return self._done(t)

    def dim(self, x1, y1, x2, y2, tx, ty):
        self._track((x1, y1), (x2, y2), (tx, ty))
        if self.gom:
            return self._xep(self._dong("D", x1 + self.ox, y1 + self.oy, x2 + self.ox, y2 + self.oy, tx + self.ox, ty + self.oy))
        return self._done(self._add("AddDimAligned", self._p(x1, y1), self._p(x2, y2), self._p(tx, ty)))

    def solid_hatch(self, loops):
        """To dac mot vung: loops[0] la bien ngoai, cac loop sau la lo. Moi loop la list (x, y)."""
        if self.gom:
            for l in loops:
                self._track(*l)
            return self._xep('("S" ' + " ".join(
                "(" + " ".join(f"{G.so(x + self.ox)} {G.so(y + self.oy)}" for x, y in l) + ")" for l in loops) + ")")
        tmp = [self.pline(l, closed=True) for l in loops]
        h = retry(lambda: self.ms.AddHatch(1, "SOLID", False))
        retry(lambda: h.AppendOuterLoop(objs([tmp[0]])))
        for t in tmp[1:]:
            retry(lambda: h.AppendInnerLoop(objs([t])))
        retry(lambda: h.Evaluate())
        for t in tmp:
            retry(lambda: t.Delete())
        self.count -= len(tmp)
        return self._done(h)

    def hatch(self, bien, mau="ANSI31", ty_le=20):
        """To vat lieu theo mau ben trong doi tuong khep kin bien (vd ket qua cua rect, circle)."""
        if self.gom:
            if isinstance(bien, DoiTuongGom) and bien._that is None and bien._cad is self:
                vi_tri = bien._vi_tri if self._dau is not None else None
                if vi_tri is not None:
                    vi_tri = -1 if vi_tri == self._dau + self._them - 1 else vi_tri  # -1: duong bao vua ve
                    return self._xep(f'("H" {vi_tri} {G.chuoi(mau)} {G.so(ty_le)})')
            self.ve_lo()  # bien la doi tuong co san trong ban ve: to truc tiep qua COM
        h = self._add("AddHatch", 1, mau, False)
        ma = self._id(h._oleobj_, "hatch", "AppendOuterLoop")
        retry(lambda: h._oleobj_.Invoke(ma, 0, pythoncom.DISPATCH_METHOD, False, objs([bien])))
        if mau != "SOLID":
            self._dat(h, "hatch", "PatternScale", float(ty_le))
        ma2 = self._id(h._oleobj_, "hatch", "Evaluate")
        retry(lambda: h._oleobj_.Invoke(ma2, 0, pythoncom.DISPATCH_METHOD, False))
        return self._done(h)

    def arrow(self, pts, head=200):
        """Duong mui ten, dau mui o diem cuoi."""
        self.pline(pts)
        (xa, ya), (xb, yb) = pts[-2], pts[-1]
        L = math.hypot(xb - xa, yb - ya)
        ux, uy = (xb - xa) / L, (yb - ya) / L
        dau = [(xb - ux * head * 1.6, yb - uy * head * 1.6), (xb, yb)]
        if self.gom:
            f = " ".join(f"{G.so(x + self.ox)} {G.so(y + self.oy)}" for x, y in dau)
            self._xep(f'("W" {G.so(head)} {f})')
            return
        h = self.pline(dau)
        retry(lambda: h.SetWidth(0, head, 0))

    def zoom(self, x0, y0, x1, y1):
        """Zoom toi khung (toa do that). Thu vien giu khung nay, chi tu zoom rong ra khi hinh vuot khung."""
        self._view = (x0, y0, x1, y1)
        retry(lambda: self.app.ZoomWindow(vec(x0, y0, 0), vec(x1, y1, 0)))

    def zoom_all(self):
        self.ve_lo()
        retry(lambda: self.app.ZoomExtents())
        self._view = self._bbox

    def table(self, x, y, rows, widths, row_h=450):
        """Bang AcDbTable tai (x, y) (goc tren trai), rows la list cac dong chu, widths la be rong cot."""
        tb = retry(lambda: self.ms.AddTable(self._p(x, y), len(rows), len(widths), row_h, widths[0]))
        for c, w in enumerate(widths):
            retry(lambda: tb.SetColumnWidth(c, w))
        for r, row in enumerate(rows):
            for c, v in enumerate(row):
                if v != "":
                    retry(lambda: tb.SetText(r, c, v))
        self._track((x, y), (x + sum(widths), y - row_h * len(rows)))
        return self._done(tb)

    def finish(self, path=None) -> str:
        """Ket thuc: zoom het ban ve. COM khong tu luu (path bo qua); tra ve ten ban ve."""
        self.zoom_all()
        return self.name

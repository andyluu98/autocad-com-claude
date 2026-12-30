# -*- coding: utf-8 -*-
"""Ham ve nha cap cao: mot loi goi ra ca cum net, de Claude viet ngan hon. Chay voi ca Acad (COM) va DxfCad.

    from acadcom import connect, nha
    cad = connect(); nha.bat_dau(cad)
    nha.truc(cad, [0, 5000], [0, 4000, 8000])
    nha.tuong(cad, 110, 0, 4890, 0, 220, lo=[(1000, 4000)])   # tuong ngang, chua lo cua tu x=1000 toi x=4000

Don vi mm, goc bang do. Moi ham tu dat lop; doi ten hoac mau lop trong LOP.
"""
from __future__ import annotations

import math

LOP = {"truc": ("TRUC", 1), "tuong": ("TUONG", 7), "cua": ("CUA", 3), "thang": ("THANG", 8),
       "chu": ("CHU", 2), "kt": ("KICHTHUOC", 4)}


def bat_dau(cad, ty_le=100):
    """Mo ban ve moi, chu Arial co dau, kich thuoc doc duoc khi in ty le 1/ty_le."""
    cad.new_drawing()
    cad.text_font("Arial")
    for k, v in (("DIMSCALE", float(ty_le)), ("DIMTXT", 2.5), ("DIMASZ", 1.5), ("DIMGAP", 0.8), ("DIMEXE", 1.0), ("DIMTAD", 1), ("DIMDEC", 0)):
        cad.setvar(k, v)
    cad.setvar("DIMBLK", "ARCHTICK")
    if hasattr(cad, "app"):  # COM: AddDim... lay theo kieu kich thuoc, khong theo bien vua dat, nen chep bien vao kieu
        from .core import retry
        retry(lambda: cad.doc.ActiveDimStyle.CopyFrom(cad.doc))


def truc(cad, xs, ys, dau=1500, cuoi=1000, r=400):
    """Luoi truc: truc dung danh so 1, 2..., truc ngang danh chu A, B..., bong tron o dau truc."""
    cad.layer(*LOP["truc"])
    for i, x in enumerate(xs):
        y = ys[0] - dau
        cad.line(x, y, x, ys[-1] + cuoi)
        cad.circle(x, y - r, r)
        cad.text(str(i + 1), x, y - r, r * 0.75)
    for i, y in enumerate(ys):
        x = xs[0] - dau
        cad.line(x, y, xs[-1] + cuoi, y)
        cad.circle(x - r, y, r)
        cad.text(chr(65 + i), x - r, y, r * 0.75)


def tuong(cad, x0, y0, x1, y1, day=110, lo=()):
    """Tuong ngang hoac dung theo tim tuong. lo: cac lo cua (tu, den), toa do doc theo tuong."""
    if x0 != x1 and y0 != y1:
        raise ValueError("tuong() chi ve tuong ngang hoac dung")
    cad.layer(*LOP["tuong"])
    doc = x0 == x1
    a, b = sorted((y0, y1) if doc else (x0, x1))
    d = day / 2
    for u, v in sorted(lo) + [(b, b)]:
        if u > a:
            cad.rect(x0 - d, a, x0 + d, u) if doc else cad.rect(a, y0 - d, u, y0 + d)
        a = v


def cua_di(cad, x, y, rong, dong=0, mo=90):
    """Cua di mot canh, ban le tai (x, y). dong, mo: huong canh cua khi dong va khi mo, bang do."""
    cad.layer(*LOP["cua"])
    m = math.radians(mo)
    cad.line(x, y, x + round(rong * math.cos(m), 6), y + round(rong * math.sin(m), 6))
    a, b = (dong, mo) if (mo - dong) % 360 <= 180 else (mo, dong)
    cad.arc(x, y, rong, math.radians(a), math.radians(b))


def cua_so(cad, x0, y0, x1, y1, day=220):
    """Cua so tren tuong ngang hoac dung, theo tim tuong."""
    cad.layer(*LOP["cua"])
    d = day / 2
    cad.rect(x0 - d, y0, x0 + d, y1) if x0 == x1 else cad.rect(x0, y0 - d, x1, y0 + d)
    cad.line(x0, y0, x1, y1)


def thang(cad, x, y, dai, rong, bac):
    """Ve thang mot ve, bac chia deu theo phuong x."""
    cad.layer(*LOP["thang"])
    cad.rect(x, y, x + dai, y + rong)
    for i in range(bac + 1):
        cad.line(x + i * dai / bac, y, x + i * dai / bac, y + rong)


def chu(cad, muc, h=250):
    """Ghi chu: muc la list (noi dung, x, y)."""
    cad.layer(*LOP["chu"])
    for s, x, y in muc:
        cad.text(s, x, y, h)


def kich_thuoc(cad, diem, tim, cach, doc=False):
    """Day kich thuoc lien tiep qua cac diem. tim: toa do canh duoc do, cach: vi tri duong kich thuoc."""
    cad.layer(*LOP["kt"])
    for a, b in zip(diem, diem[1:]):
        cad.dim(tim, a, tim, b, cach, a) if doc else cad.dim(a, tim, b, tim, a, cach)

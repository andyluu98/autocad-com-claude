# -*- coding: utf-8 -*-
"""Danh sach lenh MCP cho cung mat bang: dang tung lenh (cong cu entity, annotation, layer) va dang batch."""
import json, math

def doi_tuong(tang):
    """Liet ke (kieu, lop, tham so) dung nhu ve_com.py."""
    Y = [0, 4000, 8000, 12000, 16000]; ds = []
    for t in range(tang):
        o = t * 9000
        L = lambda l, a, b, c, d: ds.append(("line", l, dict(x1=a + o, y1=b, x2=c + o, y2=d)))
        R = lambda l, a, b, c, d: ds.append(("rectangle", l, dict(x1=a + o, y1=b, x2=c + o, y2=d)))
        C = lambda l, x, y, r: ds.append(("circle", l, dict(cx=x + o, cy=y, radius=r)))
        A = lambda l, x, y, r, a, b: ds.append(("arc", l, dict(cx=x + o, cy=y, radius=r, start_angle=a, end_angle=b)))
        T = lambda l, s, x, y, h: ds.append(("text", l, dict(x=x + o, y=y, text=s, height=h)))
        D = lambda a, b, c, d, x, y: ds.append(("dimension-linear", "KICHTHUOC", dict(x1=a + o, y1=b, x2=c + o, y2=d, dim_x=x + o, dim_y=y)))
        for i, x in enumerate([0, 5000]):
            L("TRUC", x, -1500, x, 17000); C("TRUC", x, -1900, 400); T("TRUC", str(i + 1), x, -1900, 300)
        for i, y in enumerate(Y):
            L("TRUC", -1500, y, 6000, y); C("TRUC", -1900, y, 400); T("TRUC", "ABCDE"[i], -1900, y, 300)
        for q in [(-110, -110, 110, 16110), (4890, -110, 5110, 16110), (110, -110, 1000, 110), (4000, -110, 4890, 110),
                  (110, 15890, 1500, 16110), (3500, 15890, 4890, 16110)]:
            R("TUONG", *q)
        for y in Y[1:4]:
            R("TUONG", 110, y - 55, 3700, y + 55); R("TUONG", 4600, y - 55, 4890, y + 55)
        for y in Y[1:4]:
            L("CUA", 3700, y, 3700, y + 900); A("CUA", 3700, y, 900, 0, 90)
        L("CUA", 1000, 0, 1000, 1500); A("CUA", 1000, 0, 1500, 0, 90)
        L("CUA", 4000, 0, 4000, 1500); A("CUA", 4000, 0, 1500, 90, 180)
        R("CUA", 1500, 15890, 3500, 16110); L("CUA", 1500, 16000, 3500, 16000)
        R("THANG", 300, 8200, 3300, 9200)
        for i in range(13):
            L("THANG", 300 + i * 250, 8200, 300 + i * 250, 9200)
        for i, s in enumerate(["Gara", "Phòng khách", "Cầu thang", "Bếp"]):
            T("CHU", s, 2500, 2000 + 4000 * i, 250)
        T("CHU", f"MẶT BẰNG TẦNG {t + 1}", 2500, -3000, 400)
        for a, b in zip(Y, Y[1:]):
            D(0, a, 0, b, -800, a)
        D(5000, 0, 5000, 16000, 6500, 0); D(0, 0, 5000, 0, 0, -1000)
    return ds

LOP = [("TRUC", "red"), ("TUONG", "white"), ("CUA", "green"), ("THANG", "8"), ("CHU", "yellow"), ("KICHTHUOC", "cyan")]

def tung_lenh(tang):
    """[(ten cong cu, tham so)] dung khuon MCP; ve doi tuong nho nhat co the (khong ghi tham so thua)."""
    ra = [("layer", dict(operation="create", name=n, color=c)) for n, c in LOP]
    for k, lop, p in doi_tuong(tang):
        if k in ("line", "rectangle"): ra.append(("entity", dict(operation="create_" + k, **p, layer=lop)))
        elif k in ("circle", "arc"): ra.append(("entity", dict(operation="create_" + k, data=p, layer=lop)))
        elif k == "text": ra.append(("annotation", dict(operation="create_text", data=dict(p, layer=lop))))
        else:
            if ra[-1][1].get("operation") != "create_dimension_linear": ra.append(("layer", dict(operation="set_current", name=lop)))
            ra.append(("annotation", dict(operation="create_dimension_linear", data=p)))
    return ra

def batch(tang):
    ra = [dict(command="layer-create", params=dict(name=n, color=c)) for n, c in LOP]
    for k, lop, p in doi_tuong(tang):
        if k == "dimension-linear":
            if ra[-1]["command"] != "create-dimension-linear": ra.append(dict(command="layer-set-current", params=dict(name=lop)))
            ra.append(dict(command="create-" + k, params=p))
        else: ra.append(dict(command="create-" + k, params=dict(p, layer=lop)))
    return ("system", dict(operation="batch", data=dict(commands=ra)))

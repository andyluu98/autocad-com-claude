# -*- coding: utf-8 -*-
"""Doi chieu hai cach doc: doc mot luot (mac dinh) va goi COM tung doi tuong, tren ban ve tu tao.

Chay: python benchmark/doi-chieu-doc.py
Tao mot ban ve moi co du cac loai doi tuong, so ket qua tung truong, kiem trang thai ban ve, roi dong khong luu.
"""
import glob
import math
import os
import sys
import warnings
from pathlib import Path

import pythoncom
import win32com.client as wc

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from acadcom import Acad, doc_lo, read, retry, vec  # noqa: E402

warnings.simplefilter("error")  # doc mot luot ma phai quay ve cach cu thi coi la hong
R = retry
V = lambda *a: vec(*a)  # noqa: E731


def ve(cad):
    """Moi loai doi tuong it nhat mot cai. Tra ve cac loai khong tao duoc."""
    d = cad.doc
    ms = cad.ms
    hong = []

    def thu(ten, fn):
        try:
            return R(fn)
        except Exception as e:  # noqa: BLE001
            hong.append(f"{ten}: {e}")

    for i, ten in enumerate(("Lớp tường", "0-CHỮ 'a' & b", "Ký hiệu Đ ự")):
        cad.layer(ten, i + 1)
        cad.line(0, i, 1e6 / 3, i)
        cad.circle(i, i, 0.1)
        cad.arc(0, 0, 5, 0, 1)
        cad.ellipse(0, 0, 9, 1, 0.3)
        cad.pline([(0, 0), (5, 0), (5, 5)], closed=True)
        cad.hatch(cad.rect(0, 0, 100, 100), "ANSI31", 5)
        cad.solid_hatch([[(0, 0), (9, 0), (9, 9), (0, 9)], [(3, 3), (6, 3), (6, 6), (3, 6)]])
        cad.dim(0, 0, 100, 50, 50, 80)
        cad.arrow([(0, 0), (900, 900)])
    p = cad.pline([(0, 0), (10, 0), (10, 10), (0, 10)])
    p.SetBulge(1, 0.5)
    p.SetBulge(2, -1.25)
    for s in ("Phòng ngủ ấm áp", 'a "b" \\ c', "%%c200 %%d %%p", "\\U+1EA3 x", "😀 𝔸 漢字", "VËn tèc", "tab\tgiua", "x;y{z}", "   ", "12:3", "a\x01b"):
        thu("text " + s, lambda: ms.AddText(s, V(1, 2, 0), 3))
    dai = "{\\fArial|b0|i0;Ghi chú số} \\H2x;1. Bê tông \\P" * 200
    for s in (dai, "a\\Pb\\~c \\S1/2; \\C1;đỏ", "dòng 1\ndòng 2\r\ndòng 3\ttab", "\\{ngoặc\\} \\\\ hết", "ngắn " * 50, "z" * 250, "ậ" * 251, "{\\fArial;}"):
        thu("mtext", lambda: ms.AddMText(V(0, 0, 0), 500, s))
    # block: thuong, long nhau, co thuoc tinh, MInsert, thuoc tinh nhieu dong va chu dac biet
    b = d.Blocks.Add(V(0, 0, 0), "KHUNG TÊN Đ")
    b.AddLine(V(0, 0, 0), V(420, 297, 0))
    for tag, m in (("SO_BV", 0), ("TÊN", 0), ("AN", 1), ("RONG", 0)):
        b.AddAttribute(5, m, "nhap", V(1, 1, 0), tag, "mặc định " + tag)
    b2 = d.Blocks.Add(V(0, 0, 0), "long nhau")
    b2.InsertBlock(V(1, 1, 0), "KHUNG TÊN Đ", 1, 1, 1, 0)
    b2.AddCircle(V(0, 0, 0), 3)
    for i in range(12):
        x = R(lambda: ms.InsertBlock(V(i * 500 + 1 / 3, -i * math.pi * 1e3, 0), "KHUNG TÊN Đ", 1 + i / 7, 1 + i / 7, 1, i * 0.3))
        for a, s in zip(R(lambda: x.GetAttributes()), (f"KT-{i:02d}", 'Mặt bằng "tầng" \\ 1', "ẩn\tnữa", "")):
            R(lambda: setattr(a, "TextString", s))
    ms.InsertBlock(V(1e-13, 1e-17, 0), "long nhau", 1e-3, 1e-3, 1, 0)
    ms.InsertBlock(V(3e9, 5, 0), "long nhau", 1, 1, 1, 0)  # vuot 2^31: phai doc lai qua COM
    ms.InsertBlock(V(0, 0, 0), "long nhau", 1, 1, 1, 0)
    thu("minsert", lambda: ms.AddMInsertBlock(V(0, 0, 0), "long nhau", 1, 1, 1, 0, 2, 3, 50, 50))
    # block dong: ten that nam o EffectiveName, Name la *U...
    mau = glob.glob(os.path.join(R(lambda: cad.app.Path), "Sample", "**", "Dynamic Blocks", "Architectural - Metric.dwg"), recursive=True)
    if mau:
        thu("nap block dong", lambda: ms.InsertBlock(V(0, 0, 0), mau[0], 1, 1, 1, 0))
        ds = [R(lambda: d.Blocks.Item(i)) for i in range(R(lambda: d.Blocks.Count))]
        for ten in [R(lambda: x.Name) for x in ds if R(lambda: x.IsDynamicBlock)]:
            if ten.startswith("*"):
                continue
            o = R(lambda: ms.InsertBlock(V(0, 0, 0), ten, 1, 1, 1, 0))
            for q in R(lambda: o.GetDynamicBlockProperties()):
                try:
                    if not q.ReadOnly and isinstance(q.Value, float):
                        q.Value = q.Value * 1.5 + 0.1
                except Exception:  # noqa: BLE001
                    pass
    else:
        hong.append("block dong: khong co tep mau")
    # kich thuoc
    thu("DimRotated", lambda: ms.AddDimRotated(V(0, 0, 0), V(9, 5, 0), V(5, 9, 0), 0.2))
    thu("DimAngular", lambda: ms.AddDimAngular(V(0, 0, 0), V(9, 0, 0), V(0, 9, 0), V(5, 5, 0)))
    thu("Dim3Point", lambda: ms.AddDim3PointAngular(V(0, 0, 0), V(9, 0, 0), V(0, 9, 0), V(5, 5, 0)))
    thu("DimRadial", lambda: ms.AddDimRadial(V(0, 0, 0), V(9, 0, 0), 3))
    thu("DimDiametric", lambda: ms.AddDimDiametric(V(0, 0, 0), V(9, 0, 0), 3))
    thu("DimOrdinate", lambda: ms.AddDimOrdinate(V(0, 0, 0), V(9, 5, 0), True))
    thu("DimArc", lambda: ms.AddDimArc(V(0, 0, 0), V(9, 0, 0), V(0, 9, 0), V(8, 8, 0)))
    # con lai
    thu("Spline", lambda: ms.AddSpline(V(0, 0, 0, 5, 5, 0, 9, 0, 0), V(1, 0, 0), V(1, 0, 0)))
    thu("Point", lambda: ms.AddPoint(V(1, 1, 0)))
    thu("Solid", lambda: ms.AddSolid(V(0, 0, 0), V(1, 0, 0), V(0, 1, 0), V(1, 1, 0)))
    thu("Trace", lambda: ms.AddTrace(V(0, 0, 0, 1, 0, 0, 0, 1, 0, 1, 1, 0)))
    thu("3DFace", lambda: ms.Add3DFace(V(0, 0, 0), V(1, 0, 0), V(1, 1, 0), V(0, 1, 5)))
    thu("Polyline2d", lambda: ms.AddPolyline(V(0, 0, 0, 5, 0, 0, 5, 5, 0)))
    thu("3DPoly", lambda: ms.Add3DPoly(V(0, 0, 0, 5, 0, 3, 5, 5, 0)))
    thu("3DMesh", lambda: ms.Add3DMesh(2, 2, V(0, 0, 0, 1, 0, 0, 0, 1, 0, 1, 1, 0)))
    thu("Ray", lambda: ms.AddRay(V(0, 0, 0), V(1, 1, 0)))
    thu("Xline", lambda: ms.AddXline(V(0, 0, 0), V(1, 1, 0)))
    thu("MLine", lambda: ms.AddMLine(V(0, 0, 0, 5, 5, 0)))
    thu("Tolerance", lambda: ms.AddTolerance("{\\Fgdt;j}%%v0.1", V(0, 0, 0), V(1, 0, 0)))
    thu("Box", lambda: ms.AddBox(V(0, 0, 0), 1, 2, 3))
    thu("Attribute", lambda: ms.AddAttribute(5, 0, "nhắc", V(0, 0, 0), "TAG", "giá trị"))
    ghi = ms.AddMText(V(0, 0, 0), 50, "ghi chú leader")
    thu("Leader", lambda: ms.AddLeader(V(0, 0, 0, 9, 9, 0), ghi, 2))
    thu("Region", lambda: ms.AddRegion(wc.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, [ms.AddCircle(V(0, 0, 0), 4)])))
    thu("MLeader", lambda: ms.AddMLeader(V(0, 0, 0, 9, 9, 0), 0))
    thu("Wipeout", lambda: d.SendCommand("_.WIPEOUT 0,0 5,0 5,5 0,5 \n"))
    # bang: co dau, o gop, o trong, chu dinh dang, nhieu o
    cad.table(1 / 3, -7.1, [["BẢNG KÊ", "", ""], ["TT", "Mô tả", "KL (kg)"], ["1", 'PL12x500 "a"\\P dòng 2', "565.20"],
                            ["", "{\\fArial|b1;đậm} 😀", "%%c20"]], [600, 3200, 1500])
    tb = cad.table(-1e5 / 7, 1e-7, [[f"ô {r}.{c}" * 5 for c in range(9)] for r in range(60)], [900] * 9)
    tb.MergeCells(3, 5, 1, 2)
    # xoa bot va dao thu tu hien thi: thu tu doc khong duoc doi
    R(lambda: ms.Item(5)).Delete()
    R(lambda: ms.Item(20)).Delete()
    # doi tuong o giay (layout) khong thuoc Model Space
    d.PaperSpace.AddText("chữ ở layout", V(0, 0, 0), 5)
    return hong


def khac(a, b, duong=""):
    """Danh sach cho khac nhau, tung truong, ke ca kieu du lieu."""
    if type(a) is not type(b):
        return [f"{duong}: kieu {type(a).__name__} / {type(b).__name__}"]
    if isinstance(a, dict):
        if list(a) != list(b):
            return [f"{duong}: khoa {list(a)} / {list(b)}"]
        return [x for k in a for x in khac(a[k], b[k], f"{duong}.{k}")]
    if isinstance(a, (list, tuple)):
        if len(a) != len(b):
            return [f"{duong}: dai {len(a)} / {len(b)}"]
        return [x for i, (p, q) in enumerate(zip(a, b)) for x in khac(p, q, f"{duong}[{i}]")]
    return [] if a == b else [f"{duong}: {a!r} / {b!r}"]


def doc_ca(d):
    s = read.survey(d)
    ten = [k for k, _ in s["block"]]
    return {"survey": s, "survey_5": read.survey(d, 5), "tables": read.tables(d),
            "khung": read.title_blocks(d, ("KHUNG TÊN Đ", "long nhau")), "khung_tat_ca": read.title_blocks(d, tuple(ten)),
            "khung_khong_co": read.title_blocks(d, ("khung tên đ",)), "khung_chuoi": read.title_blocks(d, "KHUNG TÊN Đ")}


if __name__ == "__main__":
    cad = Acad(live=False)
    truoc = retry(lambda: cad.app.ActiveDocument)
    d = cad.new_drawing()
    try:
        cad.text_font("Arial")
        hong = ve(cad)
        d = cad.doc
        BIEN = ("DBMOD", "USERS5", "CLAYER", "CTAB", "TILEMODE", "CMDECHO", "OSMODE", "UNDOCTL", "ERRNO", "VIEWCTR", "VIEWSIZE")
        tt = lambda: {b: retry(lambda: d.GetVariable(b)) for b in BIEN}  # noqa: E731
        t0 = tt()
        dem = []
        goc = doc_lo.doc_lo
        doc_lo.doc_lo = lambda *a: dem.append(goc(*a)) or dem[-1]
        moi = doc_ca(d)
        t1 = tt()
        read.GOM = False
        cu = doc_ca(d)
        read.GOM = True
        s = cu["survey"]
        print(s["so_doi_tuong"], "doi tuong,", len(s["loai"]), "loai:", ", ".join(f"{k[4:]} {v}" for k, v in s["loai"]))
        print("Khong tao duoc:", hong or "khong")
        br = [o for o in (retry(lambda: cad.ms.Item(i)) for i in range(s["so_doi_tuong"])) if retry(lambda: o.ObjectName) == "AcDbBlockReference"]
        print("Block dong co Name khac EffectiveName:", sum(retry(lambda: o.Name != o.EffectiveName) for o in br))
        print("So lan doc mot luot:", len(dem), "; doi tuong phai doc lai qua COM moi lan:", [sum(x[1] is None for x in q) for q in dem])
        print("Bang:", len(cu["tables"]), "; khung ten:", len(cu["khung"]), "/", len(cu["khung_tat_ca"]), "; block:", s["block"])
        k = khac(moi, cu)
        print("KHAC NHAU:" if k else "Ket qua trung khop tung truong.", *k[:20], sep="\n  " if k else " ")
        print("Trang thai ban ve:", "khong doi" if t0 == t1 else {b: (t0[b], t1[b]) for b in BIEN if t0[b] != t1[b]})
    finally:
        retry(lambda: d.Close(False))
        retry(lambda: truoc.Activate())
    sys.exit(bool(k))

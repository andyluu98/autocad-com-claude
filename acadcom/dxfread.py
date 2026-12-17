# -*- coding: utf-8 -*-
"""Doc file DXF (hoac DWG qua ODA File Converter) bang ezdxf, khong can AutoCAD. CHI DOC.

Ket qua cung dang voi read.py (COM) de dung chung bom.py va cac vi du:
    from acadcom import dxfread
    doc = dxfread.open_drawing("ban-ve.dxf")
    dxfread.survey(doc); dxfread.tables(doc); dxfread.title_blocks(doc, ("KHUNG-TEN",))

DWG: ezdxf khong doc thang DWG. Hoac xuat DXF tu AutoCAD (lenh DXFOUT), hoac cai ODA File Converter
(mien phi, co ban macOS) de open_drawing tu chuyen.
"""
from __future__ import annotations

import collections
from pathlib import Path

import ezdxf
from ezdxf import bbox as ebbox
from ezdxf.entities.acad_table import read_acad_table_content

from .chung import clean_mtext, frame_of  # noqa: F401

# Ten loai giong ObjectName ben COM, de thong ke hai ben doc giong nhau
_NAMES = {"LINE": "AcDbLine", "LWPOLYLINE": "AcDbPolyline", "POLYLINE": "AcDb2dPolyline", "CIRCLE": "AcDbCircle",
          "ARC": "AcDbArc", "ELLIPSE": "AcDbEllipse", "TEXT": "AcDbText", "MTEXT": "AcDbMText",
          "INSERT": "AcDbBlockReference", "HATCH": "AcDbHatch", "ACAD_TABLE": "AcDbTable", "SPLINE": "AcDbSpline",
          "POINT": "AcDbPoint", "SOLID": "AcDbTrace", "LEADER": "AcDbLeader", "MULTILEADER": "AcDbMLeader"}


def open_drawing(path: str | Path):
    """Mo DXF; DWG thi chuyen qua ODA File Converter (phai cai truoc)."""
    p = Path(path)
    if p.suffix.lower() == ".dwg":
        from ezdxf.addons import odafc
        if not odafc.is_installed():
            raise RuntimeError("Doc DWG can ODA File Converter. Cai ODA File Converter, hoac mo ban ve "
                               "trong AutoCAD roi xuat DXF (lenh DXFOUT) va doc file .dxf.")
        return odafc.readfile(str(p))
    return ezdxf.readfile(str(p))


def _objname(e) -> str:
    t = e.dxftype()
    if t == "DIMENSION":
        k = e.dxf.dimtype & 7  # 3 bit thap la loai kich thuoc, bit cao la co
        return {0: "AcDbRotatedDimension", 1: "AcDbAlignedDimension", 2: "AcDb2LineAngularDimension",
                3: "AcDbDiametricDimension", 4: "AcDbRadialDimension", 6: "AcDbOrdinateDimension"}.get(k, "AcDbDimension")
    return _NAMES.get(t, t)


def _layer(e) -> str:
    """Lop cua doi tuong. ACAD_TABLE ezdxf luu dang the tho nen lop nam trong the ma 8 cua AcDbEntity."""
    lay = e.dxf.get("layer")
    if lay is None and hasattr(e, "xtags"):
        lay = next((t.value for sc in e.xtags.subclasses for t in sc if t.code == 8), None)
    return lay or "0"


def survey(doc, max_texts: int = 300) -> dict:
    """Dem doi tuong theo loai, lop, block; lay mau chu (Model Space)."""
    msp = doc.modelspace()
    types, layers, blocks = collections.Counter(), collections.Counter(), collections.Counter()
    texts = []
    n = 0
    for e in msp:
        n += 1
        on = _objname(e)
        types[on] += 1
        layers[_layer(e)] += 1
        if on in ("AcDbText", "AcDbMText") and len(texts) < max_texts:
            s = clean_mtext(e.dxf.text if on == "AcDbText" else e.text)
            if s:
                texts.append(s)
        elif on == "AcDbBlockReference":
            blocks[e.dxf.name] += 1
    name = Path(doc.filename).name if doc.filename else "(trong bo nho)"
    return {"ten": name, "so_doi_tuong": n, "loai": types.most_common(), "lop": layers.most_common(),
            "block": blocks.most_common(), "chu": list(dict.fromkeys(texts))}


def tables(doc) -> list[dict]:
    """Moi bang ACAD_TABLE trong Model: handle, diem chen, noi dung tung o (da bo dinh dang)."""
    out = []
    for t in doc.modelspace().query("ACAD_TABLE"):
        rows = [[clean_mtext(c) for c in r] for r in read_acad_table_content(t)]
        p = t.dxf.insert
        out.append({"handle": t.dxf.handle, "x": p.x, "y": p.y, "rows": rows})
    return out


def title_blocks(doc, block_names: tuple[str, ...]) -> list[dict]:
    """Khung ten la block co thuoc tinh: tra ve khung bao va cac thuoc tinh (tag -> gia tri)."""
    out = []
    for e in doc.modelspace().query("INSERT"):
        if e.dxf.name not in block_names:
            continue
        ext = ebbox.extents([e])
        if not ext.has_data:
            continue
        attrs = {a.dxf.tag: a.dxf.text for a in e.attribs}
        out.append({"block": e.dxf.name, "bbox": (ext.extmin.x, ext.extmin.y, ext.extmax.x, ext.extmax.y), "attrs": attrs})
    return out

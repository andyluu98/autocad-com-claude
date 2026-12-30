"""acadcom: dieu khien AutoCAD qua COM (Windows) hoac ve, doc file DXF bang ezdxf (macOS, Linux) cho Claude.

    from acadcom import connect, open_for_read
    cad = connect()                       # dung ban ve: COM neu co, khong thi DXF
    doc, R, ten = open_for_read("x.dxf")  # doc ban ve: R.survey(doc), R.tables(doc), R.title_blocks(...)
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

from . import bom, nha
from .chung import clean_mtext, frame_of

try:  # COM chi co tren Windows (pywin32)
    from .core import Acad, retry, vec, objs
    from . import read
except ImportError:
    Acad = retry = vec = objs = read = None


def _dxf():
    from .dxf import DxfCad
    return DxfCad


def connect(backend: str | None = None, path=None, **kw):
    """Tra ve doi tuong ve ban ve.

    backend: "com" (AutoCAD dang mo, Windows), "dxf" (ghi file DXF bang ezdxf, moi he dieu hanh)
    hoac "auto" (mac dinh): Windows co pywin32 thi COM, con lai DXF. Bien moi truong ACADCOM_BACKEND
    dung thay tham so. path: file .dxf se luu khi cad.finish() (chi backend DXF).
    """
    backend = (backend or os.environ.get("ACADCOM_BACKEND") or "auto").lower()
    if backend == "auto":
        backend = "com" if Acad is not None else "dxf"
    if backend == "com":
        if Acad is None:
            raise RuntimeError("COM chi chay tren Windows co pywin32. Tren macOS dung connect('dxf').")
        return Acad(**kw)
    if backend == "dxf":
        return _dxf()(path)
    raise ValueError(f"backend khong hop le: {backend}")


def open_for_read(arg: str | None = None):
    """Mo ban ve de doc. Tra ve (doc, R, ten) voi R la module doc tuong ung.

    arg la duong dan .dxf/.dwg co that: doc file bang ezdxf (moi he dieu hanh).
    Con lai (Windows): ban ve dang mo trong AutoCAD co ten chua arg, hoac ban ve dang hien neu arg rong.
    """
    from . import dxfread
    if arg and Path(arg).suffix.lower() in (".dxf", ".dwg"):
        if not Path(arg).exists():
            raise FileNotFoundError(f"Khong thay file: {arg}")
        return dxfread.open_drawing(arg), dxfread, Path(arg).name
    if Acad is None:
        raise RuntimeError("Tren macOS/Linux can duong dan file .dxf (hoac .dwg neu co ODA File Converter).")
    cad = Acad(live=False)
    doc = cad.find(arg) if arg else cad.active
    return doc, read, retry(lambda: doc.Name)


__all__ = ["Acad", "retry", "vec", "objs", "read", "bom", "nha", "connect", "open_for_read", "clean_mtext", "frame_of"]

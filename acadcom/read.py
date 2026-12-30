# -*- coding: utf-8 -*-
"""Doc ban ve qua COM (chi doc, khong sua gi): thong ke, chu, bang, khung ten.

Mac dinh AutoCAD doc mot luot va tra ve qua tep tam (xem doc_lo.py). Tu quay ve goi COM cho tung doi tuong khi:
AutoCAD cu hon 2021, AutoLISP o che do khong Unicode, dang co lenh chay, ban ve it doi tuong, hoac so doi
tuong tra ve khong khop (truong hop nay co canh bao). Dat read.GOM = False de luon doc tung doi tuong.
"""
from __future__ import annotations

import collections
import warnings

from . import doc_lo as L
from .chung import clean_mtext, frame_of  # noqa: F401  (giu ten cu: read.clean_mtext, read.frame_of)
from .core import retry

GOM = True


def _duyet(doc, than, tu_lo, tu_com, ten=()):
    """Tra ve (so doi tuong, ket qua khac None theo dung thu tu Model Space).

    tu_lo(cac truong) doi du lieu AutoLISP, tu_com(o) doc mot doi tuong qua COM; hai ham tra ve cung dang.
    """
    L.ve_het()
    ms = retry(lambda: doc.ModelSpace)
    n = retry(lambda: ms.Count)

    def mot(i):
        return retry(lambda: tu_com(ms.Item(i)))

    if GOM and ten is not None and n >= L.NGUONG and L.dung_duoc(doc):
        try:
            dong = L.doc_lo(doc, n, than, ten)
        except (L.KhongDocLo, ValueError) as e:
            warnings.warn(f"Doc mot luot khong duoc ({e}); chuyen sang doc tung doi tuong, cham hon.", stacklevel=3)
        else:
            kq = []
            for i, d in dong:
                try:
                    kq.append(mot(i) if d is None else tu_lo(d))
                except ValueError:  # du lieu trong tep khong nguyen ven: doc lai rieng doi tuong nay
                    kq.append(mot(i))
            return n, [k for k in kq if k is not None]
    return n, [k for k in map(mot, range(n)) if k is not None]


def survey(doc, max_texts: int = 300) -> dict:
    """Dem doi tuong theo loai, lop, block; lay mau chu."""
    def tu_com(o):
        on = o.ObjectName
        if on in ("AcDbText", "AcDbMText"):
            return on, o.Layer, lambda: o.TextString  # chi doc chu khi con can lay mau
        return on, o.Layer, o.EffectiveName if on == "AcDbBlockReference" else None

    def tu_lo(d):
        return d[0], L.chu(d[1]), L.chu(d[2]) if len(d) > 2 else None

    n, ds = _duyet(doc, L.THONG_KE, tu_lo, tu_com)
    types, layers, blocks = collections.Counter(), collections.Counter(), collections.Counter()
    texts = []
    for on, lop, s in ds:
        types[on] += 1
        layers[lop] += 1
        if on in ("AcDbText", "AcDbMText") and len(texts) < max_texts:
            s = clean_mtext(retry(s) if callable(s) else s)
            if s:
                texts.append(s)
        elif on == "AcDbBlockReference":
            blocks[s] += 1
    return {"ten": retry(lambda: doc.Name), "so_doi_tuong": n, "loai": types.most_common(), "lop": layers.most_common(),
            "block": blocks.most_common(), "chu": list(dict.fromkeys(texts))}


def tables(doc) -> list[dict]:
    """Moi AcDbTable trong Model: handle, diem chen, noi dung tung o (da bo dinh dang)."""
    def tu_com(o):
        if o.ObjectName != "AcDbTable":
            return None
        p = o.InsertionPoint
        rows = [[clean_mtext(o.GetText(r, c)) for c in range(o.Columns)] for r in range(o.Rows)]
        return {"handle": o.Handle, "x": p[0], "y": p[1], "rows": rows}

    def tu_lo(d):
        h, x, y, hang, cot = L.chu(d[0]), L.so(d[1]), L.so(d[2]), int(d[3]), int(d[4])
        o = [clean_mtext(L.chu(s)) for s in d[5:]]
        if len(o) != hang * cot:
            raise ValueError("thieu o trong bang")
        return {"handle": h, "x": x, "y": y, "rows": [o[r * cot:(r + 1) * cot] for r in range(hang)]}

    return _duyet(doc, L.BANG, tu_lo, tu_com)[1]


def title_blocks(doc, block_names: tuple[str, ...]) -> list[dict]:
    """Khung ten la block co thuoc tinh: tra ve khung bao va cac thuoc tinh (tag -> gia tri)."""
    def tu_com(o):
        if o.ObjectName != "AcDbBlockReference" or o.EffectiveName not in block_names:
            return None
        mn, mx = o.GetBoundingBox()
        attrs = {a.TagString: a.TextString for a in o.GetAttributes()} if o.HasAttributes else {}
        return {"block": o.EffectiveName, "bbox": (mn[0], mn[1], mx[0], mx[1]), "attrs": attrs}

    def tu_lo(d):
        s = [L.chu(x) for x in d[5:]]
        return {"block": L.chu(d[0]), "bbox": tuple(map(L.so, d[1:5])), "attrs": dict(zip(s[::2], s[1::2]))}

    # block_names la mot chuoi thi "in" so khop mot phan ten; AutoLISP khong lam vay nen doc tung doi tuong
    ten = None if isinstance(block_names, str) else tuple(block_names)
    return _duyet(doc, L.KHUNG, tu_lo, tu_com, ten)[1]

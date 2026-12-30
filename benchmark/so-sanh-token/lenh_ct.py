# -*- coding: utf-8 -*-
"""Ghi lai moi loi goi ve cua ct_com.py thanh lenh MCP (tung lenh va batch) cho cung ban ve chi tiet."""
import math, runpy, sys
from pathlib import Path
D = Path(__file__).resolve().parent
MAU = {1: "red", 2: "yellow", 3: "green", 4: "cyan", 5: "blue", 6: "magenta", 7: "white"}
so = lambda v: int(v) if float(v).is_integer() else round(float(v), 3)

class Ghi:
    def __init__(s): s.ds, s.ox, s.count, s.lop, s.co = [], 0, 0, None, set()
    def _g(s, k, **p): s.ds.append((k, s.lop, p)); s.count += 1; return len(s.ds)
    def new_drawing(s): pass
    text_font = setvar = finish = lambda s, *a: None
    def layer(s, n, c=7): s.lop = n; s.co.add(n) if n in s.co else (s.co.add(n), s.ds.append(("layer-create", n, dict(name=n, color=MAU.get(c, str(c))))))
    def line(s, a, b, c, d): return s._g("line", x1=so(a + s.ox), y1=so(b), x2=so(c + s.ox), y2=so(d))
    def rect(s, a, b, c, d): return s._g("rectangle", x1=so(a + s.ox), y1=so(b), x2=so(c + s.ox), y2=so(d))
    def circle(s, x, y, r): return s._g("circle", cx=so(x + s.ox), cy=so(y), radius=so(r))
    def arc(s, x, y, r, a, b): return s._g("arc", cx=so(x + s.ox), cy=so(y), radius=so(r), start_angle=so(round(math.degrees(a), 6)), end_angle=so(round(math.degrees(b), 6)))
    def text(s, t, x, y, h): return s._g("text", x=so(x + s.ox), y=so(y), text=t, height=so(h))
    def hatch(s, e, mau, tl): return s._g("hatch", entity_id="last", pattern=mau, **({} if mau == "SOLID" else dict(scale=tl)))
    def dim(s, a, b, c, d, x, y): return s._g("dimension-linear", x1=so(a + s.ox), y1=so(b), x2=so(c + s.ox), y2=so(d), dim_x=so(x + s.ox), dim_y=so(y))

def ghi(tang):
    import acadcom
    g, goc, av = Ghi(), acadcom.connect, sys.argv
    acadcom.connect, sys.argv = (lambda *a, **k: g), ["x", str(tang)]
    import contextlib, io
    try:
        with contextlib.redirect_stdout(io.StringIO()): runpy.run_path(str(D / "ct_com.py"))
    finally: acadcom.connect, sys.argv = goc, av
    return g.ds

def tung_lenh(tang):
    ra, hien = [], None
    for k, lop, p in ghi(tang):
        if k == "layer-create": ra.append(("layer", dict(operation="create", **p))); continue
        if k == "dimension-linear" and hien != lop: ra.append(("layer", dict(operation="set_current", name=lop)))
        hien = lop
        if k in ("line", "rectangle"): ra.append(("entity", dict(operation="create_" + k, **p, layer=lop)))
        elif k in ("circle", "arc"): ra.append(("entity", dict(operation="create_" + k, data=p, layer=lop)))
        elif k == "hatch": q = dict(p); ra.append(("entity", dict(operation="create_hatch", entity_id=q.pop("entity_id"), data=q)))
        elif k == "text": ra.append(("annotation", dict(operation="create_text", data=dict(p, layer=lop))))
        else: ra.append(("annotation", dict(operation="create_dimension_linear", data=p)))
    return ra

def batch(tang):
    ra, hien = [], None
    for k, lop, p in ghi(tang):
        if k == "layer-create": ra.append(dict(command=k, params=p)); continue
        if k == "dimension-linear" and hien != lop: ra.append(dict(command="layer-set-current", params=dict(name=lop)))
        hien = lop
        ra.append(dict(command="create-" + k, params=p if k in ("hatch", "dimension-linear") else dict(p, layer=lop)))
    return ("system", dict(operation="batch", data=dict(commands=ra)))

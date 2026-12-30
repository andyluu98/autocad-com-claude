# -*- coding: utf-8 -*-
"""Ve cung mot mat bang bang tung cach vao ban ve MOI trong AutoCAD, do thoi gian, doi chieu hinh, luu van ban de dem token.

python chay.py <cach> <so tang> <so lan>    cach: mcp_tung mcp_batch mcp_lisp com com_toi_uu rust
Ban chi tiet: them tien to ct_ : ct_mcp_tung ct_mcp_batch ct_lisp ct_com ct_com_tung_net ct_rust ct_blood
Bien moi truong: AUTOCAD_MCP_SRC (thu muc src cua autocad-mcp), VE_NHA_EXE (file exe Rust).
Thoi gian chi tinh phan ve (sau khi da co ban ve moi), chua tinh thoi gian Claude viet.
Ban ve do script nay tao se dong lai, khong luu, tru khi dat GIU=1.
"""
import asyncio, collections, contextlib, io, json, os, runpy, subprocess, sys, time
from pathlib import Path
D = Path(__file__).resolve().parent
sys.path.insert(0, str(D)); sys.path.insert(0, str(D.parents[1]))
import acadcom
from acadcom import Acad, retry
import lenh_mcp as L
import lenh_ct as LCT

cach, tang, lan = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
CT = cach.startswith("ct_")
if CT: L = LCT

def soi(doc):
    """Dau van tay hinh hoc: so doi tuong theo loai va tong toa do khung bao."""
    ms = retry(lambda: doc.ModelSpace); dem = collections.Counter(); tong = 0.0; lop = collections.Counter()
    for i in range(retry(lambda: ms.Count)):
        e = retry(lambda: ms.Item(i)); k = retry(lambda: e.ObjectName).replace("AcDb", "")
        dem["Dimension" if "Dimension" in k else k] += 1; lop[retry(lambda: e.Layer)] += 1
        if k in ("Line", "Polyline", "Arc", "Circle") and not (CT and tang > 1):
            a, b = retry(lambda: e.GetBoundingBox()); tong += a[0] + 3 * a[1] + 7 * b[0] + 11 * b[1]
    return dict(sorted(dem.items())), dict(sorted(lop.items())), round(tong)

def moi():
    cad = Acad(live=False); cad.new_drawing(); cad.text_font("Arial"); cad.setvar("DIMSCALE", 100.0); return cad

def script(f):
    t = [0.0]; goc_new, goc_fin = Acad.new_drawing, Acad.finish; giu = {}
    def nd(self): r = goc_new(self); t[0] = time.perf_counter(); return r
    def fi(self, *a): r = goc_fin(self, *a); giu["s"] = time.perf_counter() - t[0]; giu["doc"] = self.doc; return r
    from acadcom.dxf import DxfCad
    dn, df = DxfCad.new_drawing, DxfCad.finish
    def nd2(self, *a): t[0] = time.perf_counter(); return dn(self, *a)
    def fi2(self, *a): r = df(self, *a); giu["s"] = time.perf_counter() - t[0]; giu["doc"] = getattr(self, "acad_doc", None); return r
    DxfCad.new_drawing, DxfCad.finish = nd2, fi2
    Acad.new_drawing, Acad.finish = nd, fi; av = sys.argv; sys.argv = [f, str(tang)]; out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out): runpy.run_path(str(D / f))
    finally: Acad.new_drawing, Acad.finish = goc_new, goc_fin; DxfCad.new_drawing, DxfCad.finish = dn, df; sys.argv = av
    return giu["s"], giu["doc"], [("python", (D / f).read_text(encoding="utf-8"))], [out.getvalue().strip()]

async def mcp(kieu):
    sys.path.insert(0, os.environ["AUTOCAD_MCP_SRC"])
    import structlog, logging; structlog.configure(wrapper_class=structlog.make_filtering_bound_logger(logging.CRITICAL))
    from autocad_mcp.backends.file_ipc import FileIPCBackend
    cad = Acad(live=False)
    if CT: from acadcom import nha; nha.bat_dau(cad)
    else: cad = moi()
    b = FileIPCBackend(); r = await b.initialize()
    if CT:
        import autocad_mcp.backends.file_ipc as fi; fi.TIMEOUT = 280.0 if "batch" in cach else 15.0
    if not r.ok: sys.exit("MCP: " + str(r.error))
    J = lambda r: json.dumps(r.to_dict(), ensure_ascii=False)
    vao, ra = [], []; t = time.perf_counter()
    if kieu.endswith("mcp_batch"):
        v = L.batch(tang); vao.append(v); ra.append(J(await b.batch(v[1]["data"]["commands"])))
    elif kieu.endswith("lisp"):
        f, ham = ("ct_lisp.lsp", "ve-ct") if CT else ("ve_lisp.lsp", "ve-nha")
        code = (D / f).read_text(encoding="utf-8").replace(f"(c:{ham} 1)", f"(c:{ham} {tang})")
        vao.append(("system", dict(operation="execute_lisp", data=dict(code=code)))); ra.append(J(await b.execute_lisp(code)))
    else:
        for ten, p in L.tung_lenh(tang):
            op, d = p["operation"], p.get("data", {}); lop = p.get("layer")
            if ten == "layer": r = await (b.layer_create(p["name"], p["color"]) if op == "create" else b.layer_set_current(p["name"]))
            elif op in ("create_line", "create_rectangle"): r = await getattr(b, op)(p["x1"], p["y1"], p["x2"], p["y2"], lop)
            elif op == "create_circle": r = await b.create_circle(d["cx"], d["cy"], d["radius"], lop)
            elif op == "create_arc": r = await b.create_arc(d["cx"], d["cy"], d["radius"], d["start_angle"], d["end_angle"], lop)
            elif op == "create_hatch": r = await b.create_hatch(p["entity_id"], d["pattern"], d.get("scale"), None)
            elif op == "create_text": r = await b.create_text(d["x"], d["y"], d["text"], d["height"], 0.0, d["layer"], None)
            else: r = await b.create_dimension_linear(d["x1"], d["y1"], d["x2"], d["y2"], d["dim_x"], d["dim_y"])
            vao.append((ten, p)); ra.append(J(r))
    s = time.perf_counter() - t
    return s, cad.doc, vao, ra

def rust(kieu="rust"):
    exe = os.environ["VE_NHA_EXE"]; nguon = "rust/src/main.rs"
    if kieu != "rust": exe = exe.replace("ve_nha.exe", "ct.exe" if kieu == "ct_rust" else "ct_blood.exe"); nguon = "rust/src/chi_tiet.rs" if kieu == "ct_rust" else "blood/ve.blood"
    r = subprocess.run([exe, str(tang)], env=dict(os.environ, CT_TANG=str(tang)), timeout=120, capture_output=True, text=True, encoding="utf-8")
    if r.returncode: sys.exit(r.stderr)
    cad = Acad(live=False); s = float(r.stderr.split("=")[1])
    return s, cad.active, [("rust", (D / nguon).read_text(encoding="utf-8"))], [r.stdout.strip()]

for k in range(lan):
    s, doc, vao, ra = (script("ve_com.py") if cach == "com" else script("ve_com_toi_uu.py") if cach == "com_toi_uu"
                       else script(cach + ".py") if cach in ("ct_com", "ct_com_tung_net") else rust(cach) if cach in ("rust", "ct_rust", "ct_blood") else asyncio.run(mcp(cach)))
    dem, lop, tong = soi(doc)
    print(json.dumps(dict(cach=cach, tang=tang, giay=round(s, 3), n=sum(dem.values()), dem=dem, lop=lop, tong=tong,
                          kq=ra[-1][:160]), ensure_ascii=False), flush=True)
    if not (os.environ.get("GIU") and k == lan - 1): retry(lambda: doc.Close(False))
goi = lambda v: v[1] if v[0] in ("python", "rust") else json.dumps(dict(name="mcp__autocad-mcp__" + v[0], input=v[1]), ensure_ascii=False)
(D / "ket-qua" / f"{cach}_{tang}.json").write_text(json.dumps(dict(vao=[goi(v) for v in vao], ra=ra), ensure_ascii=False), encoding="utf-8")

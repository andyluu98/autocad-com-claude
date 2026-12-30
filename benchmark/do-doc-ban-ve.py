# -*- coding: utf-8 -*-
"""Do thoi gian doc ban ve: doc mot luot (mac dinh) so voi goi COM tung doi tuong, trong mot ban ve moi tu tao.

Chay: python benchmark/do-doc-ban-ve.py [N] [so-lan-moi] [so-lan-cu]     (mac dinh 2500 5 1)
Ban ve gom net, vong tron, chu, 100 block co thuoc tinh va 5 bang; dong khong luu khi do xong.
"""
import sys
import time
import warnings
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from acadcom import Acad, read, retry, vec  # noqa: E402

N, MOI, CU = (int(sys.argv[i]) if len(sys.argv) > i else m for i, m in ((1, 2500), (2, 5), (3, 1)))
warnings.simplefilter("error")  # doc mot luot ma phai quay ve cach cu thi dung lai, khong lay so sai
cad = Acad(live=False)
truoc = retry(lambda: cad.app.ActiveDocument)
d = cad.new_drawing()
try:
    b = retry(lambda: d.Blocks.Add(vec(0, 0, 0), "KHUNG TÊN"))
    retry(lambda: b.AddLine(vec(0, 0, 0), vec(420, 297, 0)))
    retry(lambda: b.AddAttribute(5, 0, "", vec(1, 1, 0), "SO_BV", "KT-01"))
    for i in range(100):
        retry(lambda: d.ModelSpace.InsertBlock(vec(i * 500, -500, 0), "KHUNG TÊN", 1, 1, 1, 0))
    for i in range(5):
        cad.table(i * 9000, -2000, [["TT", "Mô tả", "Khối lượng"]] + [[str(r), f"PL12x{r}00x500", f"{r * 1.5}"] for r in range(1, 12)], [600, 3200, 1500])
    for i in range(N - 105):
        cad.layer(f"Lớp {i // 100 % 20}")
        k = i % 5
        if k == 3:
            cad.text(f"Phòng số {i}", i, i, 250)
        elif k == 4:
            cad.circle(i, i, 5)
        else:
            cad.line(i, 0, i, 100)
    d = cad.doc
    kq = {}
    viec = {"survey": lambda: read.survey(d), "tables": lambda: read.tables(d), "title_blocks": lambda: read.title_blocks(d, ("KHUNG TÊN",))}
    for cach, gom, lan in (("mot luot", True, MOI), ("tung doi tuong", False, CU)):
        read.GOM = gom
        for ten, f in viec.items():
            g = []
            for _ in range(lan):
                t = time.perf_counter()
                r = f()
                g.append(time.perf_counter() - t)
                assert kq.setdefault(ten, r) == r, f"{ten}: hai cach doc khac nhau"
            if g:
                print(f"{cach:15} {ten:13} {kq['survey']['so_doi_tuong']} doi tuong:", " ".join(f"{x:.2f}" for x in g), "giay", flush=True)
    print("Ket qua cac lan doc trung nhau.")
finally:
    retry(lambda: d.Close(False))
    retry(lambda: truoc.Activate())

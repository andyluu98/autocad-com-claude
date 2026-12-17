# -*- coding: utf-8 -*-
"""Vi du 01: thong ke mot ban ve dang mo (CHI DOC, khong sua gi).

Chay:
    python examples/01_thong-ke-ban-ve.py              # ban ve dang hien tren man hinh
    python examples/01_thong-ke-ban-ve.py "ten-file"   # ban ve dang mo co ten chua "ten-file"
    python examples/01_thong-ke-ban-ve.py ban-ve.dxf   # doc file DXF bang ezdxf (chay duoc tren macOS)
Ket qua: in tom tat ra man hinh va ghi file JSON canh script (thong-ke-<ten>.json).
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from acadcom import open_for_read  # noqa: E402

doc, read, ten = open_for_read(sys.argv[1] if len(sys.argv) > 1 else None)
print("Dang doc:", ten)

t = time.perf_counter()
s = read.survey(doc)
s["giay"] = round(time.perf_counter() - t, 1)

print(f"\n{s['so_doi_tuong']} doi tuong, doc het {s['giay']} giay")
print("Loai:", ", ".join(f"{k} {v}" for k, v in s["loai"][:10]))
print("Lop nhieu nhat:", ", ".join(f"{k} {v}" for k, v in s["lop"][:10]))
print("Block:", ", ".join(f"{k} {v}" for k, v in s["block"][:10]))
print("Mau chu:", " | ".join(s["chu"][:15]))

out = Path(__file__).with_name(f"thong-ke-{Path(ten).stem}.json")
out.write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
print("\nDa ghi:", out)

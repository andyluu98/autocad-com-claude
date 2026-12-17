# -*- coding: utf-8 -*-
"""Ham dung chung cho doc qua COM (read.py) va doc file DXF (dxfread.py); khong can pywin32."""
from __future__ import annotations

import re


def clean_mtext(s: str) -> str:
    """Bo ma dinh dang MText (\\fArial...;  \\H2x;  \\P  {}) chi giu chu."""
    s = re.sub(r"\\[A-Za-z][^;\\{}]*;", "", s or "")
    s = s.replace("{", "").replace("}", "").replace("\\P", " ")
    return " ".join(s.split())


def frame_of(x: float, y: float, frames: list[dict]):
    """Khung ten chua diem (x, y), khong co thi None."""
    for f in frames:
        x0, y0, x1, y1 = f["bbox"]
        if x0 <= x <= x1 and y0 <= y <= y1:
            return f
    return None

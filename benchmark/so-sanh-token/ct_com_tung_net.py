import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from acadcom import connect, nha

TANG = int(sys.argv[1]) if len(sys.argv) > 1 else 1
cad = connect(gom=False, live=False)
nha.bat_dau(cad)
Y = [0, 4000, 8000, 12000, 16000]
PI = math.pi


def to(x0, y0, x1, y1, mau="ANSI31", ty_le=20):
    cad.hatch(cad.rect(x0, y0, x1, y1), mau, ty_le)


for t in range(TANG):
    cad.ox = t * 9000
    cad.layer("TRUC", 1)
    for i, x in enumerate([0, 5000]):
        cad.line(x, -1500, x, 17000)
        cad.circle(x, -1900, 400)
        cad.text(str(i + 1), x, -1900, 300)
    for i, y in enumerate(Y):
        cad.line(-1500, y, 6000, y)
        cad.circle(-1900, y, 400)
        cad.text("ABCDE"[i], -1900, y, 300)
    cad.layer("TUONG", 7)
    to(-110, -110, 110, 16110)
    to(4890, -110, 5110, 16110)
    to(110, -110, 1000, 110)
    to(4000, -110, 4890, 110)
    to(110, 15890, 1500, 16110)
    to(3500, 15890, 4890, 16110)
    for y in Y[1:4]:
        to(110, y - 55, 3700, y + 55)
        to(4600, y - 55, 4890, y + 55)
    cad.layer("COT", 2)
    for y in Y:
        for x in (0, 5000):
            to(x - 150, y - 150, x + 150, y + 150, "SOLID")
    cad.layer("CUA", 3)
    for y in Y[1:4]:
        cad.line(3700, y, 3700, y + 900)
        cad.arc(3700, y, 900, 0, PI / 2)
        cad.circle(4150, y - 350, 200)
        cad.text("D1", 4150, y - 350, 150)
    cad.line(1000, 0, 1000, 1500)
    cad.arc(1000, 0, 1500, 0, PI / 2)
    cad.line(4000, 0, 4000, 1500)
    cad.arc(4000, 0, 1500, PI / 2, PI)
    cad.rect(1500, 15890, 3500, 16110)
    cad.line(1500, 16000, 3500, 16000)
    for s, x, y in [("D2", 2500, -500), ("S1", 2500, 16500)]:
        cad.circle(x, y, 200)
        cad.text(s, x, y, 150)
    cad.layer("GACH", 9)
    for y in Y[:4]:
        for i in range(1, 8):
            cad.line(110 + i * 600, y + 110, 110 + i * 600, y + 3890)
        for i in range(1, 7):
            cad.line(110, y + 110 + i * 600, 4890, y + 110 + i * 600)
    cad.layer("THANG", 8)
    cad.rect(300, 8200, 3300, 9200)
    for i in range(13):
        cad.line(300 + i * 250, 8200, 300 + i * 250, 9200)
    for i in range(12):
        cad.text(str(i + 1), 425 + i * 250, 8350, 100)
    cad.layer("NOITHAT", 6)
    cad.rect(1600, 700, 3400, 3700)
    cad.rect(1750, 1300, 3250, 1800)
    cad.rect(1750, 2700, 3250, 3100)
    for x in (1600, 3400):
        for y in (1200, 3200):
            cad.circle(x, y, 180)
    cad.rect(300, 5000, 1100, 7400)
    for i in range(3):
        cad.rect(400, 5050 + i * 780, 1050, 5790 + i * 780)
    cad.rect(1800, 13200, 3200, 14000)
    for i in range(3):
        cad.rect(1850 + i * 450, 12950, 2200 + i * 450, 13150)
        cad.rect(1850 + i * 450, 14050, 2200 + i * 450, 14250)
    cad.rect(110, 15290, 3000, 15890)
    for x in (500, 900):
        for y in (15440, 15740):
            cad.circle(x, y, 110)
            cad.circle(x, y, 60)
    cad.rect(1800, 15390, 2500, 15790)
    cad.circle(2150, 15590, 40)
    cad.layer("CAY", 3)
    for x, y in [(600, 600), (4400, 7400), (4400, 11400), (4400, 15400)]:
        cad.circle(x, y, 300)
        for k in range(12):
            a = k * PI / 6
            cad.line(x, y, x + 300 * math.cos(a), y + 300 * math.sin(a))
    cad.layer("CHU", 2)
    for i, s in enumerate(["Gara", "Phòng khách", "Cầu thang", "Bếp"]):
        cad.text(s, 2500, 2000 + 4000 * i, 250)
    cad.text(f"MẶT BẰNG TẦNG {t + 1}", 2500, -3000, 400)
    cad.layer("KICHTHUOC", 4)
    for a, b in zip(Y, Y[1:]):
        cad.dim(0, a, 0, b, -800, a)
    cad.dim(5000, 0, 5000, 16000, 6500, 0)
    cad.dim(0, 0, 5000, 0, 0, -1300)
    for a, b in [(0, 1000), (1000, 4000), (4000, 5000)]:
        cad.dim(a, 0, b, 0, a, -900)
    for a, b in [(0, 1500), (1500, 3500), (3500, 5000)]:
        cad.dim(a, 16000, b, 16000, a, 17000)
    cad.layer("BANG", 7)
    for i in range(9):
        cad.line(0, -4000 - i * 400, 5000, -4000 - i * 400)
    for x in (0, 800, 2600, 3800, 5000):
        cad.line(x, -4000, x, -7200)
    bang = [("STT", "Loại", "Rộng", "Cao"), ("1", "Cửa đi D1", "900", "2200"), ("2", "Cửa đi D1", "900", "2200"),
            ("3", "Cửa đi D1", "900", "2200"), ("4", "Cửa chính D2", "3000", "2800"), ("5", "Cửa sổ S1", "2000", "1500"),
            ("6", "Ô thoáng", "600", "400"), ("", "Tổng", "", "")]
    for i, d in enumerate(bang):
        for x, s in zip((400, 1700, 3200, 4400), d):
            if s:
                cad.text(s, x, -4200 - i * 400, 160)
cad.finish()
print("xong", cad.count, "doi tuong")

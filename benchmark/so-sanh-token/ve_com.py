import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from acadcom import connect

TANG = int(sys.argv[1]) if len(sys.argv) > 1 else 1
cad = connect()
cad.new_drawing()
cad.text_font("Arial")
cad.setvar("DIMSCALE", 100)
Y = [0, 4000, 8000, 12000, 16000]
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
    cad.rect(-110, -110, 110, 16110)
    cad.rect(4890, -110, 5110, 16110)
    cad.rect(110, -110, 1000, 110)
    cad.rect(4000, -110, 4890, 110)
    cad.rect(110, 15890, 1500, 16110)
    cad.rect(3500, 15890, 4890, 16110)
    for y in Y[1:4]:
        cad.rect(110, y - 55, 3700, y + 55)
        cad.rect(4600, y - 55, 4890, y + 55)
    cad.layer("CUA", 3)
    PI = 3.14159265
    for y in Y[1:4]:
        cad.line(3700, y, 3700, y + 900)
        cad.arc(3700, y, 900, 0, PI / 2)
    cad.line(1000, 0, 1000, 1500)
    cad.arc(1000, 0, 1500, 0, PI / 2)
    cad.line(4000, 0, 4000, 1500)
    cad.arc(4000, 0, 1500, PI / 2, PI)
    cad.rect(1500, 15890, 3500, 16110)
    cad.line(1500, 16000, 3500, 16000)
    cad.layer("THANG", 8)
    cad.rect(300, 8200, 3300, 9200)
    for i in range(13):
        cad.line(300 + i * 250, 8200, 300 + i * 250, 9200)
    cad.layer("CHU", 2)
    for i, s in enumerate(["Gara", "Phòng khách", "Cầu thang", "Bếp"]):
        cad.text(s, 2500, 2000 + 4000 * i, 250)
    cad.text(f"MẶT BẰNG TẦNG {t + 1}", 2500, -3000, 400)
    cad.layer("KICHTHUOC", 4)
    for a, b in zip(Y, Y[1:]):
        cad.dim(0, a, 0, b, -800, a)
    cad.dim(5000, 0, 5000, 16000, 6500, 0)
    cad.dim(0, 0, 5000, 0, 0, -1000)
cad.finish()
print("xong", cad.count, "doi tuong")

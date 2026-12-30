import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from acadcom import connect, nha

TANG = int(sys.argv[1]) if len(sys.argv) > 1 else 1
cad = connect()
nha.bat_dau(cad)
Y = [0, 4000, 8000, 12000, 16000]
for t in range(TANG):
    cad.ox = t * 9000
    nha.truc(cad, [0, 5000], Y)
    nha.tuong(cad, 0, -110, 0, 16110, 220)
    nha.tuong(cad, 5000, -110, 5000, 16110, 220)
    nha.tuong(cad, 110, 0, 4890, 0, 220, [(1000, 4000)])
    nha.tuong(cad, 110, 16000, 4890, 16000, 220, [(1500, 3500)])
    for y in Y[1:4]:
        nha.tuong(cad, 110, y, 4890, y, 110, [(3700, 4600)])
        nha.cua_di(cad, 3700, y, 900)
    nha.cua_di(cad, 1000, 0, 1500)
    nha.cua_di(cad, 4000, 0, 1500, dong=180)
    nha.cua_so(cad, 1500, 16000, 3500, 16000)
    nha.thang(cad, 300, 8200, 3000, 1000, 12)
    nha.chu(cad, [(s, 2500, 2000 + 4000 * i) for i, s in enumerate(["Gara", "Phòng khách", "Cầu thang", "Bếp"])])
    nha.chu(cad, [(f"MẶT BẰNG TẦNG {t + 1}", 2500, -3000)], 400)
    nha.kich_thuoc(cad, Y, 0, -800, doc=True)
    nha.kich_thuoc(cad, [0, 16000], 5000, 6500, doc=True)
    nha.kich_thuoc(cad, [0, 5000], 0, -1000)
cad.finish()
print("xong", cad.count, "doi tuong")

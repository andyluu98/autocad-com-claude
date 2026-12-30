use crate::cad::Cad;
use std::f64::consts::PI;

pub fn ve(cad: &mut Cad, tang: usize) {
    let ys = [0.0, 4000.0, 8000.0, 12000.0, 16000.0];
    for t in 0..tang {
        cad.ox = t as f64 * 9000.0;
        cad.layer("TRUC", 1);
        for (i, x) in [0.0, 5000.0].into_iter().enumerate() {
            cad.line(x, -1500.0, x, 17000.0);
            cad.circle(x, -1900.0, 400.0);
            cad.text(&(i + 1).to_string(), x, -1900.0, 300.0);
        }
        for (s, y) in ["A", "B", "C", "D", "E"].into_iter().zip(ys) {
            cad.line(-1500.0, y, 6000.0, y);
            cad.circle(-1900.0, y, 400.0);
            cad.text(s, -1900.0, y, 300.0);
        }
        cad.layer("TUONG", 7);
        cad.to(-110.0, -110.0, 110.0, 16110.0, "ANSI31", 20.0);
        cad.to(4890.0, -110.0, 5110.0, 16110.0, "ANSI31", 20.0);
        cad.to(110.0, -110.0, 1000.0, 110.0, "ANSI31", 20.0);
        cad.to(4000.0, -110.0, 4890.0, 110.0, "ANSI31", 20.0);
        cad.to(110.0, 15890.0, 1500.0, 16110.0, "ANSI31", 20.0);
        cad.to(3500.0, 15890.0, 4890.0, 16110.0, "ANSI31", 20.0);
        for &y in &ys[1..4] {
            cad.to(110.0, y - 55.0, 3700.0, y + 55.0, "ANSI31", 20.0);
            cad.to(4600.0, y - 55.0, 4890.0, y + 55.0, "ANSI31", 20.0);
        }
        cad.layer("COT", 2);
        for y in ys {
            for x in [0.0, 5000.0] {
                cad.to(x - 150.0, y - 150.0, x + 150.0, y + 150.0, "SOLID", 1.0);
            }
        }
        cad.layer("CUA", 3);
        for &y in &ys[1..4] {
            cad.line(3700.0, y, 3700.0, y + 900.0);
            cad.arc(3700.0, y, 900.0, 0.0, PI / 2.0);
            cad.circle(4150.0, y - 350.0, 200.0);
            cad.text("D1", 4150.0, y - 350.0, 150.0);
        }
        cad.line(1000.0, 0.0, 1000.0, 1500.0);
        cad.arc(1000.0, 0.0, 1500.0, 0.0, PI / 2.0);
        cad.line(4000.0, 0.0, 4000.0, 1500.0);
        cad.arc(4000.0, 0.0, 1500.0, PI / 2.0, PI);
        cad.rect(1500.0, 15890.0, 3500.0, 16110.0);
        cad.line(1500.0, 16000.0, 3500.0, 16000.0);
        for (s, x, y) in [("D2", 2500.0, -500.0), ("S1", 2500.0, 16500.0)] {
            cad.circle(x, y, 200.0);
            cad.text(s, x, y, 150.0);
        }
        cad.layer("GACH", 9);
        for &y in &ys[..4] {
            for i in 1..8 {
                cad.line(110.0 + i as f64 * 600.0, y + 110.0, 110.0 + i as f64 * 600.0, y + 3890.0);
            }
            for i in 1..7 {
                cad.line(110.0, y + 110.0 + i as f64 * 600.0, 4890.0, y + 110.0 + i as f64 * 600.0);
            }
        }
        cad.layer("THANG", 8);
        cad.rect(300.0, 8200.0, 3300.0, 9200.0);
        for i in 0..13 {
            cad.line(300.0 + i as f64 * 250.0, 8200.0, 300.0 + i as f64 * 250.0, 9200.0);
        }
        for i in 0..12 {
            cad.text(&(i + 1).to_string(), 425.0 + i as f64 * 250.0, 8350.0, 100.0);
        }
        cad.layer("NOITHAT", 6);
        cad.rect(1600.0, 700.0, 3400.0, 3700.0);
        cad.rect(1750.0, 1300.0, 3250.0, 1800.0);
        cad.rect(1750.0, 2700.0, 3250.0, 3100.0);
        for x in [1600.0, 3400.0] {
            for y in [1200.0, 3200.0] {
                cad.circle(x, y, 180.0);
            }
        }
        cad.rect(300.0, 5000.0, 1100.0, 7400.0);
        for i in 0..3 {
            cad.rect(400.0, 5050.0 + i as f64 * 780.0, 1050.0, 5790.0 + i as f64 * 780.0);
        }
        cad.rect(1800.0, 13200.0, 3200.0, 14000.0);
        for i in 0..3 {
            cad.rect(1850.0 + i as f64 * 450.0, 12950.0, 2200.0 + i as f64 * 450.0, 13150.0);
            cad.rect(1850.0 + i as f64 * 450.0, 14050.0, 2200.0 + i as f64 * 450.0, 14250.0);
        }
        cad.rect(110.0, 15290.0, 3000.0, 15890.0);
        for x in [500.0, 900.0] {
            for y in [15440.0, 15740.0] {
                cad.circle(x, y, 110.0);
                cad.circle(x, y, 60.0);
            }
        }
        cad.rect(1800.0, 15390.0, 2500.0, 15790.0);
        cad.circle(2150.0, 15590.0, 40.0);
        cad.layer("CAY", 3);
        for (x, y) in [(600.0, 600.0), (4400.0, 7400.0), (4400.0, 11400.0), (4400.0, 15400.0)] {
            cad.circle(x, y, 300.0);
            for k in 0..12 {
                let a = k as f64 * PI / 6.0;
                cad.line(x, y, x + 300.0 * a.cos(), y + 300.0 * a.sin());
            }
        }
        cad.layer("CHU", 2);
        for (i, s) in ["Gara", "Phòng khách", "Cầu thang", "Bếp"].into_iter().enumerate() {
            cad.text(s, 2500.0, 2000.0 + 4000.0 * i as f64, 250.0);
        }
        cad.text(&format!("MẶT BẰNG TẦNG {}", t + 1), 2500.0, -3000.0, 400.0);
        cad.layer("KICHTHUOC", 4);
        for w in ys.windows(2) {
            cad.dim(0.0, w[0], 0.0, w[1], -800.0, w[0]);
        }
        cad.dim(5000.0, 0.0, 5000.0, 16000.0, 6500.0, 0.0);
        cad.dim(0.0, 0.0, 5000.0, 0.0, 0.0, -1300.0);
        for (a, b) in [(0.0, 1000.0), (1000.0, 4000.0), (4000.0, 5000.0)] {
            cad.dim(a, 0.0, b, 0.0, a, -900.0);
        }
        for (a, b) in [(0.0, 1500.0), (1500.0, 3500.0), (3500.0, 5000.0)] {
            cad.dim(a, 16000.0, b, 16000.0, a, 17000.0);
        }
        cad.layer("BANG", 7);
        for i in 0..9 {
            cad.line(0.0, -4000.0 - i as f64 * 400.0, 5000.0, -4000.0 - i as f64 * 400.0);
        }
        for x in [0.0, 800.0, 2600.0, 3800.0, 5000.0] {
            cad.line(x, -4000.0, x, -7200.0);
        }
        let bang = [["STT", "Loại", "Rộng", "Cao"], ["1", "Cửa đi D1", "900", "2200"], ["2", "Cửa đi D1", "900", "2200"],
            ["3", "Cửa đi D1", "900", "2200"], ["4", "Cửa chính D2", "3000", "2800"], ["5", "Cửa sổ S1", "2000", "1500"],
            ["6", "Ô thoáng", "600", "400"], ["", "Tổng", "", ""]];
        for (i, d) in bang.iter().enumerate() {
            for (x, s) in [400.0, 1700.0, 3200.0, 4400.0].into_iter().zip(d) {
                if !s.is_empty() {
                    cad.text(s, x, -4200.0 - i as f64 * 400.0, 160.0);
                }
            }
        }
    }
}

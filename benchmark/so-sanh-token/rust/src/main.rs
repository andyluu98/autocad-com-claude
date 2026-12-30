mod cad;
use cad::Cad;
use std::f64::consts::PI;

fn main() {
    let tang: usize = std::env::args().nth(1).and_then(|s| s.parse().ok()).unwrap_or(1);
    let mut cad = Cad::new_drawing();
    cad.setvar("DIMSCALE", 100);
    let ys = [0.0, 4000.0, 8000.0, 12000.0, 16000.0];
    for t in 0..tang {
        cad.ox = t as f64 * 9000.0;
        cad.layer("TRUC", 1);
        for (i, &x) in [0.0, 5000.0].iter().enumerate() {
            cad.line(x, -1500.0, x, 17000.0);
            cad.circle(x, -1900.0, 400.0);
            cad.text(&(i + 1).to_string(), x, -1900.0, 300.0);
        }
        for (&y, s) in ys.iter().zip(["A", "B", "C", "D", "E"]) {
            cad.line(-1500.0, y, 6000.0, y);
            cad.circle(-1900.0, y, 400.0);
            cad.text(s, -1900.0, y, 300.0);
        }
        cad.layer("TUONG", 7);
        cad.rect(-110.0, -110.0, 110.0, 16110.0);
        cad.rect(4890.0, -110.0, 5110.0, 16110.0);
        cad.rect(110.0, -110.0, 1000.0, 110.0);
        cad.rect(4000.0, -110.0, 4890.0, 110.0);
        cad.rect(110.0, 15890.0, 1500.0, 16110.0);
        cad.rect(3500.0, 15890.0, 4890.0, 16110.0);
        for &y in &ys[1..4] {
            cad.rect(110.0, y - 55.0, 3700.0, y + 55.0);
            cad.rect(4600.0, y - 55.0, 4890.0, y + 55.0);
        }
        cad.layer("CUA", 3);
        for &y in &ys[1..4] {
            cad.line(3700.0, y, 3700.0, y + 900.0);
            cad.arc(3700.0, y, 900.0, 0.0, PI / 2.0);
        }
        cad.line(1000.0, 0.0, 1000.0, 1500.0);
        cad.arc(1000.0, 0.0, 1500.0, 0.0, PI / 2.0);
        cad.line(4000.0, 0.0, 4000.0, 1500.0);
        cad.arc(4000.0, 0.0, 1500.0, PI / 2.0, PI);
        cad.rect(1500.0, 15890.0, 3500.0, 16110.0);
        cad.line(1500.0, 16000.0, 3500.0, 16000.0);
        cad.layer("THANG", 8);
        cad.rect(300.0, 8200.0, 3300.0, 9200.0);
        for i in 0..13 {
            let x = 300.0 + i as f64 * 250.0;
            cad.line(x, 8200.0, x, 9200.0);
        }
        cad.layer("CHU", 2);
        for (i, s) in ["Gara", "Phòng khách", "Cầu thang", "Bếp"].iter().enumerate() {
            cad.text(s, 2500.0, 2000.0 + 4000.0 * i as f64, 250.0);
        }
        cad.text(&format!("MẶT BẰNG TẦNG {}", t + 1), 2500.0, -3000.0, 400.0);
        cad.layer("KICHTHUOC", 4);
        for w in ys.windows(2) {
            cad.dim(0.0, w[0], 0.0, w[1], -800.0, w[0]);
        }
        cad.dim(5000.0, 0.0, 5000.0, 16000.0, 6500.0, 0.0);
        cad.dim(0.0, 0.0, 5000.0, 0.0, 0.0, -1000.0);
    }
    cad.finish();
    println!("xong {} doi tuong", cad.count);
}

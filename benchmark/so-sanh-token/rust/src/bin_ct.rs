//! Chay ban chi tiet: `ct <so tang>` ve vao AutoCAD, `ct <so tang> rong <so lan>` chi do phan tinh hinh.
mod cad;
mod chi_tiet;
fn main() {
    let a: Vec<String> = std::env::args().collect();
    let tang = a[1].parse().unwrap();
    if a.get(2).map(|s| s == "rong").unwrap_or(false) {
        let lan: u32 = a[3].parse().unwrap();
        let mut c = cad::Cad::gia();
        let t = std::time::Instant::now();
        for _ in 0..lan { c.count = 0; c.tong = 0.0; chi_tiet::ve(&mut c, std::hint::black_box(tang)); }
        println!("rust {} doi tuong, tong {:.0}, {:.4} ms", c.count, c.tong, t.elapsed().as_secs_f64() * 1000.0 / lan as f64);
        return;
    }
    let mut c = cad::Cad::bat_dau();
    chi_tiet::ve(&mut c, tang);
    c.finish();
    println!("xong {} doi tuong", c.count);
}

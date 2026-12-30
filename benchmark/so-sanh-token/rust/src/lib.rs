//! Cung lop COM do, xuat ra dang ham C de Blood goi (Blood chua co thu vien COM chung).
#![allow(dead_code)]
mod cad;
use cad::Cad;
use std::cell::RefCell;
thread_local!(static C: RefCell<Option<Cad>> = RefCell::new(None));
fn w<R>(f: impl FnOnce(&mut Cad) -> R) -> R { C.with(|c| f(c.borrow_mut().as_mut().expect("chua goi cad_bat_dau"))) }
unsafe fn s<'a>(p: *const u8, n: usize) -> &'a str { std::str::from_utf8(std::slice::from_raw_parts(p, n)).unwrap() }
#[no_mangle] pub extern "C" fn cad_bat_dau() { let c = Cad::bat_dau(); C.with(|x| *x.borrow_mut() = Some(c)); }
#[no_mangle] pub extern "C" fn cad_ox(x: f64) { w(|c| c.ox = x) }
#[no_mangle] pub unsafe extern "C" fn cad_layer(p: *const u8, n: usize, mau: i32) { w(|c| c.layer(s(p, n), mau)) }
#[no_mangle] pub extern "C" fn cad_line(a: f64, b: f64, x: f64, y: f64) { w(|c| c.line(a, b, x, y)) }
#[no_mangle] pub extern "C" fn cad_rect(a: f64, b: f64, x: f64, y: f64) { w(|c| c.rect(a, b, x, y)) }
#[no_mangle] pub unsafe extern "C" fn cad_to(a: f64, b: f64, x: f64, y: f64, p: *const u8, n: usize, k: f64) { w(|c| c.to(a, b, x, y, s(p, n), k)) }
#[no_mangle] pub extern "C" fn cad_circle(x: f64, y: f64, r: f64) { w(|c| c.circle(x, y, r)) }
#[no_mangle] pub extern "C" fn cad_arc(x: f64, y: f64, r: f64, a: f64, b: f64) { w(|c| c.arc(x, y, r, a, b)) }
#[no_mangle] pub unsafe extern "C" fn cad_text(p: *const u8, n: usize, x: f64, y: f64, h: f64) { w(|c| c.text(s(p, n), x, y, h)) }
#[no_mangle] pub extern "C" fn cad_dim(a: f64, b: f64, x: f64, y: f64, u: f64, v: f64) { w(|c| c.dim(a, b, x, y, u, v)) }
#[no_mangle] pub extern "C" fn cad_finish() { w(|c| c.finish()); C.with(|c| drop(c.borrow_mut().take())) }

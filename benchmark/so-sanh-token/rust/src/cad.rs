//! Tuong duong acadcom/core.py: goi AutoCAD dang mo qua COM (IDispatch), khong tinh vao token cua ban ve.
use std::{cell::RefCell, collections::HashMap, mem::ManuallyDrop, thread::sleep, time::Duration};
use windows::core::{BSTR, ComInterface, GUID, HSTRING, IUnknown, Interface, PCWSTR, Result};
use windows::Win32::System::Com::*;
use windows::Win32::System::Ole::*;
use windows::Win32::System::Variant::*;

fn var(vt: VARENUM, f: impl FnOnce(&mut VARIANT_0_0_0)) -> VARIANT {
    let mut v = VARIANT::default();
    unsafe { let i = &mut *v.Anonymous.Anonymous; i.vt = vt; f(&mut i.Anonymous); }
    v
}
fn f(x: f64) -> VARIANT { var(VT_R8, |a| a.dblVal = x) }
fn n(x: i32) -> VARIANT { var(VT_I4, |a| a.lVal = x) }
fn b(x: bool) -> VARIANT { var(VT_BOOL, |a| a.boolVal = x.into()) }
fn s(x: &str) -> VARIANT { var(VT_BSTR, |a| a.bstrVal = ManuallyDrop::new(BSTR::from(x))) }
fn o(d: &IDispatch) -> VARIANT { let d = d.clone(); var(VT_DISPATCH, |a| a.pdispVal = ManuallyDrop::new(Some(d))) }
fn arr(c: &[f64]) -> VARIANT {
    unsafe {
        let p = SafeArrayCreateVector(VT_R8, 0, c.len() as u32);
        for (i, x) in c.iter().enumerate() { SafeArrayPutElement(p, &(i as i32), x as *const f64 as *const _).unwrap(); }
        var(VARENUM(VT_ARRAY.0 | VT_R8.0), |a| a.parray = p)
    }
}
fn arr_obj(d: &IDispatch) -> VARIANT {
    unsafe {
        let p = SafeArrayCreateVector(VT_DISPATCH, 0, 1);
        SafeArrayPutElement(p, &0, d.as_raw() as *const _).unwrap();
        var(VARENUM(VT_ARRAY.0 | VT_DISPATCH.0), |a| a.parray = p)
    }
}
fn disp(v: VARIANT) -> IDispatch { unsafe { (*v.Anonymous.Anonymous.Anonymous.pdispVal).clone().unwrap() } }

pub struct Cad { app: IDispatch, doc: IDispatch, ms: IDispatch, ids: RefCell<HashMap<String, i32>>, pub ox: f64, pub count: usize, t0: std::time::Instant, pub rong: bool, pub tong: f64 }
impl Cad {
    fn call(&self, d: &IDispatch, name: &str, kind: DISPATCH_FLAGS, mut args: Vec<VARIANT>) -> Result<VARIANT> {
        args.reverse();
        let mut tries = 0;
        loop {
            let r: Result<VARIANT> = (|| unsafe {
                let key = format!("{:p}{name}", d.as_raw());
                let cached = self.ids.borrow().get(&key).copied();
                let id = match cached { Some(i) => i, None => {
                    let h = HSTRING::from(name); let mut id = 0;
                    d.GetIDsOfNames(&GUID::zeroed(), &PCWSTR(h.as_ptr()), 1, 0x400, &mut id)?;
                    // chi nho dispid cua ModelSpace (doi tuong song suot phien), dia chi doi tuong tam co the bi dung lai
                    if self.ms.as_raw() == d.as_raw() { self.ids.borrow_mut().insert(key, id); }
                    id } };
                let mut put = -3i32;
                let mut p = DISPPARAMS { rgvarg: args.as_mut_ptr(), cArgs: args.len() as u32, ..Default::default() };
                if kind == DISPATCH_PROPERTYPUT { p.rgdispidNamedArgs = &mut put; p.cNamedArgs = 1; }
                let mut out = VARIANT::default();
                d.Invoke(id, &GUID::zeroed(), 0x400, kind, &p, Some(&mut out), None, None)?;
                Ok(out)
            })();
            match r {
                Err(ref e) if [0x80010001u32, 0x8001010A].contains(&(e.code().0 as u32)) && tries < 100 => { tries += 1; sleep(Duration::from_millis(100)); }
                r => { for v in args.iter_mut() { unsafe { let _ = VariantClear(v); } } return r; }
            }
        }
    }
    fn get(&self, d: &IDispatch, name: &str) -> IDispatch { disp(self.call(d, name, DISPATCH_PROPERTYGET, vec![]).unwrap()) }
    fn put(&self, d: &IDispatch, name: &str, v: VARIANT) { self.call(d, name, DISPATCH_PROPERTYPUT, vec![v]).unwrap(); }
    fn m(&self, d: &IDispatch, name: &str, a: Vec<VARIANT>) -> IDispatch { disp(self.call(d, name, DISPATCH_METHOD, a).unwrap()) }
    fn add(&mut self, name: &str, a: Vec<VARIANT>) -> IDispatch { self.count += 1; self.m(&self.ms, name, a) }
    fn p(&self, x: f64, y: f64) -> VARIANT { arr(&[x + self.ox, y, 0.0]) }

    pub fn new_drawing() -> Self {
        unsafe {
            CoInitializeEx(None, COINIT_APARTMENTTHREADED).unwrap();
            let clsid = CLSIDFromProgID(&HSTRING::from("AutoCAD.Application")).unwrap();
            let mut u: Option<IUnknown> = None;
            GetActiveObject(&clsid, None, &mut u).expect("Chua mo AutoCAD");
            let app: IDispatch = u.unwrap().cast().unwrap();
            let mut c = Cad { doc: app.clone(), ms: app.clone(), app, ids: Default::default(), ox: 0.0, count: 0, t0: std::time::Instant::now(), rong: false, tong: 0.0 };
            let docs = c.get(&c.app, "Documents");
            c.doc = c.m(&docs, "Add", vec![]);
            sleep(Duration::from_secs(1));
            c.ms = c.get(&c.doc, "ModelSpace");
            c.ids.borrow_mut().clear();
            c.setvar("INSUNITS", 4);
            c.t0 = std::time::Instant::now();
            let st = c.get(&c.doc, "ActiveTextStyle");
            c.call(&st, "SetFont", DISPATCH_METHOD, vec![s("Arial"), b(false), b(false), n(0), n(0)]).unwrap();
            c
        }
    }
    /// Chi dem va cong toa do, khong goi AutoCAD (do rieng phan tinh hinh).
    pub fn gia() -> Self {
        // IDispatch bat ky de lap cho trong: khong bao gio duoc goi khi rong = true
        unsafe {
            CoInitializeEx(None, COINIT_APARTMENTTHREADED).unwrap();
            let id = CLSIDFromProgID(&HSTRING::from("Scripting.Dictionary")).unwrap();
            let d: IDispatch = CoCreateInstance(&id, None, CLSCTX_INPROC_SERVER).unwrap();
            Cad { app: d.clone(), doc: d.clone(), ms: d, ids: Default::default(), ox: 0.0, count: 0, t0: std::time::Instant::now(), rong: true, tong: 0.0 }
        }
    }
    /// Kieu kich thuoc va chu nhu nha.bat_dau() ben Python.
    pub fn bat_dau() -> Self {
        let c = Self::new_drawing();
        for (k, v) in [("DIMSCALE", 100.0), ("DIMTXT", 2.5), ("DIMASZ", 1.5), ("DIMGAP", 0.8), ("DIMEXE", 1.0)] {
            c.call(&c.doc, "SetVariable", DISPATCH_METHOD, vec![s(k), f(v)]).unwrap();
        }
        for (k, v) in [("DIMTAD", 1i16), ("DIMDEC", 0)] {
            c.call(&c.doc, "SetVariable", DISPATCH_METHOD, vec![s(k), var(VT_I2, |a| a.iVal = v)]).unwrap();
        }
        c.call(&c.doc, "SetVariable", DISPATCH_METHOD, vec![s("DIMBLK"), s("ARCHTICK")]).unwrap();
        let st = c.get(&c.doc, "ActiveDimStyle");
        c.call(&st, "CopyFrom", DISPATCH_METHOD, vec![o(&c.doc)]).unwrap();
        c
    }
    pub fn setvar(&self, name: &str, v: i32) {
        // SetVariable can dung kieu cua bien: DIMSCALE la so thuc, INSUNITS la so nguyen 16 bit
        let x = if name.starts_with("DIM") { f(v as f64) } else { var(VT_I2, |a| a.iVal = v as i16) };
        self.call(&self.doc, "SetVariable", DISPATCH_METHOD, vec![s(name), x]).unwrap();
    }
    pub fn layer(&self, name: &str, color: i32) {
        if self.rong { return; }
        let l = self.m(&self.get(&self.doc, "Layers"), "Add", vec![s(name)]);
        self.put(&l, "color", n(color));
        self.put(&self.doc, "ActiveLayer", o(&l));
    }
    pub fn line(&mut self, x1: f64, y1: f64, x2: f64, y2: f64) { if self.rong { self.count += 1; self.tong += x1 + 3.0 * y1 + 7.0 * x2 + 11.0 * y2 + self.ox; return; } let a = vec![self.p(x1, y1), self.p(x2, y2)]; self.add("AddLine", a); }
    pub fn circle(&mut self, x: f64, y: f64, r: f64) { if self.rong { self.count += 1; self.tong += x + 3.0 * y + r + self.ox; return; } let a = vec![self.p(x, y), f(r)]; self.add("AddCircle", a); }
    pub fn arc(&mut self, x: f64, y: f64, r: f64, a0: f64, a1: f64) { if self.rong { self.count += 1; self.tong += x + 3.0 * y + r + a0 + a1 + self.ox; return; } let a = vec![self.p(x, y), f(r), f(a0), f(a1)]; self.add("AddArc", a); }
    pub fn rect(&mut self, x0: f64, y0: f64, x1: f64, y1: f64) {
        if self.rong { self.count += 1; self.tong += x0 + 3.0 * y0 + 7.0 * x1 + 11.0 * y1 + self.ox; return; } 
        self.rect_e(x0, y0, x1, y1);
    }
    pub fn to(&mut self, x0: f64, y0: f64, x1: f64, y1: f64, mau: &str, ty_le: f64) {
        if self.rong { self.rect(x0, y0, x1, y1); self.count += 1; return; }
        let e = self.rect_e(x0, y0, x1, y1);
        let h = self.add("AddHatch", vec![n(1), s(mau), b(false)]);
        self.call(&h, "AppendOuterLoop", DISPATCH_METHOD, vec![arr_obj(&e)]).unwrap();
        if mau != "SOLID" { self.put(&h, "PatternScale", f(ty_le)); }
        self.call(&h, "Evaluate", DISPATCH_METHOD, vec![]).unwrap();
    }
    fn rect_e(&mut self, x0: f64, y0: f64, x1: f64, y1: f64) -> IDispatch {
        let k = self.ox;
        let e = self.add("AddLightWeightPolyline", vec![arr(&[x0 + k, y0, x1 + k, y0, x1 + k, y1, x0 + k, y1])]);
        self.put(&e, "Closed", b(true));
        e
    }
    pub fn text(&mut self, t: &str, x: f64, y: f64, h: f64) {
        if self.rong { self.count += 1; self.tong += x + 3.0 * y + h + t.len() as f64 + self.ox; return; } 
        let a = vec![s(t), self.p(x, y), f(h)];
        let e = self.add("AddText", a);
        self.put(&e, "Alignment", n(10));
        self.put(&e, "TextAlignmentPoint", self.p(x, y));
    }
    pub fn dim(&mut self, x1: f64, y1: f64, x2: f64, y2: f64, tx: f64, ty: f64) {
        if self.rong { self.count += 1; self.tong += x1 + 3.0 * y1 + 7.0 * x2 + 11.0 * y2 + tx + ty + self.ox; return; } 
        let a = vec![self.p(x1, y1), self.p(x2, y2), self.p(tx, ty)];
        self.add("AddDimAligned", a);
    }
    pub fn finish(&self) { let _ = self.call(&self.app, "ZoomExtents", DISPATCH_METHOD, vec![]); eprintln!("giay={}", self.t0.elapsed().as_secs_f64()); }
}

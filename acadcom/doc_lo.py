# -*- coding: utf-8 -*-
"""Doc ca Model Space trong mot lan: chieu nguoc lai cua gom.py.

Python gui AutoCAD mot lenh; doan AutoLISP duoi day duyet Model Space ben trong AutoCAD, ghi du lieu ra tep
tam UTF-8, Python doc tep. AutoLISP lay dung cac thuoc tinh ma read.py lay qua COM (vla-get-ObjectName...)
nen gia tri giong nhau. Khong dat bien he thong nao, khong tao buoc Undo, khong danh dau ban ve da sua.

Tep: dong dau "acadcom<TAB>so-doi-tuong[<TAB>ten-block...]"; moi doi tuong mot dong "vi-tri<TAB>cac truong";
"vi-tri<TAB>?" la doi tuong AutoLISP khong doc chinh xac duoc, read.py se doc lai qua COM; dong cuoi
"HET<TAB>so-doi-tuong-da-duyet", hoac "LOI<TAB>thong-bao" khi AutoLISP dung giua chung. Chuoi ghi kem do dai "12:noi dung" de phat hien chu bi doi khi ghi.
"""
from __future__ import annotations

import os
import tempfile
import time
import uuid

import pywintypes

from .core import retry, ve_het
from .gom import chuoi

NGUONG = 60  # it doi tuong hon muc nay thi doc tung doi tuong qua COM, khong can gui lenh vao AutoCAD

# x: chuoi kem do dai, tab va xuong dong doi thanh ky tu 1-3. d: so thuc tach thanh 4 so nguyen (khong lam tron); khong tach het thi bao loi.
_LISP = r'''
((lambda (tep ten / *error* f ms i r x d lam)
(vl-load-com)
(defun *error* (m) (if f (progn (write-line (strcat "LOI\t" m) f) (close f))) (princ))
(defun x (s) (if (or (vl-string-position 1 s) (vl-string-position 2 s) (vl-string-position 3 s)) (exit))
(strcat "\t" (itoa (strlen s)) ":" (vl-string-translate "\t\n\r" "\001\002\003" s)))
(defun d (v / k a s) (if (> (abs v) 2e9) (exit)) (setq s "\t" k 0)
(while (< k 4) (setq a (fix v) s (strcat s (if (= k 0) "" ",") (itoa a)) v (* (- v a) 1073741824.0) k (1+ k)))
(if (/= v 0.0) (exit)) s)
(defun lam (o / n p q a b r c)
(setq n (vla-get-ObjectName o))
%s)
(setq ms (vla-get-ModelSpace (vla-get-ActiveDocument (vlax-get-acad-object))) i 0)
(if (setq f (open tep "w" "utf8")) (progn
(write-line (strcat "acadcom\t" (itoa (vla-get-Count ms)) (apply 'strcat (mapcar 'x ten))) f)
(vlax-for o ms
(setq r (vl-catch-all-apply 'lam (list o)))
(cond ((vl-catch-all-error-p r) (write-line (strcat (itoa i) "\t?") f)) (r (write-line (strcat (itoa i) r) f)))
(setq i (1+ i)))
(write-line (strcat "HET\t" (itoa i)) f)
(close f) (setq f nil)))
(princ))
"%s"
(list
%s
))
'''

THONG_KE = r'''(strcat "\t" n (x (vla-get-Layer o)) (cond ((or (= n "AcDbText") (= n "AcDbMText")) (x (vla-get-TextString o)))
((= n "AcDbBlockReference") (x (vla-get-EffectiveName o))) (t "")))'''

BANG = r'''(if (= n "AcDbTable") (progn
(setq p (vlax-safearray->list (vlax-variant-value (vla-get-InsertionPoint o))) r 0)
(setq q (list (itoa (vla-get-Columns o)) "\t" (itoa (vla-get-Rows o)) "\t" (d (cadr p)) (d (car p)) (x (vla-get-Handle o))))
(repeat (vla-get-Rows o) (setq c 0)
(repeat (vla-get-Columns o) (setq q (cons (x (vla-GetText o r c)) q) c (1+ c)))
(setq r (1+ r)))
(apply 'strcat (reverse q))))'''

KHUNG = r'''(if (and (= n "AcDbBlockReference") (member (setq p (vla-get-EffectiveName o)) ten)) (progn
(vla-GetBoundingBox o 'a 'b)
(setq a (vlax-safearray->list a) b (vlax-safearray->list b))
(setq q (list (d (cadr b)) (d (car b)) (d (cadr a)) (d (car a)) (x p)))
(if (= :vlax-true (vla-get-HasAttributes o))
(foreach r (vlax-safearray->list (vlax-variant-value (vla-GetAttributes o)))
(setq q (cons (x (vla-get-TextString r)) (cons (x (vla-get-TagString r)) q)))))
(apply 'strcat (reverse q))))'''


class KhongDocLo(Exception):
    """Khong doc duoc mot luot; read.py quay ve doc tung doi tuong."""


def chu(s: str) -> str:
    dai, s = s.split(":", 1)
    if len(s.encode("utf-16-le", "surrogatepass")) // 2 != int(dai):
        raise ValueError("chuoi bi doi khi ghi tep")
    return s.translate({1: "\t", 2: "\n", 3: "\r"})


def so(s: str) -> float:
    n = 0
    for k in s.split(","):
        n = (n << 30) + int(k)
    return n / (1 << 90)  # chia so nguyen: Python lam tron dung, ra lai dung so thuc ban dau


def dung_duoc(doc) -> bool:
    """AutoCAD 2021 tro len, AutoLISP che do Unicode, khong co lenh nao dang chay."""
    try:
        return (float(retry(lambda: doc.GetVariable("ACADVER")).split()[0].rstrip("s")) >= 24
                and retry(lambda: doc.GetVariable("LISPSYS")) != 0
                and retry(lambda: doc.GetVariable("CMDACTIVE")) == 0)
    except (pywintypes.com_error, AttributeError, ValueError, TimeoutError):
        return False


def _gui(doc, lenh: str, tep: str) -> str:
    """Gui lenh vao ban ve doc (tam dua len truoc neu can), cho tep ghi xong, tra ve noi dung."""
    app = retry(lambda: doc.Application)
    truoc = retry(lambda: app.ActiveDocument)
    doi = retry(lambda: truoc.HWND) != retry(lambda: doc.HWND)
    try:
        if doi:
            retry(lambda: doc.Activate())
        retry(lambda: doc.SendCommand(lenh))
        t = time.perf_counter()
        while True:
            try:
                with open(tep, encoding="utf-8", errors="surrogateescape", newline="\n") as f:
                    s = f.read()
            except OSError:
                s = ""
            cuoi = s.rstrip("\r\n").rpartition("\n")[2]
            if cuoi.startswith("HET\t"):
                return s
            if cuoi.startswith("LOI\t"):
                raise KhongDocLo("AutoLISP dung giua chung: " + cuoi[4:])
            # SendCommand chi tra ve khi AutoLISP chay xong, nen binh thuong khong phai cho o day
            if time.perf_counter() - t > (30 if os.path.exists(tep) else 5):
                raise KhongDocLo("AutoCAD khong ghi xong tep du lieu")
            time.sleep(0.05)
    finally:
        if doi:
            try:
                retry(lambda: truoc.Activate())
            except pywintypes.com_error:
                pass  # ban ve do vua bi dong: khong con gi de dua lai len truoc


def doc_lo(doc, n: int, than: str, ten=()) -> list[tuple[int, list[str] | None]]:
    """Chay than AutoLISP tren moi doi tuong Model Space. Tra ve [(vi tri, cac truong hoac None neu can doc qua COM)].

    Nem KhongDocLo neu so doi tuong khong khop n.
    """
    tep = os.path.join(tempfile.gettempdir(), f"acadcom-doc-{uuid.uuid4().hex}.txt")
    lenh = (_LISP % (than, tep.replace("\\", "/"), "\n".join(map(chuoi, ten)))).strip() + "\n"
    try:
        s = _gui(doc, lenh, tep)
    except pywintypes.com_error as e:
        raise KhongDocLo(f"AutoCAD tu choi lenh doc: {e}") from None
    finally:
        try:
            os.unlink(tep)
        except OSError:
            pass
    dong = [d.rstrip("\r").split("\t") for d in s.rstrip("\r\n").split("\n")]
    if dong[0][:2] != ["acadcom", str(n)] or dong[-1] != ["HET", str(n)]:
        raise KhongDocLo(f"can {n} doi tuong, AutoCAD tra ve {dong[-1][-1]}")
    if [chu(x) for x in dong[0][2:]] != list(ten):
        raise KhongDocLo("ten block bi doi khi gui sang AutoCAD")
    return [(int(d[0]), None if d[1] == "?" else d[1:]) for d in dong[1:-1]]

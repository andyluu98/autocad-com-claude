# -*- coding: utf-8 -*-
"""Gom net ve roi giao cho AutoCAD ve mot luot, thay vi goi COM cho tung doi tuong.

Moi loi goi COM la mot chuyen di ve giua Python va AutoCAD. O day Python ghi ca loat net vao mot tep
du lieu, gui AutoCAD mot lenh duy nhat; doan AutoLISP ben duoi chay ben trong AutoCAD, doc tep va ve.
Tep chi chua du lieu (doc bang open/read-line), khong phai ma lenh, nen khong dung toi load va SECURELOAD.
"""
from __future__ import annotations

import os
import tempfile

# q: mot dong du lieu, phan tu dau la loai. z: duong bao vua ve, de to vat lieu ngay (tra vla-Item theo so rat cham). Ket qua ghi vao USERS5: "so-net-ve;so-loi;loi-dau-tien".
_LISP = r'''
((lambda (tep / *error* doc ms f l q ok err e1 r z pt obj poly lam)
(vl-load-com)
(setq doc (vla-get-ActiveDocument (vlax-get-acad-object)) ms (vla-get-ModelSpace doc) ok 0 err 0 e1 "")
(defun *error* (m) (if f (close f)) (vla-EndUndoMark doc) (setvar "USERS5" (strcat (itoa ok) ";1;" m)) (princ))
(defun pt (x y) (vlax-3d-point x y 0.0))
(defun poly (c / a) (setq a (vlax-make-safearray vlax-vbDouble (cons 0 (1- (length c))))) (vlax-safearray-fill a c)
(vla-AddLightWeightPolyline ms (vlax-make-variant a)))
(defun obj (o / a) (setq a (vlax-make-safearray vlax-vbObject '(0 . 0))) (vlax-safearray-put-element a 0 o) a)
(defun lam (q / k o b p) (setq k (car q) q (cdr q))
(cond
((= k "K") (setvar "CLAYER" (car q)))
((= k "Y") (if (not (tblsearch "LAYER" (car q))) (progn (setq o (vla-Add (vla-get-Layers doc) (car q))) (vla-put-Color o (cadr q))
(if (/= "Continuous" (caddr q)) (progn (if (not (tblsearch "LTYPE" (caddr q))) (vla-Load (vla-get-Linetypes doc) (caddr q) "acadiso.lin")) (vla-put-Linetype o (caddr q))))
(if (cadddr q) (vla-put-Lineweight o (cadddr q))))) (setvar "CLAYER" (car q)))
((= k "L") (vla-AddLine ms (pt (nth 0 q) (nth 1 q)) (pt (nth 2 q) (nth 3 q))))
((= k "P") (setq o (poly (cddr q)) z o) (if (= 1 (car q)) (vla-put-Closed o :vlax-true)))
((= k "W") (setq o (poly (cdr q))) (vla-SetWidth o 0 (car q) 0.0))
((= k "C") (setq z (vla-AddCircle ms (pt (nth 0 q) (nth 1 q)) (nth 2 q))))
((= k "A") (vla-AddArc ms (pt (nth 0 q) (nth 1 q)) (nth 2 q) (nth 3 q) (nth 4 q)))
((= k "E") (setq z (vla-AddEllipse ms (pt (nth 0 q) (nth 1 q)) (pt (nth 2 q) (nth 3 q)) (nth 4 q))))
((= k "T") (setq o (vla-AddText ms (nth 0 q) (pt (nth 1 q) (nth 2 q)) (nth 3 q)))
(if (= 1 (nth 5 q)) (progn (vla-put-Alignment o 10) (vla-put-TextAlignmentPoint o (pt (nth 1 q) (nth 2 q)))))
(if (/= 0.0 (nth 4 q)) (vla-put-Rotation o (nth 4 q))))
((= k "D") (vla-AddDimAligned ms (pt (nth 0 q) (nth 1 q)) (pt (nth 2 q) (nth 3 q)) (pt (nth 4 q) (nth 5 q))))
((= k "H") (setq b (if (minusp (car q)) z (vla-Item ms (car q))) o (vla-AddHatch ms 1 (cadr q) :vlax-false)) (vla-AppendOuterLoop o (obj b))
(if (/= "SOLID" (cadr q)) (vla-put-PatternScale o (caddr q))) (vla-Evaluate o))
((= k "S") (setq b (mapcar '(lambda (c / p) (setq p (poly c)) (vla-put-Closed p :vlax-true) p) q) o (vla-AddHatch ms 1 "SOLID" :vlax-false))
(vla-AppendOuterLoop o (obj (car b))) (foreach p (cdr b) (vla-AppendInnerLoop o (obj p)))
(vla-Evaluate o) (foreach p b (vla-Delete p)))))
(setvar "USERS5" "")
(vla-StartUndoMark doc)
(if (setq f (open tep "r" "utf8")) (progn
(while (setq l (read-line f))
(setq r (vl-catch-all-apply 'lam (list (read l))))
(if (vl-catch-all-error-p r) (progn (if (= err 0) (setq e1 (strcat (substr l 1 80) " : " (vl-catch-all-error-message r)))) (setq err (1+ err))) (setq ok (1+ ok))))
(close f) (setq f nil)))
(vla-EndUndoMark doc)
(setvar "USERS5" (strcat (itoa ok) ";" (itoa err) ";" e1))
(princ))
"%s")
'''


def so(x) -> str:
    return repr(float(x))


def chuoi(s) -> str:
    s = str(s).replace("\\", "\\\\").replace('"', '\\"').replace("\r", "").replace("\n", "\\n")
    return f'"{s}"'


def ghi_tep(dong) -> str:
    """Ghi cac dong du lieu ra tep tam, tra ve duong dan."""
    fd, p = tempfile.mkstemp(prefix="acadcom-", suffix=".txt")
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(dong) + "\n")
    return p


def lenh(tep: str) -> str:
    """Bieu thuc AutoLISP gui qua SendCommand. Giu tung dong ngan: dong lenh AutoCAD khong nhan dong qua dai."""
    return (_LISP % tep.replace("\\", "/")).strip() + "\n"

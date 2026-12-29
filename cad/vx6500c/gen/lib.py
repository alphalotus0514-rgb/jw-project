# -*- coding: utf-8 -*-
"""Generate AutoLISP for 자동문 조립도 + 부품도, and a matplotlib preview."""
import math, sys

ACI = {"외형선": 7, "숨은선": 93, "중심선": 11, "가상선": 191, "치수선": 140, "치수문자": 40, "문자": 141, "가는선": 252, "해치": 8, "3D": 7,
       "3D가는선": 252, "도면틀": 252, "도면틀_굵게": 253, "로고": 150, "로고2": 30, "레이저마킹": 40}       # 도면층 색 (R35, 캐드 어두운 배경 기준)
def aci(n):
    """AutoCAD 색 번호 → 화면 색"""
    if n in (1, 3, 5, 7, 8, 30): return {1: "#ff0000", 3: "#00ff00", 5: "#0000ff", 7: "#ffffff", 8: "#808080", 30: "#ff7f00"}[n]
    if n >= 250: return "#"+("%02x" % (51, 91, 132, 173, 214, 255)[n-250])*3
    import colorsys
    v = (1, .65, .5, .3, .15)[n % 10//2]; return "#%02x%02x%02x" % tuple(int(255*c) for c in colorsys.hsv_to_rgb((n//10-1)*15/360, .5 if n % 2 else 1, v))
COL = {k: aci(v) for k, v in ACI.items()}; BG = "#212830"      # 미리보기도 캐드 화면 색
LW = {"외형선": 1.0, "도면틀_굵게": 1.0, "3D": 0.8, "레이저마킹": 1.0}
LMAP = {"OUTLINE": "외형선", "HIDDEN": "숨은선", "CENTER": "중심선", "PHANTOM": "가상선", "DIM": "치수선",
        "TEXT": "문자", "THIN": "가는선", "HATCH": "해치", "ISO": "3D", "ISOTHIN": "3D가는선",
        "LOGO": "로고", "LOGO2": "로고2", "MARK": "레이저마킹"}


SC_PREV = 1
DIMTXT = 3.0       # 치수, 지시선 글자 높이 (출력 mm)


def arcs(pts, closed, tol=.004, most=19.0):
    """잘게 나눈 점들 가운데 한 원 위에 있는 곳을 진짜 호로 바꾼다 (레이저 업체에 보낼 외형). → [(점, bulge)]"""
    P = [tuple(q[:2]) for q in pts]; P = [q for i, q in enumerate(P) if i == 0 or math.dist(q, P[i-1]) > 1e-7]
    if closed and len(P) > 1 and math.dist(P[0], P[-1]) < 1e-7: P.pop()
    n = len(P)
    if n < 5: return [(q, 0.0) for q in P]
    def turn(a, b, c): u, v = (b[0]-a[0], b[1]-a[1]), (c[0]-b[0], c[1]-b[1]); return math.degrees(math.atan2(u[0]*v[1]-u[1]*v[0], u[0]*v[0]+u[1]*v[1]))
    if closed: s = max(range(n), key=lambda i: abs(turn(P[i-1], P[i], P[(i+1) % n]))); P = P[s:]+P[:s]+[P[s]]
    def circ(a, b, c):
        d = 2*(a[0]*(b[1]-c[1])+b[0]*(c[1]-a[1])+c[0]*(a[1]-b[1]))
        if abs(d) < 1e-9: return None
        A, B, C = (q[0]**2+q[1]**2 for q in (a, b, c)); o = ((A*(b[1]-c[1])+B*(c[1]-a[1])+C*(a[1]-b[1]))/d, (A*(c[0]-b[0])+B*(a[0]-c[0])+C*(b[0]-a[0]))/d); return o, math.dist(o, a)
    out, i, t = [], 0, tol/SC
    while i < len(P)-1:
        j = i; f = circ(P[i], P[i+2], P[i+4]) if i+4 < len(P) else None
        if f:
            ref = 1.4*sorted(math.dist(P[q], P[q+1]) for q in range(i, i+4))[1]          # 곧은 변이 호에 섞이지 않게 (긴 변은 뺌)
            o, r = f; an = lambda a, b: math.degrees(math.atan2((a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0]), (a[0]-o[0])*(b[0]-o[0])+(a[1]-o[1])*(b[1]-o[1])))
            sg = 1 if an(P[i], P[i+1]) > 0 else -1
            while j+1 < len(P) and abs(math.dist(P[j+1], o)-r) < t and math.dist(P[j], P[j+1]) < ref and 0 < an(P[j], P[j+1])*sg < most: j += 1
        if j-i >= 4:
            m = [i, j] if sum(an(P[q], P[q+1]) for q in range(i, j))*sg < 170 else [i, (i+j)//2, j]
            for a, b in zip(m, m[1:]): out.append((P[a], math.tan(math.radians(sum(an(P[q], P[q+1]) for q in range(a, b)))/4)))
            i = j
        else: out.append((P[i], 0.0)); i += 1
    if not closed: out.append((P[-1], 0.0))
    return out

class Sheet:
    def __init__(self):
        self.out = []      # lisp lines
        self.prims = []    # preview primitives
        self.lay = "외형선"
        self.sheet = False
        self.lfac = 1.0

    def e(self, s):
        self.out.append(s)

    # ---- helpers ----
    @staticmethod
    def p(pt):
        return "'(%.5f %.5f)" % (pt[0], pt[1])

    def LY(self, n):
        m = LMAP.get(n, n)
        if self.sheet and n not in ("LOGO", "LOGO2", "TEXT"):
            m = "도면틀_굵게" if n == "OUTLINE" else "도면틀"
        self.lay = m
        self.e('(LY "%s")' % n)

    def L(self, a, b):
        self.e("(L %s %s)" % (self.p(a), self.p(b)))
        self.prims.append(("l", self.lay, [a, b]))

    def PL(self, pts, closed=True):
        B = arcs(pts, closed)
        if any(b for q, b in B): self.e("(PLB2 (list %s) %s)" % (" ".join("(list %s %.8f)" % (self.p(q), b) for q, b in B), "T" if closed else "nil"))
        else: self.e("(PL (list %s) %s)" % (" ".join(self.p(q) for q in pts), "T" if closed else "nil"))
        self.prims.append(("l", self.lay, list(pts) + ([pts[0]] if closed else [])))

    def RECT(self, x1, y1, x2, y2):
        self.PL([(x1, y1), (x2, y1), (x2, y2), (x1, y2)])

    def WIPE(self, pts):
        self.e("(WIPE (list %s))" % " ".join(self.p(q) for q in pts))
        self.prims.append(("w", self.lay, list(pts)))

    def WRECT(self, x1, y1, x2, y2):
        pts = [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]
        self.WIPE(pts)
        self.PL(pts)

    def CIR(self, c, r):
        self.e("(CIR %s %.5f)" % (self.p(c), r))
        self.prims.append(("c", self.lay, (c, r)))

    def ARC(self, c, r, a0, a1):
        self.e("(ARC %s %.5f %.4f %.4f)" % (self.p(c), r, a0, a1))
        self.prims.append(("a", self.lay, (c, r, a0, a1)))

    def TX(self, pt, h, s, j=0, bold=False):
        self.e('(%s %s %.2f "%s" %d)' % ("TXB" if bold else "TX", self.p(pt), h, s, j))
        self.prims.append(("t", self.lay, (pt, h, s, j)))

    def LFAC(self, f):
        if f != self.lfac:
            self.e('(setvar "DIMLFAC" %.6f)' % (f / SC))
            self.lfac = f

    def _ov(self, ov):
        return '"%s"' % ov if ov else "nil"

    def DIMH(self, p1, p2, y, ov=None):
        self.e("(DIMH %s %s %.3f %s)" % (self.p(p1), self.p(p2), y, self._ov(ov)))
        v = abs(p2[0] - p1[0]) * self.lfac
        self.prims.append(("dh", "치수선", (p1, p2, y, ov, v)))

    def DIMV(self, p1, p2, x, ov=None):
        self.e("(DIMV %s %s %.3f %s)" % (self.p(p1), self.p(p2), x, self._ov(ov)))
        v = abs(p2[1] - p1[1]) * self.lfac
        self.prims.append(("dv", "치수선", (p1, p2, x, ov, v)))

    def DIMA(self, p1, p2, off):
        """정렬 치수: p1→p2 왼쪽으로 off 만큼 띄움"""
        d = math.hypot(p2[0]-p1[0], p2[1]-p1[1]); n = (-(p2[1]-p1[1])/d*off, (p2[0]-p1[0])/d*off)
        q1 = (p1[0]+n[0], p1[1]+n[1]); q2 = (p2[0]+n[0], p2[1]+n[1])
        pm = ((q1[0]+q2[0])/2, (q1[1]+q2[1])/2)
        self.e("(DIMA %s %s %s)" % (self.p(p1), self.p(p2), self.p(pm)))
        for a, b in ((p1, q1), (p2, q2), (q1, q2)): self.prims.append(("l", "치수선", [a, b]))
        self.prims.append(("t", "문자", ((pm[0]+n[0]/d*0+(-3 if n[0] < 0 else 3), pm[1]-2), DIMTXT, "%g" % round(d*self.lfac*SC_PREV, 1), 1)))

    def LDR(self, pt, ang, ln, d, txt):
        p2 = (pt[0] + ln * math.cos(math.radians(ang)), pt[1] + ln * math.sin(math.radians(ang)))
        p3 = (p2[0] + (5 if d == 1 else -5)*DIMTXT/3, p2[1])
        self.e('(LDR %s %s %s "%s")' % (self.p(pt), self.p(p2), self.p(p3), txt))
        self.prims.append(("ld", "치수선", (pt, p2, p3, txt, d)))

    def BAL(self, pt, ang, ln, num):
        """balloon: leader line + circle with part number"""
        c = (pt[0] + (ln + 3.2) * math.cos(math.radians(ang)), pt[1] + (ln + 3.2) * math.sin(math.radians(ang)))
        p2 = (pt[0] + ln * math.cos(math.radians(ang)), pt[1] + ln * math.sin(math.radians(ang)))
        self.LY("DIM"); self.L(pt, p2)
        self.TRI_DOT(pt)
        self.CIR(c, 3.2)
        self.LY("TEXT"); self.TX(c, 2.6, str(num), 1)

    def TRI_DOT(self, pt):
        self.e("(DOT %s)" % self.p(pt))
        self.prims.append(("c", self.lay, (pt, 0.5)))

    def HATCH(self, loops, scale=0.5, ang=0):
        """loops: list of point lists (closed); hatched with island detection."""
        names = []
        for i, pts in enumerate(loops):
            self.PL(pts)
            self.e("(setq h%d (entlast))" % i)
            names.append("h%d" % i)
        self.e('(setq *lay0* *lay*) (LY "HATCH")')
        self.e('(command "_.-HATCH" "_P" "ANSI31" "%.3f" "%d" "_S" %s "" "")' % (scale * SC, ang, " ".join(names)))
        self.e('(setq *lay* *lay0*) (setvar "CLAYER" *lay0*)')
        self.prims.append(("h", "해치", loops))

    def VT(self, x, y, s, w=42, h=4.5):
        self.LY("TEXT"); self.TX((x, y), h, s, 0)
        self.LY("THIN"); self.L((x, y - 4.0), (x + w, y - 4.0))

    def CENTERX(self, c, r):
        self.LY("CENTER")
        self.L((c[0] - r, c[1]), (c[0] + r, c[1]))
        self.L((c[0], c[1] - r), (c[0], c[1] + r))

    def SLOT(self, cx, cy, ln, w):
        """horizontal obround slot, total length ln, width w"""
        r = w / 2.0
        a = cx - ln / 2.0 + r
        b = cx + ln / 2.0 - r
        self.L((a, cy - r), (b, cy - r)); self.L((a, cy + r), (b, cy + r))
        self.ARC((b, cy), r, -90, 90); self.ARC((a, cy), r, 90, 270)

    def HEX(self, c, af, ang0=30):
        r = af / math.sqrt(3)
        self.PL([(c[0] + r * math.cos(math.radians(ang0 + 60 * i)), c[1] + r * math.sin(math.radians(ang0 + 60 * i))) for i in range(6)])


# ======================================================================
SC = 15

def lisp_header(title):
    return r'''
;;; %s  (generated)
(setvar "CMDECHO" 0) (setvar "OSMODE" 0) (setvar "INSUNITS" 4) (setvar "MEASUREMENT" 1)
(setvar "BACKGROUNDPLOT" 0) (setvar "LUNITS" 2)
(setq *lay* "0" *SHEET* nil *SC* @SC@)
(defun S2 (p) (list (* *SC* (car p)) (* *SC* (cadr p))))
(defun L (a b) (entmake (list '(0 . "LINE") (cons 8 *lay*) (cons 10 (S2 a)) (cons 11 (S2 b)))))
(defun PL (pts cl)
  (entmake (append (list '(0 . "LWPOLYLINE") '(100 . "AcDbEntity") (cons 8 *lay*)
                         '(100 . "AcDbPolyline") (cons 90 (length pts)) (cons 70 (if cl 129 128)))
                   (mapcar '(lambda (p) (cons 10 (S2 p))) pts))))
(defun PLB2 (pb cl)
  (entmake (append (list '(0 . "LWPOLYLINE") '(100 . "AcDbEntity") (cons 8 *lay*)
                         '(100 . "AcDbPolyline") (cons 90 (length pb)) (cons 70 (if cl 129 128)))
                   (apply 'append (mapcar '(lambda (x) (list (cons 10 (S2 (car x))) (cons 42 (cadr x)))) pb)))))
(defun RAD (d) (/ (* d pi) 180.0))
(defun CIR (c r) (entmake (list '(0 . "CIRCLE") (cons 8 *lay*) (cons 10 (S2 c)) (cons 40 (* *SC* r)))))
(defun ARC (c r a0 a1) (entmake (list '(0 . "ARC") (cons 8 *lay*) (cons 10 (S2 c)) (cons 40 (* *SC* r)) (cons 50 (RAD a0)) (cons 51 (RAD a1)))))
(defun DOT (c) (entmake (list '(0 . "CIRCLE") (cons 8 *lay*) (cons 10 (S2 c)) (cons 40 (* *SC* 0.45)))))
(defun TX (pt h s j)
  (entmake (list '(0 . "TEXT") (cons 8 *lay*) (cons 7 "OT_KOR") (cons 10 (S2 pt)) (cons 11 (S2 pt))
                 (cons 40 (* *SC* h)) (cons 1 s) (cons 72 j) '(73 . 2))))
(defun TXB (pt h s j)
  (entmake (list '(0 . "TEXT") (cons 8 *lay*) (cons 7 "OT_KORB") (cons 10 (S2 pt)) (cons 11 (S2 pt))
                 (cons 40 (* *SC* h)) (cons 1 s) (cons 72 j) '(73 . 2))))
(defun RECT (x1 y1 x2 y2) (PL (list (list x1 y1) (list x2 y1) (list x2 y2) (list x1 y2)) T))
(defun DIMH (p1 p2 y ov)
  (command "_.DIMLINEAR" (S2 p1) (S2 p2) "_H") (if ov (command "_T" ov))
  (command (S2 (list (/ (+ (car p1) (car p2)) 2.0) y))))
(defun DIMV (p1 p2 x ov)
  (command "_.DIMLINEAR" (S2 p1) (S2 p2) "_V") (if ov (command "_T" ov))
  (command (S2 (list x (/ (+ (cadr p1) (cadr p2)) 2.0)))))
(defun DIMA (p1 p2 pm) (command "_.DIMALIGNED" (S2 p1) (S2 p2) (S2 pm)))
(defun LDR (pt p2 p3 txt) (command "_.LEADER" (S2 pt) (S2 p2) (S2 p3) "" txt ""))
;;; ===== ONE TOP standard layers / styles (2026-12-02) =====
(setq *LMAP* '(("OUTLINE" . "외형선") ("OUT-S" . "외형선") ("HIDDEN" . "숨은선") ("HID" . "숨은선")
               ("CENTER" . "중심선") ("PHANTOM" . "가상선") ("DIM" . "치수선") ("TEXT" . "문자")
               ("THIN" . "가는선") ("HATCH" . "해치") ("ISO" . "3D") ("ISOTHIN" . "3D가는선")
               ("LOGO" . "로고") ("LOGO2" . "로고2") ("MARK" . "레이저마킹")))
(defun LY (n / m)
  (setq m (cdr (assoc n *LMAP*)))
  (if (null m) (setq m n))
  (if (and *SHEET* (not (member n '("LOGO" "LOGO2" "TEXT")))) (setq m (if (= n "OUTLINE") "도면틀_굵게" "도면틀")))
  (setq *lay* m) (setvar "CLAYER" m))
(command "_.-STYLE" "OT_KOR" "malgun.ttf" 0 1 0 "_N" "_N")
(command "_.-STYLE" "OT_KORB" "malgunbd.ttf" 0 1 0 "_N" "_N")
(foreach lt '("HIDDEN2" "CENTER2" "PHANTOM2" "BORDER2")
  (if (not (tblsearch "LTYPE" lt)) (command "_.-LINETYPE" "_L" lt "acadiso.lin" "")))
(defun MKLAY (n c lw lt)
  (command "_.-LAYER" "_M" n "_C" c "" "_LW" lw "") (if lt (command "_L" lt "")) (command ""))
(MKLAY "외형선"      "7"  "0.50" nil)
(MKLAY "숨은선"      "93"  "0.25" "HIDDEN2")
(MKLAY "중심선"      "11"  "0.18" "CENTER2")
(MKLAY "가상선"      "191"  "0.18" "PHANTOM2")
(MKLAY "치수선"      "140"  "0.18" nil)
(MKLAY "문자"        "141"  "0.25" nil)
(MKLAY "가는선"      "252"  "0.18" nil)
(MKLAY "해치"        "8"  "0.18" nil)
(MKLAY "3D"          "7"  "0.35" nil)
(MKLAY "3D가는선"    "252"  "0.18" nil)
(MKLAY "도면틀"      "252"  "0.25" nil)
(MKLAY "도면틀_굵게" "253"  "0.50" nil)
(MKLAY "로고"        "150"  "0.25" nil)
(MKLAY "로고2"       "30" "0.25" nil)
(MKLAY "레이저마킹"  "40"  "0.40" "BORDER2")
(setvar "DIMCLRD" 0) (setvar "DIMCLRE" 0) (setvar "DIMCLRT" 40)
;;; ===== end standard block =====
(command "_.WIPEOUT" "_F" "_OFF")
(setvar "DIMSCALE" (float *SC*)) (setvar "DIMTXT" @TXT@) (setvar "DIMASZ" @ASZ@) (setvar "DIMGAP" 0.8)
(setvar "DIMEXO" 1.0) (setvar "DIMEXE" 1.5) (setvar "DIMDEC" 1) (setvar "DIMZIN" 8)
(setvar "DIMTAD" 1) (setvar "DIMTIH" 0) (setvar "DIMTOH" 0) (setvar "DIMJUST" 0)
(setvar "DIMTXSTY" "OT_KOR") (setvar "DIMDSEP" ".") (setvar "DIMATFIT" 3) (setvar "DIMTOL" 0)
(setvar "DIMLFAC" 1.0) (setvar "DIMDLI" 7.0) (setvar "LTSCALE" (* 0.4 *SC*))
(command "_.-DIMSTYLE" "_S" "OT_1-@SC@")
(defun WIPE (pts) (PL pts T) (command "_.WIPEOUT" "_P" (entlast) "_Y"))
''' .replace('@SC@', str(SC)).replace('@TXT@', "%.1f" % DIMTXT).replace('@ASZ@', "%.1f" % (DIMTXT*2.5/3)) % title


def title_block_std(S, dwgno, title, mat, qty, post, wt, scale, date="2026-12-17"):
    e = S.e
    S.sheet = True; e("(setq *SHEET* T)")
    e(r'''(defun CELL (x1 y1 x2 y2 lab val vh)
  (LY "THIN") (RECT x1 y1 x2 y2)
  (LY "TEXT")
  (TX (list (+ x1 1.5) (- y2 2.6)) 1.8 lab 0)
  (TX (list (/ (+ x1 x2) 2.0) (- (/ (+ y1 y2) 2.0) 1.2)) vh val 1))
(defun STAD (x1 x2 cy r) (PLB2 (list (list (list x1 (- cy r)) 0.0) (list (list x2 (- cy r)) 1.0)
                                    (list (list x2 (+ cy r)) 0.0) (list (list x1 (+ cy r)) 1.0)) T))
(LY "THIN") (RECT 0 0 420 297)
(LY "OUTLINE") (RECT 10 10 410 287)
(LY "THIN") (RECT 270 40 350 52)
(LY "LOGO")
(STAD 275 284 44.6 2.4) (setq lo (entlast))
(STAD 275 284 44.6 1.4) (setq li (entlast))
(command "_.-HATCH" "_P" "_S" "_S" lo li "" "")
(LY "LOGO2") (RECT 276.2 47.3 278.8 49.8) (setq b1 (entlast))
(RECT 279.8 47.3 283.2 50.2) (setq b2 (entlast))
(command "_.-HATCH" "_P" "_S" "_S" b1 b2 "" "")
(LY "TEXT") (TXB '(289 47.6) 3.6 "ONE TOP CONVEYOR" 0)
(TX '(289 43.0) 2.0 "원탑콘베이어" 0)''')
    e('(CELL 350 40 410 52 "도번 DWG NO." "%s" 3.0)' % dwgno)
    e('(CELL 270 28 410 40 "도명 TITLE" "%s" 3.6)' % title)
    e('(CELL 270 10 298 28 "재질" "%s" 2.8)' % mat)
    e('(CELL 298 10 319 28 "수량" "%s" 3.0)' % qty)
    e('(CELL 319 10 342 28 "후처리" "%s" 2.8)' % post)
    e('(CELL 342 10 363 28 "중량" "%s" 3.0)' % wt)
    e('(CELL 363 10 381 28 "척도" "%s" 2.2)' % scale)
    e(r'''(LY "THIN") (RECT 381 10 410 28)
(LY "TEXT") (TX '(382.5 25.4) 1.8 "투상법" 0)
(LY "THIN")
(PL '((384.5 14) (391 15.2) (391 18.8) (384.5 20)) T)
(CIR '(400 17) 3.0) (CIR '(400 17) 1.6)
(LY "TEXT") (TX '(395.5 11.8) 1.6 "제3각법" 1)
(CELL 220 10 236 22 "작성" "" 3.0)
(CELL 236 10 252 22 "검도" "" 3.0)''')
    e('(CELL 252 10 270 22 "일자" "%s" 2.2)' % date)
    e('(LY "OUTLINE") (RECT 270 10 410 52)')
    S.sheet = False; e("(setq *SHEET* nil)")
    # preview of frame
    S.prims.append(("l", "도면틀", [(0, 0), (420, 0), (420, 297), (0, 297), (0, 0)]))
    S.prims.append(("l", "도면틀_굵게", [(10, 10), (410, 10), (410, 287), (10, 287), (10, 10)]))
    for r in [(270, 10, 410, 52), (270, 40, 350, 52), (350, 40, 410, 52), (270, 28, 410, 40), (220, 10, 270, 22)]:
        x1, y1, x2, y2 = r
        S.prims.append(("l", "도면틀", [(x1, y1), (x2, y1), (x2, y2), (x1, y2), (x1, y1)]))
    S.prims.append(("t", "문자", ((289, 47.6), 3.6, "ONE TOP CONVEYOR", 0)))
    S.prims.append(("t", "문자", ((340, 34), 3.6, title, 1)))
    S.prims.append(("t", "문자", ((380, 46), 3.0, dwgno, 1)))
    for x, v in [(284, mat), (308.5, qty), (330.5, post), (352.5, wt), (372, scale)]:
        S.prims.append(("t", "문자", ((x, 18), 2.6, v, 1)))


STAD = """(defun STAD (x1 x2 cy r) (PLB2 (list (list (list x1 (- cy r)) 0.0) (list (list x2 (- cy r)) 1.0)
                                    (list (list x2 (+ cy r)) 0.0) (list (list x1 (+ cy r)) 1.0)) T))"""
TITLE_STYLE = "기본"      # "현장": 부품표·개정란 붙은 양식, "기본": 이전 원탑 표제란
COMPANY = "원탑콘베이어"
def title_block(S, dwgno, title, mat, qty, post, wt, scale, date="2026-12-17", rows=(), rev="최초 작성"):
    """현장용 표제란 (용지 좌표). 오른쪽 아래 85.5 × 25, 왼쪽에 개정란, 위에 부품표(rows: 번호, 품명, 규격, 재질, 수량)"""
    if TITLE_STYLE == "기본": return title_block_std(S, dwgno, title, mat, qty, post, wt, scale, date)
    S.sheet = True; S.e("(setq *SHEET* T)")
    S.LY("THIN"); S.RECT(0, 0, 420, 297); S.LY("OUTLINE"); S.RECT(10, 10, 410, 287)
    S.RECT(324.5, 10, 410, 35); S.RECT(264.5, 10, 324.5, 32.5); S.LY("THIN")
    for a, b in (((324.5, 20), (374, 20)), ((324.5, 23), (410, 23)), ((324.5, 29), (362, 29)), ((362, 27), (374, 27)), ((362, 31), (374, 31)), ((377, 27), (410, 27)), ((377, 31), (410, 31)), ((374, 15), (410, 15)),
                 ((337.5, 10), (337.5, 23)), ((350, 10), (350, 23)), ((362, 10), (362, 35)), ((367, 23), (367, 35)), ((374, 10), (374, 35)), ((377, 23), (377, 35)), ((392, 10), (392, 15))): S.L(a, b)
    for y in (13, 17.9, 22.8, 27.6): S.L((264.5, y), (324.5, y))
    for x in (268.5, 293.5, 302, 309.5, 317): S.L((x, 10), (x, 32.5))
    for i in range(4): y = 14.0+i*4.88; S.PL([(264.8, y), (268.2, y), (266.5, y+2.96)])
    S.LY("LOGO"); S.e(STAD)
    S.e("(STAD 326.5 332 25.6 1.5) (setq lo (entlast)) (STAD 326.5 332 25.6 0.8) (setq li (entlast))"); S.e('(command "_.-HATCH" "_P" "_S" "_S" lo li "" "")')
    S.LY("LOGO2"); S.e("(RECT 327.2 27.2 328.9 28.5) (setq b1 (entlast)) (RECT 329.5 27.2 331.6 28.6) (setq b2 (entlast))"); S.e('(command "_.-HATCH" "_P" "_S" "_S" b1 b2 "" "")')
    S.LY("TEXT")
    for i in range(4): S.TX((266.5, 15.1+i*4.88), 1.3, str(i+1), 1)
    for x, t in ((331, "DATE"), (343.75, "DESIGN"), (356, "CHECKED"), (368, "APPROVED"), (383, "PART NAME"), (281, "REVISION"), (297.75, "DATE"), (305.75, "DGN"), (313.25, "CHK"), (320.75, "APV"), (266.5, "NO.")):
        S.TX((x, 21.5 if x > 324.5 and t != "PART NAME" else 11.5 if t != "PART NAME" else 21.5), 1.3, t, 1)
    S.TX((331, 15), 1.7, date[2:], 1); S.TX((325.3, 33.6), 1.3, "CUSTOMER", 0); S.TX((343, 31), 2.2, "미확정", 1)
    S.TX((334, 26), 3.0, COMPANY, 0)
    for y, t, v in ((33, "Q'TY", qty), (29, "SCALE", scale), (25, "MAT'L", mat)): S.TX((364.5, y), 0.9, t, 1); S.TX((370.5, y), 1.5 if len(v) < 7 else 1.2, v, 1)
    [S.TX((375.5, 33.4-i*2.2), 1.2, c, 1) for i, c in enumerate("TITLE")]; S.TX((393.5, 33), 1.9, title, 1); S.TX((393.5, 29), 1.7, "두산 VX6500C용", 1); S.TX((393.5, 25), 1.7, "제3각법", 1)
    S.TX((392, 17.6), 2.8, dwgno, 1); S.TX((383, 12.5), 1.5, "SIZE : A3", 1); S.TX((401, 12.5), 1.5, "후처리 " + post, 1)
    S.TX((269.5, 15.3), 1.6, rev, 0); S.TX((297.75, 15.3), 1.3, date[2:], 1)
    if rows:
        S.LY("THIN"); xs = [270, 278, 318, 356, 384, 410]; rh = 4.2; n = len(rows)+1
        for i in range(n+1): S.L((270, 35+i*rh), (410, 35+i*rh))
        for x in xs: S.L((x, 35), (x, 35+n*rh))
        S.LY("TEXT")
        for i, r in enumerate([("NO.", "NAME", "SPECIFICATION", "MAT'L", "Q'TY")]+list(rows)):
            for j, v in enumerate(r): S.TX(((xs[j]+xs[j+1])/2, 35+i*rh+rh/2), 1.9, v, 1)
    S.sheet = False; S.e("(setq *SHEET* nil)")

def save_plot(S, outb, tag):
    # 확대 그림용 치수 배율이 남으면 받는 사람이 찍는 치수가 틀리므로 1:1 로 되돌려 저장
    S.e('(command "_.-DIMSTYLE" "_R" "OT_1-%s") (setvar "DIMLFAC" 1.0)' % SC)
    S.e('(setvar "CLAYER" "0")')
    S.e("(command \"_.ZOOM\" \"_W\" (S2 '(0 0)) (S2 '(420 297)))")
    S.e('(setq OUTB "%s")' % outb)
    S.e('(foreach fn (list (strcat OUTB ".dwg") (strcat OUTB ".pdf")) (if (findfile fn) (vl-file-delete fn)))')
    S.e('(command "_.SAVEAS" "2018" (strcat OUTB ".dwg"))')
    S.e("(command \"_.-PLOT\" \"_Y\" \"Model\" \"DWG To PDF.pc3\" \"ISO_full_bleed_A3_(420.00_x_297.00_MM)\" "
        "\"_M\" \"_L\" \"_N\" \"_W\" (S2 '(0 0)) (S2 '(420 297)) \"1=" + str(SC) + "\" \"_C\" \"_Y\" \"monochrome.ctb\" \"_Y\" \"_A\" "
        "(strcat OUTB \".pdf\") \"_N\" \"_Y\")")
    S.e('(princ "\\nDONE-%s\\n")' % tag)
    S.e("(princ)")


# ======================================================================
# preview
def preview(S, fn):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon, Circle, Arc
    plt.rcParams["font.family"] = ["WenQuanYi Zen Hei", "DejaVu Sans"]
    fig = plt.figure(figsize=(16.8, 11.88), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 420); ax.set_ylim(0, 297); ax.set_aspect("equal"); ax.axis("off")
    z = [1]
    def zz():
        z[0] += 1; return z[0]
    for kind, lay, d in S.prims:
        c = COL.get(lay, "k"); lw = LW.get(lay, 0.4)
        ls = "--" if lay == "숨은선" else ("-." if lay in ("중심선", "가상선", "레이저마킹") else "-")
        if kind == "l":
            xs, ys = zip(*d); ax.plot(xs, ys, c, lw=lw, ls=ls, zorder=zz())
        elif kind == "w":
            ax.add_patch(Polygon(d, closed=True, fc=BG, ec="none", zorder=zz()))
        elif kind == "c":
            ax.add_patch(Circle(d[0], d[1], fill=False, ec=c, lw=lw, ls=ls, zorder=zz()))
        elif kind == "a":
            (cx, r, a0, a1) = d
            ax.add_patch(Arc(cx, 2 * r, 2 * r, theta1=a0, theta2=a1, ec=c, lw=lw, ls=ls, zorder=zz()))
        elif kind == "t":
            pt, h, s, j = d
            ha = {0: "left", 1: "center", 2: "right"}[j]
            ax.text(pt[0], pt[1], s.replace("%%c", "Ø").replace("%%d", "°").replace("%%p", "±"), fontsize=h * 3.9,
                    ha=ha, va="center", color=c, zorder=zz())
        elif kind == "rt":
            ax.text(*d[0], d[2].replace("%%d", "°"), fontsize=d[1]*3.9, ha="center", va="center", rotation=d[3], color=c, zorder=zz())
        elif kind == "h":
            for lp in d:
                ax.add_patch(Polygon(lp, closed=True, fc="none", ec=COL["해치"], hatch="////", lw=0, zorder=zz()))
        elif kind == "dh":
            p1, p2, y, ov, v = d[:5]
            for q in (p1, p2):
                ax.plot([q[0], q[0]], [q[1], y + (1.5 if y > q[1] else -1.5)], COL["치수선"], lw=0.3, zorder=zz())
            ax.plot([p1[0], p2[0]], [y, y], COL["치수선"], lw=0.3, zorder=zz())
            t = (ov.replace("<>", "%g" % round(v, 1)) if ov else "%g" % round(v, 1)).replace("%%c", "Ø")
            if len(d) > 5: ax.text(*d[5], t, fontsize=DIMTXT*3.9, ha="center", va="center", color=COL["치수문자"], zorder=zz())
            else: ax.text((p1[0] + p2[0]) / 2, y + 0.8, t, fontsize=DIMTXT*3.9, ha="center", va="bottom", color=COL["치수문자"], zorder=zz())
        elif kind == "dv":
            p1, p2, x, ov, v = d[:5]
            for q in (p1, p2):
                ax.plot([q[0], x + (1.5 if x > q[0] else -1.5)], [q[1], q[1]], COL["치수선"], lw=0.3, zorder=zz())
            ax.plot([x, x], [p1[1], p2[1]], COL["치수선"], lw=0.3, zorder=zz())
            t = (ov.replace("<>", "%g" % round(v, 1)) if ov else "%g" % round(v, 1)).replace("%%c", "Ø")
            if len(d) > 5: ax.text(*d[5], t, fontsize=DIMTXT*3.9, ha="center", va="center", rotation=90, color=COL["치수문자"], zorder=zz())
            else: ax.text(x - 0.8, (p1[1] + p2[1]) / 2, t, fontsize=DIMTXT*3.9, ha="right", va="center", rotation=90, color=COL["치수문자"], zorder=zz())
        elif kind == "ld":
            pt, p2, p3, txt, dd = d
            ax.plot([pt[0], p2[0], p3[0]], [pt[1], p2[1], p3[1]], COL["치수선"], lw=0.4, zorder=zz())
            ax.text(p3[0] + (0.8 if dd == 1 else -0.8), p3[1] + 0.6, txt.replace("%%c", "Ø").replace("%%d", "°"), fontsize=DIMTXT*3.9,
                    ha="left" if dd == 1 else "right", va="bottom", color=COL["치수문자"], zorder=zz())
    fig.savefig(fn, facecolor=BG)

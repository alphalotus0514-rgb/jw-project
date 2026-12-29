# -*- coding: utf-8 -*-
"""가로보 + 실린더 BKT 용접 부품도. Model space real size; A3 frame x K."""
import math, sys
sys.path.insert(0, "/tmp/scr")
import gen
from gen import Sheet, lisp_header, title_block, preview

K = 10.0   # A3 print 1:10


class KSheet(Sheet):
    def p(self, pt):
        return "'(%.3f %.3f)" % (pt[0] * K, pt[1] * K)

    def CIR(self, c, r):
        self.e("(CIR %s %.3f)" % (self.p(c), r * K)); self.prims.append(("c", self.lay, (c, r)))

    def ARC(self, c, r, a0, a1):
        self.e("(ARC %s %.3f %.3f %.3f)" % (self.p(c), r * K, a0, a1)); self.prims.append(("a", self.lay, (c, r, a0, a1)))

    def TX(self, pt, h, s, j=0, bold=False):
        self.e('(%s %s %.2f "%s" %d)' % ("TXB" if bold else "TX", self.p(pt), h * K, s, j))
        self.prims.append(("t", self.lay, (pt, h, s, j)))

    def DIMH(self, p1, p2, y, ov=None):
        self.e("(DIMH %s %s %.3f %s)" % (self.p(p1), self.p(p2), y * K, self._ov(ov)))
        self.prims.append(("dh", "치수선", (p1, p2, y, ov, abs(p2[0] - p1[0]) * self.lfac * K)))

    def DIMV(self, p1, p2, x, ov=None):
        self.e("(DIMV %s %s %.3f %s)" % (self.p(p1), self.p(p2), x * K, self._ov(ov)))
        self.prims.append(("dv", "치수선", (p1, p2, x, ov, abs(p2[1] - p1[1]) * self.lfac * K)))

    def HATCH(self, loops, scale=0.5, ang=0):
        Sheet.HATCH(self, loops, scale * K, ang)


S = KSheet()
hdr = lisp_header("가로보 실린더 BKT 용접 부품도 (모형 1:1, A3 1:10)")
# new colours (2026-12-24 / 12-28)
for n, c in [("외형선", "7"), ("숨은선", "93"), ("중심선", "11"), ("가상선", "191"), ("치수선", "140"), ("문자", "141"),
             ("가는선", "252"), ("해치", "8"), ("3D", "7"), ("3D가는선", "252"), ("도면틀", "252"), ("도면틀_굵게", "253"),
             ("로고", "150"), ("로고2", "30")]:
    hdr = hdr.replace('(MKLAY "%s"' % n + " " * (12 - len(n)) if False else '(MKLAY "%s"' % n, '(MKLAY "%s"' % n)
import re
cmap = {"외형선": "7", "숨은선": "93", "중심선": "11", "가상선": "191", "치수선": "140", "문자": "141", "가는선": "252",
        "해치": "8", "3D": "7", "3D가는선": "252", "도면틀": "252", "도면틀_굵게": "253", "로고": "150", "로고2": "30"}
def _rc(m):
    return '(MKLAY "%s"%s"%s"' % (m.group(1), m.group(2), cmap.get(m.group(1), m.group(3)))
hdr = re.sub(r'\(MKLAY "([^"]+)"(\s+)"(\d+)"', _rc, hdr)
hdr = hdr.replace('(setvar "DIMCLRT" 4)', '(setvar "DIMCLRT" 40)')
hdr = hdr.replace('(setvar "DIMSCALE" 1.0)', '(setvar "DIMSCALE" %.1f)' % K)
hdr = hdr.replace('(setvar "LTSCALE" 0.4)', '(setvar "LTSCALE" %.1f)' % (0.4 * K))
hdr = hdr.replace("(defun DOT (c) (entmake (list '(0 . \"CIRCLE\") (cons 8 *lay*) (cons 10 c) (cons 40 0.45))))",
                  "(defun DOT (c) (entmake (list '(0 . \"CIRCLE\") (cons 8 *lay*) (cons 10 c) (cons 40 %.2f))))" % (0.45 * K))
hdr = hdr.replace('(command "_.-DIMSTYLE" "_S" "OT_PAPER")', '(command "_.-DIMSTYLE" "_S" "OT_1-10")')
S.e(hdr)
assert '"DIMCLRT" 40' in hdr and 'MKLAY "치수선"      "140"' in hdr.replace('"140"', '"140"')

T = 2.3
L = 2060.0
BC = L / 2.0          # BKT centre from crossbeam left end
PW, PH, PT = 120.0, 80.0, 8.0
TAPX = 23.0

def WELD(pt, ang, ln, size, length, d=1):
    """fillet weld symbol, arrow side: leader + ref line + triangle below line"""
    p2 = (pt[0] + ln * math.cos(math.radians(ang)), pt[1] + ln * math.sin(math.radians(ang)))
    p3 = (p2[0] + (16 if d == 1 else -16), p2[1])
    S.LY("DIM"); S.L(pt, p2); S.L(p2, p3)
    # arrow head
    a = math.atan2(p2[1] - pt[1], p2[0] - pt[0])
    h1 = (pt[0] + 2.2 * math.cos(a + 0.3), pt[1] + 2.2 * math.sin(a + 0.3))
    h2 = (pt[0] + 2.2 * math.cos(a - 0.3), pt[1] + 2.2 * math.sin(a - 0.3))
    S.e("(entmake (list '(0 . \"SOLID\") (cons 8 *lay*) (cons 10 %s) (cons 11 %s) (cons 12 %s) (cons 13 %s)))" %
        (S.p(pt), S.p(h1), S.p(h2), S.p(h2)))
    S.prims.append(("l", "치수선", [pt, h1, h2, pt]))
    xs = min(p2[0], p3[0]) + 5.5
    tri = [(xs, p2[1]), (xs, p2[1] - 2.6), (xs + 2.6, p2[1])]
    S.PL(tri)
    S.LY("TEXT")
    S.TX((xs - 1.0, p2[1] - 1.5), 2.2, size, 2)
    S.TX((xs + 3.6, p2[1] - 1.5), 2.2, length, 0)


# ---------------- header ----------------
S.LY("TEXT")
S.TX((20, 280), 6.0, "가로보 · 실린더 BKT 용접 부품도", 0, bold=True)
S.TX((20, 273.5), 2.8, "도번: 가로보 실린더 BKT 용접  /  REV 01   (포스코 자동문 ⑧+⑨, 2 SET)", 0)

# ================= plan view 1:10 (top) =================
# model: X along crossbeam, Z: crossbeam front face Z=-50, back face Z=0 (= pipe front face), BKT Z 0..8
s10 = 10.0
P = lambda x, z: (30 + x / s10, 264 + z / s10)
S.VT(250, 268, "평면도 (1:10)", 30)
S.LY("OUTLINE"); S.RECT(*P(0, -50), *P(L, 0)); S.RECT(*P(BC - PW / 2, 0), *P(BC + PW / 2, PT))
S.LY("HIDDEN"); S.L(P(0, -50 + T), P(L, -50 + T)); S.L(P(0, -T), P(L, -T))
S.LY("CENTER"); S.L(P(BC, -60), P(BC, 18))
S.LY("TEXT"); S.TX(P(L + 40, 4), 2.0, "← 실린더 쪽", 0); S.TX(P(L + 40, -46), 2.0, "← 문 앞쪽", 0)

# ================= front view 1:10 =================
F = lambda x, y: (30 + x / s10, 236 + y / s10)
S.VT(30, 254, "정면도 (1:10, 문 앞쪽에서 봄)", 52)
S.LY("OUTLINE")
S.RECT(*F(BC - PW / 2, -PH / 2), *F(BC + PW / 2, PH / 2))
S.WRECT(*F(0, -25), *F(L, 25))
S.LY("HIDDEN")
S.L(F(BC - PW / 2, -25), F(BC - PW / 2, 25)); S.L(F(BC + PW / 2, -25), F(BC + PW / 2, 25))
S.LY("CENTER"); S.L(F(BC, -55), F(BC, 55)); S.L(F(-15, 0), F(L + 15, 0))
S.LY("DIM"); S.LFAC(1.0)
S.DIMH(F(0, -25), F(BC, -PH / 2), F(0, -PH / 2)[1] - 6)
S.DIMH(F(0, -25), F(L, -25), F(0, -PH / 2)[1] - 13)
S.DIMV(F(L, -25), F(L, 25), F(L, 0)[0] + 6)
S.LDR(F(1500, 25), 60, 6, 1, "⑧ □-50×50×2.3  L2060")
S.LDR(F(BC - PW / 2, PH / 2), 120, 6, 0, "⑨ BKT (뒷면, 위아래 15 나옴)")
# detail mark B circle
S.LY("THIN"); S.CIR(F(BC, 0), 11.0)
S.LY("TEXT"); S.TX((F(BC, 0)[0] + 9, F(BC, 0)[1] + 9), 3.5, "B", 1)

# ================= detail B : BKT back view 1:2 =================
s2 = 2.0
Bv = lambda x, y: (98 + (x - BC) / s2, 160 + y / s2)
S.VT(25, 205, "상세 B – BKT 부분 (1:2, 실린더 쪽에서 봄)", 74)
xa, xb = BC - 130, BC + 130
S.LY("OUTLINE")
S.RECT(*Bv(xa, -25), *Bv(xb, 25))
S.WRECT(*Bv(BC - PW / 2, -PH / 2), *Bv(BC + PW / 2, PH / 2))
# break lines at ends of crossbeam
S.LY("THIN")
for xx in (xa, xb):
    a, b = Bv(xx, -30), Bv(xx, 30)
    S.PL([a, (a[0], a[1] + 23), (a[0] + 2, a[1] + 26), (a[0] - 2, a[1] + 34), (a[0], a[1] + 37), b], False)
for xo in (-TAPX, TAPX):
    c = Bv(BC + xo, 0)
    S.LY("OUTLINE"); S.CIR(c, 8.5 / 2 / s2)
    S.LY("THIN"); S.ARC(c, 10.0 / 2 / s2, 0, 270)
    S.CENTERX(c, 9.0)
S.LY("CENTER"); S.L(Bv(BC, -50), Bv(BC, 50)); S.L(Bv(xa - 6, 0), Bv(xb + 6, 0))
S.LY("DIM"); S.LFAC(s2 / K)
S.DIMH(Bv(BC - PW / 2, -PH / 2), Bv(BC + PW / 2, -PH / 2), Bv(0, -PH / 2)[1] - 7)
S.DIMH(Bv(BC - TAPX, 0), Bv(BC + TAPX, 0), Bv(0, -PH / 2)[1] - 14)
S.DIMV(Bv(BC + PW / 2, -PH / 2), Bv(BC + PW / 2, PH / 2), Bv(BC + PW / 2, 0)[0] + 7)
S.DIMV(Bv(xb, 25), Bv(BC + PW / 2, PH / 2), Bv(xb, 0)[0] + 7)
S.DIMV(Bv(xb, -25), Bv(xb, 25), Bv(xb, 0)[0] + 7)
S.LDR(Bv(BC + TAPX + 3, 3), 60, 14, 1, "M10 TAP 관통 (2곳)")
S.LDR(Bv(BC - TAPX - 3.5, -3.5), 225, 12, 0, "가로보 뒷벽 %%c12 (2곳)")
WELD(Bv(BC - 40, PH / 2 - 15), 120, 16, "6", "120 (위·아래)", 0)

# ================= section A-A 1:2 =================
# Z: crossbeam front -50 .. back 0, BKT 0..8, foot 8..16, cylinder axis at 51
Av = lambda z, y: (212 + z / s2, 160 + y / s2)
S.VT(178, 205, "단면 A–A (1:2)", 30)
S.LY("OUTLINE")
S.HATCH([[Av(-50, -25), Av(0, -25), Av(0, 25), Av(-50, 25)], [Av(-50 + T, -25 + T), Av(-T, -25 + T), Av(-T, 25 - T), Av(-50 + T, 25 - T)]], 0.5, 0)
S.HATCH([[Av(0, -PH / 2), Av(PT, -PH / 2), Av(PT, PH / 2), Av(0, PH / 2)]], 0.35, 90)
# fillet welds (solid triangles)
for sy in (1, -1):
    tri = [Av(0, sy * 25), Av(-6, sy * 25), Av(0, sy * 31)]
    S.e("(entmake (list '(0 . \"SOLID\") (cons 8 *lay*) (cons 10 %s) (cons 11 %s) (cons 12 %s) (cons 13 %s)))" %
        (S.p(tri[0]), S.p(tri[1]), S.p(tri[2]), S.p(tri[2])))
    S.PL(tri)
# phantom: cylinder foot + body + bolt
S.LY("PHANTOM")
S.RECT(*Av(PT, -34.5), *Av(PT + 8, 34.5))
S.RECT(*Av(PT + 8, -32.5), *Av(PT + 8 + 65, 32.5))
S.RECT(*Av(-6, -5), *Av(PT + 8 + 7, 5))
S.LY("CENTER"); S.L(Av(PT + 43, -45), Av(PT + 43, 45)); S.L(Av(-58, 0), Av(PT + 80, 0))
S.LY("DIM"); S.LFAC(s2 / K)
S.DIMH(Av(-50, 25), Av(0, 25), Av(0, PH / 2)[1] + 6)
S.DIMH(Av(0, PH / 2), Av(PT, PH / 2), Av(0, PH / 2)[1] + 6)
S.DIMH(Av(0, -PH / 2), Av(PT + 43, -32.5), Av(0, -PH / 2)[1] - 7)
S.DIMV(Av(-50, -25), Av(-50, 25), Av(-50, 0)[0] - 6)
S.LDR(Av(PT + 20, 34.5), 60, 8, 1, "실린더 풋 (가상선)")
S.LY("TEXT"); S.TX((Av(0, 0)[0], Av(0, -PH / 2)[1] - 16), 2.2, "가로보 뒷면 = 레일 각관 앞면", 1)
# section line marks on detail B at tap (x = BC + 23)
S.LY("CENTER"); S.L(Bv(BC + TAPX, -48), Bv(BC + TAPX, -42)); S.L(Bv(BC + TAPX, 42), Bv(BC + TAPX, 48))
S.LY("TEXT"); S.TX((Bv(BC + TAPX, 0)[0] + 3.5, Bv(0, 48)[1] + 2.5), 3.5, "A", 1); S.TX((Bv(BC + TAPX, 0)[0] + 3.5, Bv(0, -48)[1] - 2.5), 3.5, "A", 1)

# ================= iso of BKT area =================
ox, oy, s3 = 60.0, 32.0, 0.22
def IP(x, y, z):
    return (ox + s3 * 0.866025 * (x - z), oy + s3 * (y + 0.5 * (x + z)))
def BOX(x0, x1, y0, y1, z0, z1):
    c = [IP(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    hull = gen_hull(c)
    S.LY("ISO"); S.WIPE(hull); S.PL(hull)
    S.PL([IP(x0, y1, z0), IP(x1, y1, z0), IP(x1, y1, z1), IP(x0, y1, z1)])
    S.L(IP(x0, y0, z0), IP(x0, y1, z0))
def gen_hull(points):
    pts2 = sorted(set((round(a, 4), round(b, 4)) for a, b in points))
    def cr(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts2:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts2):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]
# view from back-left-top: x along beam, y up, z toward viewer = toward cylinder (BKT side visible)
BOX(-150, 150, 15, 65, 0, 50)          # crossbeam segment (z=0 back face, toward viewer is -z)
BOX(-PW / 2, PW / 2, 0, PH, -PT, 0)    # BKT on back face
S.VT(25, 96, "입체 참고도 (BKT 부분)", 46)

# ================= parts list =================
S.sheet = True; S.e("(setq *SHEET* T)")
cols = [270, 279, 305, 352, 364, 410]
top = 200.0; rh = 6.0
rows = [("번호", "품명", "규격", "수량", "비고"),
        ("⑧", "가로보", "□-50×50×2.3  L2060", "1", "사내 절단"),
        ("⑨", "실린더 BKT", "SS275 t8  120×80", "1", "레이저"),
        ("-", "볼트", "M10×20 + 스프링와셔", "2", "실린더 풋 고정")]
S.LY("TEXT"); S.TX((272, top + 4.5), 3.0, "부품표 (1 SET, 위·아래 2 SET 제작)", 0)
for i, row in enumerate(rows):
    y2 = top - i * rh; y1 = y2 - rh
    S.LY("THIN")
    for k in range(5):
        S.RECT(cols[k], y1, cols[k + 1], y2)
    S.LY("TEXT")
    for k in range(5):
        S.TX(((cols[k] + cols[k + 1]) / 2.0, (y1 + y2) / 2.0), 2.1, row[k], 1)
S.sheet = False; S.e("(setq *SHEET* nil)")

# ================= NOTE =================
notes = [
    "1. 단위 mm. 모형은 실제 크기(1:1), A3 출력 1:10.",
    "   상세 B · 단면 A–A · 입체도는 보기 쉽게 키운 그림 (치수는 실제 값).",
    "2. 위·아래 같은 모양 2 SET. 설치 높이 (바닥 ~ 가로보 중심):",
    "   위 3256.2 / 아래 2051.2, 앞뒤 풋 구멍 간격 1205.",
    "3. ⑨는 가로보 길이 가운데(끝에서 1030)에 위아래 15씩 나오게",
    "   가로보 뒷면(실린더 쪽)에 용접.",
    "4. 용접: ⑨ 위·아래 모서리 필릿 6, 길이 120 (2곳).",
    "   가로보 양끝은 레일 각관 앞면에 둘레 필릿 4*.",
    "5. M10 TAP은 용접 후 가공*. 뒷벽 %%c12는 볼트 끝 여유 구멍.",
    "6. 실린더 중심 = 가로보 뒷면에서 51 (BKT 8 + 풋 43) = 판넬 중심 +1.",
    "7. 실린더 DHC-140H-LB40C-B1000-AB (풋 구멍 %%c11, 간격 46).",
    "8. 기준 파일: 포스코 자동문.dwg (OT26-036)  /  REV 01",
]
S.LY("TEXT"); S.TX((272, 168), 3.0, "NOTE", 0)
S.LY("THIN"); S.L((270, 165), (410, 165))
S.LY("TEXT")
for i, n in enumerate(notes):
    S.TX((272, 160 - i * 8.0), 2.2, n, 0)

# ================= title block (paper coords, then scaled x K) =================
S.e('(setq *mark* (entlast))')
title_block(S, "가로보 실린더 BKT 용접", "자동문 가로보 / 실린더 BKT 용접", "SS275", "2 SET", "도장*", "약 6.2 kg", "1:10 (1:2)", date="2026-12-29")
S.e(r'''(setq ss (ssadd) e (entnext *mark*))
(while e (ssadd e ss) (setq e (entnext e)))
(command "_.SCALE" ss "" '(0 0) %.1f)''' % K)

outb = "C:/Users/COM/Desktop/작업중/CAD_auto/auto_door/bkt/가로보_실린더BKT_용접_부품도"
S.e('(setvar "CLAYER" "0")')
S.e("(command \"_.ZOOM\" \"_W\" '(0 0) '(%.0f %.0f))" % (420 * K, 297 * K))
S.e('(setq OUTB "%s")' % outb)
S.e('(foreach fn (list (strcat OUTB ".dwg") (strcat OUTB ".pdf")) (if (findfile fn) (vl-file-delete fn)))')
S.e('(command "_.SAVEAS" "2018" (strcat OUTB ".dwg"))')
S.e("(command \"_.-PLOT\" \"_Y\" \"Model\" \"DWG To PDF.pc3\" \"ISO_full_bleed_A3_(420.00_x_297.00_MM)\" "
    "\"_M\" \"_L\" \"_N\" \"_W\" '(0 0) '(%.0f %.0f) \"1:%.0f\" \"_C\" \"_Y\" \"monochrome.ctb\" \"_Y\" \"_A\" "
    "(strcat OUTB \".pdf\") \"_N\" \"_Y\")" % (420 * K, 297 * K, K))
S.e('(princ "\\nDONE-BKT\\n")')
S.e("(princ)")

open("/tmp/scr/out/bkt_src.lsp", "w", encoding="utf-8").write("\n".join(S.out) + "\n")
preview(S, "/tmp/scr/out/bkt_preview.png")
print("ok", len(S.out))

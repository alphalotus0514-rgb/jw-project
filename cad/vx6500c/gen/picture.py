# -*- coding: utf-8 -*-
"""VX6500C 칩 컨베이어 – 치수 없는 그림 도면 (모형 1:1, A3 출력 1:10)"""
import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
lib.SC = 10
from lib import Sheet, lisp_header, title_block, save_plot, preview
OUT = sys.argv[1]
S = Sheet(); S.e(lisp_header("VX6500C chip conveyor picture"))
def line(F, *p):
    for a, b in zip(p, p[1:]): S.L(F(*a), F(*b))
def poly(F, *p): S.PL([F(*q) for q in p])
def wpoly(F, *p): S.WIPE([F(*q) for q in p]); poly(F, *p)
c60, s60 = .5, math.sin(math.pi/3)
xi = lambda y, o: (o - c60*y)/s60
W, T, D, SH, SPC = 215.0, 2.3, 160.0, 1100.0, 168.0
HB = 800 + 240*s60; HT = HB + D; M = SH - HB
XE = xi(HT, D) - 420; XS = XE + 100; G0 = 115.0; XT = G0 + 2300
r = 38.1/math.sin(math.pi/7)/2; h = W/2
TAN = math.tan(math.pi/3)

S.LY("TEXT"); S.TX((20, 279), 6.0, "VX6500C 칩 컨베이어", 0, True)

# ===== 정면도 =====
A = lambda x, y: (112 + x/10, 118 + y/10)
S.VT(230, 262, "정면도", 24)
S.LY("THIN")
S.L(A(-960, 0), A(2560, 0))
xs, LW = xi(800, 0), 150
poly(A, (xs, 800), (xs+LW, 800-LW*TAN), (xs+LW, 110), (xs, 110))
poly(A, (xs-60, 110), (xs+LW+60, 110), (xs+LW+60, 98), (xs-60, 98))
for q in (xs-20, xs+LW+20):
    S.CIR(A(q, 40), 4); S.CIR(A(q, 40), 1.2); line(A, (q-25, 98), (q-12, 40)); line(A, (q+25, 98), (q+12, 40))
line(A, (XT, 0), (0, 0), (xi(HB, 0), HB), (XE, HB), (XE, HT)); S.ARC(A(XT, D/2), D/20, -90, 90)
S.LY("OUTLINE")
poly(A, (XE, HT), (XE, HT+40), (xi(HT+40, D+40), HT+40), (xi(D+40, D+40), D+40), (G0, D+40), (G0, D), (xi(D, D), D), (xi(HT, D), HT))
poly(A, (G0, D), (G0, D+50), (XT, D+50), (XT, D))
wpoly(A, (XE+80, HT), (XE+80, HT+80), (XE+360, HT+80), (XE+360, HT)); S.L(A(XE+80, HT+40), A(XE+360, HT+40))
S.LY("THIN"); poly(A, (XE+80, HT+80), (XE+80, HT+195), (XE+360, HT+195), (XE+360, HT+80))
poly(A, (XE+72, HT+195), (XE+72, HT+215), (XE+368, HT+215), (XE+368, HT+195))
for i in range(5): S.CIR(A(XE+130+i*45, HT+138), 1.2)
S.LY("CENTER")
for s in (1, -1):
    o = M + s*r; line(A, (XS, SH+s*r), (xi(SH+s*r, o), SH+s*r), (xi(o, o), o), (XT, o))
S.LY("HIDDEN"); S.CIR(A(XS, SH), r/10); S.CIR(A(XT, M), r/10)
S.LY("OUTLINE"); poly(A, (XS-46, SH-44.5), (XS+51, SH-44.5), (XS+51, SH+44.5), (XS-46, SH+44.5)); S.CIR(A(XS, SH), 2.6); S.CIR(A(XS, SH), 1.25)

# ===== 평면도 =====
B = lambda x, y: (112 + x/10, 84 + y/10)
S.VT(230, 107, "평면도", 24)
S.LY("THIN"); poly(B, (XE, -h), (XT+D/2, -h), (XT+D/2, h), (XE, h))
S.LY("OUTLINE")
poly(B, (XE, -h+35), (G0, -h+35), (G0, h-30), (XE, h-30)); S.L(B(xi(HT+40, D+40), -h+35), B(xi(HT+40, D+40), h-30))
poly(B, (G0, h), (G0, h+30), (G0+260, h+30), (G0+260, h))
poly(B, (G0, -h-15), (XT, -h-15), (XT, -h-12.7), (G0, -h-12.7))
poly(B, (G0+200, h-30), (XT, h-30), (XT, h-32.3), (G0+200, h-32.3))
S.L(B(XT, -h-12.7), B(XT, h-32.3))
S.LY("THIN")
x = G0 + 80
while x < XT - 60:
    poly(B, (x, -72), (x+30, -72), (x+30, 72), (x, 72)); x += 38.1*6
S.LY("CENTER")
for s in (1, -1): S.L(B(G0, s*SPC/2), B(XT, s*SPC/2))
S.LY("OUTLINE")
for s in (1, -1): poly(B, (XS-46, s*(h+9)), (XS+51, s*(h+9)), (XS+51, s*(h+41)), (XS-46, s*(h+41)))
line(B, (XS-12.5, h+41), (XS-12.5, h+55)); line(B, (XS+12.5, h+41), (XS+12.5, h+55))
S.LY("THIN"); poly(B, (XS-75, h+55), (XS+75, h+55), (XS+75, h+175), (XS-75, h+175))
S.LY("TEXT"); S.TX(B(XS, h+115), 2.4, "모터", 1)
S.LY("OUTLINE"); wpoly(B, (XE+80, -h-85), (XE+360, -h-85), (XE+360, h-30), (XE+80, h-30))

# ===== 단면 1:5 =====
S.VT(20, 63, "단면", 20)
G = lambda x, y: (24 + x/5, 15 + y/5)
S.LY("THIN"); poly(G, (42, D), (0, D), (0, 0), (W, 0), (W, D), (185, D), (185, D-T), (W-T, D-T), (W-T, T), (T, T), (T, D-T), (42, D-T))
S.LY("OUTLINE")
poly(G, (30, D+50), (30, D+28), (42, D), (44.6, D), (32.3, D+28.6), (32.3, D+50))
poly(G, (230, D+50), (230, D+28), (185, D), (181, D+.4), (227.7, D+29.4), (227.7, D+50))
for s in (1, -1):
    x = h + s*SPC/2
    for zc, u in ((M+r, 1), (M-r, -1)):
        S.RECT(*G(x-6, zc-11.1), *G(x+6, zc+11.1))
        for t in (-11, 7.8): S.RECT(*G(x+t, zc-8.6), *G(x+t+3.2, zc+8.6))
        poly(G, (x-s*7.8, zc), (x-s*7.8, zc+u*14.7), (x-s*28.2, zc+u*14.7), (x-s*28.2, zc+u*11.5), (x-s*11, zc+u*11.5), (x-s*11, zc))
S.LY("PHANTOM")
for zc, u in ((M+r, 1), (M-r, -1)):
    a, b = sorted((zc+u*14.7, zc+u*19.7)); S.RECT(*G(h-72, a), *G(h+72, b))

# ===== 체인 1:2 =====
S.VT(88, 63, "체인 (2060 어태치먼트)", 56)
P = 38.1
K = lambda x, y: (97 + x/2, 45 + y/2)
for i in range(4):
    S.LY("OUTLINE"); S.CIR(K(i*P, 0), 22.23/4); S.CIR(K(i*P, 0), 1.5)
for i in range(3):
    x = i*P; S.LY("OUTLINE" if i % 2 == 0 else "HIDDEN")
    S.L(K(x, 8.6), K(x+P, 8.6)); S.L(K(x, -8.6), K(x+P, -8.6)); S.ARC(K(x, 0), 4.3, 90, 270); S.ARC(K(x+P, 0), 4.3, -90, 90)
    if i % 2 == 0:
        S.RECT(*K(x+P/2-14.3, 11.5), *K(x+P/2+14.3, 14.7)); S.L(K(x+P/2-14.3, 11.5), K(x+P/2-14.3, 8.6)); S.L(K(x+P/2+14.3, 11.5), K(x+P/2+14.3, 8.6))
N = lambda x, y: (97 + x/2, 29 + y/2)
S.LY("OUTLINE")
for i in range(4): S.RECT(*N(i*P-11.1, -6), *N(i*P+11.1, 6))
for i in range(3):
    e = 0 if i % 2 == 0 else 3.4
    for y in (-11-e, 7.8+e): S.RECT(*N(i*P-8.6, y), *N(i*P+P+8.6, y+3.2))
    if i % 2 == 0:
        S.RECT(*N(i*P+P/2-14.3, -28.2), *N(i*P+P/2+14.3, -11))
        for q in (-7.15, 7.15): S.CIR(N(i*P+P/2+q, -21.45), 1.3)

# ===== 구동축 1:5 =====
S.VT(178, 63, "구동축", 24)
H = lambda x, y: (234 + x/5, 41 + y/5)
S.LY("THIN")
for s in (1, -1):
    for k in (h, h-T): S.L(H(s*k, -65), H(s*k, 65))
S.LY("OUTLINE"); S.PL([H(-280, -12.5), H(155, -12.5), H(155, 12.5), H(-280, 12.5)])
for s in (1, -1):
    x = s*SPC/2; wpoly(H, (x-5.8, -r-5), (x+5.8, -r-5), (x+5.8, r+5), (x-5.8, r+5))
    x2 = x - s*5.8; wpoly(H, (x2, -28), (x2-s*22, -28), (x2-s*22, 28), (x2, 28))
    y = s*(h+25); wpoly(H, (y-16, -44.5), (y+16, -44.5), (y+16, 44.5), (y-16, 44.5))
S.LY("THIN"); wpoly(H, (-275, -65), (-155, -65), (-155, 65), (-275, 65))
S.LY("TEXT"); S.TX(H(-215, 0), 2.4, "모터", 1)

title_block(S, "칩 컨베이어 그림", "VX6500C 칩 컨베이어", "미확정", "1 SET", "미확정", "미산출", "1:10", "2026-12-22")
save_plot(S, "C:/Users/COM/Desktop/작업중/CAD_auto/vx6500c/VX6500C_칩컨베이어_그림", "VX6500C-PIC")
open(os.path.join(OUT, "vx6500c_picture_src.lsp"), "w", encoding="utf-8").write("\n".join(S.out) + "\n")
preview(S, "/tmp/w/pic2.png")

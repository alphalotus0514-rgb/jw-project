# -*- coding: utf-8 -*-
"""VX6500C 칩 컨베이어 그림 도면 R1 – 치수 없음 (모형 1:1, A3 출력 1:10)"""
import math, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lib
lib.SC = 10
from lib import Sheet, lisp_header, title_block, save_plot, preview
OUT = sys.argv[1]
S = Sheet(); S.e(lisp_header("VX6500C chip conveyor picture R1"))
def line(F, *p):
    for a, b in zip(p, p[1:]): S.L(F(*a), F(*b))
def poly(F, *p): S.PL([F(*q) for q in p])
def path(F, p): S.PL([F(*q) for q in p], False)
def wpoly(F, *p): S.WIPE([F(*q) for q in p]); poly(F, *p)
def rect(F, x1, y1, x2, y2, w=False): (wpoly if w else poly)(F, (x1, y1), (x2, y1), (x2, y2), (x1, y2))
def circ(F, x, y, r, k): S.CIR(F(x, y), r/k)
def arc(cx, cy, r, a0, a1, n=16): return [(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)), cy+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def caster(F, u):                # 조정볼트 + 캐스터 (옆모습), u = 볼트 중심, m = +u 쪽
    rect(F, u-12, 128, u+12, 270); rect(F, u-21, 185, u+21, 204, True); rect(F, u-21, 165, u+21, 184, True); rect(F, u-21, 128, u+21, 142, True)
    w = u - 32
    circ(F, w, 50, 50, 10); circ(F, w, 50, 22, 10); circ(F, w, 50, 10, 10)
    poly(F, (w-24, 112), (w-20, 45), (w+4, 28), (w+20, 38), (u+30, 95), (u+30, 112)); rect(F, u-47, 118, u+47, 128, True); rect(F, u-35, 112, u+35, 118)
def motor(F, x, y):              # 축상모터 (앞모습, 모델 미확정)
    circ(F, x, y+25, 58, 5); circ(F, x, y+25, 48, 5); rect(F, x-30, y+81, x+30, y+92)
    rect(F, x-43, y-58, x+43, y+82, True); circ(F, x, y+50, 28, 5); circ(F, x, y+50, 23, 5)
    for a in (-34, 34):
        for b in (-48, 72): circ(F, x+a, y+b, 4.5, 5)
    rect(F, x-48, y-30, x+48, y+30, True); circ(F, x, y, 20, 5)

s60, TAN = math.sin(math.pi/3), math.tan(math.pi/3)
W, T, D, NK = 215.0, 2.3, 96.6, 40.0
SH, SPC, P = 1100.0, 168.0, 38.1
HB = 800 + 240*s60               # 헤드 바닥
HT = HB + 163.0                  # 헤드 몸체 위 *
YB = 150.0                       # 하부 몸체 바닥 높이*
R = 250.0                        # 아래 굽힘 바깥 R *
XL = 2300.0
r = P/math.sin(math.pi/7)/2      # 2060 7T*
u1, y1 = R*s60, YB + R/2         # 굽힘 끝
uH = u1 + (HB - y1)/TAN          # 헤드와 경사 만나는 곳
uE = uH + 447; uS = uE - 130     # 헤드 끝, 축
nx, ny = -s60, .5                # 경사 위쪽 법선
def inc(o, y):                   # 경사 바닥에서 o 만큼 뜬 선의 u
    return u1 + nx*o + (y - (y1 + ny*o))/TAN
A = lambda u, y: (32 + (uE - u)/10, 120 + y/10)

S.LY("TEXT"); S.TX((20, 279), 6.0, "VX6500C 칩 컨베이어", 0, True)
# ===== 정면도 =====
S.VT(20, 268, "정면도", 24)
S.LY("THIN"); S.L(A(uE+60, 0), A(-XL-200, 0))
# 절삭유 탱크 (가상선)
S.LY("PHANTOM"); path(A, [(210, 270), (110, 60), (-XL-110, 60), (-XL-190, 270)]); 
# 몸체
def off(o):                      # 바닥에서 o 뜬 몸체선 (수평 → 굽힘 → 경사 y 까지)
    return [(-XL, YB+o)] + arc(0, YB+R, R-o, -90, -30, 14)
S.LY("THIN")
path(A, off(0) + [(uH, HB), (uE, HB), (uE, HT)])
# 헤드 위 모서리 둥글게
Rf = 170.0; tl = Rf*math.tan(math.radians(30)); uc = inc(D, HT)
cen = (uc + tl, HT - Rf)
path(A, off(D) + arc(cen[0], cen[1], Rf, 150, 90, 12) + [(uE, HT)])
path(A, [(-XL, YB)] + arc(-XL, YB+D/2, D/2, -90, -270))
S.L(A(0, YB), A(0, YB+D))
# 옆 투입구 260x30 은 뒤쪽 → 평면도에만
# 새 커버
S.LY("OUTLINE")
rect(A, -XL, YB+D, 0, YB+D+50)
k = D + NK
pts = [(0, YB+k), (inc(k, YB+k), YB+k), (inc(k, HT+NK), HT+NK), (uE, HT+NK)]
low = [(uE, HT)] + arc(cen[0], cen[1], Rf, 90, 150, 12) + list(reversed(arc(0, YB+R, R-D, -90, -30, 14)))
S.PL([A(*q) for q in pts + low])
# 다리발 (경사 위 끝에서 240)
uL = uH - 240*.5
S.LY("THIN")
poly(A, (uL, 800), (uL, 310), (uL-50, 310), (uL-151, 800-151*TAN))
S.L(A(uL-3.2, 795), A(uL-3.2, 310)); S.L(A(uL-46.8, 310), A(uL-147, 800-151*TAN+6))
rect(A, uL-50, 204, uL, 310); rect(A, uL-46.8, 213, uL-3.2, 306.8)
caster(A, uL-25)
# 전기박스 + 받침
S.LY("OUTLINE"); rect(A, uE-80, HT, uE-360, HT+80, True); S.L(A(uE-80, HT+40), A(uE-360, HT+40))
S.LY("THIN"); rect(A, uE-80, HT+80, uE-360, HT+200); rect(A, uE-72, HT+200, uE-368, HT+218)
for i in range(5): circ(A, uE-125-i*47, HT+140, 13, 10); circ(A, uE-125-i*47, HT+140, 8, 10)
# 체인 (2060) 피치선 + 스프로킷
S.LY("CENTER")
for o, s in ((71.2, 1), (25.7, -1)):
    ye = SH + s*r
    rc = Rf - (D - o)            # 윗판 둥근 모서리를 따라 도는 체인
    path(A, [(-XL, YB+o)] + arc(0, YB+R, R-o, -90, -30, 14) + arc(inc(o, ye) + rc*math.tan(math.radians(30)), ye - rc, rc, 150, 90, 12) + [(uS, ye)])
S.LY("HIDDEN"); circ(A, uS, SH, r, 10); circ(A, -XL, YB+48.5, 22.8, 10)
S.CENTERX(A(uS, SH), 9)
# 헤드 베어링 UCTM205 (짧은 타입): 틀 + 베어링 + 조정볼트
def bearing(F, u, y, m, k):
    S.LY("OUTLINE")
    rect(F, u+m*62, y-52, u-m*128, y+52, True); rect(F, u+m*56, y-38, u-m*122, y+38)
    rect(F, u+m*48, y-44, u-m*49, y+44, True); circ(F, u, y, 33, k); circ(F, u, y, 26, k); circ(F, u, y, 17, k); circ(F, u, y, 12.5, k)
    rect(F, u-m*49, y-6, u-m*150, y+6, True); rect(F, u-m*128, y-11, u-m*138, y+11, True); rect(F, u-m*112, y-11, u-m*122, y+11, True)
bearing(A, uS, SH, 1, 10)

# ===== 헤드부 앞모습 1:5 =====
S.VT(196, 268, "헤드부 앞모습 (배출 쪽에서, 1:5)", 96)
V = lambda x, y: (262 + x/5, 153 + (y-880)/5)
h = W/2
S.LY("THIN")
# 경사 몸체 + 다리발 (아래쪽은 잘라 표시)
line(V, (-h, 882), (-h, HB)); line(V, (h, 882), (h, HB)); path(V, [(-h-25, 884), (-20, 876), (-8, 892), (8, 868), (20, 884), (h+25, 878)])
# 헤드 몸체
def shell(F, y0, y1, l, rr):
    poly(F, (-h, y0), (-h, y1), (-h+l, y1), (-h+l, y1-T), (-h+T, y1-T), (-h+T, y0))
    poly(F, (h, y0), (h, y1), (h-rr, y1), (h-rr, y1-T), (h-T, y1-T), (h-T, y0))
shell(V, HB, HT, 32, 37); S.L(V(-h, HB), V(h, HB)); S.L(V(-h, HB+20), V(h, HB+20))
S.LY("OUTLINE")
# 커버 목 + 뚜껑
for x, m in ((-h+30, 1), (h-35, -1)): poly(V, (x, HT), (x, HT+NK), (x-m*22, HT+NK), (x-m*22, HT+NK-T), (x-m*T, HT+NK-T), (x-m*T, HT))
rect(V, -h+6, HT+NK, h-11, HT+NK+T)
# 전기박스 받침
b0 = -h + 30 - 12
poly(V, (b0, HT), (b0, HT+80), (b0+270, HT+80), (b0+270, HT+40), (h-14, HT), (h-14-T, HT), (h-14-T, HT+80-T), (b0+T, HT+80-T), (b0+T, HT))
S.L(V(h-14, HT), V(h-14, HT+80-T)); S.L(V(b0+270-T, HT+80-T), V(b0+270-T, HT+41))
S.LY("THIN"); rect(V, b0+2, HT+80, b0+268, HT+200); rect(V, b0-6, HT+200, b0+276, HT+218)
# 축
S.LY("OUTLINE"); rect(V, -h-165, SH-12.5, h+62, SH+12.5)
# 스프로킷(2060) + 체인
for m in (-1, 1):
    x = m*SPC/2
    S.LY("OUTLINE"); poly(V, (x-5.8, SH-r+6), (x-2.5, SH-r-8), (x+2.5, SH-r-8), (x+5.8, SH-r+6), (x+5.8, SH+r-6), (x+2.5, SH+r+8), (x-2.5, SH+r+8), (x-5.8, SH+r-6))
    rect(V, x-m*5.8, SH-26, x-m*28, SH+26, True)
    for s in (1, -1):
        yc = SH + s*r
        rect(V, x-6.2, yc-11.1, x+6.2, yc+11.1, True)
        for t in (-10.6, 7.4): rect(V, x+t, yc-8.6, x+t+3.2, yc+8.6, True)
        S.L(V(x-15.5, yc), V(x+15.5, yc))
        poly(V, (x-m*10.6, yc+s*4), (x-m*10.6, yc+s*14.7), (x-m*28.2, yc+s*14.7), (x-m*28.2, yc+s*11.5), (x-m*13.8, yc+s*11.5), (x-m*13.8, yc+s*4))
# 연결 바
S.LY("PHANTOM")
for s in (1, -1): rect(V, -SPC/2+12, SH+s*(r+14.7), SPC/2-12, SH+s*(r+19.2))
# 베어링 옆모습
for m in (-1, 1):
    x = m*(h + 27)
    S.LY("OUTLINE")
    rect(V, m*h, SH-52, m*(h+44), SH-46, True); rect(V, m*h, SH+46, m*(h+44), SH+52, True)
    rect(V, m*h, SH-52, m*(h+5), SH+52, True); rect(V, x-16, SH-44, x+16, SH+44, True); rect(V, x-19, SH-17, x+19, SH+17, True); rect(V, x-6, SH+20, x+6, SH+36)
# 축상모터 
S.LY("THIN"); motor(V, -h-128, SH)
S.LY("CENTER"); S.L(V(-h-255, SH), V(h+80, SH)); S.L(V(0, 865), V(0, HT+235))
S.LY("DIM")
S.LDR(V(h+30, SH-52), -50, 16, 1, "베어링 UCTM205 (교체)")
S.LDR(V(SPC/2+10, SH-r-6), -58, 26, 1, "2060 체인·스프로킷 (교체)")
S.LDR(V(-h-170, SH+68), 120, 12, 0, "축상모터")

# ===== 평면도 =====
S.VT(250, 106, "평면도", 24)
B = lambda u, v: (32 + (uE - u)/10, 86 + v/10)
S.LY("THIN"); poly(B, (uE, -h), (-XL-D/2, -h), (-XL-D/2, h), (uE, h))
S.LY("OUTLINE")
poly(B, (uE, -h+35), (0, -h+35), (0, h-30), (uE, h-30)); S.L(B(inc(k, YB+k), -h+35), B(inc(k, YB+k), h-30)); S.L(B(inc(k, HT+NK), -h+35), B(inc(k, HT+NK), h-30))
poly(B, (0, h), (0, h+30), (-260, h+30), (-260, h))
rect(B, 0, -h-15, -XL, -h-12.7); rect(B, -200, h-30, -XL, h-32.3); S.L(B(-XL, -h-12.7), B(-XL, h-30))
S.LY("THIN"); u = -70.0
while u > -XL+30: rect(B, u, -68, u-28.6, 68); u -= P*6
S.LY("CENTER")
for s in (1, -1): S.L(B(0, s*SPC/2), B(-XL, s*SPC/2))
for m in (1, -1):
    S.LY("OUTLINE"); rect(B, uS+62, m*h, uS-128, m*(h+44)); rect(B, uS+48, m*(h+11), uS-49, m*(h+43)); rect(B, uS-49, m*(h+21), uS-150, m*(h+33))
S.LY("OUTLINE"); rect(B, uS-12.5, h+44, uS+12.5, h+70)
S.LY("THIN"); rect(B, uS-60, h+70, uS+60, h+185); rect(B, uS-60, h+88, uS-120, h+168); rect(B, uS-120, h+72, uS-300, h+184)
for i in range(1, 6): S.L(B(uS-150-i*18, h+72), B(uS-150-i*18, h+184))
S.LY("OUTLINE"); wpoly(B, (uE-80, h-18), (uE-80, h-18-270), (uE-360, h-18-270), (uE-360, h-18))

# ===== 단면 1:4 =====
def section(x0, title, cover):
    S.VT(x0, 63, title, 50)
    G = lambda x, y: (x0 + 6 + x/4, 16 + y/4)
    S.LY("THIN")
    poly(G, (40, D), (4, D), (0, D-4), (0, 4), (4, 0), (W-4, 0), (W, 4), (W, D-4), (W-4, D), (W-40, D), (W-40, D-T), (W-T, D-T), (W-T, T), (T, T), (T, D-T), (40, D-T))
    rect(G, T, 52, W-T, 57)                       # 가운데 받침
    for m, x in ((1, (W-SPC)/2), (-1, (W+SPC)/2)):
        xe = 0 if m == 1 else W
        rect(G, xe+m*T, 57, x+m*7, 60)            # 위 레일
        rect(G, xe+m*T, T, x+m*7, 14.6)           # 아래 레일
        rect(G, xe+m*T, 83, x+m*3, D-T)
        for zc, s in ((71.2, 1), (25.7, -1)):
            S.LY("OUTLINE"); rect(G, x-6.2, zc-11.1, x+6.2, zc+11.1, True)
            for t in (-10.6, 7.4): rect(G, x+t, zc-8.6, x+t+3.2, zc+8.6, True)
            S.L(G(x-15.5, zc), G(x+15.5, zc))
            poly(G, (x+m*10.6, zc+s*4), (x+m*10.6, zc+s*14.7), (x+m*28.2, zc+s*14.7), (x+m*28.2, zc+s*11.5), (x+m*13.8, zc+s*11.5), (x+m*13.8, zc+s*4))
            S.LY("THIN")
    S.LY("PHANTOM")
    for zc, s in ((71.2, 1), (25.7, -1)): rect(G, W/2-SPC/2+12, zc+s*14.7, W/2+SPC/2-12, zc+s*19.2)
    S.LY("CENTER"); S.L(G(W/2, -6), G(W/2, D+58))
    S.LY("OUTLINE")
    if cover:
        for x, m in ((30, 1), (W-35, -1)): poly(G, (x, D), (x, D+NK), (x-m*22, D+NK), (x-m*22, D+NK-T), (x-m*T, D+NK-T), (x-m*T, D))
        rect(G, 6, D+NK, W-11, D+NK+T)
    else:
        poly(G, (30, D+50), (30, D+14), (44, D), (47, D), (32.3, D+14.8), (32.3, D+50))
        poly(G, (230, D+50), (230, D+14), (178, D), (176, D+2), (227.7, D+15.8), (227.7, D+50))
        S.LY("THIN")
section(20, "하부 단면 (1:4)", False)
section(86, "경사부 단면 (1:4)", True)

# ===== 체인 1:2 =====
S.VT(150, 63, "2060 어태치먼트 체인 (1:2)", 76)
K = lambda x, y: (156 + x/2, 47 + y/2); N = lambda x, y: (156 + x/2, 31 + y/2)
for i in range(4):
    S.LY("OUTLINE"); circ(K, i*P, 0, 11.1, 2); circ(K, i*P, 0, 3, 2); rect(N, i*P-11.1, -6, i*P+11.1, 6)
for i in range(3):
    x, g = i*P, i % 2 == 0
    S.LY("OUTLINE" if g else "HIDDEN")
    S.L(K(x, 8.6), K(x+P, 8.6)); S.L(K(x, -8.6), K(x+P, -8.6)); S.ARC(K(x, 0), 4.3, 90, 270); S.ARC(K(x+P, 0), 4.3, -90, 90)
    S.LY("OUTLINE")
    if g:
        rect(K, x+P/2-14.3, 11.5, x+P/2+14.3, 14.7); S.L(K(x+P/2-14.3, 11.5), K(x+P/2-14.3, 8.6)); S.L(K(x+P/2+14.3, 11.5), K(x+P/2+14.3, 8.6))
        rect(N, x+P/2-14.3, -28.2, x+P/2+14.3, -11)
        for q in (-7.15, 7.15): circ(N, x+P/2+q, -21.45, 2.6, 2)
    e = 0 if g else 3.4
    for y in (-11-e, 7.8+e): rect(N, x-8.6, y, x+P+8.6, y+3.2)

title_block(S, "칩 컨베이어 그림", "VX6500C 칩 컨베이어", "미확정", "1 SET", "미확정", "미산출", "1:10", "2026-12-22")
save_plot(S, "C:/Users/COM/Desktop/작업중/CAD_auto/vx6500c/VX6500C_칩컨베이어_그림_R2", "VX6500C-PIC2")
src = "\n".join(S.out) + "\n"
open(os.path.join(OUT, "vx6500c_picture_src.lsp"), "w", encoding="utf-8").write(src)
preview(S, "/tmp/w/pic3.png")
print(len(S.out), len(src), "uE %.0f" % uE)

# -*- coding: utf-8 -*-
"""두산 VX6500C 칩 컨베이어 개조 배치도 (모형 1:1, A3 출력 1:15)"""
import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import Sheet, lisp_header, title_block, save_plot, preview
OUT = sys.argv[1]
S = Sheet(); S.e(lisp_header("VX6500C chip conveyor"))
S.lfac = 0
def line(A, *p):
    for a, b in zip(p, p[1:]): S.L(A(*a), A(*b))

# ---------- 기준 치수 ----------
W, T = 215.0, 2.3
D = 160.0            # 몸체 깊이* (배출부 사진 비율로 추정)
SH = 1100.0          # 베어링 센터
ANG = math.radians(60); c60, s60 = math.cos(ANG), math.sin(ANG)
G0, GL = 115.0, 2300.0
P = 38.1; Z = 7; PCD = P / math.sin(math.pi / Z)
SPC = 168.0
def xi(y, off): return (off - c60 * y) / s60      # 경사면에서 off 만큼 떨어진 선의 x
HB = 800 + 240 * s60      # 다리발: 경사 위쪽 끝에서 240 내려온 곳의 높이가 800
HT = HB + D
M = SH - HB              # 바닥판에서 축·체인 중심까지
XE = xi(HT, D) - 420                               # 배출 끝*
XS = XE + 100                                      # 축 위치*
XT = G0 + GL                                       # 꼬리쪽 끝
LM = (xi(SH, M) - XS) + math.hypot(xi(M, M) - xi(SH, M), SH - M) + (XT - xi(M, M))
CH = 2 * LM + math.pi * PCD
NL = 2 * math.ceil(CH / P / 2)
print("PCD %.1f chain %.0f mm links %d" % (PCD, CH, NL))

S.LY("TEXT"); S.TX((20, 280.5), 6.0, "VX6500C 칩 컨베이어 개조 배치도", 0, True)
S.TX((20, 273.8), 2.6, "도번: 칩 컨베이어 배치도 / REV 00", 0)

# ================= 정면도 =================
S.LFAC(15.0)
ox, oy = 94.0, 160.0
A = lambda x, y: (ox + x / 15.0, oy + y / 15.0)
S.VT(128, 263, "정면도 (A3 출력 1:15)", 56)
# 기존 몸체 (가는 실선)
S.LY("THIN")
line(A, (XT, 0), (0, 0), (xi(HB, 0), HB), (XE, HB), (XE, HT), (xi(HT, D), HT), (xi(D, D), D), (XT, D))
S.ARC(A(XT, D/2), D/2/15, -90, 90)
S.L(A(-1000, 0), A(0, 0))
# 받침대 (기존, 가상선)
S.LY("PHANTOM")
xs = xi(800, 0)
LW = 150.0           # 다리발 폭*
line(A, (xs, 800), (xs, 110)); line(A, (xs+LW, 800-LW*math.tan(ANG)), (xs+LW, 110))
line(A, (xs-60, 110), (xs+LW+60, 110), (xs+LW+60, 98), (xs-60, 98), (xs-60, 110))
for q in (xs-20, xs+LW+20): S.CIR(A(q, 42), 40/15)
S.DIMA(A(xs, 800), A(xi(HB, 0), HB), 5)
S.DIMH(A(xs, 250), A(xs+LW, 250), A(0, 250)[1], "<>*")

# 새 커버: 배출부·경사부 40, 하부 가이드 50
S.LY("OUTLINE")
cv = [(XE, HT), (XE, HT+40), (xi(HT+40, D+40), HT+40), (xi(D+40, D+40), D+40), (G0, D+40), (G0, D), (xi(D, D), D), (xi(HT, D), HT)]
S.PL([A(*q) for q in cv])
S.PL([A(G0, D), A(G0, D+50), A(XT, D+50), A(XT, D)])
S.LY("HIDDEN"); S.L(A(G0+200, D), A(G0+200, D+50))
# 전기박스 받침 + 박스
S.LY("OUTLINE"); S.PL([A(XE+80, HT), A(XE+80, HT+80), A(XE+360, HT+80), A(XE+360, HT)])
S.LY("PHANTOM"); S.PL([A(XE+80, HT+80), A(XE+80, HT+210), A(XE+360, HT+210), A(XE+360, HT+80)])
# 체인 피치선·스프로킷
r = PCD/2
S.LY("CENTER")
for s in (1, -1):
    o = M + s*r
    line(A, (XS, SH+s*r), (xi(SH+s*r, o), SH+s*r), (xi(o, o), o), (XT, o))
S.CIR(A(XS, SH), r/15); S.CIR(A(XT, M), r/15)
S.CENTERX(A(XS, SH), 7); S.CENTERX(A(XT, M), 7)
# 베어링 UCT205
S.LY("OUTLINE")
S.PL([A(XS-46, SH-44.5), A(XS+51, SH-44.5), A(XS+51, SH+44.5), A(XS-46, SH+44.5)]); S.CIR(A(XS, SH), 12.5/15)
# 치수
FL = 0
S.DIMV(A(XS, 0), A(XS, SH), 18)
S.DIMV(A(xs, 0), A(xs, 800), A(xs-75, 0)[0])
S.DIMV(A(XE, HT), A(XE, HT+40), 27)
S.DIMV(A(XT, D), A(XT, D+50), 264.5)
S.DIMV(A(2100, 0), A(2100, D), A(2100, 0)[0], "<>*")
S.DIMH(A(G0, 0), A(XT, 0), 151)
# 경사 각도 / 경사부 폭
S.LY("DIM"); S.ARC(A(0, 0), 13, 120, 180); S.LY("TEXT"); S.TX((A(0,0)[0]-9.5, A(0,0)[1]+4.6), 3.0, "60%%d", 1)
for q, a, l, k in [((XS-20, SH-20), -110, 13, 4), ((xi(650, D+40), 650), 30, 15, 2), ((900, D+50), 70, 14, 1),
                   ((XE+330, HT+60), 15, 26, 3), ((600, M+r), 65, 25, 5)]:
    if k: S.BAL(A(*q), a, l, k)
S.LY("DIM")
S.LDR(A(XE+300, HT+170), 18, 22, 1, "전기박스 (재사용)")
S.LDR(A(1700, 75), 60, 30, 1, "기존 몸체 (가는 선)")
# 단면 위치
for z0, d in ((D+110, 1), (-60, 1)):
    q = A(1150, z0); S.LY("OUTLINE"); S.L((q[0], q[1]-1.5), (q[0], q[1]+1.5)); S.L(q, (q[0]+4, q[1])); S.L((q[0]+4, q[1]), (q[0]+2.6, q[1]+.8)); S.L((q[0]+4, q[1]), (q[0]+2.6, q[1]-.8))
    S.LY("TEXT"); S.TX((q[0]-2.8, q[1]), 4.0, "A", 1)

# ================= 평면도 =================
S.VT(150, 141, "평면도 (A3 출력 1:15)", 56)
B = lambda x, y: (ox + x / 15.0, 117.0 + y / 15.0)
h = W/2
S.LY("THIN"); S.PL([B(XE, -h), B(XT+D/2, -h), B(XT+D/2, h), B(XE, h)])
S.LY("OUTLINE")
S.PL([B(G0, h), B(G0, h+30), B(G0+260, h+30), B(G0+260, h)])
S.L(B(G0, -h-15), B(XT, -h-15)); S.L(B(G0, -h-15), B(G0, h-30)); S.L(B(XT, -h-15), B(XT, h-30)); S.L(B(G0+200, h-30), B(XT, h-30))
S.L(B(XE, h-30), B(G0, h-30)); S.L(B(XE, -h+35), B(G0, -h+35)); S.L(B(XE, h-30), B(XE, -h+35))
S.WRECT(*B(XE+80, -h-85), *B(XE+360, h-30))
S.PL([B(XE+80, h-30), B(XE+360, h-30), B(XE+360, -h-85), B(XE+80, -h-85)])
S.LY("HIDDEN")
S.L(B(XS-12.5, -h-45), B(XS-12.5, h+45)); S.L(B(XS+12.5, -h-45), B(XS+12.5, h+45))
S.LY("OUTLINE")
for s in (1, -1): S.PL([B(XS-46, s*(h+9)), B(XS+51, s*(h+9)), B(XS+51, s*(h+41)), B(XS-46, s*(h+41))])
S.LY("CENTER")
for s in (1, -1): S.L(B(XS-90, s*SPC/2), B(XT+90, s*SPC/2))
S.L(B(XS, -h-90), B(XS, h+240))
S.LY("PHANTOM"); S.PL([B(XS-75, h+55), B(XS+75, h+55), B(XS+75, h+185), B(XS-75, h+185)])
S.DIMV(B(XT+D/2, -h), B(XT+D/2, h), 266)
S.DIMV(B(XE, -SPC/2), B(XE, SPC/2), 26)
S.DIMH(B(G0, h+30), B(G0+260, h+30), 131)
S.DIMV(B(G0+260, h), B(G0+260, h+30), B(G0+260, 0)[0]+6)
S.DIMH(B(G0, -h-15), B(XT, -h-15), 104)
S.LY("DIM"); S.LDR(B(XS+75, h+150), 20, 9, 1, "축상모터 (모델 미확정)")

# ================= 가이드 커버 =================
S.VT(20, 97, "하부 가이드 커버 (A3 출력 1:15)", 74)
C = lambda x, y: (24 + x/15.0, y)
S.LY("OUTLINE"); S.RECT(24, 84.5, 24+2300/15, 84.5+50/15); S.RECT(24+200/15, 75.5, 24+2300/15, 75.5+50/15)
S.DIMH((24+200/15, 75.5), (24+2300/15, 75.5), 71)
S.DIMH((24, 75.5+50/15), (24+200/15, 75.5+50/15), 71)
S.LY("TEXT"); S.TX((100, 86.2), 2.2, "바깥쪽  L2300", 1); S.TX((100, 77.2), 2.2, "기계쪽  L2100", 1)

# ================= 전기박스 받침 1:5 =================
S.LFAC(5.0)
S.VT(20, 63, "전기박스 받침 (A3 출력 1:5)", 64)
E = lambda x, y: (28 + x/5.0, 27 + y/5.0)
S.LY("THIN"); line(E, (0, -45), (0, 0), (W, 0), (W, -45))
S.LY("OUTLINE")
S.PL([E(*q) for q in [(30, 0), (30, 80), (300, 80), (300, 40), (180, 0), (180-2.3, 0), (180-2.3, 80-2.3), (30+2.3, 80-2.3), (30+2.3, 0)]])
S.L(E(180, 0), E(180, 80-2.3)); 
S.DIMH(E(30, 80), E(300, 80), 51)
S.DIMV(E(30, 0), E(30, 80), 22)
S.DIMV(E(300, 40), E(300, 80), 92, "<>*")
S.DIMH(E(0, 0), E(W, 0), 15)
F = lambda x, y: (100 + x/5.0, 27 + y/5.0)
S.LY("THIN"); line(F, (380, 0), (0, 0), (0, -45))
S.LY("OUTLINE"); S.PL([F(80, 0), F(80, 80), F(360, 80), F(360, 0)]); S.L(F(80, 40), F(360, 40))
S.DIMH(F(80, 80), F(360, 80), 51); S.DIMH(F(0, 0), F(80, 0), 15)

# ================= 구동축 1:5 =================
S.VT(186, 97, "구동축 (A3 출력 1:5)", 52)
cx, cy = 233.5, 55.0
H = lambda x, y: (cx + x/5.0, cy + y/5.0)
S.LY("THIN")
for s in (1, -1): S.L(H(s*h, -90), H(s*h, 90)); S.L(H(s*(h-T), -90), H(s*(h-T), 90))
S.LY("OUTLINE")
S.PL([H(-290, -12.5), H(155, -12.5), H(155, 12.5), H(-290, 12.5)])
for s in (1, -1):
    x = s*SPC/2
    S.PL([H(x-5.8, -r-5), H(x+5.8, -r-5), H(x+5.8, r+5), H(x-5.8, r+5)])
    x2 = x - s*5.8; S.PL([H(x2, -30), H(x2 - s*22, -30), H(x2 - s*22, 30), H(x2, 30)])
    y = s*(h+25); S.PL([H(y-16, -44.5), H(y+16, -44.5), H(y+16, 44.5), H(y-16, 44.5)])
S.LY("PHANTOM"); S.PL([H(-285, -70), H(-162, -70), H(-162, 70), H(-285, 70)])
S.LY("CENTER"); S.L(H(-300, 0), H(165, 0))
for s in (1, -1): S.L(H(s*SPC/2, -80), H(s*SPC/2, 80))
S.DIMH(H(-SPC/2, r+5), H(SPC/2, r+5), 77)
S.DIMH(H(-h, -90), H(h, -90), 29)
S.LY("DIM")
S.LDR(H(150, 12.5), 100, 24, 0, "%%c25")
S.BAL(H(-SPC/2+4, -r+8), -30, 9, 7); S.BAL(H(30, 0), 75, 12, 8); S.BAL(H(-240, -62), -60, 6, 9)
S.LY("TEXT"); S.TX(H(-223, 40), 2.2, "축상모터", 1); S.TX(H(-223, -40), 2.0, "(미확정)", 1)

# ================= A-A 1:5 =================
S.VT(274, 278, "A–A 단면 (A3 출력 1:5)", 58)
G = lambda x, y: (286 + x/5.0, 212 + y/5.0)
S.LY("THIN")
S.PL([G(*q) for q in [(42, D), (0, D), (0, 0), (W, 0), (W, D), (185, D), (185, D-T), (W-T, D-T), (W-T, T), (T, T), (T, D-T), (42, D-T)]])
S.LY("OUTLINE")
def plate(a):       # 두께 2.3 절곡판
    S.PL([G(*q) for q in a])
plate([(30, D+50), (30, D+28), (42, D), (44.6, D), (32.3, D+28.6), (32.3, D+50)])
plate([(230, D+50), (230, D+28), (185, D), (181, D+.4), (227.7, D+29.4), (227.7, D+50)])
for s in (1, -1):
    for zc in (M+r, M-r):
        x = W/2 + s*SPC/2
        S.RECT(*G(x-6, zc-11.1), *G(x+6, zc+11.1))
        for t in (-11, 7.8): S.RECT(*G(x+t, zc-8.6), *G(x+t+3.2, zc+8.6))
        S.L(G(x-16, zc), G(x+16, zc))
for zc, u in ((M+r, 1), (M-r, -1)):          # 2060 A2형 어태치먼트 (S 14.7, C 21.45, X2 28.2)
    for s in (1, -1):
        x = W/2 + s*SPC/2
        S.PL([G(x-s*7.8, zc), G(x-s*7.8, zc+u*14.7), G(x-s*28.2, zc+u*14.7), G(x-s*28.2, zc+u*11.5), G(x-s*11, zc+u*11.5), G(x-s*11, zc)])
        S.LY("CENTER"); S.L(G(x-s*21.45, zc+u*5), G(x-s*21.45, zc+u*24)); S.LY("OUTLINE")
S.LY("PHANTOM")
for zc, u in ((M+r, 1), (M-r, -1)):
    a, b = sorted((zc+u*14.7, zc+u*19.7)); S.RECT(*G(W/2-72, a), *G(W/2+72, b))
S.LY("TEXT"); S.BAL(G(80, M+r+17), -70, 8, 6); S.TX(G(W/2+38, D/2), 2.0, "바 미정*", 1)
S.LY("CENTER"); S.L(G(W/2, -8), G(W/2, D+60))
S.DIMH(G(30, D+50), G(230, D+50), 259)
S.DIMV(G(230, D), G(230, D+50), 337)
S.DIMV(G(W, 0), G(W, D), 337, "<>*")
S.DIMH(G(0, 0), G(W, 0), 205)
S.LY("DIM")
S.LDR(G(30, D+40), 155, 6, 0, "30")

# ================= 체인 1:2 =================
S.LFAC(2.0)
S.VT(346, 278, "2060 A2형 체인 (1:2)", 56)
K = lambda x, y: (354 + x/2.0, 251 + y/2.0)
for i in range(3):
    x = i*P
    S.LY("OUTLINE"); S.CIR(K(x, 0), 22.23/4); S.CIR(K(x, 0), 5.96/4)
    S.LY("CENTER"); S.L(K(x, -15), K(x, 15))
for i in range(2):
    x = i*P; S.LY("OUTLINE" if i == 0 else "HIDDEN")
    S.L(K(x, 8.6), K(x+P, 8.6)); S.L(K(x, -8.6), K(x+P, -8.6))
    S.ARC(K(x, 0), 4.3, 90, 270); S.ARC(K(x+P, 0), 4.3, -90, 90)
S.LY("CENTER"); S.L(K(-15, 0), K(P*2+15, 0))
S.LY("OUTLINE"); S.RECT(*K(P/2-14.3, 11.5), *K(P/2+14.3, 14.7)); S.L(K(P/2-14.3, 11.5), K(P/2-14.3, 8.6)); S.L(K(P/2+14.3, 11.5), K(P/2+14.3, 8.6))
S.DIMH(K(0, -11), K(P, -11), 240.5); S.DIMH(K(P, -11), K(2*P, -11), 240.5)
S.DIMV(K(P/2+14.3, 0), K(P/2+14.3, 14.7), 403)
# 위에서 본 모양
M = lambda x, y: (354 + x/2.0, 230 + y/2.0)
S.LY("OUTLINE")
for i in range(3): S.RECT(*M(i*P-11.1, -6), *M(i*P+11.1, 6))
for y in (-11, 7.8): S.RECT(*M(-8.6, y), *M(P+8.6, y+3.2))
for y in (-14.4, 11.2): S.RECT(*M(P-8.6, y), *M(2*P+8.6, y+3.2))
S.RECT(*M(P/2-14.3, -28.2), *M(P/2+14.3, -11))
for q in (-7.15, 7.15): S.CIR(M(P/2+q, -21.45), 1.3)
S.LY("CENTER"); S.L(M(-14, 0), M(2*P+14, 0))
S.DIMV(M(P/2+7.15, -21.45), M(P/2+7.15, 0), 403)
S.DIMH(M(P/2-14.3, -28.2), M(P/2+14.3, -28.2), 210.5)
S.LY("DIM"); S.LDR(M(P/2+8, -22.5), -35, 9, 1, "%%c5.2 (2곳) 간격 14.3")
S.LY("DIM"); S.LDR(K(2*P-6, 9.4), 100, 7.5, 0, "%%c22.23 (R롤러*)")
S.LY("TEXT")
S.TX((342, 205), 1.9, "기존 2050 (피치 31.75) → 2060 A2형 (2피치마다)", 0)
S.TX((342, 201.5), 1.9, "스프로킷 %d T* : P.C.D %%%%c%.1f / 한 줄 약 %d 링크*" % (Z, PCD, NL), 0)

# ================= 부품표 =================
S.sheet = True; S.e("(setq *SHEET* T)")
cols = [270, 277, 308, 352, 363, 410]; top = 191.0; rh = 5.0
rows = [("번호", "품명", "규격", "수량", "비고"),
 ("1", "하부 가이드 커버", "t2.3 절곡 50×L2300·L2100", "각 1", "제작"),
 ("2", "배출·경사부 커버", "t2.3 절곡 높이 40", "1", "제작"),
 ("3", "전기박스 받침", "t2.3 절곡 270×80×L280", "1", "제작"),
 ("4", "베어링 유닛", "UCTM205* (안지름 25)", "2", "교체, 구매품"),
 ("5", "어태치먼트 체인", "2060 A2형 R롤러 약 %d링크*" % NL, "2", "교체, 구매품"),
 ("6", "체인 연결 바", "크기·간격 미정*", "미정", "제작, 좌우 체인 연결"),
 ("7", "스프로킷", "2060용 %d T* 축 Ø25" % Z, "2", "교체, 구매품*"),
 ("8", "구동축", "Ø25* 길이 미확정", "1", "모터 정한 뒤 확정"),
 ("9", "축상모터", "미확정", "1", "모델 확인 필요")]
S.LY("TEXT"); S.TX((272, top + 3.6), 3.0, "부품표", 0)
for i, row in enumerate(rows):
    y2 = top - i*rh; y1 = y2 - rh; S.LY("THIN")
    for k in range(5): S.RECT(cols[k], y1, cols[k+1], y2)
    S.LY("TEXT")
    for k in range(5): S.TX(((cols[k]+cols[k+1])/2, (y1+y2)/2), 2.0 if len(row[k]) < 16 else 1.8, row[k].replace("Ø", "%%c"), 1)
S.sheet = False; S.e("(setq *SHEET* nil)")

notes = ["1. 단위 mm. * 표시는 가정값 → 제작 전 현장 확인.",
 "2. 굵은 선 = 새로 만들거나 바꾸는 것, 가는 선 = 기존 몸체.",
 "3. 새 철판은 모두 t2.3. 볼트 구멍은 사장님 지정 (도면에 없음).",
 "4. 몸체 깊이 160, 다리발 폭 150은 사진으로 추정한 값 (실측 필요).",
 "5. 배출부 길이 420, 축 위치(끝에서 100)는 가정값.",
 "6. A–A의 가이드 바깥 돌출은 계산하면 15 (30+200-215).",
 "    스케치에는 20 → 현장 확인.",
 "7. 가이드 커버 높이는 끝까지 50으로 일정하게 그림*.",
 "8. 체인 바깥 끝과 몸체 안쪽 틈이 한쪽 약 4.7",
 "    (핀 반길이 16.55 기준) → 현장에서 걸림 확인.",
 "9. 연결 바(가상선) 모양·간격 미정. 좌우 구멍 중심 125.1.",
 "10. 스프로킷 %d T는 몸체 깊이 160에 맞춘 가정값." % Z,
 "11. 모형 공간은 실척(1:1), A3 출력 1:15. 1:5, 1:2 그림은 확대도.",
 "12. 기준: 원탑 폴더 스케치 2장, 현장 사진 (2026-12-22) / REV 00"]
S.LY("TEXT"); S.TX((272, 135.5), 3.0, "NOTE", 0); S.LY("THIN"); S.L((270, 132.5), (410, 132.5)); S.LY("TEXT")
for i, n in enumerate(notes): S.TX((272, 128.5 - i*5.2), 2.2, n, 0)

title_block(S, "칩 컨베이어 배치도", "VX6500C 칩 컨베이어 / 체인·커버 개조", "SS275*", "1 SET", "도장*", "미산출", "1:15", "2026-12-22")
save_plot(S, "C:/Users/COM/Desktop/작업중/CAD_auto/vx6500c/VX6500C_칩컨베이어_배치도", "VX6500C")
open(os.path.join(OUT, "vx6500c_src.lsp"), "w", encoding="utf-8").write("\n".join(S.out) + "\n")
preview(S, "/tmp/w/prev.png")

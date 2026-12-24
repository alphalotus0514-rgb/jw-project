# -*- coding: utf-8 -*-
"""VX6500C 칩 컨베이어 조립도, 제3각법 (평면도 / 정면도 / 좌측면도). 부품 번호 없음.
사용: python3 assembly3.py ..   → vx6500c_02_src.lsp"""
from parts import *
import iso
g = (top[0]-120, top[1]-240*U[1])
class VC(V):                                          # 평면도: 전기박스에 가린 가로·세로 선은 잘라 냄
    box = None
    def line(s, a, b, lay="OUTLINE"):
        if s.box and lay != "CENTER":
            x1, y1, x2, y2 = s.box; h = 0 if abs(a[1]-b[1]) < 1e-6 else 1
            lo, hi, c, p, q = (x1, x2, a[1], y1, y2) if h == 0 else (y1, y2, a[0], x1, x2)
            u, v = sorted((a[h], b[h]))
            if p < c < q and u < hi and v > lo:
                f = (lambda t: (t, c)) if h == 0 else (lambda t: (c, t))
                for i, j in ((u, lo), (hi, v)):
                    if j-i > .5: V.line(s, f(i), f(j), lay)
                return
        V.line(s, a, b, lay)
    def poly(s, pts, closed=True, lay="OUTLINE"):
        if not s.box: return V.poly(s, pts, closed, lay)
        for a, b in zip(pts, pts[1:]+(pts[:1] if closed else [])): s.line(a, b, lay)
    def rect(s, x1, y1, x2, y2, lay="OUTLINE"): s.poly([(x1, y1), (x2, y1), (x2, y2), (x1, y2)], True, lay)
k = 12; S = start(k, "VX6500C assembly third angle")
head(S, "VX6500C 전체 조립도 (제3각법)", "02장 / 모형 1:1, A3 출력 1:12")
X0, Y0, CY, CX = 92, 90, 243, 47                     # 정면도 원점, 평면도 중심, 좌측면도 중심
A = V(S, X0, Y0, k); P = VC(S, X0, CY, k); L = V(S, CX, Y0, k)
W2, NI = W/2, W/2-IN                                 # 몸체 반폭, 윗날개 안쪽 반폭
# 정면도, 평면도의 아래쪽, 좌측면도의 오른쪽이 모두 긴 스커트 쪽

# ================= 정면도 =================
def put(pts, at="B", closed=True, lay="OUTLINE"): A.poly([M(q, at) for q in pts], closed, lay)
A.line((-20, 0), (OX+TOT+80, 0), "THIN")
put([(0, 0), (-LF, 0), (-LF, D), (0, D)])
put([o, top, (top[0]+nu(D+NK)[0], top[1]+nu(D+NK)[1]), (o[0]+nu(D+NK)[0], o[1]+nu(D+NK)[1])])
put([(o[0]+nu(D)[0], o[1]+nu(D)[1]), (top[0]+nu(D)[0], top[1]+nu(D)[1])], closed=False)
i_ = [i for i, q in enumerate(HEAD) if q[0] < XS+100 and abs(q[1]-YS) < SLR+.1 and q[0] > SLC-SLR-1]      # 카바에 가린 축 홈은 생략
h_ = (XS-CX_[0]+CFL, YS+SLR), (XS-CX_[0]+CFL, YS-SLR)
put([h_[1]] + HEAD[i_[-1]+1:] + HEAD[:i_[0]] + [h_[0]], "H", False); put([(CH[0], HTP), (XE, HTP), (XE, HH+NK), (CH[0], HH+NK)], "H"); put(SKU, "H"); put(PNB); put(SKB)
put(arc(CB, RB, -90, -30), closed=False)
put(TS, "T"); put(arc((0, RT), RT, 270, 90, 30) + [(10, 2*RT), (LT, D)], "T", False)
put([(0, KB[1]), KB, (top[0]+KU[0], top[1]+KU[1]), (top[0]+XE, top[1]+HH+NK), (top[0]+XE, top[1]+HH+NK+T), (top[0]+KU[0]-1.3, top[1]+HH+NK+T), (KB[0]-1.3, KB[1]+T), (0, KB[1]+T)])
put(SKL, "S"); put([(0, D+SH_), (0, D+115), (-TOT, D+115), (-TOT, D+SH_)], closed=False)
put([(-T, AX0), (0, AX0), (0, AX0+AXH), (-T, AX0+AXH)], "T")
put([(-330, 28), (0, 28), (0, 83), (-330, 83)], lay="HIDDEN")
A.poly([(gx+x, 310+y) for x, y in LEG]); A.rect(gx, 210, gx+50, 310)
u = gx+25; A.rect(u-25, 204, u+25, 210); A.rect(u-12, 128, u+12, 204); A.rect(u-18, 170, u+18, 204); A.rect(u-35, 118, u+35, 128)
S.LY("OUTLINE"); S.CIR(A(u+10, 50), 50/k); S.CIR(A(u+10, 50), 12/k); A.poly([(u-22, 118), (u+2, 42), (u+18, 42), (u+30, 118)], False)
put([(XE, HH+NK+T), (XE+T, HH+NK+T), (XE+T, HH+NK+T-DH), (XE, HH+NK+T-DH)], "H")
put([(XE-BE0, HH), (XE-BE0, HH+80), (XE-BE1, HH+80), (XE-BE1, HH)], "H"); put([(XE-BE0, HH+80), (XE-BE0, HH+200), (XE-BE1, HH+200), (XE-BE1, HH+80)], "H", True, "PHANTOM")
sx, sy = M((XS, YS), "H"); S.CENTERX(A(sx, sy), 4); S.LY("OUTLINE"); S.CIR(A(sx, sy), 12.5/k)
D_ = V(S, *A(sx, sy), k)                              # 구동부: 앞쪽 카바, 뒤쪽 모터(숨은선)
D_.poly([(CX_[1]+CFL, -CNX/2), (CX_[1]+CFL, -CUP), (CX_[0]-CFL, -CUP), (CX_[0]-CFL, CUP), (CX_[1]+CFL, CUP), (CX_[1]+CFL, CNX/2), (CX_[1], CNX/2), (CX_[1], -CNX/2)]); D_.rect(CX_[1], -7, UF1+30, 7); D_.rect(CX_[0], -CUP, CX_[1], CUP); D_.rect(-55, -30, 55, 30); D_.rect(-70, -45, 70, 45, "THIN")
S.LY("OUTLINE"); S.CIR(A(sx, sy), 24/k)
motor_side(D_, "HIDDEN")

# ================= 평면도 (아래쪽 = 정면) =================
xt = OX+TOT; x1 = OX+LF
kx = M(KU, "H")[0]; bx = M(KB)[0]
ju, jl = M(nu(D), "H")[0], OX-(o[0]+nu(D)[0])        # 경사 프레임 위 끝, 아래 끝 (윗날개 높이)
by0 = W2 - BX0; P.box = (BE0, by0-BW, BE1, by0)         # 전기박스 받침 (긴 스커트 쪽으로 나감)
for m in (-1, 1):
    P.poly([(0, m*CW/2), (0, m*W2), (x1, m*W2)], False)
    P.line((0, m*NI), (OX, m*NI), "HIDDEN")
    for x in (ju, jl): P.line((x, m*CW/2), (x, m*W2))
    P.line((OX, m*NI), (xt, m*NI)); P.line((-20, m*SPC/2), (xt, m*SPC/2), "CENTER")
P.rect(0, -CW/2, OX, CW/2)                            # 덮개
for x in (kx, bx): P.line((x, -CW/2), (x, CW/2))
P.line((-T, -DW/2), (-T, DW/2)); P.line((-T, -DW/2), (0, -DW/2)); P.line((-T, DW/2), (0, DW/2))
P.line((OX, -W2-OR), (OX, W2-OL)); P.line((xt, -W2-OR), (xt, W2-OL))
P.rect(OX, -W2-OR, xt, -W2-OR+T); P.rect(OX, -W2-OR-5, xt, -W2-OR)      # 긴 스커트, 우레탄판
P.rect(OX+200, W2-OL-T, xt, W2-OL)                                       # 짧은 스커트
P.line((x1, -W2), (x1, -NI)); P.line((x1, W2), (x1, NI)); P.poly([(x1, -W2), (xt+RT, -W2), (xt+RT, W2), (x1, W2)], False)
P.rect(OX, W2, OX+330, W2+30); P.line((OX, W2+30-T), (OX+330, W2+30-T))  # 드레인
for b in BARS:                                                           # 연결 BAR, 부유 방지판
    c = x1-b; P.rect(c-156, -NI, c+156, NI); P.rect(c-156, -PW/2, c+156, PW/2, "HIDDEN")
    for q in (-125, 125): P.line((c+q, -NI), (c+q, NI), "THIN")
P.rect(OX+346, -NI, OX+384, NI)
for m in (-1, 1):                                                        # 베어링 카바, PC판
    P.poly([(sx+CX_[0], m*W2), (sx+CX_[0], m*(W2+CDP)), (sx+CX_[1], m*(W2+CDP)), (sx+CX_[1], m*W2)], False); P.poly([(sx-70, m*(W2+CDP)), (sx-70, m*(W2+CDP+3)), (sx+70, m*(W2+CDP+3)), (sx+70, m*(W2+CDP))], False)
    P.poly([(sx+CX_[0], m*(W2+T)), (sx+CX_[0]-CFL, m*(W2+T)), (sx+CX_[0]-CFL, m*W2)], False); P.poly([(sx+CX_[1], m*(W2+T)), (sx+CX_[1]+CFL, m*(W2+T)), (sx+CX_[1]+CFL, m*W2)], False)
P.rect(sx-60, W2+68, sx+60, W2+157); P.rect(sx-57, W2+59, sx+57, W2+68); P.rect(sx-57, W2+157, sx+57, W2+181)   # 모터 (짧은 스커트 쪽)
P.rect(sx+60, W2+75, sx+86, W2+150); P.rect(sx+86, W2+62, sx+135, W2+163); P.rect(sx+135, W2+55, sx+304, W2+170); P.rect(sx+154, W2+73, sx+234, W2+150); P.rect(sx+304, W2+65, sx+314, W2+160)
P.box = None
P.rect(BE0, by0-BW, BE1, by0); P.rect(BE0, by0-BW, BE1, by0, "PHANTOM"); P.line((BE0, by0-BW), (BE1, by0), "PHANTOM"); P.line((BE0, by0), (BE1, by0-BW), "PHANTOM")
for m in (-1, 1):                                                        # 각파이프와 캐스터
    y0 = by0-BW if m < 0 and gx < BE1 else m*W2
    P.poly([(gx, m*W2), (gx, m*225), (gx+50, m*225), (gx+50, m*W2)], False)
    P.poly([(gx+50, m*184), (u+60, m*184), (u+60, m*216), (gx+50, m*216)], False)
    P.poly([(gx, m*184), (u-40, m*184), (u-40, m*216), (gx, m*216)], False)
P.line((-30, 0), (xt+RT+12, 0), "CENTER"); P.line((sx, -W2-75), (sx, W2+195), "CENTER")

# ================= 좌측면도 (헤드 쪽에서 봄, 오른쪽 = 긴 스커트) =================
L.line((-250, 0), (250, 0), "THIN")
zt = HB+HH+NK+T; zd = zt-DH
L.poly([(x-DW/2, zd+y) for x, y in DOOR]); L.rect(-50, zd+22, 50, zd+32); L.poly([(-W2, zd), (-W2, HB), (W2, HB), (W2, zd)], False)
bl = -W2+BX0; L.poly([(bl, zt), (bl, HB+HH+80), (bl+BW, HB+HH+80), (bl+BW, HB+HH+80-BR), (W2-6, zt)], False)
L.rect(bl, HB+HH+80, bl+BW, HB+HH+200, "PHANTOM")
drive_end(V(S, *L(0, SH), k))
for m in (-1, 1): L.line((m*W2, HB), (m*W2, 310))                         # 경사 프레임
yj = YB+o[1]; L.poly([(-W2, yj), (-100, yj)], False); L.poly([(100, yj), (W2, yj)], False)
L.rect(-100, 310, 100, 800); LM_ = 310+LM                                  # 레그
L.rect(-225, 210, 225, 310)
sk = YB+D
L.poly([(W2, sk+SH_+65), (W2+OR+5, sk+SH_+65), (W2+OR+5, 310)], False); L.line((W2+OR, 310), (W2+OR, sk+SH_+65)); L.line((W2, sk+SH_), (W2+OR, sk+SH_))
for m in (-1, 1):
    c = m*200; L.rect(c-25, 204, c+25, 210); L.rect(c-12, 128, c+12, 204); L.rect(c-18, 170, c+18, 204); L.rect(c-35, 118, c+35, 128)
    L.rect(c-16, 0, c+16, 100); L.poly([(c-22, 118), (c-22, 40), (c-16, 40)], False); L.poly([(c+22, 118), (c+22, 40), (c+16, 40)], False)
L.line((0, -15), (0, HB+HH+215), "CENTER"); L.line((-W2-195, SH), (W2+75, SH), "CENTER")

A.poly([M(q, "H") for q in BPSEC], True, "HIDDEN")          # HEAD BOTTOM PLATE

# ================= 치수, 제목 =================
A.dv((0, 0), (sx, sy), 84); A.dv((gx, 0), (gx, 800), A(gx, 0)[0]-13)
A.da(M(g), M(top), 8); A.da(M((top[0]+nu(D+NK)[0], top[1]+nu(D+NK)[1])), M((o[0]+nu(D+NK)[0], o[1]+nu(D+NK)[1])), 8)
A.dh((OX, YB), (x1, YB), 81); A.dh((0, HB), (OX, YB), 81, "(<>)"); A.dh((0, HB), (xt+RT, YB+RT), 73.5, "(<>)")
A.dv((xt, YB), (OX+TOT, 0), A(xt+130, 0)[0], "(<>)")
A.dh((0, HB+HH+NK), (BE0, HB+HH+80), 210)
P.dv((x1, -W2), (x1, W2), P(xt+130, 0)[0]); P.dv((BE0, by0-BW), (BE0, by0), 84)
L.dh((-200, 0), (200, 0), 81); L.dh((-225, 210), (225, 210), 73.5); L.dh((-W2, HB), (W2, HB), 210)
S.LY("TEXT")
S.VT(62, 258, "평면도", 24, 3.4); S.VT(148, 212, "정면도", 24, 3.4); S.VT(16, 222, "좌측면도", 24, 3.4)
S.LY("TEXT"); S.TX(P(OX+1150, -W2-OR-55), 2.2, "긴 스커트 + 우레탄판", 1); S.TX(P(OX+1500, W2+45), 2.2, "짧은 스커트", 1); S.TX(P(OX+130, W2+58), 2.2, "드레인", 1)
S.TX(P(sx+175, W2+200), 2.2, "축상 모터", 0); S.TX(A((BE0+BE1)/2, HB+HH+140), 1.7, "전기박스", 1)
for i, n in enumerate(["NOTE", "1. 바닥~베어링 센터 1100, 경사 프레임 800 기준. ( )는 계산한 값.", "2. 모터는 참고도면 크기. 베어링은 UCTM205A, 체인은 그리지 않음.", "3. 전기박스와 캐스터는 자리 표시용 모양."]): S.TX((18, 47-i*5), 2.4, n, 0)
S.VT(212, 212, "입체 참고도", 30, 3.4); iso.put(S, "전체", 187, 130, 303, 204, None, "ISOTHIN", False)

# ================= 사양표 (주원 님 양식). 모르는 값은 "-" 글자 하나로 두어 캐드에서 더블클릭해 고친다 =================
HZ, VT_ = xt-sx, SH-(YB+RT)                          # 구동축에서 테일 축까지
CL = (CPL-math.pi*(PCR+(RT-PL1)))/2                  # 체인 길이에서 양 끝 감긴 길이를 뺀 반
SPECS = [("CONVEYOR LENGTH", [("HORIZONTAL", "(%.1f)" % HZ, "mm"), ("VERTICAL", "(%.1f)" % VT_, "mm"), ("INCLINATION", "60", "DEG"), ("CENTER LENGTH", "(%.0f)" % CL, "mm"), ("NUMBER OF", "(%d)" % LINKS, "LINK"), ("TOTAL LENGTH", "(%.1f)" % (OX+TOT+RT), "mm"), ("BEARING HEIGHT", "1100", "mm")]),
         ("FRAME", [("WIDTH", "215", "mm"), ("TYPE", "MT-10 D60 W150", "")]),
         ("CHAIN", [("NO.", "RF2060R A2", ""), ("PITCH", "38.1", "mm"), ("ROW", "2", ""), ("SPROCKET", "8T", "")]),
         ("CLEAT", [("WIDTH", "-", "mm"), ("HEIGHT", "-", "mm"), ("PITCH", "EVERY(     )LINKS", "")]),
         ("GEAR MOTOR", [("MOTOR", "-", ""), ("TYPE", "축상 GEARED MOTOR", ""), ("SPECIFICATIONS", "-", ""), ("RATIO", "-", ""), ("SPEED", "-", "M/MIN")]),
         ("", [("BEARING", "UCTM205A", ""), ("MAIN POWER", "-", "")])]
def vtext(x, y, h, t):                               # 세로 글자
    S.LY("TEXT"); S.e('(entmake (list \'(0 . "TEXT") (cons 8 *lay*) (cons 7 "OT_KOR") (cons 10 (S2 %s)) (cons 11 (S2 %s)) (cons 40 (* *SC* %s)) (cons 1 "%s") (cons 50 (/ pi 2)) \'(72 . 1) \'(73 . 2)))' % (S.p((x, y)), S.p((x, y)), h, t)); S.prims.append(("rt", S.lay, ((x, y), h, t, 90)))
def spec_table(x0, yt, w1=8, w2=33, w3=55, rh=3.75):
    x1, x2, x3 = x0+w1, x0+w1+w2, x0+w1+w2+w3; y = yt-6
    S.LY("TEXT"); S.TX(((x0+x3)/2, yt-3), 2.9, "SPECIFICATIONS OF CONVEYOR", 1)
    for g_, rows in SPECS:
        n = len(rows); S.LY("THIN"); S.L((x0, y), (x3, y))
        if g_: S.L((x1, y), (x1, y-n*rh)); vtext(x0+w1/2, y-n*rh/2, {"FRAME": 1.4, "CHAIN": 1.7, "CLEAT": 1.7}.get(g_, 1.8), g_)
        for i, (a_, b_, u_) in enumerate(rows):
            c = y-i*rh-rh/2; S.LY("THIN")
            if i or not g_: S.L((x1 if g_ else x0, y-i*rh), (x3, y-i*rh)) if i else None
            S.LY("TEXT"); S.TX((((x1 if g_ else x0)+x2)/2, c), 2.1, a_, 1); S.TX((x3-13, c) if u_ else ((x2+x3)/2, c), 2.3, b_, 2 if u_ else 1)
            if u_: S.TX((x3-11, c), 2.1, u_, 0)
        y -= n*rh
    S.LY("THIN"); S.L((x2, yt-6), (x2, y)); S.RECT(x0, y, x3, yt); return y
print("사양표 아래 끝 %.1f, 센터 길이 %.0f" % (spec_table(308, 221), CL))

# ================= 부품 내역 (볼트류 빼고) =================
PL_ = [("헤드 프레임", "SS400 2.3t", "1"), ("경사 프레임", "SS400 2.3t, 800", "1"), ("하곡 프레임", "SS400 2.3t", "1"), ("직선 프레임", "SS400 2.3t, 2300", "1"), ("테일 프레임", "SS400 2.3t", "1"), ("TOP COVER", "SS400 2.3t", "1"), ("스커트, 우레탄판", "SS400 2.3t, 우레탄", "1조"), ("다리발", "SS400 3.2t", "1"), ("구동축", "S45C %%c25", "1"),
       ("스프라켓", "2060 8T, S45C", "2"), ("베어링", "UCTM205A", "2"), ("베어링 카바", "SS400 2.3t, PC판", "2"), ("축상 기어드모터", "-", "1"), ("체인", "RF2060R A2", "2열"), ("클리트", "-", "-"), ("TAIL PULLEY", "S45C %%c47", "2"), ("캐스터", "M24", "2"), ("전기박스", "재사용", "1")]
S.LY("TEXT"); S.TX((120, 66.5), 3.0, "부품 내역", 0)
for c in range(2): table_on(S, [(str(c*9+i+1),)+q for i, q in enumerate(PL_[c*9:c*9+9])], 120+c*74, 63.5, (7, 27, 28, 10), ("NO", "품명", "규격", "수량"), 4.0, 2.0)
def balloon(n, p, c):                              # 그림 위 점 p (용지), 동그라미 가운데 c
    d = math.dist(p, c); Sheet.BAL(S, p, math.degrees(math.atan2(c[1]-p[1], c[0]-p[0])), d-3.2, n)
for n, p, c in ((1, (99, 174.2), (76, 160)), (2, A(620, 850), (171, 171)), (3, A(940, 330), (152, 105)), (4, A(2050, 250), (286, 136)), (5, A(3380, 215), (362, 97)), (6, A(613, 1010), (171, 186)), (7, A(1750, 385), (254, 136)), (8, (144, 133), (114, 127)), (9, A(130, 1100), (76, 191)),
                (11, A(118, 1122), (76, 203)), (12, A(265, 1040), (114, 156)), (13, P(sx+230, W2+110), (150, 270)), (16, A(3451.4, 257), (376, 97)), (17, A(600, 60), (118, 95)), (18, A(330, 1330), (130, 209))): balloon(n, p, c)
title_block(S, "전체 조립도 (제3각법)", "VX6500C 칩 컨베이어", "SS400", "1 SET", "미확정", "미산출", "1:%d" % k, DATE, (), "")
save_plot(S, "C:/Users/COM/Desktop/작업중/CAD_auto/vx6500c/VX6500C_R34_02_전체_조립도_3각법", "VX6500C-R34-02")
src = "\n".join(wrap(l) for l in S.out) + "\n"; assert max(map(len, src.split("\n"))) < 1500
open(os.path.join(OUT, "vx6500c_02_src.lsp"), "w", encoding="utf-8").write(src)
preview(S, "/tmp/w/s02.png")

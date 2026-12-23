# -*- coding: utf-8 -*-
"""VX6500C 칩 컨베이어 조립도, 제3각법 (평면도 / 정면도 / 좌측면도). 부품 번호 없음.
사용: python3 assembly3.py ..   → vx6500c_assembly3_src.lsp"""
from parts import *
k = 12; S = start(k, "VX6500C assembly third angle")
head(S, "VX6500C 칩 컨베이어 조립도", "제3각법 / 모형 1:1, A3 출력 1:12")
X0, Y0, CY, CX = 92, 90, 243, 47                     # 정면도 원점, 평면도 중심, 좌측면도 중심
A = V(S, X0, Y0, k); P = V(S, X0, CY, k); L = V(S, CX, Y0, k)
W2, NI = W/2, W/2-IN                                 # 몸체 반폭, 윗날개 안쪽 반폭
# 정면도, 평면도의 아래쪽, 좌측면도의 오른쪽이 모두 긴 스커트 쪽

# ================= 정면도 =================
def put(pts, at="B", closed=True, lay="OUTLINE"): A.poly([M(q, at) for q in pts], closed, lay)
A.line((-20, 0), (OX+2300+80, 0), "THIN")
put([(0, 0), (-LF, 0), (-LF, D), (0, D)])
put([o, top, (top[0]+nu(D+NK)[0], top[1]+nu(D+NK)[1]), (o[0]+nu(D+NK)[0], o[1]+nu(D+NK)[1])])
put([(o[0]+nu(D)[0], o[1]+nu(D)[1]), (top[0]+nu(D)[0], top[1]+nu(D)[1])], closed=False)
put(HEAD, "H"); put([(CH[0], HTP), (XE, HTP), (XE, HH+NK), (CH[0], HH+NK)], "H"); put(SKU, "H"); put(PNB); put(SKB)
put(arc(CB, RB, -90, -30), closed=False)
put(TS, "T"); put(arc((0, RT), RT, 270, 90, 30) + [(10, 2*RT), (LT, D)], "T", False)
put([(0, D+NK), KB, (top[0]+KU[0], top[1]+KU[1]), (top[0]+XE, top[1]+HH+NK), (top[0]+XE, top[1]+HH+NK+T), (top[0]+KU[0]-1.3, top[1]+HH+NK+T), (KB[0]-1.3, D+NK+T), (0, D+NK+T)])
put(SKL, "S"); put([(0, D+SH_), (0, D+115), (-2300, D+115), (-2300, D+SH_)], closed=False)
put([(-T, D+SH_-30), (0, D+SH_-30), (0, D+SH_+30), (-T, D+SH_+30)], "T")
put([(-260, 30), (0, 30), (0, 85), (-260, 85)], lay="HIDDEN")
A.poly([(gx+x, 310+y) for x, y in LEG]); A.rect(gx, 210, gx+50, 310)
u = gx+25; A.rect(u-25, 204, u+25, 210); A.rect(u-12, 128, u+12, 204); A.rect(u-18, 170, u+18, 204); A.rect(u-35, 118, u+35, 128)
S.LY("OUTLINE"); S.CIR(A(u+10, 50), 50/k); S.CIR(A(u+10, 50), 12/k); A.poly([(u-22, 118), (u+2, 42), (u+18, 42), (u+30, 118)], False)
put([(XE, HH+NK+T), (XE+T, HH+NK+T), (XE+T, HH+NK+T-DH), (XE, HH+NK+T-DH)], "H")
put([(XE-80, HH), (XE-80, HH+80), (XE-360, HH+80), (XE-360, HH)], "H"); put([(XE-80, HH+80), (XE-80, HH+200), (XE-360, HH+200), (XE-360, HH+80)], "H", True, "PHANTOM")
sx, sy = M((XS, YS), "H"); S.CENTERX(A(sx, sy), 4); S.LY("OUTLINE"); S.CIR(A(sx, sy), 12.5/k)

# ================= 평면도 (아래쪽 = 정면) =================
xt = OX+2300; x1 = OX+LF
kx = M(KU, "H")[0]; bx = M(KB)[0]
ju, jl = M(nu(D), "H")[0], OX-(o[0]+nu(D)[0])        # 경사 프레임 위 끝, 아래 끝 (윗날개 높이)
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
P.rect(OX, W2, OX+260, W2+30); P.line((OX, W2+30-T), (OX+260, W2+30-T))  # 드레인
for b in BARS:                                                           # 연결 BAR, 부유 방지판
    c = x1-b; P.rect(c-156, -NI, c+156, NI); P.rect(c-156, -PW/2, c+156, PW/2, "HIDDEN")
    for q in (-125, 125): P.line((c+q, -NI), (c+q, NI), "THIN")
P.rect(OX+91, -NI, OX+129, NI)
by0 = W2 - BX0                                                           # 전기박스 받침, 전기박스 (긴 스커트 쪽으로 나감)
P.rect(80, by0-BW, 360, by0); P.rect(80, by0-BW, 360, by0, "PHANTOM"); P.line((80, by0-BW), (360, by0), "PHANTOM"); P.line((80, by0), (360, by0-BW), "PHANTOM")
for m in (-1, 1):                                                        # 각파이프와 캐스터
    y0 = by0-BW if m < 0 and gx < 360 else m*W2
    P.poly([(gx, m*W2), (gx, m*225), (gx+50, m*225), (gx+50, m*W2)], False)
    P.poly([(gx+50, m*184), (u+60, m*184), (u+60, m*216), (gx+50, m*216)], False)
    P.poly([(gx, m*184), (u-40, m*184), (u-40, m*216), (gx, m*216)], False)
P.line((-30, 0), (xt+RT+30, 0), "CENTER"); P.line((sx, -W2-25), (sx, W2+25), "CENTER")

# ================= 좌측면도 (헤드 쪽에서 봄, 오른쪽 = 긴 스커트) =================
L.line((-250, 0), (250, 0), "THIN")
zt = HB+HH+NK+T; zd = zt-DH
L.poly([(x-DW/2, zd+y) for x, y in DOOR]); L.rect(-50, zd+22, 50, zd+32); L.poly([(-W2, zd), (-W2, HB), (W2, HB), (W2, zd)], False)
bl = -W2+BX0; L.poly([(bl, HB+HH), (bl, HB+HH+80), (bl+BW, HB+HH+80), (bl+BW, HB+HH+80-BR), (W2-6, HB+HH)], False)
L.rect(bl, HB+HH+80, bl+BW, HB+HH+200, "PHANTOM")
for m in (-1, 1): L.line((m*W2, HB), (m*W2, 310))                         # 경사 프레임
yj = YB+o[1]; L.poly([(-W2, yj), (-100, yj)], False); L.poly([(100, yj), (W2, yj)], False)
L.rect(-100, 310, 100, 800); LM_ = 310+LM                                  # 레그
L.rect(-225, 210, 225, 310)
sk = YB+D
L.poly([(W2, sk+SH_+65), (W2+OR+5, sk+SH_+65), (W2+OR+5, 310)], False); L.line((W2+OR, 310), (W2+OR, sk+SH_+65)); L.line((W2, sk+SH_), (W2+OR, sk+SH_))
for m in (-1, 1):
    c = m*200; L.rect(c-25, 204, c+25, 210); L.rect(c-12, 128, c+12, 204); L.rect(c-18, 170, c+18, 204); L.rect(c-35, 118, c+35, 128)
    L.rect(c-16, 0, c+16, 100); L.poly([(c-22, 118), (c-22, 40), (c-16, 40)], False); L.poly([(c+22, 118), (c+22, 40), (c+16, 40)], False)
L.line((0, -15), (0, HB+HH+215), "CENTER"); L.line((-W2-25, SH), (W2+25, SH), "CENTER")

# ================= 치수, 제목 =================
A.dv((0, 0), (sx, sy), 84); A.dv((gx, 0), (gx, 800), A(gx, 0)[0]-7)
A.da(M(g), M(top), 8); A.da(M((top[0]+nu(D+NK)[0], top[1]+nu(D+NK)[1])), M((o[0]+nu(D+NK)[0], o[1]+nu(D+NK)[1])), 8)
A.dh((OX, YB), (xt, YB), 81); A.dh((0, HB), (OX, YB), 81, "(<>)"); A.dh((0, HB), (xt+RT, YB+RT), 73.5, "(<>)")
A.dv((xt, YB), (OX+2300, 0), A(xt+130, 0)[0], "(<>)")
A.dh((0, HB+HH+NK), (80, HB+HH+80), 210); A.dh((80, HB+HH+80), (360, HB+HH+80), 210)
P.dv((x1, -W2), (x1, W2), P(xt+130, 0)[0]); P.dv((80, by0-BW), (80, by0), 84)
L.dh((-200, 0), (200, 0), 81); L.dh((-225, 210), (225, 210), 73.5); L.dh((-W2, HB), (W2, HB), 210)
S.LY("TEXT")
S.VT(92, 266, "평면도", 24, 3.4); S.VT(230, 196, "정면도", 24, 3.4); S.VT(16, 222, "좌측면도", 24, 3.4)
S.LY("TEXT"); S.TX(P(OX+1150, -W2-OR-48), 2.2, "긴 스커트 + 우레탄판", 1); S.TX(P(OX+1500, W2+18), 2.2, "짧은 스커트", 1); S.TX(P(OX+280, W2+18), 2.2, "드레인", 0)
S.TX(A(220, HB+HH+140), 1.7, "전기박스", 1)
for i, n in enumerate(["NOTE", "1. 바닥~베어링 센터 1100, 경사 프레임 800 기준. ( )는 계산한 값.", "2. 모터, 베어링, 체인은 그리지 않음 (중심선만 표시).", "3. 전기박스와 캐스터는 자리 표시용 모양."]): S.TX((18, 47-i*5), 2.4, n, 0)
title_block(S, "조립도 (제3각법)", "VX6500C 칩 컨베이어", "SS400", "1 SET", "미확정", "미산출", "1:%d" % k, DATE)
save_plot(S, "C:/Users/COM/Desktop/작업중/CAD_auto/vx6500c/VX6500C_조립도_3각법_R1", "VX6500C-ASSY3-R1")
src = "\n".join(wrap(l) for l in S.out) + "\n"; assert max(map(len, src.split("\n"))) < 1500
open(os.path.join(OUT, "vx6500c_assembly3_src.lsp"), "w", encoding="utf-8").write(src)
preview(S, "/tmp/w/assy3.png")

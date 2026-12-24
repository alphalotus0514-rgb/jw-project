# -*- coding: utf-8 -*-
"""VX6500C 칩 컨베이어 프레임 부품도면 (레이저 주문용). 모든 부품은 모형 공간 1:1.
모든 그림은 먼저 묶음(blk/cell)으로 기록하고, 맨 아래에서 부위별 장에 배치한다.
사용: python3 parts.py ..   → vx6500c_01_src.lsp ~ (02 는 assembly3.py)"""
import math, sys, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lib
from lib import Sheet, lisp_header, title_block, save_plot, preview
from shapely.geometry import LineString
OUT = sys.argv[1]
PC = "C:/Users/COM/Desktop/작업중/CAD_auto/vx6500c/VX6500C_R26_"
DATE = "2026-12-24"
rad = math.radians

# ================= 설계값 =================
# 2026-12-24 사용자 "수정도면.dwg" 기준: 몸체 폭 215, 높이 101.8, 목 40, 입구 안쪽 122.6
W, T, D, NK = 215.0, 2.3, 101.83, 40.0        # 몸체 폭, 판 두께, 몸체 높이, 목 높이
WI = W - 2*T                               # 안쪽 폭
FL, LIP = 43.9, 20.0                       # 윗날개(안쪽 기준), 목 위 날개
SH, SPC = 1100.0, 156.2                    # 바닥~베어링 센터 (사용자 확정), 좌우 체인 간격 (A2 날개가 폭 32 레일 끝에 걸리지 않는 위치)
HB = 800 + 240*math.sin(rad(60))           # 헤드 바닥 높이
LS, RB = 800.0, D+147.47                      # SLOPE 길이 (사용자 확정), 하곡 바깥 R
YB = HB - LS*math.sin(rad(60)) - RB/2      # 몸체 바닥 높이
LT = 89.5; LF = 2300; TOT = LF + LT     # TAIL 직선, STRAIGHT FRAME 길이 (사용자 확정), 직선 이음~TAIL 중심
RU = 233.53                                # HEAD PANEL 위 R (사용자 "레일도면")
N = (-math.cos(rad(30)), .5); U = (.5, math.sin(rad(60)))    # 경사 위쪽 법선, 진행 방향
def nu(n, t=0): return (n*N[0]+t*U[0], n*N[1]+t*U[1])
CH = (nu(D-T)[0] + RU*math.cos(rad(30)), nu(D-T)[1] - RU/2)  # 상곡 중심 (원점: 헤드 바닥과 경사가 만나는 점)
HTP = CH[1] + RU; HH = HTP + T             # 헤드 몸체 높이
XE = CH[0] + 330                           # 헤드 끝
YS = SH - HB; XS = XE - 130                # 축 위치
RP = RB - T; RI = RB - D + T               # 하곡 PANEL 바깥/안쪽 R
CB = (0, RB)                               # 하곡 중심 (원점: 직선과 만나는 점 바닥)
RT = 66.89                                 # TAIL COVER 바깥 R

def arc(c, r, a0, a1, n=24): return [(c[0]+r*math.cos(rad(a0+(a1-a0)*i/n)), c[1]+r*math.sin(rad(a0+(a1-a0)*i/n))) for i in range(n+1)]
def strip(pts, t=T, ro=4.5):
    """중심선 pts 를 절곡 R 로 둥글린 두께 t 판 단면"""
    r = ro - t/2; out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        u = (a[0]-b[0], a[1]-b[1]); v = (c[0]-b[0], c[1]-b[1]); lu = math.hypot(*u); lv = math.hypot(*v)
        u = (u[0]/lu, u[1]/lu); v = (v[0]/lv, v[1]/lv); th = math.acos(max(-1, min(1, u[0]*v[0]+u[1]*v[1])))
        d = r/math.tan(th/2); w = (u[0]+v[0], u[1]+v[1]); k = r/math.sin(th/2)/math.hypot(*w); c0 = (b[0]+w[0]*k, b[1]+w[1]*k)
        p = (b[0]+u[0]*d, b[1]+u[1]*d); q = (b[0]+v[0]*d, b[1]+v[1]*d)
        a0 = math.degrees(math.atan2(p[1]-c0[1], p[0]-c0[0])); a1 = math.degrees(math.atan2(q[1]-c0[1], q[0]-c0[0]))
        if a1-a0 > 180: a1 -= 360
        if a0-a1 > 180: a1 += 360
        out += arc(c0, r, a0, a1, 6)
    out.append(pts[-1])
    return [q for q in LineString(out).buffer(t/2, cap_style=2, join_style=1).exterior.coords][:-1]

h = T/2
SEC_STR = [(-W/2+T+FL, D-h), (-W/2+h, D-h), (-W/2+h, h), (W/2-h, h), (W/2-h, D-h), (W/2-T-FL, D-h)]
def neck(m): return [(m*(W/2-T-FL+LIP), D+NK-h), (m*(W/2-T-FL+h), D+NK-h), (m*(W/2-T-FL+h), D-h)]
SEC_SLP = neck(-1) + [(-W/2+h, D-h), (-W/2+h, h), (W/2-h, h), (W/2-h, D-h)] + neck(1)[::-1]

# ----- HEAD PANEL -----
SLC, SLR = XE-157.5, 20.0
HEAD = ([(0, 0), nu(D-T)] + arc(CH, RU, 150, 90)[1:] + [(XE, HTP), (XE, YS+SLR+5)] + arc((XE-5, YS+SLR+5), 5, 0, -90, 5)
        + arc((SLC, YS), SLR, 90, 270, 20) + arc((XE-5, YS-SLR-5), 5, 90, 0, 5) + arc((XE-20, 20), 20, 0, -90, 8))
KU = (nu(D+NK)[0] + (HH+NK-nu(D+NK)[1])/math.tan(rad(60)), HH+NK)        # 상곡 목 꺾임점
SKU = [(CH[0], HH), (CH[0], HH+NK), KU, nu(D+NK), nu(D)] + arc(CH, RU+T, 150, 90)[1:-1]
# ----- HEAD BOTTOM PLATE (사용자 "추가건": ∧ 절곡, HEAD 쪽 끝 톱니). 안쪽 면 기준 세 점 -----
BP = [(0.0, 0.0), (CH[0], 63.0), (CH[0]+146.0, -12.2)]
BPC = list(LineString(BP).parallel_offset(T/2, "left", join_style=2, mitre_limit=9).coords)
BPO = list(LineString(BP).parallel_offset(T, "left", join_style=2, mitre_limit=9).coords)
if BPC[0][0] > BPC[-1][0]: BPC = BPC[::-1]; BPO = BPO[::-1]
BP1, BP2 = math.dist(BPO[0], BPO[1]), math.dist(BPO[1], BPO[2])          # 다리 바깥 길이
BPB = 180-math.degrees(math.atan2(63.0, CH[0])+math.atan2(75.2, 146.0))    # 두 다리 사이 각
BPSEC = strip(BPC, T, 4.6)
BPF = BP1+BP2-1.7                                                       # 펼친 길이 (절곡 R2.3)
def teeth():
    """펼친 모양: 아래 끝에 톱니 (골 6, 간격 25, 깊이 20, R2)"""
    from shapely.geometry import Polygon as P_
    g = P_([(0, 0), (WI, 0), (WI, BPF), (0, BPF)]); d = 25.0; a = WI/2-2.5*25
    for i in range(6): g = g.difference(P_([(a+i*25-12.5, 0), (a+i*25+12.5, 0), (a+i*25, d)]))
    g = g.buffer(2).buffer(-4).buffer(2); return list(g.exterior.coords)[:-1], a
# ----- 하곡 -----
def cb(r, a): return (CB[0]+r*math.sin(rad(a)), CB[1]-r*math.cos(rad(a)))
PNB = arc(CB, RP, -90, -30) + arc(CB, RI, -30, -90)
HK = 50.0                                  # 직선 쪽 높이 50 (사용자 확정, 스커트와 같음), 경사 쪽은 목 40
KC = cb(RB-D-NK, 60); KB = (KC[0]-(KC[1]-D-HK)/math.tan(rad(60)), D+HK)      # 덮개 꺾임점: 수평 50 선과 경사 목 선이 만나는 곳
SKB = [(0, D), (0, KB[1]), KB, KC, cb(RB-D, 60)] + arc(CB, RB-D, -30, -90)[1:-1]
# ----- TAIL (원점: 둥근 중심 바닥, +x = 직선 프레임 쪽) -----
SL = math.degrees(math.atan2(2*RT-D, LT-10))
TS = arc((0, RT), RT-T, 270, 90, 30) + [(9.48, 2*RT-T), (32.96, RT+55.16), (33.82, RT+57.3), (LT, RT+34.94), (LT, T)]
TC = [(LT, h)] + arc((0, RT), RT-h, 270, 90, 30) + [(9.7, 2*RT-h), (32.47, RT+56.6)]
# ----- TOP COVER 길이 -----
CV1, CV3 = XE-KU[0], KB[0]
CV2 = math.dist(KU, nu(D+NK)) + LS + math.dist(KC, KB)
CW = W - 2*(T+FL) + 2*LIP
BE0, BE1 = 50.0, 330.0                     # 전기박스 BKT 앞뒤 끝 (헤드 끝에서, 사용자 확정 50). 윗면이 평평한 330 안
CVE = 15.0; CVP = (CV2-2*CVE)/5            # 덮개 구멍: 꺾임·끝에서 15, 경사 간격 (참고도면 방식)
CVH = [(x, 10) for x in [CVE, CV3-CVE] + [CV3+CVE+i*CVP for i in range(6)] + [CV3+CV2+x for x in (CVE, CV1-BE1-15, CV1-CVE)]]   # 하곡 쪽 끝에서. 전기박스 BKT 밑은 피함
# ----- 레일 단면 (x: 안쪽 벽에서, y: 바닥에서). 수정도면 경사 프레임 단면 그대로 -----
r1, r2, r3, RW, RWB = 18.3, 63.8, 87.53, 32.0, 29.0
RA = [(RW-1.6, T), (RW-1.6, r1-1.6), (1.6, r1-1.6), (1.6, r1+22)]        # 아래 레일
RBB = [(RWB, r2-1.6), (1.6, r2-1.6), (1.6, r3+1.6), (RW-1.6, r3+1.6), (RW-1.6, D-T)]   # 위 레일 (한 몸)
BB, BU = r2-9.2, r2-3.2                    # 연결 BAR 밑면, 윗면
# ----- TAIL (원점: 테일 둥근 중심 바닥, +x = 직선 쪽). 수정도면 테일 파트 그대로 -----
PL1, PU1 = r1+11.1, r2+11.1                # 아래·위 체인 핀 높이
RK = 48.59; TRP = RK-11.1                  # 가이드 안쪽 R, 핀 R
RS2, TGA, SCC = 112.85, 54.41, (LT+1.28, RT+133.48)
def scurve(R, n=16): return arc(SCC, R, 269.35, 236.37, n)                 # 직선 쪽 끝 → 코
TIN = scurve(RS2) + arc((0, RT), RK, TGA, 270, 40)[1:] + [(LT, r1)]         # 가이드 안쪽 면
P1W, P2W, P3T = 16.0, 16.0, 3.2            # 가이드1, 가이드2, PULLEY 브라켓 두께
RO, RO2 = RT-T, 57.0
P1 = [(LT, RT+32.46), (9.49, RT+RO), (0, RT+RO)] + arc((0, RT), RO, 90, 270, 40)[1:] + [(LT, T)] + TIN[::-1]
P2 = [(LT, RT+24.8), (9.32, RT+RO2), (0, RT+RO2)] + arc((0, RT), RO2, 90, 270, 40)[1:] + [(LT, RT-RO2)] + TIN[::-1]
P3 = TIN
DKR, DKW, HBD, HL, BL = 23.5, 11.5, 32.0, 32.1, 21.33    # PULLEY 머리 R, 머리 폭, 축부 지름, 브라켓 구멍, 축부 길이
BA = 5.0; _b = (LT, BB); _u = (-math.cos(rad(BA)), math.sin(rad(BA))); _n = (-_u[1], _u[0]); _n = (-_n[0], -_n[1]) if _n[1] < 0 else _n
FBT = [_b, (_b[0]+65*_u[0], _b[1]+65*_u[1]), (_b[0]+65*_u[0]+6*_n[0], _b[1]+65*_u[1]+6*_n[1]), (_b[0]+6*_n[0], _b[1]+6*_n[1])]   # FB65: 5도 기울임 (참고도면 방식)
TPIN = [(LT+30, PU1)] + scurve(RS2+11.1) + arc((0, RT), TRP, TGA, 270, 24)[1:] + [(LT, PL1)]
# ----- 체인 TSUBAKI RF2060R A2 (체인 도면 값. 굽힘 R과 롤러 폭은 가정) -----
CIN, COUT, CPT, CPH = 6.35, 9.55, 3.2, 8.6  # 안쪽·바깥 링크판 안쪽 면까지 (체인 중심에서), 판 두께, 판 높이의 반
CS, CX1, CX2, CRB = 14.7, 31.5, 28.2, 3.2   # 핀~날개 바깥면, 날개 끝 (바깥 링크, 안쪽 링크), 굽힘 안쪽 R*
def chain_section(B, m, y, s, lay="OUTLINE"):
    """체인 단면. m: 좌우 (-1, 1), s: 날개 방향 (-1 아래, 1 위). 날개는 컨베이어 가운데 쪽"""
    c = m*SPC/2; q = lambda u, v: (c-m*u, y+s*v)
    B.rect(c-6.2, y-11.1, c+6.2, y+11.1, lay); B.line((c-19, y), (c+19, y), "CENTER")
    for a in (CIN, COUT): B.poly([q(-a, -CPH), q(-a-CPT, -CPH), q(-a-CPT, CPH), q(-a, CPH)], True, lay)
    for a, x in ((CIN, CX2), (COUT, CX1)):
        o_ = arc((a+CPT+CRB, CS-CPT-CRB), CPT+CRB, 180, 90, 6); i_ = arc((a+CPT+CRB, CS-CPT-CRB), CRB, 90, 180, 6)
        B.poly([q(*t) for t in [(a, -CPH)]+o_+[(x, CS), (x, CS-CPT)]+i_+[(a+CPT, -CPH)]], True, lay)
# ================= 맞춤 검사 =================
assert WI/2-SPC/2+CIN-RW > 1.4 and WI/2-SPC/2-6.2 < RWB-8   # 날개와 폭 32 레일 끝 틈, 받침 레일에 얹히는 롤러 폭
def near(a, b, tol=.06): assert math.hypot(a[0]-b[0], a[1]-b[1]) < tol, (a, b)
o = cb(RB, 60); top = (o[0]+LS*U[0], o[1]+LS*U[1])          # 직선 바닥 원점 기준 헤드 원점
assert abs(YB + top[1] - HB) < .01
near((cb(RB-D, 60)[0]-o[0], cb(RB-D, 60)[1]-o[1]), nu(D)); near((cb(RB-D-NK, 60)[0]-o[0], cb(RB-D-NK, 60)[1]-o[1]), nu(D+NK))
near((math.hypot(*CH), 0), (RU+T-D, 0))                     # HEAD BOTTOM 바깥 R = 경사 바닥과 이어짐
assert abs((YB+top[1]+YS) - SH) < .01
lk = math.sqrt(TRP**2-19.05**2)            # 테일에서 링크 가운데까지 거리
lk0 = math.sqrt((DKR+11.115)**2-19.05**2)  # 체인이 안쪽으로 당겨졌을 때 링크 가운데까지 거리
near(TIN[0], (LT, r3)); near(TIN[-2], (0, r1)); near(scurve(RS2)[-1], arc((0, RT), RK, TGA, TGA, 1)[0]); near(TS[-2], (LT, D)); near((abs(WI/2-SPC/2), 0), (BL+DKW/2, 0))
assert lk0-8.6 > HBD/2+.3 and lk+8.6 < RK-1 and TRP+14.7+4.5 < RT-T-5 and 1 < RK-DKR-22.23 < 3.5 and DKW < 12.7-.6
assert WI/2-SPC/2-P3T-16.55 > 1.5 and min(q[1] for q in FBT) > PL1+11.1+5
from shapely.geometry import Point, Polygon as Pg
FBG = Pg(FBT).distance(Point(0, RT).buffer(DKR, 64)); assert FBG > .8
assert min(LineString([(LT+30, PU1)] + scurve(RS2+11.1) + arc((0, RT), TRP, TGA, 180, 24)).distance(Pg(FBT)) for _ in (0,)) > 11.5
print("TAIL 핀 R %.2f  롤러 틈 %.2f  링크판-축부 %.2f  핀 끝-브라켓 %.2f  FB65-PULLEY %.2f" % (TRP, RK-DKR-22.23, lk0-8.6-HBD/2, WI/2-SPC/2-P3T-16.55, FBG))
NT = 8                                     # 스프로킷 잇수 (참고도면과 같음, 사용자 확정). 피치는 2060
PCR = 38.1/math.sin(math.pi/NT)/2          # 피치원 반지름 49.8
SOD = 38.1*(.6+1/math.tan(math.pi/NT))     # 바깥지름 약 114.8 (표준식)
SRC = 60.0                                 # 간섭 검사용 바깥 반지름 (참고도면 이 모양을 2060으로 키운 값)
assert YS+PCR+11.1 < HH-T-2 and YS-SRC > T and math.hypot(PCR+14.7+4.5, 19) < YS-T
print("YB %.1f  LF %.1f  헤드 H %.2f  전체 %.1f  축 위 여유 %.1f  체인날개+바 %.1f  윗체인 %.1f/%.1f" % (YB, LF, HH, XE-nu(D-T)[0], HH-T-YS, PCR+14.7+4.5, YS+PCR, HH-2.3-14-12.9))
print("TOP COVER %.1f %.1f %.1f  폭 %.1f" % (CV1, CV2, CV3, CW))

# ================= 그리기 도구 =================
class V:
    """실물 좌표 → 용지 좌표 (한 장은 한 척도)"""
    def __init__(s, S, ox, oy, k): s.S, s.ox, s.oy, s.k = S, ox, oy, k
    def __call__(s, x, y): return (s.ox+x/s.k, s.oy+y/s.k)
    def poly(s, pts, closed=True, lay="OUTLINE"): s.S.LY(lay); s.S.PL([s(*q) for q in pts], closed)
    def line(s, a, b, lay="OUTLINE"): s.S.LY(lay); s.S.L(s(*a), s(*b))
    def rect(s, x1, y1, x2, y2, lay="OUTLINE"): s.poly([(x1, y1), (x2, y1), (x2, y2), (x1, y2)], True, lay)
    def dh(s, a, b, y, ov=None): s.S.LFAC(s.k); s.S.LY("DIM"); s.S.DIMH(s(*a), s(*b), y, ov)
    def dv(s, a, b, x, ov=None): s.S.LFAC(s.k); s.S.LY("DIM"); s.S.DIMV(s(*a), s(*b), x, ov)
    def da(s, a, b, off, ov=None):
        s.S.LFAC(s.k); s.S.LY("DIM"); s.S.DIMA(s(*a), s(*b), off, ov)
    def ld(s, a, ang, ln, d, t): s.S.LY("DIM"); s.S.LDR(s(*a), ang, ln, d, t)
def ldt(A, p, q, d, t):                          # 지시선: 부품 위 점 p 에서 용지 위 점 q 로
    a = A(*p); A.ld(p, math.degrees(math.atan2(q[1]-a[1], q[0]-a[0])), math.dist(a, q), d, t)
def cell(S, x1, y1, x2, y2, no, name, spec, key=None):
    S.blk(key or "c%s" % no, (x1, y1, x2, y2)); S.HEADER(no, name, spec, globals().get("k"))
def view(S, key, x1, y1, x2, y2, name, w): S.blk(key, (x1, y1, x2, y2)); S.HEADER(0, name, w)
NUM = {3: 101, 4: 102, 5: 103, 6: 104, 26: 105, 24: 106, "32A": "107A", "32B": "107B", "32C": "107C", 34: 108, 35: 109, 36: 110, 37: 111, 38: 112, 39: 113, 40: 114,
       2: 201, 281: 202, 291: 203, 13: 204, 7: 301, 8: 302, 9: 303, 10: 304, "31A": "305A", "31B": "305B", "31C": "305C", "31D": "305D", 18: 306,
       1: 401, 28: 402, 29: 403, 15: 404, 33: 405, 14: 406, 16: 407, 17: 408, 27: 409,
       11: 501, 12: 502, 19: 503, 25: 504, 151: 505, 41: 506, 42: 507, 43: 508, 44: 509, 20: 601, 21: 602, 22: 603, 23: 604}      # 그림 코드의 번호 → 부위별 부품 번호
def num(t): return re.sub(r"#(\d+[A-D]?)", lambda m: str(NUM[int(m[1]) if m[1].isdigit() else m[1]]), t) if isinstance(t, str) else t
class Rec:
    """그리기 명령을 묶음 이름별로 기록"""
    def __init__(s): s.B = {}; s.box = {}; s.lfac = None; s.blk("-")
    def blk(s, name, box=None): assert name not in s.B or name == "-"; s.B[name] = []; s.cur = s.B[name]; s.box[name] = box
    def __getattr__(s, f): return lambda *a, **kw: s.cur.append((f, a, kw))
class Page(Sheet):
    """묶음을 옮겨 그리는 장"""
    dx = dy = 0.0
    def q(s, p): return (p[0]+s.dx, p[1]+s.dy)
    def L(s, a, b): Sheet.L(s, s.q(a), s.q(b))
    def PL(s, pts, closed=True): Sheet.PL(s, [s.q(p) for p in pts], closed)
    def CIR(s, c, r): Sheet.CIR(s, s.q(c), r)
    def ARC(s, c, r, a, b): Sheet.ARC(s, s.q(c), r, a, b)
    def TX(s, p, h, t, j=0, bold=False): Sheet.TX(s, s.q(p), h, num(t), j, bold)
    def DIMH(s, a, b, y, ov=None): Sheet.DIMH(s, s.q(a), s.q(b), y+s.dy, ov)
    def DIMV(s, a, b, x, ov=None): Sheet.DIMV(s, s.q(a), s.q(b), x+s.dx, ov)
    def DIMA(s, a, b, off, ov=None):
        Sheet.DIMA(s, s.q(a), s.q(b), off)
        if ov: s.out[-1] = s.out[-1].replace("(DIMA ", "(DIMAO ")[:-1] + ' "%s")' % ov; k_, l_, d_ = s.prims[-1]; s.prims[-1] = (k_, l_, d_[:2]+(ov,)+d_[3:])
    def LDR(s, p, ang, ln, d, t): Sheet.LDR(s, s.q(p), ang, ln, d, num(t))
    def TRI_DOT(s, p): Sheet.TRI_DOT(s, s.q(p))
    def BAL(s, pt, ang, ln, n):
        c, p2 = [(pt[0]+q*math.cos(rad(ang)), pt[1]+q*math.sin(rad(ang))) for q in (ln+3.5, ln)]
        s.LY("DIM"); s.L(pt, p2); s.TRI_DOT(pt); s.CIR(c, 3.5); s.LY("TEXT"); s.TX(c, 2.1, str(NUM[n]), 1)
    def HATCH(s, loops, scale=.5, ang=0):
        i = len(s.prims); Sheet.HATCH(s, loops, scale, ang); s.prims[-1] = ("h", "해치", [[s.q(p) for p in lp] for lp in loops])
    def place(s, name, x1=None, y1=None, x2=None, y2=None, top=False):
        """묶음을 칸 (x1 y1 x2 y2) 에 놓는다. 자리를 안 주면 원래 자리"""
        bx = REC.box[name]; s.dx = s.dy = 0.0
        if x1 is not None: s.dx = (x1+x2-bx[0]-bx[2])/2; s.dy = y2-bx[3] if top else (y1+y2-bx[1]-bx[3])/2
        s.lfac = None; USED.add(name)
        for f, a, kw in REC.B[name]:
            if f == "HEADER":
                dx, dy = s.dx, s.dy; s.dx = s.dy = 0.0; X1, Y1, X2, Y2 = (x1, y1, x2, y2) if x1 is not None else bx
                no, nm, sp, kk = (a+(0,))[:4]
                if no and kk != s.k and "(1:" not in sp: sp += " (1:%g)" % kk
                s.LY("THIN"); s.RECT(X1, Y1, X2, Y2)
                if no: s.CIR((X1+7, Y2-7), 3.9); s.LY("TEXT"); s.TX((X1+7, Y2-7), 2.4 if len(str(NUM[no])) < 4 else 2.0, str(NUM[no]), 1); s.TX((X1+13, Y2-5), 3.2, nm, 0); s.TX((X1+13, Y2-9.8), 2.4, sp, 0)
                else: s.VT(X1+4, Y2-7, nm, float(sp), 3.4)
                s.dx, s.dy = dx, dy
            else: getattr(s, f)(*a, **kw)
        s.dx = s.dy = 0.0
USED = set()
def start(k, head):
    lib.SC = k; S = Page(); S.k = k; S.lfac = None; S.e(lisp_header(head).replace("*SC* 15)", "*SC* %d)" % k).replace("OT_1-15", "OT_1-%d" % k))
    S.e('(defun DIMAO (p1 p2 pm ov) (command "_.DIMALIGNED" (S2 p1) (S2 p2) "_T" ov (S2 pm)))')
    return S
def head(S, t, sub):
    S.LY("TEXT"); S.TX((16, 281), 5.0, t, 0, True); S.TX((16, 275), 2.4, sub, 0)
def wrap(l, n=900):
    """AutoCAD 가 긴 줄을 자르므로 좌표 사이에서 줄을 바꾼다"""
    if len(l) <= n: return l
    out, cur = [], ""
    for i, p in enumerate(l.split(" '(")):
        p = p if i == 0 else " '(" + p
        if len(cur) + len(p) > n: out.append(cur); cur = ""
        cur += p
    return "\n".join(out + [cur])
SHEETS = []
def finish(S, n, title, k, mat="SS400"):
    title_block(S, title, "VX6500C 칩 컨베이어", mat, "1 SET", "미확정", "미산출", "1:%d" % k, DATE)
    save_plot(S, PC + "%02d_%s" % (n, title.replace(", ", "_").replace(" ", "_")), "VX6500C-R26-%02d" % n)
    src = "\n".join(wrap(l) for l in S.out) + "\n"
    assert max(map(len, src.split("\n"))) < 1500
    open(os.path.join(OUT, "vx6500c_%02d_src.lsp" % n), "w", encoding="utf-8").write(src)
    preview(S, "/tmp/w/s%02d.png" % n)
S = REC = Rec()

# ================= 1장: 직선·경사·덮개·드레인 (1:8) =================
k = 8
cell(S, 14, 196, 406, 271, 1, "STRAIGHT FRAME", "SS400 2.3t / 1EA (일체 절곡)")
A = V(S, 40, 218, k)
A.rect(0, 0, LF, D); A.line((0, D-T), (LF, D-T), "HIDDEN"); A.line((0, T), (LF, T), "HIDDEN")
DRY, DRL = 50.4, 300.0; a, b = LF-17-DRL, LF-17   # 드레인 구멍 (한쪽 면만). 위아래 레일의 벽 날개 사이
assert r1+22+.8 < DRY-9 and DRY+9 < r2-3.2-.8
A.poly(arc((b, DRY), 9, -90, 90, 10) + arc((a, DRY), 9, 90, 270, 10)); A.line((a-14, DRY), (b+14, DRY), "CENTER")
A.dh((0, 0), (LF, 0), 204); A.dh((a, DRY), (b, DRY), 211.5); A.dh((b, DRY), (LF, 0), 211.5)
A.dv((LF, 0), (LF, DRY), 341.2)
bx_ = [465.5, 965.5, 1465.5, LF-365]             # 연결 BAR 가운데
for x in bx_: A.rect(x-19, BB, x+19, BU, "MARK")
A.line((1, BU), (LF-1, BU), "MARK")
for a, b in zip([0]+bx_, bx_+[LF]): A.dh((a, D), (b, D), 240)
A.dv((0, 0), (0, BU), 33); A.ld((bx_[1]+60, BU), 62, 34, 1, "마킹선: #29 위 레일 밑면, 네모는 #15 BAR 38 × 6 (양쪽 벽 안쪽 면)")
A.ld((LF-200, DRY+9), 107, 22, 0, "드레인 장공 폭 18, 중심 거리 300 (한쪽 면만)*")
B = V(S, 364, 218, k); B.poly(strip(SEC_STR)); B.line((0, -20), (0, D+25), "CENTER")
B.dh((-W/2, 0), (W/2, 0), 204); B.dv((W/2, 0), (W/2, D), 385); B.dh((-W/2, D), (-W/2+T+FL, D), 238); B.dh((-W/2+T+FL, D), (W/2-T-FL, D), 245)
S.LY("TEXT"); S.TX((42, 247), 2.4, "TAIL 쪽", 0); S.TX((325, 247), 2.4, "하곡 쪽", 2)

cell(S, 14, 118, 212, 194, 2, "SLOPE FRAME", "SS400 2.3t / 1EA (일체 절곡)")
A = V(S, 28, 141, k); A.rect(0, 0, LS, D+NK); A.line((0, D), (LS, D)); A.line((0, D-T), (LS, D-T), "HIDDEN"); A.line((0, T), (LS, T), "HIDDEN")
A.dh((0, 0), (LS, 0), 125)
LGC = 151.0/math.cos(rad(60))                    # LEG 위 끝 240, 경사면에 닿는 길이
for x in (240, 240+LGC): A.line((x, -10), (x, D), "PHANTOM")
A.dh((0, 0), (240, 0), 133); A.dh((240, 0), (240+LGC, 0), 133)
for x in (100, LS-100): A.rect(x-19, BB, x+19, BU, "MARK")
A.line((1, BU), (LS-1, BU), "MARK")
for a, b in ((0, 100), (100, LS-100), (LS-100, LS)): A.dh((a, D+NK), (b, D+NK), 164)
A.dv((0, 0), (0, BU), 21); A.ld((420, BU), 60, 34, 1, "마킹선: #291 밑면, #15 BAR (안쪽)")
S.LY("TEXT"); S.TX((A(240+LGC/2, 0)[0], 146), 2.2, "LEG 용접 자리 (밑면)", 1); S.TX((28, 172.5), 2.4, "상곡(HEAD) 쪽", 0)
B = V(S, 172, 141, k); B.poly(strip(SEC_SLP)); B.line((0, -20), (0, D+NK+25), "CENTER")
B.dh((-W/2, 0), (W/2, 0), 127); B.dv((W/2, 0), (W/2, D), 193); B.dv((W/2, D), (W/2-T-FL+LIP, D+NK), 193); B.dv((W/2, 0), (W/2-T-FL+LIP, D+NK), 201)
B.dh((-W/2+T+FL, D+NK), (W/2-T-FL, D+NK), 166); B.dh((-CW/2, D+NK), (CW/2, D+NK), 173)

cell(S, 214, 54, 406, 194, 13, "TOP COVER", "SS400 2.3t / 1EA (절곡품, 치수는 안쪽 기준)")
A = V(S, 262, 70, k)
q0 = (0, 0); q1 = (CV3, 0); q2 = (q1[0]+CV2*U[0], CV2*U[1]); q3 = (q2[0]+CV1, q2[1])
A.poly(strip([(0, h), (q1[0]-h*math.tan(rad(30)), h), (q2[0]-h*math.tan(rad(30)), q2[1]+h), (q3[0], q2[1]+h)], T, 4.5))
A.ld((CV3/2, T), 110, 12, 0, "%.1f" % CV3); A.dh(q2, q3, 170); A.da(q2, q1, 9)
S.LY("TEXT")
A.ld((q1[0]+2, 2), -15, 14, 1, "120%%d"); A.ld((q2[0]-2, q2[1]+2), 200, 14, 0, "120%%d")
S.LY("TEXT"); S.TX((227, 180), 2.4, "폭 %.1f / 볼트 구멍 %d-%%%%c6 (좌우 %d곳씩)" % (CW, 2*len(CVH), len(CVH)), 0)
for x, y in CVH:                                    # 구멍 자리 (옆에서 10)
    a = rad(60) if CV3 < x < CV3+CV2 else rad(90); f = 1 if a < 1.2 else 0
    if x < CV3: p = (x, 0); n_ = (0, 1)
    elif f: p = (q1[0]+(x-CV3)*U[0], q1[1]+(x-CV3)*U[1]); n_ = N
    else: p = (q2[0]+x-CV3-CV2, q2[1]); n_ = (0, 1)
    A.line((p[0]-14*n_[0], p[1]-14*n_[1]), (p[0]+16*n_[0], p[1]+16*n_[1]), "CENTER")
hx = [q2[0]] + [q2[0]+x-CV3-CV2 for x, y in CVH if x > CV3+CV2] + [q3[0]]
for a, b in zip(hx[1:-1], hx[2:-1]): A.dh((a, q2[1]), (b, q2[1]), 184.5)
sl = lambda t: (q1[0]+t*U[0], q1[1]+t*U[1])
A.dh((CVE, 0), (CV3-CVE, 0), 58); A.da(sl(CVE), sl(CVE+CVP), 9); A.da(sl(CVE+CVP), sl(CVE+5*CVP), 9, "4 × %.1f = %.1f" % (CVP, 4*CVP))
B = V(S, 340, 92, k); B.poly([(0, 0), (240, 0), (240, CW), (0, CW)], False); B.line((-20, CW/2), (255, CW/2), "CENTER"); S.LY("OUTLINE")
for x in (240-CVE,):
    for y in (10, CW-10): S.CIR(B(x, y), 3/k); S.CENTERX(B(x, y), 1.6)
B.dv((240, 0), (240, CW), 384); B.dv((240, CW-10), (240, CW), 377); B.dh((240-CVE, 0), (240, 0), 81)
S.LY("TEXT"); S.TX((340, 128), 2.4, "덮개 HEAD 쪽 끝 (위에서 본 모양)", 0); S.TX((340, 76.5), 2.2, "구멍은 옆에서 10, 끝과 꺾인 곳에서 15.", 0); S.TX((340, 72), 2.2, "몸체 윗날개는 덮개를 대고", 0); S.TX((340, 68), 2.2, "같이 뚫어 M5 볼트로 조립.", 0)
DW, DH = W+4.4, 205.0                            # 앞 문 폭, 높이 (헤드 위 목까지 덮음)
DOOR = [(0, 0), (DW, 0), (DW, DH-NK), (DW/2+CW/2, DH), (DW/2-CW/2, DH), (0, DH-NK)]
cell(S, 216, 125, 258, 176, 26, "HEAD 앞 문*", "SS400 2.3t / 1EA")
A = V(S, 221, 137, k); A.poly(DOOR); A.dh((0, 0), (DW, 0), 130); A.dv((DW, 0), (DW/2+CW/2, DH), 254.5)
A.poly([(DW/2-50, 22), (DW/2+50, 22), (DW/2+50, 32), (DW/2-50, 32)], True, "PHANTOM"); S.LY("TEXT"); S.TX((A(DW/2, 50)), 1.8, "손잡이", 1); S.TX((A(DW/2, DH-14)), 1.8, "경첩", 1)
cell(S, 216, 87, 258, 123, 27, "우레탄판*", "우레탄 5t / 1EA")
A = V(S, 221, 98, k)
A.poly([(120, 0), (0, 0), (0, 100), (120, 100)], False); A.poly([(120, 0), (128, 33), (112, 66), (120, 100)], False, "THIN"); A.poly([(136, 0), (144, 33), (128, 66), (136, 100)], False, "THIN"); A.poly([(136, 0), (216, 0), (216, 100), (136, 100)], False)
A.dh((0, 0), (216, 0), 92, "%.1f" % TOT); A.dv((216, 0), (216, 100), 254.5)

cell(S, 14, 54, 112, 116, 14, "DRAIN CHUTE*", "SS400 2.3t / 1EA")
A = V(S, 30, 74, k); A.rect(0, 0, 330, 55); A.rect(T, T, 330-T, 55, "HIDDEN"); A.dh((0, 0), (330, 0), 66.5); A.dv((0, 0), (0, 55), 25)
A = V(S, 92, 74, k); A.poly([(0, 0), (30, 0), (30, 55), (30-T, 55), (30-T, T), (0, T)]); A.dh((0, 0), (30, 0), 66.5)
S.LY("TEXT"); S.TX((20, 94), 2.2, "위와 프레임 쪽은 뚫림", 0)
cell(S, 114, 64, 212, 116, 15, "연결 BAR", "SS400 FB38 × 6t / 7EA* (용접)")
A = V(S, 124, 88, k); A.rect(0, 0, 209, 38); A.dh((0, 0), (209, 0), 81); A.dv((209, 0), (209, 38), 157); S.LY("TEXT"); S.TX((118, 67.5), 2.2, "직선 4, 경사 2, 헤드 1", 0)
cell(S, 114, 54, 212, 90, 151, "TAIL 연결 BAR", "SS400 FB65 × 6t / 1EA (용접)")
A = V(S, 124, 66, k); A.rect(0, 0, 203, 65); A.dh((0, 0), (203, 0), 59); A.dv((203, 0), (203, 65), 157)



# ================= 2장: 헤드·상곡·하곡·테일 (1:4) =================
k = 4
cell(S, 14, 190, 222, 271, 3, "HEAD PANEL", "SS400 2.3t / 본도 1, 대칭 1")
A = V(S, 56, 207, k); A.poly(HEAD); HEADV = A
A.poly([(CH[0], HTP), (XE, HTP), (XE, HH+NK), (CH[0], HH+NK)]); A.line((CH[0], HH), (XE, HH)); A.line((CH[0], HH+NK-T), (XE, HH+NK-T), "HIDDEN")
A.line((SLC-32, YS), (XE+15, YS), "CENTER"); A.line((XS, YS-34), (XS, YS+34), "CENTER")
A.dh(nu(D-T), (XE, 0), 196); A.dh((XS, YS), (XE, 0), 201.5)
A.dh((CH[0], HH+NK), (XE, HH+NK), 262.5)
A.dv((XE, 0), (XE, YS), 176); A.dv((XE, 0), (XE, HH), 183); A.dv((XE, HH), (XE, HH+NK), 183)
A.ld(arc(CH, RU, 120, 120, 1)[0], 135, 12, 0, "R%.1f" % RU); A.ld((SLC-14, YS+14), 150, 14, 0, "R20 (축 홈, 폭 40)"); A.dh((SLC-SLR, YS), (XE, YS+SLR), A(0, YS+38)[1]); A.da((0, 0), nu(D-T), 8)
S.LY("TEXT"); S.TX(A(-96, 104), 2.2, "끝면 30%%d", 1)
B = V(S, 198, 207, k)
B.poly(strip([(h, 0), (h, HH-h), (T+FL-h, HH-h), (T+FL-h, HH+NK-h), (T+FL-LIP, HH+NK-h)]))
B.dh((0, 0), (T+FL, HH), 262.5)
S.LY("TEXT")

cell(S, 224, 190, 406, 271, 4, "HEAD BOTTOM PLATE", "SS400 2.3t / 1EA (절곡품)")
R4 = RU+T-D
A = V(S, 236, 208, k); A.poly(BPSEC); A.da(BPO[0], BPO[1], 4); A.da(BPO[1], BPO[2], 4); A.dh(BP[0], BP[2], 197); A.dh(BP[0], BP[1], 202.5); A.dv((BP[2][0], BP[2][1]), BPO[1], 316)
S.LY("TEXT"); S.TX((A(BP[1][0]+6, 26)), 2.4, "%.1f%%%%d" % BPB, 0); S.TX((A(BP[1][0]+6, 10)), 2.2, "안쪽 R2.3", 0); S.TX((A(6, -30)), 2.0, "경사 쪽", 0); S.TX((A(BP[2][0]-6, -30)), 2.0, "HEAD 쪽", 2)
TEE, t0_ = teeth(); td = max(q[1] for q in TEE if 30 < q[0] < WI-30 and q[1] < 60)
B = V(S, 328, 206, 6); B.poly(TEE); B.line((0, BP2-.85), (WI, BP2-.85), "HIDDEN")
B.dh((0, BPF), (WI, BPF), 258.5); B.dv((WI, 0), (WI, BPF), 384); B.dv((WI, 0), (WI, BP2-.85), 375); B.dh((t0_, td), (t0_+125, td), 193, "5 × 25 = 125"); B.dh((0, 0), (t0_, td), 199)
S.LY("TEXT"); S.TX((B(WI/2, BP2+60)), 2.4, "펼친 모양 (1:6)", 1); S.TX((B(WI/2, BP2+12)), 2.2, "꺾는 선", 1); S.TX((B(WI/2, 90)), 2.2, "톱니 깊이 %.0f, R2" % td, 1)

cell(S, 14, 118, 110, 188, 5, "상곡 SKIRT 하단", "SS400 2.3t / 2EA (롤 벤딩)")
def rolled(ox, oy, R, up):
    A = V(S, ox, oy, k); a0, a1 = (150, 90) if up else (-90, -30)
    e = arc((0, 0), R+h, a0, a1); A.poly([q for q in LineString(e).buffer(h, cap_style=2, join_style=1).exterior.coords][:-1])
    m = arc((0, 0), R, sum((a0, a1))/2, 0, 1)[0]
    A.ld(m, -60 if up else 120, 12, 1 if up else 0, "안쪽 R%.1f" % R)
    return A
A = rolled(82, 107, RU, True)
S.LY("TEXT"); S.TX((60, 131), 2.4, "60%%%%d / 폭 %.1f" % (T+FL), 0); S.TX((60, 126), 2.4, "펼친 길이 약 %.0f" % (math.pi/3*(RU+h)), 0)

cell(S, 112, 118, 222, 188, 6, "상곡 SKIRT", "SS400 2.3t / 본도 1EA, 대칭 1EA (절곡품)")
A = V(S, 150, 124, k); A.poly(SKU)
A.poly([(CH[0], HH+NK-T), (KU[0]+T*math.tan(rad(30)), HH+NK-T), nu(D+NK-T)], False, "HIDDEN")
A.dv((CH[0], HH), (CH[0], HH+NK), 187)
A.dh(nu(D+NK), (CH[0], HH), 129)
A.da(KU, nu(D+NK), 9); A.dv(nu(D), (CH[0], HH+NK), 195); A.ld(arc(CH, RU+T, 118, 118, 1)[0], -60, 9, 1, "R%.1f" % (RU+T))
S.LY("TEXT"); S.TX((188, 126.5), 2.2, "위·경사변 날개 20", 0); S.TX((188, 122.5), 2.2, "(바깥쪽 절곡)", 0)

cell(S, 316, 118, 406, 188, 8, "하곡 BOTTOM PLATE", "SS400 2.3t / 1EA (롤 벤딩)")
A = V(S, 324, 190.5, k)
e = arc((0, 0), RP+h, -90, -30); A.poly([q for q in LineString(e).buffer(h, cap_style=2, join_style=1).exterior.coords][:-1])
A.ld(arc((0, 0), RP, -55, -55, 1)[0], 125, 10, 0, "안쪽 R%.1f" % RP)
S.LY("TEXT"); S.TX((364, 133), 2.4, "60%%%%d / 폭 %.1f" % W, 0); S.TX((364, 128), 2.4, "펼친 길이 약 %.0f" % (math.pi/3*(RP+h)), 0)

cell(S, 14, 54, 78, 116, 9, "하곡 SKIRT 하단", "SS400 2.3t / 2EA (롤 벤딩)")
A = V(S, 26, 114, k); e = arc((0, 0), RB-D+h, -90, -30); A.poly([q for q in LineString(e).buffer(h, cap_style=2, join_style=1).exterior.coords][:-1])
A.ld(arc((0, 0), RB-D, -52, -52, 1)[0], 128, 9, 0, "안쪽 R%.1f" % (RB-D))
S.LY("TEXT"); S.TX((20, 66), 2.4, "60%%%%d / 폭 %.1f" % FL, 0); S.TX((20, 61), 2.4, "펼친 길이 약 %.0f" % (math.pi/3*(RB-D+h)), 0)
cell(S, 80, 54, 146, 116, 10, "하곡 SKIRT", "SS400 2.3t / 본도 1, 대칭 1")
A = V(S, 96, 45, k); A.poly(SKB); A.poly([(0, KB[1]-T), (KB[0]+T*.58, KB[1]-T), (KC[0]+T*.87, KC[1]-T*.5)], False, "HIDDEN")
A.dv((0, D), (0, KB[1]), 92); A.dh((0, D), cb(RB-D, 60), 62.5); A.dh((0, KB[1]), KB, 98.5); A.da(KC, cb(RB-D, 60), 5); A.da(KB, KC, 9); A.dv((0, D), KC, 137)
S.LY("TEXT"); S.TX((84, 57.5), 2.2, "R%.1f / 60%%%%d / 위 두 변 날개 20" % (RB-D), 0)

cell(S, 148, 54, 268, 116, 11, "TAIL FRAME", "SS400 2.3t / 좌우 각 1EA")
A = V(S, 172, 68, k); A.poly(TS)
A.line((32.96, RT+55.16), (LT, RT+32.46), "HIDDEN"); S.CENTERX(A(0, RT), 4)
A.dh((0, T), (LT, T), 61); A.dv((LT, T), (LT, RT+32.46), 200); A.dv((LT, T), (0, 2*RT-T), 207); A.ld(arc((0, RT), RT-T, 232, 232, 1)[0], 20, 3, 1, "R%.1f" % (RT-T)); A.da((33.82, RT+57.3), (LT, D), 6.5, "60")
B = V(S, 232, 68, k); B.poly(strip([(h, T), (h, D-h), (44.2, D-h)], T, 3.3)); B.poly([(0, D-T), (0, 2*RT-T), (T, 2*RT-T), (T, D)], False); B.dh((0, T), (44.2, D-T), 63)
S.LY("TEXT"); S.TX((245, 76), 2.2, "경사변 60만", 0); S.TX((245, 72), 2.2, "안쪽 절곡", 0)

cell(S, 270, 54, 406, 116, 12, "TAIL COVER", "SS400 2.3t / 1EA (롤 + 절곡)")
A = V(S, 292, 68, k); A.poly([q for q in LineString(TC).buffer(h, cap_style=2, join_style=1).exterior.coords][:-1]); S.CENTERX(A(0, RT), 4)
A.dh((0, 0), (LT, 0), 61); A.dv((LT, 0), (9.7, 2*RT), 322); A.ld(arc((0, RT), RT-T, 232, 232, 1)[0], 20, 3, 1, "안쪽 R%.1f" % (RT-T)); S.LY("TEXT"); S.TX((340, 105), 2.2, "위 끝: 평평 9.5 + 꺾임 24.3 (158.1%%d)", 0)
B = V(S, 340, 68, k); B.rect(0, 0, W, 2*RT); B.dh((0, 0), (W, 0), 61)



# ================= 3장: 스커트·레그·전기박스 받침 (1:8) =================
SH_, RS, OL, OR = 50.0, 14.5, 30.0, 20.0        # 스커트 높이, 경사면 올라간 높이, 왼쪽 들어감, 오른쪽 나감 (스케치)
IN = T + FL                                     # 몸체 바깥에서 윗날개 안쪽 끝까지
RZ = 2*RT - D; TL = LT - 10                     # TAIL COVER 가 몸체보다 높은 양, 경사 길이
CUT = RS*TL/RZ
SKL = [(LT, 0), (TOT, 0), (TOT, SH_), (0, SH_), (0, RS), (LT-CUT, RS)]          # 긴 쪽 (원점 TAIL 중심)
SKS = [(LT, 0), (TOT-200, 0), (TOT-200, SH_), (0, SH_), (0, RZ), (10, RZ)]              # 짧은 쪽
PLL = [(IN, 0), (OL, RS), (OL, SH_), (IN, SH_)]             # SKIRT 막음판 (짧은 쪽, 긴 쪽 두 장)
PLR = [(W-IN, 0), (W+OR, RS), (W+OR, SH_), (W-IN, SH_)]
LH, LD = 800.0-310, 151.0; LM = LH - LD*math.tan(rad(60))                          # LEG 높이, 깊이, 꺾임 높이
LEG = [(0, 0), (50, 0), (LD, LM), (0, LH)]
BX0, BW, BR = 14.0, 270.0, 40.0                                                    # 전기박스 BKT 왼쪽 자리, 폭, 오른쪽 내림
BKT = [(BX0+h, 0), (BX0+h, 80-h), (BX0+BW-h, 80-h), (BX0+BW-h, 80-BR), (W-6, h)]
k = 8
def skirt(y1, y2, no, name, pts, L, w, zt):
    cell(S, 14, y1, 406, y2, no, name, "SS400 2.3t / 1EA (절곡품)")
    A = V(S, 34, y1+21, k); A.poly(pts)
    if zt == RS: A.line((LT-CUT, RS), (L, RS))
    else: A.line((LT-RS*TL/RZ, RS), (L, RS))
    A.dh((0, SH_), (L, SH_), y1+6); A.dh((LT, 0), (L, 0), y1+13); A.dh((0, zt), (LT, 0), y1+13)
    fl = LT-CUT if zt == RS else 10
    B = V(S, 366, y1+21, k); q = strip([(0, h), (w-h, RS+h), (w-h, SH_)]) if zt == RS else strip([(0, h), (-w+h, RS+h), (-w+h, SH_)])
    B.poly(q); B.dv((w if zt == RS else -w, 0), (w if zt == RS else -w, SH_), 392); B.dh((0, 0), (w if zt == RS else -w, RS), y1+13)
    S.LY("TEXT"); S.TX((100, y1+31.5), 2.4, "TAIL 쪽 아래 따냄: 끝에서 수평 %.1f + 경사 %.1f, 끝 높이 %.1f" % (fl, LT-fl, SH_-zt), 0); S.TX((A(L, 0)[0]-2, y1+31.5), 2.4, "하곡 쪽", 2)
skirt(228, 271, 16, "TAIL SKIRT (긴 쪽, 몸체 밖으로 20)", SKL, TOT, IN+OR, RS)
skirt(183, 226, 17, "TAIL SKIRT (짧은 쪽, 몸체 안으로 30)", SKS, TOT-200, IN-OL, RZ)
cell(S, 14, 118, 110, 181, 18, "SKIRT 막음판", "SS400 2.3t / 짧은 쪽 1EA, 긴 쪽 1EA")
A = V(S, 44, 136, k); assert HK == SH_; A.poly(PLL); A.poly(PLR); A.poly([(IN, 0), (IN, -14), (W-IN, -14), (W-IN, 0)], False, "PHANTOM"); A.poly([(IN-LIP, HK), (IN-LIP, HK+T), (W-IN+LIP, HK+T), (W-IN+LIP, HK)], True, "PHANTOM")
A.dh((OL, RS), (IN, 0), 127); A.dh((W-IN, 0), (W+OR, RS), 127); A.dh((IN, HK), (W-IN, HK), 150, "(<>)");
A.dv((W+OR, RS), (W+OR, SH_), 82); A.dv((W-IN, 0), (W+OR, SH_), 89)
S.LY("TEXT"); S.TX((A(W/2, 20)), 2.2, "뚫림", 1); S.TX((18, 121), 2.2, "점선: TOP COVER와 몸체 자리. 짧은 쪽 높이는 같음.", 0)
EW, EH = W-OL+OR-2*T, D+SH_-2*RT
cell(S, 14, 54, 65, 116, 19, "TAIL END 막음판", "SS400 2.3t / 1EA")
A = V(S, 20, 78, k); A.rect(0, 0, EW, EH); A.dh((0, 0), (EW, 0), 69); A.dv((EW, 0), (EW, EH), 57)
cell(S, 67, 54, 110, 116, 25, "TAIL 보조 SKIRT*", "SS400 2.3t / 1EA")
A = V(S, 73, 78, k); A.poly([(0, 0), (EW, 0), (EW, 45)] + arc((EW-15, 45), 15, 0, 90, 6)[1:] + arc((15, 45), 15, 90, 180, 6))
for x in (34, EW-34): A.poly(arc((x, 14.5), 4.5, 180, 360, 8) + arc((x, 25.5), 4.5, 0, 180, 8))
A.dh((0, 0), (EW, 0), 64); A.dh((34, 14.5), (EW-34, 14.5), 71); A.dv((EW, 0), (EW-15, 60), 105)
S.LY("TEXT"); S.TX((73, 93), 2.2, "2-장공 9 × 20", 0); S.TX((73, 89), 2.2, "#19 위에 볼트 조립", 0)
cell(S, 112, 54, 208, 181, 20, "LEG", "SS400 3.2t / 1EA (절곡품)")
A = V(S, 128, 74, k); A.poly([(LD-x, y) for x, y in LEG]); A.line((LD-3.2, 0), (LD-3.2, LH-5), "HIDDEN"); A.line((LD-50+3.4, 0), (3.4, LM), "HIDDEN")
A.dh((LD, 0), (LD-50, 0), 66); A.dh((0, LM), (LD, 0), 59.5); A.dv((LD, 0), (LD, LH), 157); A.dv((LD-50, 0), (0, LM), 121)
B = V(S, 172, 74, k); B.rect(0, 0, 200, LH); B.line((3.2, 0), (3.2, LH), "HIDDEN"); B.line((196.8, 0), (196.8, LH), "HIDDEN")
B.poly([(0, 0), (25, 0), (25, LM), (0, LM)]); B.poly([(200, 0), (175, 0), (175, LM), (200, LM)]); B.line((100, -15), (100, LH+15), "CENTER")
B.dh((0, 0), (200, 0), 59.5); B.dh((0, 0), (25, 0), 66)
S.LY("TEXT"); S.TX((117, 163), 2.2, "위 60%%d로 경사에 맞춤", 0)
cell(S, 210, 118, 308, 181, 21, "각파이프", "SS400 100 × 50 × 3.2t / 1EA")
A = V(S, 222, 146, k); A.rect(0, 0, 450, 100); A.dh((0, 0), (450, 0), 138); A.dv((450, 0), (450, 100), 285)
B = V(S, 292, 146, k); B.rect(0, 0, 50, 100); B.rect(3.2, 3.2, 46.8, 96.8); B.dh((0, 0), (50, 0), 138)
S.CENTERX(A(25, 50), 3); S.CENTERX(A(425, 50), 3); A.dh((25, 50), (425, 50), 131); S.LY("TEXT"); S.TX((222, 124), 2.2, "400: 캐스터 볼트 간격 (밑면 2곳, M24)", 0)
cell(S, 210, 54, 256, 116, 22, "각파이프 막음판", "SS400 2.3t / 2EA")
A = V(S, 226, 78, k); A.rect(0, 0, 47, 97); A.dh((0, 0), (47, 0), 69); A.dv((47, 0), (47, 97), 244)
cell(S, 258, 54, 308, 116, 23, "너트 받침", "SS400 6t / 2EA")
A = V(S, 274, 80, k); A.rect(0, 0, 50, 50); circ = A(25, 25); S.LY("OUTLINE"); S.CIR(circ, 13/k); S.CENTERX(circ, 4); A.dh((0, 0), (50, 0), 71); A.dv((50, 0), (50, 50), 290); S.LY("DIM"); S.LDR(A(25, 38), 80, 7, 1, "%%c26")
cell(S, 310, 54, 406, 181, 24, "전기박스 BKT", "SS400 2.3t / 1EA (절곡품)")
A = V(S, 330, 136, k); A.poly(strip(BKT))
A.dh((BX0, 80), (BX0+BW, 80), 153); A.dv((BX0, 0), (BX0, 80), 325); A.dv((BX0+BW, 80-BR), (BX0+BW, 80), 374); A.dh((BX0, 0), (W-6, 0), 128, "<>*")
A.poly([(0, -30), (0, 0), (IN, 0)], False, "PHANTOM"); A.poly([(W, -30), (W, 0), (W-IN, 0)], False, "PHANTOM")
B = V(S, 334, 80, k); B.rect(0, 0, 280, BW); B.dh((0, 0), (280, 0), 71); B.dv((280, 0), (280, BW), 380)
S.LY("TEXT"); S.TX((351.5, 97), 2.4, "위에서 본 모양", 1)



# ================= 4장: 조립도 (1:12) =================
k = 12
S.blk("asm")
OX = top[0] + XE                      # 헤드 끝에서 직선 이음까지
A = V(S, 36, 150, k)
def M(p, at="B"):                     # 부품 좌표 → 조립 좌표 (헤드 왼쪽)
    x, y = p
    if at == "H": x, y = x+top[0], y+top[1]
    if at == "T": x -= TOT
    if at == "S": x, y = x-TOT, y+D
    return (OX - x, YB + y)
def put(pts, at="B", closed=True, lay="OUTLINE"): A.poly([M(q, at) for q in pts], closed, lay)
A.line((-20, 0), (OX+TOT+80, 0), "THIN")
put([(0, 0), (-LF, 0), (-LF, D), (0, D)])
put([o, top, (top[0]+nu(D+NK)[0], top[1]+nu(D+NK)[1]), (o[0]+nu(D+NK)[0], o[1]+nu(D+NK)[1])])
put([(o[0]+nu(D)[0], o[1]+nu(D)[1]), (top[0]+nu(D)[0], top[1]+nu(D)[1])], closed=False)
put(HEAD, "H"); put([(CH[0], HTP), (XE, HTP), (XE, HH+NK), (CH[0], HH+NK)], "H"); put(SKU, "H"); put(PNB); put(SKB)
put(arc(CB, RB, -90, -30), closed=False); put(BPSEC, "H", True, "HIDDEN")
put([(x, y) for x, y in TS], "T"); put(arc((0, RT), RT, 270, 90, 30) + [(10, 2*RT), (LT, D)], "T", False)
hbx, hby = XE-219, CH[1]+RU+T-D+r2-9; put([(hbx-19, hby-6), (hbx+19, hby-6), (hbx+19, hby), (hbx-19, hby)], "H", True, "HIDDEN")
put([(-330, 28), (0, 28), (0, 83), (-330, 83)], lay="HIDDEN")
for x in (-LF+465.5, -LF+965.5, -LF+1465.5, -365):
    put([(x-19, BB), (x+19, BB), (x+19, BU), (x-19, BU)], lay="HIDDEN")
for t in (100, LS-100):
    put([(o[0]+nu(n, t+d)[0], o[1]+nu(n, t+d)[1]) for n, d in ((BB, -19), (BB, 19), (BU, 19), (BU, -19))], lay="HIDDEN")
A.poly([M(q, "T") for q in FBT], True, "HIDDEN")
S.CENTERX(A(*M((XS, YS), "H")), 4)
# 덮개
put([(0, KB[1]), KB, (top[0]+KU[0], top[1]+KU[1]), (top[0]+XE, top[1]+HH+NK), (top[0]+XE, top[1]+HH+NK+T), (top[0]+KU[0]-1.3, top[1]+HH+NK+T), (KB[0]-1.3, KB[1]+T), (0, KB[1]+T)])
# 스커트, 막음판
put(SKL, "S"); put([(0, D), (-T, D), (-T, KB[1]+T), (0, KB[1]+T)]); put([(0, 2*RT), (T, 2*RT), (T, D+SH_), (0, D+SH_)], "T"); put([(-T, D+SH_-30), (0, D+SH_-30), (0, D+SH_+30), (-T, D+SH_+30)], "T")
# 레그, 각파이프, 캐스터
g = (top[0]-120, top[1]-240*U[1]); gx = M(g)[0]
A.poly([(gx+x, 310+y) for x, y in LEG]); A.line((gx+3.2, 312), (gx+3.2, 795), "HIDDEN"); A.rect(gx, 210, gx+50, 310)
u = gx+25; A.rect(u-25, 204, u+25, 210); A.rect(u-12, 128, u+12, 204); A.rect(u-18, 170, u+18, 204); A.rect(u-35, 118, u+35, 128)
S.LY("OUTLINE"); S.CIR(A(u+10, 50), 50/k); S.CIR(A(u+10, 50), 12/k); A.poly([(u-22, 118), (u+2, 42), (u+18, 42), (u+30, 118)], False)
# 전기박스 BKT, 전기박스
put([(XE-BE0, HH), (XE-BE0, HH+80), (XE-BE1, HH+80), (XE-BE1, HH)], "H"); put([(XE-BE0, HH+80), (XE-BE0, HH+200), (XE-BE1, HH+200), (XE-BE1, HH+80)], "H", True, "PHANTOM")
put([(XE, HH+NK+T), (XE+T, HH+NK+T), (XE+T, HH+NK+T-DH), (XE, HH+NK+T-DH)], "H"); put([(0, D+15), (-TOT, D+15), (-TOT, D+115), (0, D+115)], lay="PHANTOM")
def bal(p, at, ang, ln, n): S.BAL(A(*M(p, at)), ang, ln, n)
bal((-1100, 48), "B", 70, 22, 1); bal((o[0]+nu(48, 420)[0], o[1]+nu(48, 420)[1]), "B", 0, 40, 2); bal((XE-60, 40), "H", -100, 16, 3)
bal((BP[1][0]+70, 29), "H", -100, 26, 4); bal(arc(CH, RU+T, 118, 118, 1)[0], "H", 20, 26, 5); bal((60, HH+20), "H", 60, 18, 6)
bal(arc(CB, 200, -60, -60, 1)[0], "B", -165, 22, 7); bal(arc(CB, RB, -45, -45, 1)[0], "B", -120, 13, 8); bal(arc(CB, RB-D, -65, -65, 1)[0], "B", 50, 24, 9); bal((40, D+22), "B", 72, 24, 10)
bal((40, 45), "T", 112, 26, 11); bal((-RT*.94, RT*1.35), "T", 45, 14, 12); bal((o[0]+nu(D+NK+T, 300)[0], o[1]+nu(D+NK+T, 300)[1]), "B", 30, 18, 13)
bal((-LF+965.5, 50), "B", -70, 10, 15)
A.dv((OX-top[0]-XE, 0), M((XS, YS), "H"), 18)
A.dh(M((0, 0)), M((-TOT, 0)), 133); A.dh(M((0, 0)), M((-LF, 0)), 140); A.dv(M((-TOT, 0)), (OX+TOT, 0), A(OX+TOT+120, 0)[0], "(<>)")
A.da(M((top[0]+nu(D+NK)[0], top[1]+nu(D+NK)[1])), M((o[0]+nu(D+NK)[0], o[1]+nu(D+NK)[1])), 8)
assert abs(math.hypot(g[0]-top[0], g[1]-top[1])-240) < .01 and abs(M(g)[1]-800) < .01
A.da(M(g), M(top), 8); A.dv((gx, 0), (gx, 800), A(gx, 0)[0]-13); A.dh(M((XE, HH+80), "H"), M((XE-BE0, HH+80), "H"), 268)
A.dv(M((-1300, D)), M((-1300, D+SH_)), A(OX+1300, 0)[0])
bal((-900, D+30), "B", 60, 14, 16); bal((-1, D+42), "B", 40, 30, 18); bal((1, D+40), "T", 58, 18, 19)
S.BAL(A(gx+60, 560), -168, 24, 20); S.BAL(A(gx+3, 290), 168, 18, 21); S.BAL(A(gx+25, 235), 180, 30, 22); S.BAL(A(gx+3, 207), 188, 17, 23); bal((-130, 32), "B", -60, 7, 14); bal((T, D+SH_+20), "T", 98, 14, 25); bal((XE-100, HH+62), "H", 170, 12, 24); bal((XE+T, 30), "H", 190, 5, 26); bal((-1700, D+100), "B", 60, 11, 27)
S.LY("TEXT"); S.TX((A(*M((XE-(BE0+BE1)/2, HH+140), "H"))), 1.7, "전기박스 (재사용)", 1)
# ----- 레일 단면 1:2 -----
S.VT(16, 122, "프레임 단면과 레일 높이 (1:2.5, 2060 체인)*", 90, 3.4)
B = V(S, 76, 42, 2.5)
B.poly(strip(SEC_STR))
for m in (-1, 1):
    x = lambda d: m*(WI/2-d)
    for R_ in (RA, RBB): B.poly([(x(p), q) for p, q in strip(R_, 3.2, 5.2)], True, "THIN")
    for y, s in ((r1+11.1, -1), (r2+11.1, 1)):
        chain_section(B, m, y, s)
B.rect(-WI/2, BB, WI/2, BU, "HIDDEN"); B.line((0, -8), (0, D+8), "CENTER")
B.poly([(W/2-IN+x, D+y) for x, y in strip([(0, h), (IN+OR-h, RS+h), (IN+OR-h, SH_)])]); B.poly([(-W/2+IN+x, D+y) for x, y in strip([(0, h), (-(IN-OL)+h, RS+h), (-(IN-OL)+h, SH_)])])
B.dh((-SPC/2, r1), (SPC/2, r1), 35); B.dh((-W/2, 0), (W/2, 0), 28); B.dv((-W/2+OL, D), (-W/2+OL, D+SH_), 26)
B.dh((-W/2, D), (-W/2+OL, D+SH_), 105); B.dh((W/2, D), (W/2+OR, D+SH_), 105)
B.dv((W/2, 0), (WI/2-10, r1), 130); B.dv((W/2, 0), (WI/2-10, r2), 137); B.dv((W/2, 0), (WI/2-10, r3), 144); B.dv((W/2, 0), (W/2, D), 151)
# ----- 부품표 -----
Z = lambda t: ("", "[ %s ]" % t, "", "")
allr = [Z("헤드"), ("#3", "HEAD PANEL", "2.3t", "좌우 각1"), ("#4", "HEAD BOTTOM PLATE", "2.3t 톱니", "1"), ("#5", "상곡 SKIRT 하단", "2.3t", "2"), ("#6", "상곡 SKIRT", "2.3t", "좌우 각1"), ("#26", "HEAD 앞 문", "2.3t*", "1"), ("#24", "전기박스 BKT", "2.3t", "1"),
        ("#32A", "HEAD 레일 A (아래)", "6t", "좌우 각1"), ("#32B", "HEAD 레일 B (받침)", "9t", "2"), ("#32C", "HEAD 레일 C (누름)", "12t", "2"), ("#34", "베어링 BKT", "10t", "2"), ("#35", "모터 BKT", "10t", "1"), ("#36", "베어링 카바", "2.3t*", "2"), ("#37", "PC판", "PC 3t*", "각 1"), ("#38", "구동축 (SHAFT)", "S45C %%c25", "1"), ("#39", "스프라켓 2060 8T", "S45C 11.7t*", "2"), ("#40", "KEY 8 × 7 × 80", "구매", "1"),
        Z("경사"), ("#2", "SLOPE FRAME", "2.3t", "1"), ("#281", "경사 아래 레일", "3.2t", "2"), ("#291", "경사 위 레일", "3.2t", "2"), ("#13", "TOP COVER", "2.3t", "1"),
        Z("하곡"), ("#7", "하곡 PANEL", "2.3t", "2"), ("#8", "하곡 BOTTOM PLATE", "2.3t", "1"), ("#9", "하곡 SKIRT 하단", "2.3t", "2"), ("#10", "하곡 SKIRT", "2.3t", "좌우 각1"), ("#31A", "하곡 레일 A (아래)", "16t", "2"), ("#31B", "하곡 레일 B (누름)", "4.5t", "2"), ("#31C", "하곡 레일 C (받침)", "4.5t", "2"), ("#31D", "하곡 레일 D (누름)", "12t", "2"), ("#18", "SKIRT 막음판", "2.3t", "좌우 각1"),
        Z("직선"), ("#1", "STRAIGHT FRAME", "2.3t", "1"), ("#28", "직선 아래 레일", "3.2t", "2"), ("#29", "직선 위 레일", "3.2t", "2"), ("#15", "연결 BAR", "FB38 × 6t", "7*"), ("#33", "부유 방지판", "2.3t*", "3"), ("#14", "DRAIN CHUTE", "2.3t", "1*"), ("#16", "TAIL SKIRT 긴 쪽", "2.3t", "1"), ("#17", "TAIL SKIRT 짧은 쪽", "2.3t", "1"), ("#27", "스커트 우레탄판", "우레탄 5t*", "1"),
        Z("테일"), ("#11", "TAIL FRAME", "2.3t", "좌우 각1"), ("#12", "TAIL COVER", "2.3t", "1"), ("#19", "TAIL END 막음판", "2.3t", "1"), ("#25", "TAIL 보조 SKIRT", "2.3t*", "1"), ("#151", "TAIL 연결 BAR", "FB65 × 6t", "1"), ("#41", "TAIL 가이드1", "16t", "2"), ("#42", "TAIL 가이드2", "16t", "2"), ("#43", "PULLEY 브라켓", "3.2t", "2"), ("#44", "TAIL PULLEY", "S45C %%c47", "2"),
        Z("다리발"), ("#20", "LEG", "3.2t", "1"), ("#21", "각파이프 100 × 50", "3.2t", "1"), ("#22", "각파이프 막음판", "2.3t", "2"), ("#23", "너트 받침", "6t", "2")]
def table(rows, x0, yt, ws, hd, rh=4.4, h=2.1):
    xs = [x0]
    for w in ws: xs.append(xs[-1]+w)
    S.LY("THIN")
    for i in range(len(rows)+2): S.L((x0, yt-i*rh), (xs[-1], yt-i*rh))
    for x in xs: S.L((x, yt), (x, yt-(len(rows)+1)*rh))
    S.LY("TEXT")
    for i, q in enumerate([hd]+rows):
        for j, v in enumerate(q): S.TX(((xs[j]+xs[j+1])/2, yt-i*rh-rh/2), h, v, 1)
hd = ("NO", "품명", "규격", "수량")
NR = -(-len(allr)//3)
for i in range(3): table(allr[i*NR:i*NR+NR], 199+i*69, 278, (8, 28, 17, 15), hd, 3.85, 1.9)
S.VT(272, 126, "구매품", 24, 3.4)
table([("베어링", "UCTM205A", "2"), ("축상 기어드모터", "0.25kW 4P 220/380V 1/244", "1"), ("체인", "RF2060R A2, 약 206링크*", "2열"), ("캐스터", "M24, 바퀴 %%c100*", "2"), ("너트", "M24", "4"), ("베어링 볼트", "M8 × 25*", "8"), ("카바 용접 볼트, 너트, 와셔", "M8 × 20*", "8"), ("PC판 볼트, 너트, 와셔", "M5 × 10*", "8"), ("덮개 볼트, 너트, 와셔", "M5 × 15*", "%d" % (2*len(CVH))), ("회전 방지 볼트, 이중 너트", "M12 × 55*", "1"), ("KEY", "8 × 7 × 80", "1")], 272, 118, (44, 66, 22), ("품명", "규격", "수량"), 4.8, 2.3)
for y, n in ((30, 28), (75, 29)): S.BAL(B(-WI/2+1.6, y), 180, 7, n)



# ================= 5장: 레일, 부유 방지판 (1:8) =================
k = 8
BARS = [465.5, 965.5, 1465.5]                    # TAIL 쪽 끝에서 연결 BAR 중심
def rail(y1, no, name, sec, hgt, base, w, note, slope=False):
    if slope: cell(S, 14, y1, 206, y1+75, no, name, "SS400 3.2t / 800 2EA (절곡품)"); A = V(S, 22, y1+27, k); L_ = LS; B = V(S, 166, y1+22-base/2, 2)
    else: cell(S, 14, y1, 406, y1+42, no, name, "SS400 3.2t / 2300 2EA (절곡품)"); A = V(S, 34, y1+17, k); L_ = LF; B = V(S, 358, y1+15-base/2, 2)
    A.rect(0, 0, L_, hgt); A.dh((0, 0), (L_, 0), y1+(14 if slope else 7)); S.LY("TEXT")
    for i, t_ in enumerate(note): S.TX((18, y1+55-i*5) if slope else (160, y1+37-i*4.8), 2.4, t_, 0)
    B.poly(strip(sec, 3.2, 5.2)); B.dh((0, base), (w, base), y1+(12 if slope else 6.5))
    return B, B(0, 0)[0]
for sl_, n1, n2 in ((False, 28, 29), (True, 281, 291)):
    t1 = ("바닥판 위에 놓고 벽에 용접. 좌우 같음.", "모양과 치수는 수정도면 경사 프레임 단면."); t2 = ("연결 BAR 위에 놓고 벽에 용접, 위 끝은 몸체 윗날개에 붙임.", "롤러가 지나가는 안쪽 틈 23.7이 중요 치수. 좌우 같음.")
    B, x_ = rail(229, n1, "%s 아래 레일" % ("경사" if sl_ else "직선"), RA, r1+22-T, T, RW, t1, sl_)
    B.dv((RW, T), (RW, r1), x_+24); B.dv((0, T), (0, r1+22), x_-8)
    B, x_ = rail(185, n2, "%s 위 레일 (받침과 누름이 한 몸)" % ("경사" if sl_ else "직선"), RBB, D-T-r2+3.2, r2-3.2, RW, t2, sl_)
    B.dv((RW, r2-3.2), (RW, D-T), x_+32); B.dv((RWB, r2), (RW, r3), x_+24); B.dh((0, D-T), (RWB, r2-3.2), B(0, D-T)[1]+6)
view(S, "railsec", 14, 141, 406, 183, "직선 프레임 단면과 레일 높이 (1:3)", 70)
B = V(S, 262, 146, 3); B.poly(strip(SEC_STR)); B.rect(-WI/2, BB, WI/2, BU, "HIDDEN"); B.line((0, -5), (0, D+6), "CENTER")
for m in (-1, 1):
    for R_ in (RA, RBB): B.poly([(m*(WI/2-p), q) for p, q in strip(R_, 3.2, 5.2)], True, "THIN")
    for y in (PL1, PU1): S.LY("PHANTOM"); B.rect(m*SPC/2-6.2, y-11.1, m*SPC/2+6.2, y+11.1, "PHANTOM")
B.dv((W/2, 0), (WI/2-10, r1), 308); B.dv((W/2, 0), (WI/2-10, r2), 315); B.dv((W/2, 0), (WI/2-10, r3), 322); B.dv((W/2, 0), (W/2, D), 329)
S.LY("TEXT")
for i, t_ in enumerate(("높이는 모두 바닥판 밑면에서 잰 값.", "점선은 연결 BAR(#15), 작은 네모는 체인 롤러.", "경사 프레임 단면은 10장.")): S.TX((22, 164-i*5.5), 2.4, t_, 0)
# ----- 헤드·하곡 레일 (사용자 "레일도면", 2026-12-24 14:44). 체인 닿는 면은 어느 구간이나 r1, r2, r3 -----
e0, STK = RU+T-D, 55.0
HRB, HRC, HGAP = 140.0, 330.0, 1.0               # 헤드 레일 B, C 곧은 부분, 하곡 레일이 PANEL 끝에서 짧은 양
HRL = {"A": (e0+r1-6, e0+r1), "B": (e0+r2-9, e0+r2), "C": (e0+r3, RU)}                        # 헤드 (CH 기준 안쪽 R, 바깥 R)
URL = {"A": (RB-r1, RP), "B": (RB-46.5, RB-42.0), "C": (RB-r2, RB-r2+4.5), "D": (RI, RB-r3)}    # 하곡 (CB 기준)
HBX, HBY = XE-219, CH[1]+HRL["B"][0]             # 헤드 연결 BAR 가운데, 윗면
def rr(c, r, a0, a1, ext=0, c3=0, gap=0):
    """둥근 레일 옆모양 (안쪽 R, 바깥 R). ext: 90도 끝에서 곧게 더 가는 길이, gap: 양 끝에서 짧은 양"""
    g = [math.degrees(gap/q) for q in r]; s_ = 1 if a1 > a0 else -1
    out = arc(c, r[1], a0+s_*g[1], a1-s_*g[1], 30); inn = arc(c, r[0], a0+s_*g[0], a1-s_*g[0], 30)
    if ext: out += [(c[0]+ext-c3, c[1]+r[1])] + ([(c[0]+ext, c[1]+r[1]-c3)] if c3 else []); inn += [(c[0]+ext, c[1]+r[0])]
    return out + inn[::-1]
HPL = {"A": rr(CH, HRL["A"], 150, 30), "B": rr(CH, HRL["B"], 150, 90, HRB, 3), "C": rr(CH, HRL["C"], 150, 90, HRC)}
UPL = {q: rr(CB, URL[q], -90, -30, gap=HGAP) for q in URL}
HBAR = [(HBX-19, HBY-6), (HBX+19, HBY-6), (HBX+19, HBY), (HBX-19, HBY)]
from shapely.geometry import Polygon as PG_
DLIM = next(d for d in range(159, 100, -1) if min(PG_(HPL["B"]).distance(Point(XE-d, YS)), PG_(HBAR).distance(Point(XE-d, YS))) > SOD/2+.8)      # 축을 안쪽으로 밀 수 있는 한계
assert HGAP > 0 and abs(HRL["C"][1]-HRL["C"][0]-12) < .01 and abs(HRC-(XE-CH[0])) < .01 and DLIM > 135
assert CH[1]+HRL["C"][0] > YS+PCR+11.1+1 and YS+PCR+11.1 > CH[1]+HRL["B"][1]+20
assert min(PG_(HPL["A"]).distance(PG_(BPSEC)), PG_(HBAR).distance(PG_(HPL["A"]))) > 2
print("상곡 중심 헤드 끝에서 %.1f, 바닥 아래 %.1f / 헤드 BAR %.1f~%.1f / 축 한계 %d / 레일 C-체인 틈 %.1f / 레일 A-BOTTOM %.1f / 레일 B 윗면 %.1f, 체인 밑 %.1f" % (XE-CH[0], -CH[1], HBY-6, HBY, DLIM, CH[1]+HRL["C"][0]-YS-PCR-11.1, PG_(HPL["A"]).distance(PG_(BPSEC)), CH[1]+HRL["B"][1], YS+PCR-11.1))
print("HEAD BOTTOM 폭 %.1f 펼침 %.1f 다리 %.1f/%.1f 각 %.1f" % (WI, BPF, BP1, BP2, BPB))
cell(S, 270, 54, 406, 139, 33, "부유 방지판*", "SS400 2.3t / 3EA (1:6)")
PW = 120.0                                    # 좌우 체인의 핀 머리 사이에 들어가는 폭
assert PW < SPC-2*14.55-5
A = V(S, 290, 91, 6); c = 17.2
A.poly([(0, c), (31, 0), (137, 0), (137, 5), (175, 5), (175, 0), (281, 0), (312, c), (312, PW-c), (281, PW), (175, PW), (175, PW-5), (137, PW-5), (137, PW), (31, PW), (0, PW-c)])
for x in (31, 281): A.line((x, 0), (x, PW), "THIN")
A.dh((0, c), (312, c), 79.5); A.dh((31, 0), (281, 0), 85.5); A.dv((312, c), (312, PW-c), 350); A.dv((281, 0), (281, PW), 358); A.dh((137, PW), (175, PW), 121.5)
B = V(S, 290, 68, 6); B.poly(strip([(0, h), (31, 19.5-h), (281, 19.5-h), (312, h)], T, 4.5)); B.dv((312, 0), (281, 19.5), 349)
S.LY("TEXT"); S.TX((366, 110), 2.2, "양 옆 따냄 5 × 38", 0); S.TX((366, 105), 2.2, "연결 BAR 위에", 0); S.TX((366, 100), 2.2, "올려 용접", 0)



# ================= 6장: 구동부 (1:4) =================
# 베어링 UCTM205A (판매처 치수표): 틀 170 x 102 x 26, 볼트 4-M8 (150 x 82), 스트로크 55, 끝에서 축까지 35
UL, UW, UH, UP, UQ, US = 170.0, 102.0, 26.0, 150.0, 82.0, 35.0
UF0 = -(US+STK/2); UF1 = UF0+UL                   # 틀의 앞뒤 끝 (축 = 조절 가운데, 조절 볼트는 경사 쪽)
BT, BX, BH = 10.0, (UF0-10, UF1+10), UW+20        # BKT 두께, 앞뒤 끝, 높이
SW, SLN = 40.0, 40.0+STK                          # 축 장공
CX_, CFL, CDP, CUP = (BX[0]-7.5, BX[1]+7.5), 20.0, 52.0, 69.0    # 카바 앞뒤 끝, 날개, 깊이, 축 위아래
CHT, CNX = 2*CUP, 40.0                            # 카바 높이, 조절 볼트 자리 홈
SHL = (48.0, 156.7)                               # 축이 몸체 밖으로 나온 길이 (반대쪽, 모터쪽)
PIN, TW, TD, TY = 100.0, 110.0, 54.0, 76.0        # 회전 방지 핀까지, BKT 폭, 나온 길이, 윗면 (축 아래)
RING = BT+2.5+34                                  # 베어링 내륜 바깥 끝
assert XE-XS+CX_[0]-CFL > 0 and CUP < HH-YS and CUP < TY < YS-BT and CDP-T > max(RING, SHL[0]) and CDP+3 < 59
assert SLC <= XS-STK/2 and BH/2+5 < CUP-T and CUP+5 < TY
def slot(c, w, L):                               # 가로 장공 (c 중심, w 폭, L 전체 길이)
    a = (L-w)/2; return arc((c[0]+a, c[1]), w/2, -90, 90, 10)+arc((c[0]-a, c[1]), w/2, 90, 270, 10)
BKO = [(BX[0], -BH/2), (BX[1], -BH/2), (BX[1], BH/2), (BX[0], BH/2), (BX[0], SW/2)] + arc((STK/2, 0), SW/2, 90, -90, 12) + [(BX[0], -SW/2)]   # 스프라켓을 용접한 축이 앞에서 들어가게 앞쪽을 틈
def motor_side(A, lay="OUTLINE"):                # 축상 기어드모터 옆모습, +x = 경사 쪽 (참고도면 크기)
    A.rect(-60, -60, 60, 84, lay); A.S.LY(lay); A.S.CIR(A(0, 0), 57/A.k); A.S.CIR(A(0, 0), 12.5/A.k)
    A.rect(60, 10, 86, 75, lay); A.rect(86, -60, 135, 84, lay); A.rect(135, -50, 247, 70, lay); A.poly([(247, -50), (304, -50), (314, -40), (314, 60), (304, 70), (247, 70)], False, lay); A.rect(154, 70, 234, 108.7, lay)
    A.poly([(-30, -48), (-14, -PIN-10), (14, -PIN-10), (30, -48)], False, lay); A.S.CIR(A(0, -PIN), 6/A.k)
def drive_end(B):                                # 헤드 쪽에서 본 카바, 모터 (왼쪽 = 모터 쪽)
    for m in (-1, 1):
        x = lambda d: m*(W/2+d)
        B.poly([(x(0), CUP), (x(CDP), CUP), (x(CDP), -CUP), (x(0), -CUP)], False); B.rect(min(x(CDP), x(CDP+3)), -45, max(x(CDP), x(CDP+3)), 45)
    g = -W/2
    B.rect(g-157, -60, g-68, 84, "PHANTOM"); B.rect(g-68, -57, g-59, 57, "PHANTOM"); B.rect(g-181, -20, g-157, 60, "PHANTOM"); B.poly([(g-150, 84), (g-150, 108.7), (g-73, 108.7), (g-73, 84)], False, "PHANTOM")
    B.rect(g-68, -PIN-14, g-62, -57, "PHANTOM"); B.line((g-75, -PIN), (g-TD+18, -PIN), "CENTER")
    B.poly([(g, -TY), (g-TD, -TY), (g-TD, -PIN-20), (g-TD+BT, -PIN-20), (g-TD+BT, -TY-BT), (g, -TY-BT)])
k = 4
view(S, "drv1", 14, 140, 130, 271, "모터 BKT 자리 (1:4)", 60)
class VM(V):                                     # 좌우를 뒤집은 뷰
    def __call__(s, x, y): return V.__call__(s, -x, y)
dy = -YS
A = VM(S, 102, 200, k)                            # 원점 = 축 중심, +x = 경사 쪽 (왼쪽)
motor_side(A, "PHANTOM")
A.poly([(250, dy), (-TW/2+0, dy)], False, "PHANTOM"); A.rect(-TW/2, -PIN-20, TW/2, -TY); A.poly(slot((0, -PIN), 14, 14+STK))
S.CENTERX(A(0, 0), 5)
A.dv((0, 0), (0, -PIN), 124); A.dh((-TW/2, -PIN-20), (0, -PIN), 160); A.dh((0, -PIN), (TW/2, -PIN-20), 160)
A.ld((TW/2-8, -PIN-14), 215, 18, 0, "#35 모터 BKT")
S.LY("TEXT"); S.TX((20, 250), 2.4, "가는 점선: 축상 기어드모터 (구매품)", 0); S.TX((20, 245), 2.4, "HM-TECH 0.25kW, 축 구멍 %%c25", 0)
view(S, "drv2", 132, 140, 248, 271, "베어링 쪽, 카바 뺀 모습 (1:4)", 66)
A = V(S, 180, 200, k)                             # 베어링 쪽
A.poly([(200, dy), (-130, dy), (-130, HTP-YS), (200, HTP-YS)], False, "PHANTOM")
A.poly(BKO); A.rect(UF0, -UW/2, UF1, UW/2, "THIN"); A.rect(UF0+18, -UW/2+20, UF1-18, UW/2-20, "THIN"); A.rect(UF1, -7, UF1+30, 7, "THIN")
S.LY("OUTLINE"); S.CIR(A(0, 0), 12.5/k); S.LY("THIN"); S.CIR(A(0, 0), 26/k); S.LY("PHANTOM")
for m in (-1, 1): S.CIR(A(m*STK/2, 0), 12.5/k)
for x in (UF0+10, UF1-10):
    for y in (-UQ/2, UQ/2): S.LY("OUTLINE"); S.CIR(A(x, y), 4/k)
S.CENTERX(A(0, 0), 5)
A.dh((-STK/2, 0), (STK/2, 0), 168, " "); A.dh((-130, dy), (0, 0), 160); A.dv((200, dy), (0, 0), 238)
S.LY("TEXT"); S.TX((181.2, 170.9), 3.0, "55", 0); A.ld((UF1-30, UW/2), 60, 26, 0, "UCTM205A"); A.ld((BX[0]+10, BH/2), 94, 24, 0, "#34 BKT 10t"); A.ld((UF1+25, -7), -60, 34, 0, "조절 볼트 M14")
S.LY("TEXT"); S.TX((136, 146), 2.2, "카바를 떼고 축을 앞뒤로 조절. 경사 쪽은 HEAD 끝에서 %d까지만." % DLIM, 0)
view(S, "drv3", 250, 140, 406, 271, "헤드 쪽에서 본 조립, 카바는 단면 (1:4)", 90)
B = V(S, 334, 200, k)                             # 원점 = 축 중심, 왼쪽 = 모터 쪽
for m in (-1, 1):
    x = lambda d: m*(W/2+d)
    def bx_(a, b, y, l="OUTLINE"): B.rect(min(x(a), x(b)), -y, max(x(a), x(b)), y, l)
    B.line((x(0), -YS), (x(0), HH-YS)); B.line((x(-T), -YS), (x(-T), HH-YS-T)); B.poly([(x(0), HH-YS), (x(-IN), HH-YS), (x(-IN), HH-YS+NK)], False)
    bx_(0, BT, BH/2); bx_(BT, BT+UH, UW/2, "THIN"); bx_(BT+2.5, RING, 17, "THIN")
    B.line((m*SPC/2, -66), (m*SPC/2, 66), "CENTER"); B.rect(m*SPC/2-3.6, -SOD/2, m*SPC/2+3.6, SOD/2, "THIN")
B.rect(-W/2-SHL[1], -12.5, W/2+SHL[0], 12.5); B.line((-W/2-195, 0), (W/2+80, 0), "CENTER"); drive_end(B)
B.dh((-W/2, -YS), (W/2, -YS), 160); B.dh((-W/2-SHL[1], 0), (-W/2, -YS), 160); B.dh((W/2, -YS), (W/2+SHL[0], 0), 160); B.dh((-SPC/2, 0), (SPC/2, 0), 168); B.dh((-W/2-SHL[1], 0), (W/2+SHL[0], 0), 152)
B.ld((W/2+CDP, 60), 105, 38, 0, "#36 카바, #37 PC판"); B.ld((W/2+5, -BH/2+4), -60, 18, 1, "#34 BKT 10t"); B.ld((-W/2-BT-13, UW/2), 70, 26, 1, "UCTM205A")
S.LY("TEXT"); S.TX((262, 236), 2.4, "축상 모터", 0)

cell(S, 14, 54, 102, 138, 34, "베어링 BKT", "SS400 10t / 2EA (좌우 같음, 몸체에 용접)")
A = V(S, 52, 95, k); A.poly(BKO); S.CENTERX(A(0, 0), 8)
for x in (UF0+10, UF1-10):
    for y in (-UQ/2, UQ/2): S.LY("OUTLINE"); S.CIR(A(x, y), 4/k); S.CENTERX(A(x, y), 2.5)
A.dh((UF0+10, -UQ/2), (0, 0), 74); A.dh((0, 0), (UF1-10, -UQ/2), 74); A.dh((BX[0], -BH/2), (BX[1], -BH/2), 67)
A.dv((UF1-10, -UQ/2), (UF1-10, UQ/2), 88); A.dh((0, 0), (STK/2+SW/2, SW/2), 113.5); A.dv((BX[0], -SW/2), (BX[0], SW/2), 26); A.dv((BX[1], -BH/2), (BX[1], BH/2), 96)
A.ld((UF1-8, UQ/2+3), 80, 9, 1, "4-M8 탭"); A.ld((10, SW/2), 125, 25, 1, "장공 폭 %.0f (앞쪽 터짐)" % SW)
S.LY("TEXT"); S.TX((18, 58), 2.2, "긴 쪽이 경사 쪽. 축이 %.0f 움직이고 앞(HEAD 끝)에서 끼움." % STK, 0)
cell(S, 104, 54, 176, 138, 35, "모터 BKT* (회전 방지)", "SS400 10t / 1EA (모터 쪽)")
HB_ = PIN+20-TY; A = V(S, 136, 101, k); A.rect(-TW/2, 0, TW/2, HB_); A.poly(slot((0, 20), 14, 14+STK)); S.CENTERX(A(0, 20), 4); A.line((-TW/2, HB_-BT), (TW/2, HB_-BT), "HIDDEN")
A.dh((-TW/2, 0), (TW/2, 0), 94); A.dv((TW/2, 0), (TW/2, HB_), 160); A.dv((-TW/2, 0), (0, 20), 115); A.ld((-20, 27), 115, 14, 1, "장공 14 × %.0f" % (14+STK))
A = V(S, 128, 68, k); A.poly([(0, 0), (BT, 0), (BT, HB_-BT), (TD, HB_-BT), (TD, HB_), (0, HB_)]); A.dh((0, 0), (TD, HB_), 62); A.ld((BT, 8), 0, 8, 1, "10t")
S.LY("TEXT"); S.TX((144, 86), 2.2, "이쪽을 몸체에", 0); S.TX((144, 82), 2.2, "용접", 0)
cell(S, 178, 54, 282, 138, 36, "베어링 카바*", "SS400 2.3t / 2EA (좌우 대칭, 위아래 막힘, 볼트 조립)")
A = V(S, 229, 99, k); A.rect(CX_[0], -CUP, CX_[1], CUP); A.rect(CX_[0]-CFL, -CUP, CX_[0], CUP); A.poly([(CX_[1], -CNX/2), (CX_[1]+CFL, -CNX/2), (CX_[1]+CFL, -CUP), (CX_[1], -CUP)]); A.poly([(CX_[1], CNX/2), (CX_[1]+CFL, CNX/2), (CX_[1]+CFL, CUP), (CX_[1], CUP)])
A.rect(-55, -30, 55, 30); A.line((CX_[0], CUP-T), (CX_[1], CUP-T), "HIDDEN"); A.line((CX_[0], T-CUP), (CX_[1], T-CUP), "HIDDEN"); S.LY("OUTLINE")
for x in (-62, 62):
    for y in (-37, 37): S.CIR(A(x, y), 3/k)
S.CENTERX(A(0, 0), 3)
A.dh((CX_[0], -CUP), (0, 0), 77.5); A.dh((0, 0), (CX_[1], -CUP), 77.5); A.dh((CX_[0]-CFL, -CUP), (CX_[1]+CFL, -CUP), 72); A.dh((-55, 30), (55, 30), 119); A.dv((CX_[1]+CFL, -CUP), (CX_[1]+CFL, CUP), 279.5); A.dv((-55, -30), (-55, 30), 238); A.dv((CX_[1]+CFL, -CNX/2), (CX_[1]+CFL, CNX/2), 271.5)
A.ld((62, 37), 95, 12.2, 1, "4-%%c6 (124×74)")
S.LY("OUTLINE")
for x in (CX_[0]-CFL/2, CX_[1]+CFL/2):
    for y in (-50, 50): S.CIR(A(x, y), 4.5/k)
S.LY("TEXT"); S.TX((236, 65), 2.2, "날개 구멍 4-%%c9 (225 × 100)", 1)
B = V(S, 229, 55.5, k); h = T/2; a, b = CX_; B.poly(strip([(a-CFL, h), (a+h, h), (a+h, CDP-h), (b-h, CDP-h), (b-h, h), (b+CFL, h)])); B.dv((b+CFL, 0), (b, CDP), 271.5)
A = V(S, 195, 99, k); A.poly(strip([(0, CUP-h), (-CDP+h, CUP-h), (-CDP+h, 30)])); A.poly(strip([(-CDP+h, -30), (-CDP+h, h-CUP), (0, h-CUP)])); A.line((0, -CUP-12), (0, CUP+12), "PHANTOM")   # 세로 단면
S.LY("TEXT"); S.TX((181, 121), 2.2, "세로 단면", 0); S.TX((181, 77), 2.0, "점선: 몸체", 0)
cell(S, 284, 54, 340, 138, 37, "PC판*", "투명 PC 3t / 2종 각 1EA")
for y0, t_ in ((102, "축 끝 쪽"), (64, "모터 쪽 (축 홈)")):
    A = V(S, 310, y0, k)
    if y0 == 102: A.rect(-70, 0, 70, 90)
    else: A.poly([(-70, 0), (-43, 0)] + arc((-28, 45), 15, 180, 90, 6) + arc((28, 45), 15, 90, 0, 6) + [(43, 0), (70, 0), (70, 90), (-70, 90)])
    S.LY("OUTLINE")
    for x in (-62, 62):
        for y in (8, 82): S.CIR(A(x, y), 3/k)
    S.LY("TEXT"); S.TX((310, y0+(11 if y0 == 102 else 18.5)), 2.0, t_, 1); S.TX((310, y0+(7 if y0 == 102 else 1.8)), 1.8, "4-%%c6 (124 × 74)" if y0 == 102 else "", 1) if y0 == 102 else None; A.dv((70, 0), (70, 90), 334.5)
    A.dh((-70, 0), (70, 0), y0-5.5)
    if y0 == 64: S.TX((310, 70), 1.8, "홈 86 × 60, R15", 1)
S.blk("drvbuy", (342, 54, 406, 138)); S.LY("THIN"); S.RECT(342, 54, 406, 138); S.LY("TEXT"); S.TX((346, 133), 3.2, "구동부 구매품", 0)
for i, (a, b) in enumerate((("베어링 UCTM205A", "2"), ("축상 기어드모터 0.25kW", "1"), ("  4P 220/380V 1/244", ""), ("베어링 볼트 M8 × 25*", "8"), ("카바 용접 볼트 M8 × 20*", "8"), ("  너트, 와셔 M8", "8"), ("PC판 볼트 M5 × 10*", "8"), ("  너트, 와셔 M5", "8"), ("회전 방지 M12 × 55*", "1"), ("  이중 너트, 와셔 M12", "1조"))): S.TX((346, 126-i*5), 2.3, a, 0); S.TX((401, 126-i*5), 2.3, b, 2)
S.TX((346, 70), 2.2, "구동축 #38, 스프라켓 #39,", 0); S.TX((346, 66), 2.2, "KEY #40은 09장에 있음.", 0)



# ================= 체인이 지나가는 길 (핀 중심, 직선 원점 기준) =================
def chain_path():
    H = lambda q: (q[0]+top[0], q[1]+top[1]); c = (XS, YS); RD = e0+PL1
    a = math.degrees(math.atan2(c[1]-CH[1], c[0]-CH[0])) + math.degrees(math.acos((RD+PCR)/math.hypot(c[0]-CH[0], c[1]-CH[1])))
    p = [(-TOT, PL1), (0, PL1)] + arc(CB, RB-PL1, -90, -30, 16) + [H(q) for q in arc(CH, RD, 150, a, 16) + arc(c, PCR, a-180, 90, 24) + arc(CH, e0+PU1, 90, 150, 16)]
    p += arc(CB, RB-PU1, -30, -90, 16) + [(-TOT+x, y) for x, y in TPIN[:-1]]
    return p
CP = chain_path(); CPL = sum(math.dist(a, b) for a, b in zip(CP, CP[1:]+CP[:1])); LINKS = 2*round(CPL/38.1/2)
print("체인 길이 %.0f = %.1f 링크 → %d" % (CPL, CPL/38.1, LINKS))

# ================= 7장: 샤프트·스프라켓 (1:2) =================
STH = 11.7                                       # 스프라켓 두께 (RS60 이 폭)
def sprocket():
    """2060 큰 롤러 (22.23) 8T, 이 골 원호 + 이 옆 원호"""
    from shapely.geometry import Point, Polygon
    dr = 22.23; ri = .505*dr+.069*dr**(1/3); re_ = .12*dr*(NT+2); al = rad(140-90/NT)/2
    g = Point(0, 0).buffer(SOD/2, 64)
    for i in range(NT):
        th = 2*math.pi*i/NT + math.pi/NT; C = (PCR*math.cos(th), PCR*math.sin(th)); left, right = [], []
        for sgn, side in ((1, left), (-1, right)):
            d = th+math.pi+sgn*al; F = (C[0]+(ri+re_)*math.cos(d), C[1]+(ri+re_)*math.sin(d))
            for j in range(26):
                b = d+math.pi-sgn*rad(j*2.4); side.append((F[0]+re_*math.cos(b), F[1]+re_*math.sin(b)))
        bot = [(C[0]+ri*math.cos(th+math.pi+al*(1-2*j/16)), C[1]+ri*math.sin(th+math.pi+al*(1-2*j/16))) for j in range(17)]
        cut = left[::-1] + bot + right; g = g.difference(Polygon(cut).buffer(0))
    if g.geom_type != "Polygon": g = max(g.geoms, key=lambda q: q.area)
    return list(g.exterior.coords)[:-1]
SPR = sprocket()
k = 2
cell(S, 14, 168, 406, 271, 38, "구동축 (HEAD SHAFT)", "S45C %%c25 / 1EA")
SL_ = sum(SHL)+W; b0 = SHL[0]; s1, s2 = b0+W/2-SPC/2, b0+W/2+SPC/2; K1, K0 = SL_-6, SL_-86     # 몸체 면, 스프라켓 중심, 키 홈 (참고도면: 끝에서 6, 길이 80)
assert K0 > b0+W+RING
A = V(S, 62, 218, k)
A.poly([(.5, -12.5), (SL_-.5, -12.5), (SL_, -12), (SL_, 12), (SL_-.5, 12.5), (.5, 12.5), (0, 12), (0, -12)]); A.line((.5, -12.5), (.5, 12.5)); A.line((SL_-.5, -12.5), (SL_-.5, 12.5)); A.line((-12, 0), (SL_+12, 0), "CENTER")
A.poly(slot(((K0+K1)/2, 0), 8, 80))
for x in (b0, b0+T, b0+W-T, b0+W): A.line((x, -44), (x, 44), "PHANTOM")
for x0 in (b0-RING, b0+W+BT+2.5): A.rect(x0, -17, x0+34, 17, "PHANTOM")
for c in (s1, s2):
    A.poly([(c-STH/2, 12.5), (c-STH/2, 44), (c-3, 52), (c+3, 52), (c+STH/2, 44), (c+STH/2, 12.5)], False, "THIN"); A.poly([(c-STH/2, -12.5), (c-STH/2, -44), (c-3, -52), (c+3, -52), (c+STH/2, -44), (c+STH/2, -12.5)], False, "THIN"); A.line((c, -58), (c, 58), "CENTER")
    for m in (-1, 1):
        for y in (-1, 1): A.poly([(c+m*STH/2, y*12.5), (c+m*(STH/2+3), y*12.5), (c+m*STH/2, y*15.5)], True, "OUTLINE")
for x in (s1+36, s2-36): A.poly([(x-2.5, 12.5), (x, 11), (x+2.5, 12.5)], False)      # 드릴 자국 (키 홈에서 90도)
A.dh((0, 0), (s1-STH/2, 0), 186); A.dh((s1-STH/2, 0), (s1+STH/2, 0), 186, "<>*"); A.dh((s1+STH/2, 0), (s2-STH/2, 0), 186); A.dh((s2+STH/2, 0), (K0, 0), 186); A.dh((K0, 0), (K1, 0), 186); A.dh((K1, 0), (SL_, 0), 186)
A.dh((0, 0), (SL_, 0), 172.5); A.dh((s1, 0), (s2, 0), 179)
A.dh((0, 0), (b0, 44), 246); A.dh((b0, 44), (b0+W, 44), 246); A.dh((b0+W, 44), (SL_, 0), 246)
A.dv((0, -12.5), (0, 12.5), 48, "%%c<> h7")
A.ld((s1+STH/2+2, -14), -80, 9, 1, "양쪽 둘레 용접 3 (2곳)"); A.ld((s2-36, 12), 115, 9, 0, "%%c5 드릴 자국 (2곳)"); A.dh((s2-36, 12.5), (s2, 52), 239, "<>*"); A.ld((SL_, 12), 60, 12, 1, "양 끝 C0.5")
S.LY("TEXT"); S.TX((42, 252.5), 2.2, "점선: 몸체 판, 베어링 자리", 0); S.TX((275, 252.5), 2.2, "모터 쪽 (짧은 스커트 쪽)", 0)
B = V(S, 362, 214, 1); a = math.degrees(math.asin(4/12.5)); B.poly(arc((0, 0), 12.5, 90+a, 450-a, 40)+[(4, 8.5), (-4, 8.5)]); S.CENTERX(B(0, 0), 16)
B.dh((-4, 8.5), (4, 8.5), 234); B.dv((0, 12.5), (4, 8.5), 384); B.dv((4, 8.5), (0, -12.5), 391)
S.VT(338, 262, "키 홈 단면 (1:1)", 34, 3.0); S.LY("TEXT"); S.TX((338, 188), 2.2, "#40 KEY 8 × 7 × 80 (양쪽 둥근 것) 1EA", 0); S.TX((338, 184), 2.2, "홈 폭 8 P9*, 깊이 4", 0)

cell(S, 14, 54, 256, 166, 39, "스프라켓 (HEAD SPROCKET)", "S45C 11.7t* / 2EA (허브 없음, 축에 용접)")
A = V(S, 66, 103, 1.5); A.poly(SPR); S.LY("OUTLINE"); S.CIR(A(0, 0), 12.5/1.5); S.LY("CENTER"); S.CIR(A(0, 0), PCR/1.5); S.CENTERX(A(0, 0), 43)
A.ld((12.5*.7, 12.5*.7), 35, 52, 1, "%%c25 H7"); A.ld((PCR*math.cos(rad(-14)), PCR*math.sin(rad(-14))), -20, 9, 1, "피치원 %%%%c%.2f" % (2*PCR)); A.dv((0, -SOD/2), (0, SOD/2), 20, "%%c<>")
A = V(S, 146, 103, 1.5); hw = STH/2; pr = [(-hw, 12.5), (hw, 12.5), (hw, SOD/2-9), (hw-3, SOD/2), (-hw+3, SOD/2), (-hw, SOD/2-9)]
for m in (1, -1): S.LY("OUTLINE"); S.HATCH([[A(x, m*y) for x, y in pr]], .5)
A.line((-hw, -12.5), (-hw, 12.5)); A.line((hw, -12.5), (hw, 12.5)); A.line((-16, 0), (16, 0), "CENTER"); A.dh((-hw, -SOD/2+9), (hw, -SOD/2+9), 58, "<>*"); A.ld((-hw+1.5, SOD/2-4.5), 120, 14, 0, "이 옆 깎기 3 × 9*")
S.LY("TEXT"); S.TX((172, 148), 3.0, "스프라켓 요목표", 0)
rw = [("체인", "RF2060R A2"), ("피치", "38.1"), ("롤러 바깥지름", "22.23"), ("잇수", "%d" % NT), ("피치원 지름", "%.2f" % (2*PCR)), ("이끝원 지름", "%.1f" % SOD), ("이뿌리원 지름", "%.2f" % (2*PCR-22.23)), ("이 폭 (두께)", "%.1f*" % STH), ("이 모양", "S 치형"), ("열처리", "이 끝 고주파*")]
S.LY("THIN")
for i in range(len(rw)+1): S.L((172, 144-i*6), (250, 144-i*6))
for x in (172, 204, 250): S.L((x, 144), (x, 144-len(rw)*6))
S.LY("TEXT")
for i, (a, b) in enumerate(rw): S.TX((174, 141-i*6), 2.4, a, 0); S.TX((227, 141-i*6), 2.4, b, 1)
S.TX((172, 78), 2.2, "표준 치형 규격품을 사서 구멍만", 0); S.TX((172, 74), 2.2, "%%c25로 가공해도 됨.", 0)



# ================= 8장: 다리발 제작도 (1:5) =================
k = 6
S.blk("leg")
S.VT(20, 264, "옆에서 본 모양 (경사 프레임에 붙는 자리)", 92, 3.4); S.VT(146, 264, "HEAD 쪽에서 본 모양", 50, 3.4); S.VT(278, 134, "아래에서 본 각파이프 (1:5)", 60, 3.4)
def caster_side(A, u):
    A.rect(u-25, 204, u+25, 210); A.rect(u-18, 170, u+18, 204); A.rect(u-12, 128, u+12, 170); A.rect(u-35, 118, u+35, 128); S.LY("OUTLINE"); S.CIR(A(u+10, 50), 50/k); S.CIR(A(u+10, 50), 12/k); A.poly([(u-22, 118), (u+2, 42), (u+18, 42), (u+30, 118)], False)
def caster_front(A, c):
    A.rect(c-25, 204, c+25, 210); A.rect(c-18, 170, c+18, 204); A.rect(c-12, 128, c+12, 170); A.rect(c-35, 118, c+35, 128); A.rect(c-16, 0, c+16, 100); A.poly([(c-22, 118), (c-22, 40), (c-16, 40)], False); A.poly([(c+22, 118), (c+22, 40), (c+16, 40)], False); A.line((c, -12), (c, 225), "CENTER")
A = V(S, 66, 64, k); LC = LD/U[0]                # LEG 가 경사 밑면에 닿는 길이
A.line((-90, 0), (330, 0), "THIN"); A.poly([(x, 310+y) for x, y in LEG]); A.line((3.2, 312), (3.2, 793), "HIDDEN"); A.line((50-3.4, 310), (LD-3.4, 310+LM), "HIDDEN")
A.rect(0, 210, 50, 310); A.rect(3.2, 213.2, 46.8, 306.8, "HIDDEN"); caster_side(A, 25)
f = lambda t, n=0: (-t*U[0]+n*U[1], 800+t*U[1]+n*U[0]); t0, t1 = 240.0, 240.0-LS       # 경사 프레임 위 끝, 아래 끝
A.poly([f(t0), f(t1), f(t1, D+NK), f(t0, D+NK)]); A.line(f(t0, D), f(t1, D))
for t in (0, -LC): A.line(f(t), f(t, D+NK), "PHANTOM")
A.da(f(t0, D+NK), f(0, D+NK), 8); A.da(f(0, D+NK), f(-LC, D+NK), 8); A.da(f(-LC, D+NK), f(t1, D+NK), 8); A.da(f(t0, D+NK), f(t1, D+NK), 16)
A.dv((0, 0), (0, 210), 46); A.dv((0, 210), (0, 310), 46); A.dv((0, 310), (0, 800), 46); A.dv((0, 0), (0, 800), 37); A.dh((0, 210), (50, 210), 57)
A.ld((130, 575), -83, 50, 1, "틈새없이 용접 3"); A.ld((25, 310), -33, 30, 1, "둘레 용접 3"); A.ld(f(200, D/2), 155, 14, 0, "#2 경사")
S.LY("TEXT"); S.TX((20, 255), 2.4, "LEG 위 끝을 경사 프레임 위쪽(HEAD 쪽) 끝에서 240 자리에 맞춤", 0)
for p, a_, l_, n in (((20, 600), 200, 9, 20), ((40, 260), -40, 24, 21), ((25, 207), -50, 27, 23)): S.BAL(A(*p), a_, l_, n)
A = V(S, 196, 64, k); yt, yb = f(t0)[1], f(t1)[1]
A.line((-300, 0), (300, 0), "THIN"); A.rect(-100, 310, 100, 800); A.poly([(-W/2, yb), (-W/2, yt), (W/2, yt), (W/2, yb)], False); A.line((-W/2, yb), (-100, yb)); A.line((100, yb), (W/2, yb))
for m in (-1, 1): A.line((m*96.8, 310), (m*96.8, 800), "HIDDEN"); A.line((m*75, 310), (m*75, 310+LM), "HIDDEN"); A.line((m*75, 310+LM), (m*100, 310+LM), "HIDDEN"); caster_front(A, m*200); A.rect(min(m*225, m*(225+T)), 211.5, max(m*225, m*(225+T)), 308.5)
A.rect(-225, 210, 225, 310); A.line((0, -12), (0, yt-20), "CENTER")
A.dh((-100, 800), (100, 800), 205); A.dh((-W/2, yt), (W/2, yt), 242); A.dh((-225, 310), (-100, 310), 124); A.dh((100, 310), (225, 310), 124); A.dh((-200, 0), (200, 0), 57.5); A.dh((-225, 210), (225, 210), 51)
A.dv((W/2, yt), (100, 800), 224); S.LY("TEXT"); S.TX((230, 205), 2.2, "LEG는 프레임 폭", 0); S.TX((230, 201), 2.2, "가운데 (양쪽 7.5)", 0)
A.ld((100, 700), 20, 14, 1, "틈새없이 용접 3"); A.ld((225+T, 230), -30, 9, 1, "둘레 용접"); S.BAL(A(225+T, 290), 60, 14, 22); S.BAL(A(60, 600), 20, 24, 20)
A = V(S, 334, 98, 5)
A.rect(-225, 0, 225, 50); A.rect(-225, 3.2, 225, 46.8, "HIDDEN"); A.line((0, -15), (0, 65), "CENTER")
for m in (-1, 1): A.rect(min(m*225, m*175), 0, max(m*225, m*175), 50); S.LY("OUTLINE"); S.CIR(A(m*200, 25), 13/5); S.CENTERX(A(m*200, 25), 4); A.rect(min(m*225, m*(225+T)), 1.5, max(m*225, m*(225+T)), 48.5)
A.dh((-200, 25), (200, 25), 88); A.dh((-225, 0), (-200, 25), 88); A.dh((200, 25), (225, 0), 88); A.dh((-225, 0), (225, 0), 81); A.dv((225, 0), (225, 50), 395); A.dv((225, 0), (200, 25), 386); A.dh((-225, 50), (-175, 50), 113)
A.ld((200, 38), 110, 13, 0, "%%c26 같이 뚫고 M24 너트 용접")
S.LY("THIN"); S.RECT(278, 212, 406, 271); S.LY("TEXT"); S.TX((282, 265), 3.2, "부품과 구매품", 0)
rw = [("NO", "품명", "규격", "수량"), ("#20", "LEG", "3.2t 절곡", "1"), ("#21", "각파이프", "100 × 50 × 3.2t, 450", "1"), ("#22", "각파이프 막음판", "2.3t, 47 × 97", "2"), ("#23", "너트 받침", "6t, 50 × 50", "2"), ("-", "너트 M24", "구매", "4"), ("-", "캐스터 M24", "바퀴 %%c100, 브레이크*", "2")]
S.LY("THIN")
for i in range(len(rw)+1): S.L((282, 260-i*6), (402, 260-i*6))
for x in (282, 292, 326, 388, 402): S.L((x, 260), (x, 260-len(rw)*6))
S.LY("TEXT")
for i, q in enumerate(rw):
    for x, v in zip((287, 309, 357, 395), q): S.TX((x, 257-i*6), 2.4, v, 1)



# ================= 9장: 조립 상세도 (1:5) =================
k = 5
view(S, "headin", 14, 136, 208, 271, "헤드 안쪽 조립 (1:5)", 50)
A = VM(S, 134, 176, k)                            # HEAD 원점, +x = 헤드 끝 (왼쪽)
sq = lambda n, t: nu(n, t)
A.poly([sq(0, -170), (0, 0), (XE-20, 0)] + arc((XE-20, 20), 20, -90, 0, 6) + [(XE, HH), (CH[0], HH)] + arc(CH, RU+T, 90, 150, 16) + [sq(D, -170)], False)
A.poly([sq(D+NK, -170), KU, (XE, HH+NK), (XE, HH)], False); A.line(sq(0, 0), sq(D+NK, 0), "THIN")
A.poly(BPSEC); A.poly(HBAR)
for q in "ABC": A.poly(HPL[q], True, "THIN")
for y1_, y2_ in ((r1-3.2, r1), (r2-3.2, r2), (r3, r3+3.2)): A.poly([sq(y1_, 0), sq(y1_, -160), sq(y2_, -160), sq(y2_, 0)], True, "THIN")
A.poly([(XS+x, YS+y) for x, y in SPR], True); S.LY("OUTLINE"); S.CIR(A(XS, YS), 12.5/k)
A.poly([(XS-x, YS+y) for x, y in BKO], True, "HIDDEN")
hp = [(x-top[0], y-top[1]) for x, y in CP]; ii = [i for i, (x, y) in enumerate(hp) if x > nu(PL1, -10)[0]-1 and y > -30]
A.poly([sq(PL1, -165)] + [hp[i] for i in ii] + [sq(PU1, -165)], False, "CENTER")
A.poly([(XE, HH+NK+T), (XE+T, HH+NK+T), (XE+T, HH+NK+T-DH), (XE, HH+NK+T-DH)])
A.poly([sq(D+NK, -170), KU, (XE, HH+NK), (XE, HH+NK+T), (KU[0]-1.3, HH+NK+T), sq(D+NK+T, -170)], False)
for x in (CV1-CVE, CV1-BE1-15, CVE): A.line((KU[0]+x, HH+NK-12), (KU[0]+x, HH+NK+14), "CENTER")
A.dh((XS, YS), (XE, 0), 164); A.dv((XE, 0), (XS, YS), 26); A.dv((XE, HH), (XE, HH+NK), 26)
def lab(p, a_, l_, d, t): A.ld(p, a_, l_, d, t)
ldt(A, (XS+PCR*.5, YS-PCR*.86), (32, 149), 1, "#39 스프라켓 8T"); ldt(A, arc(CH, HRL["A"][0]+3, 138, 138, 1)[0], (129, 167), 0, "#32A 레일 A"); lab(arc(CH, e0+r2, 125, 125, 1)[0], 20, 34, 1, "#32B 레일 B"); lab(arc(CH, e0+r3+3.2, 110, 110, 1)[0], 38, 30, 1, "#32C 레일 C"); ldt(A, (BP[1][0]+100, 12.5), (92, 152), 1, "#4 BOTTOM"); A.dh(BPO[2], (XE, 0), 157); lab((XE+T, 165), 120, 34, 1, "#26 앞 문"); lab((XE-40, HH+NK+T), 100, 10, 1, "#13 덮개, M5 볼트")
S.LY("TEXT"); S.TX((18, 143), 2.3, "점선은 바깥에 용접한 베어링 BKT(#34). 일점쇄선은 체인이 지나가는 길.", 0)

view(S, "tailin", 210, 136, 406, 271, "테일 안쪽 조립 (1:5)", 50)
def tail_in(A, lay="THIN"):                       # TAIL 안쪽: 41 가이드1, 42 가이드2, 43 브라켓, 44 PULLEY
    A.poly(P1, True, lay); S.LY(lay); S.CIR(A(0, RT), DKR/A.k); S.LY("HIDDEN"); S.CIR(A(0, RT), HBD/2/A.k)
A = VM(S, 374, 180, k)                            # TAIL 원점, 왼쪽 = 하곡 쪽
A.poly(TS); A.poly([q for q in LineString(TC).buffer(h, cap_style=2, join_style=1).exterior.coords][:-1])
A.poly([(LT, 0), (720, 0)], False); A.poly([(LT, D), (720, D)], False); A.line((LT, 0), (LT, D))
A.poly([(0, 2*RT), (0, D+SH_), (720, D+SH_)], False); A.line((LT, D+RS), (720, D+RS), "THIN"); A.poly([(720, D+15), (0, D+15), (0, D+115), (720, D+115)], False, "PHANTOM")
A.rect(-T, D+SH_-30, 0, D+SH_+30); A.rect(0, 2*RT, T, D+SH_)
for y, t_ in ((r1-3.2, 3.2), (r2-3.2, 3.2), (r3, 3.2)): A.rect(LT, y, 720, y+t_, "THIN")
A.poly(FBT)
for x in BARS[:1]: A.rect(LT+x-19, BB, LT+x+19, BU); A.poly([(LT+x-156, BU), (LT+x-125, BU+19.5), (LT+x+125, BU+19.5), (LT+x+156, BU)], False)
A.poly([(720, PU1)] + TPIN + [(720, PL1)], False, "CENTER"); tail_in(A)
A.dh((0, 0), (LT, 0), 170); A.dh((LT, 0), (LT+BARS[0], BB), 170); A.dv((0, 0), (0, 2*RT), 396); A.dh((LT-65, BB), (LT, BB), 163.5, "65")
lab((LT+330, BU+19.5), 95, 48, 1, "#33 부유 방지판"); lab((LT+BARS[0], BB), -100, 24, 0, "#15 연결 BAR FB38"); lab((LT-30, BB+2), -110, 32, 0, "#151 FB65"); lab((LT+80, D+100), 100, 16, 0, "#27 우레탄판"); lab((LT+560, D+30), 100, 26, 1, "#16 긴 스커트"); lab((-T, D+SH_+20), 75, 18, 0, "#25 보조 스커트"); lab((-RT*.77, RT*.36), -75, 28, 0, "#12 TAIL COVER")
S.LY("TEXT"); S.TX((214, 148), 2.3, "TAIL 가이드, 브라켓, PULLEY(#41~#44)는 16장에 크게 그림.", 0); S.TX((214, 143), 2.3, "부유 방지판은 연결 BAR 위에 올려 용접 (3곳).", 0)

view(S, "slpsec", 14, 54, 134, 134, "경사 프레임 단면 (1:2.5)", 34)
B = V(S, 60, 60.5, 2.5)
B.poly(strip(SEC_SLP)); B.rect(-CW/2, D+NK, CW/2, D+NK+T)
for m in (-1, 1):
    x = lambda d: m*(WI/2-d)
    for R_ in (RA, RBB): B.poly([(x(p), q) for p, q in strip(R_, 3.2, 5.2)], True, "THIN")
    for y, s in ((PL1, -1), (PU1, 1)): chain_section(B, m, y, s)
    B.line((m*(CW/2-10), D+NK-14), (m*(CW/2-10), D+NK+14), "CENTER")
B.rect(-WI/2, BB, WI/2, BU, "HIDDEN")
B.dh((-CW/2, D+NK), (CW/2, D+NK), 124-3); B.ld((CW/2-10, D+NK+T), 25, 8, 1, "%%c6, M5"); B.ld((W/2-4, r2+12), 10, 3, 1, "#291 위 레일"); B.ld((W/2-4, r1+12), 10, 3, 1, "#281 아래 레일")
# BKT 위치: 모터 쪽 바깥에서 본 모양 (오른쪽 = 헤드 끝)과 헤드 쪽에서 본 모양
view(S, "bktpos", 270, 54, 406, 134, "모터 BKT, 베어링 BKT 위치 (1:5, 모터 쪽)", 78)
A = VM(S, 330, 101, k); xh = XS-XE                # 원점 = 축 중심, +x = 경사 쪽 (왼쪽), xh = 헤드 끝
A.poly([(180, -YS), (xh, -YS), (xh, HH-YS), (180, HH-YS)], False); A.poly(BKO); A.rect(-TW/2, -PIN-20, TW/2, -TY); A.poly(slot((0, -PIN), 14, 14+STK)); A.line((-TW/2, -TY-BT), (TW/2, -TY-BT), "HIDDEN")
S.CENTERX(A(0, 0), 4); A.line((0, -PIN-26), (0, -PIN+16), "CENTER")
A.dh((xh, -YS), (-TW/2, -PIN-20), 71, "%.0f" % (-TW/2-xh)); A.dh((-TW/2, -PIN-20), (0, -PIN-20), 71); A.dh((0, -PIN-20), (TW/2, -PIN-20), 71)
A.dh((xh, -YS), (BX[0], -BH/2), 64.5); A.dh((BX[0], -BH/2), (BX[1], -BH/2), 64.5); A.dh((xh, -YS), (0, 0), 58)
A.ld((BX[1]-8, -20), 165, 2.6, 0, "#34 베어링 BKT"); A.ld((TW/2-4, -PIN-12), 192, 18, 0, "#35 모터 BKT")
B = V(S, 392, 107, 3)                             # 몸체 옆면이 x=0, 모터 쪽이 왼쪽
B.line((0, -YS), (0, 30)); B.line((T, -YS), (T, 30)); B.line((0, -YS), (18, -YS)); B.line((T, -YS+T), (18, -YS+T))
B.rect(-BT, -BH/2, 0, 30); B.poly([(0, -TY), (-TD, -TY), (-TD, -PIN-20), (-TD+BT, -PIN-20), (-TD+BT, -TY-BT), (0, -TY-BT)]); B.line((-TD-12, 0), (22, 0), "CENTER"); B.line((-TD-8, -PIN), (-TD+BT+8, -PIN), "CENTER")
B.dv((-TD, -TY), (0, 0), 367.5); B.dv((-TD, -PIN), (0, 0), 361); B.dv((18, -YS), (18, 0), 403); B.dh((-TD, -PIN-20), (0, -YS), 60)
S.LY("TEXT"); S.TX((384, 120), 2.2, "HEAD 쪽에서 봄 (1:3)", 1)



# ================= 10장: 테일 가공품·레일 (1:2) =================
k = 2
view(S, "tail2", 14, 156, 236, 271, "테일 안쪽 조립 (1:2, 옆판을 떼고 본 모양)", 88)
A = VM(S, 176, 180, k); XB = 235
A.poly(TS); A.poly([q for q in LineString(TC).buffer(h, cap_style=2, join_style=1).exterior.coords][:-1])
for y in (0, D): A.line((LT, y), (XB, y))
for a_, b_ in ((r1-3.2, r1), (r2-3.2, r2), (r3, r3+3.2)): A.line((LT, a_), (XB, a_), "THIN"); A.line((LT, b_), (XB, b_), "THIN")
A.poly(P2[:len(P2)-len(TIN)], False, "HIDDEN"); A.poly(FBT, True, "THIN"); tail_in(A, "OUTLINE")
A.poly([(XB, PU1)] + TPIN + [(XB, PL1)], False, "CENTER")
for a_ in (TGA, TGA+2*math.degrees(math.asin(19.05/TRP)), 270): S.LY("PHANTOM"); S.CIR(A(TRP*math.cos(rad(a_)), RT+TRP*math.sin(rad(a_))), 11.1/k)
S.CENTERX(A(0, RT), 12); A.line((0, -10), (0, 2*RT+10), "CENTER")
S.LY("TEXT"); S.TX((A(0, 0)[0], A(0, 2*RT+17)[1]), 3.6, "A", 1); S.TX((A(0, 0)[0], A(0, -17)[1]-1.5), 3.6, "A", 1)
A.dh((0, 0), (LT, 0), 163); A.dv((0, 0), (0, RT), 212); A.dv((0, 0), (0, 2*RT), 219); A.dv((XB, 0), (XB, r1), 54); A.dv((XB, 0), (XB, r2), 47); A.dv((XB, 0), (XB, r3), 40)
A.ld((-20, RT+45), 70, 25, 1, "#41 가이드1"); A.ld((6, RT-12), -52, 46, 1, "#44 PULLEY"); A.ld((30, T+20), -100, 20, 0, "#43 브라켓"); A.ld((45, RT+38), 108, 26, 0, "#42 가이드2 (뒤)"); A.ld((LT-20, FBT[0][1]+1), -128, 43, 0, "#151 FB65"); A.ld((190, r2-1.6), 100, 40, 0, "#29 위 레일")
view(S, "tailaa", 238, 156, 406, 271, "A-A 단면 (1:1.75)", 40)
B = V(S, 322, 178, 1.75)                           # A-A
B.rect(-W/2, 0, W/2, T); B.rect(-W/2, 2*RT-T, W/2, 2*RT); B.rect(-W/2, T, -WI/2, 2*RT-T); B.rect(WI/2, T, W/2, 2*RT-T)
for m in (-1, 1):
    x = lambda d: m*(WI/2-d); c = m*SPC/2
    bx = lambda a, b, y1, y2, l="OUTLINE": B.rect(min(a, b), y1, max(a, b), y2, l)
    for g in (-1, 1):
        lo, hi = sorted((RT+g*RK, RT+g*RO)); bx(x(P2W), x(P2W+P1W), lo, hi)
        lo, hi = sorted((RT+g*RK, RT+g*RO2)); bx(x(0), x(P2W), lo, hi)
        lo, hi = sorted((RT+g*RK, RT+g*HL/2)); bx(x(0), x(P3T), lo, hi, "THIN")
        chain_section(B, m, RT+g*TRP, g, "PHANTOM")
    BS = [(0, HBD/2), (BL, HBD/2), (BL, DKR-2), (BL+2, DKR), (BL+DKW-2, DKR), (BL+DKW, DKR-2)]
    B.poly([(x(p), RT+q) for p, q in BS] + [(x(p), RT-q) for p, q in BS[::-1]]); B.line((m*(WI/2-34), RT), (m*(W/2+8), RT), "CENTER")
B.line((0, -8), (0, 2*RT+8), "CENTER")
B.dh((-SPC/2, 0), (SPC/2, 0), 169); B.dh((-W/2, 0), (W/2, 0), 161.5); B.dh((WI/2-P2W, 2*RT), (WI/2, 2*RT), 259.5); B.dh((WI/2-P2W-P1W, 2*RT), (WI/2-P2W, 2*RT), 259.5); B.dv((W/2, 0), (W/2, RT), 401)
B.ld((-WI/2+P2W+P1W, 2*RT-10), -20, 20, 1, "#41"); B.ld((-WI/2+P2W-5, 11), -100, 12.5, 0, "#42"); B.ld((-WI/2+P3T, RT-24), 14, 42, 1, "#43"); B.ld((-WI/2+BL+DKW, RT+4), 0, 14, 1, "#44")

cell(S, 14, 54, 124, 154, 41, "TAIL 가이드1", "SS400 16t / 2EA, 1:2")
def tpart(ox, oy, P, dxr, dxs, hr, ro, lb):
    A = VM(S, ox, oy, 2); A.poly(P); S.CENTERX(A(0, RT), 5); y0 = RT-ro
    A.dh((0, y0), (LT, y0), oy-8); A.dv((LT, y0), (LT, r1), dxs) if ro == RO else None; A.dv((LT, r1), (LT, r3), dxs); A.dv((LT, y0), (LT, RT+hr), dxs-7); A.dv((0, y0), (0, RT+ro), dxr); A.dh((-ro, RT), (LT, y0), oy-15)
    A.ld(arc((0, RT), RK, 205, 205, 1)[0], -170, 8, 0, "R48.6"); A.ld(scurve(RS2, 4)[1], -84, 13, 1, "R112.9"); A.ld(arc((0, RT), ro, 125, 125, 1)[0], 60, 6, 1, lb); return A
A = tpart(80, 74, P1, 119, 28, 32.46, RO, "R64.6")
A.ld((50, RT+RO-40.5*.402), 100, 4, 0, "비탈 21.9%%d")
cell(S, 126, 54, 232, 154, 42, "TAIL 가이드2", "SS400 16t / 2EA, 1:2")
A = tpart(190, 74, P2, 226, 140, 24.8, RO2, "R57")
S.LY("TEXT"); S.TX((130, 139), 2.2, "안쪽 면은 #41과 같음. 옆판 쪽에 놓음.", 0)
cell(S, 234, 54, 330, 154, 43, "TAIL PULLEY 브라켓", "SS400 3.2t / 본도 1, 대칭 1 (안쪽 면 마킹) 1:2")
A = VM(S, 292, 78, 2); A.poly(P3); A.poly([(q[0]-(1 if q[0] > LT-.1 else 0), q[1]) for q in FBT], True, "MARK"); S.LY("TEXT"); S.TX((249, 117), 2.0, "마킹: #151 FB65", 0); A.dv((LT, r1), (LT, BB), 244.7); S.LY("OUTLINE"); S.CIR(A(0, RT), HL/4); S.CENTERX(A(0, RT), 11)
A.dh((0, r1), (LT, r1), 76); A.dh((-RK, RT), (LT, r1), 69); A.dv((LT, r1), (LT, r3), 238.7); A.dv((0, r1), (0, RT), 323); A.ld((HL/2*.7, RT-HL/2*.7), -135, 7, 0, "%%c32.1"); A.ld(arc((0, RT), RK, 125, 125, 1)[0], 80, 6, 0, "R48.6"); A.ld(scurve(RS2, 4)[1], 96, 9, 1, "R112.9")
S.LY("TEXT"); S.TX((238, 60), 2.2, "#41, #42 안쪽 면에 맞춰 옆판에 붙임.", 0)
cell(S, 332, 54, 406, 154, 44, "TAIL PULLEY", "S45C / 2EA (선반 가공) 1:1")
A = V(S, 356, 106, 1.0); A.poly(BS + [(p, -q) for p, q in BS[::-1]]); A.line((BL, -DKR+2), (BL, DKR-2), "OUTLINE"); A.line((-5, 0), (BL+DKW+5, 0), "CENTER")
for x in (BL+2, BL+DKW-2): A.line((x, -DKR), (x, DKR), "OUTLINE")
A.dh((0, -HBD/2), (BL, -DKR+2), 76.5); A.dh((BL, -DKR+2), (BL+DKW, -DKR+2), 76.5); A.dh((0, -HBD/2), (BL+DKW, -DKR+2), 69.5); A.dv((0, -HBD/2), (0, HBD/2), 345, "%%c32"); A.dv((BL+DKW, -DKR), (BL+DKW, DKR), 394, "%%c47"); A.ld((BL+1, DKR-1), 120, 8, 0, "C2 (양쪽)")
S.LY("TEXT")
for i, t_ in enumerate(("%%c32 공차 0 / -1, 열처리 HRc53 이상,", "깊이 2.5 이상 (머리 전둘레).")): S.TX((335, 64-i*4.4), 2.2, t_, 0)



# ================= 전기박스 BKT 위치 (1:4) =================
k = 4; view(S, "ebpos", 14, 143, 268, 271, "전기박스 BKT 위치 (1:4)", 46)
A = VM(S, 142, 168, k)                            # 정면도와 같은 방향: 왼쪽 = 헤드 끝
A.poly(HEAD); A.poly([(CH[0], HTP), (XE, HTP), (XE, HH+NK), (CH[0], HH+NK)]); A.poly(SKU); A.poly([(XE, HH+NK+T), (XE+T, HH+NK+T), (XE+T, HH+NK+T-DH), (XE, HH+NK+T-DH)])
A.poly([(XE, HH+NK), KU, (KU[0]-1.3, HH+NK+T), (XE, HH+NK+T)]); S.CENTERX(A(XS, YS), 4)
A.poly([(XE-BE0, HH), (XE-BE0, HH+80), (XE-BE1, HH+80), (XE-BE1, HH)]); A.poly([(XE-BE0, HH+80), (XE-BE0, HH+110), (XE-BE1, HH+110), (XE-BE1, HH+80)], False, "PHANTOM")
A.dh((XE, HH+NK+T), (XE-BE0, HH+80), 246); A.dh((XE-BE0, HH+80), (XE-BE1, HH+80), 246); A.dv((XE, HH), (XE-BE0, HH+80), 25); A.dv((XE, YS), (XE, HH), 25)
A.ld((XE-BE1+20, HH+60), 30, 26, 1, "#24 전기박스 BKT"); S.LY("TEXT"); S.TX((A(XE-(BE0+BE1)/2, HH+95)), 2.2, "전기박스 (재사용)", 1)
B = V(S, 176, 168, k)                             # 헤드 쪽에서 봄, 오른쪽 = 긴 스커트 쪽
B.poly([(0, 0), (0, HH), (IN, HH), (IN, HH+NK), (IN-LIP, HH+NK)], False); B.poly([(W, 0), (W, HH), (W-IN, HH), (W-IN, HH+NK), (W-IN+LIP, HH+NK)], False); B.rect(IN-LIP, HH+NK, W-IN+LIP, HH+NK+T)
B.poly([(x, HH+y) for x, y in strip(BKT)]); B.line((W/2, -10), (W/2, HH+100), "CENTER"); B.line((-10, YS), (W+10, YS), "CENTER")
B.dh((BX0, HH+80), (BX0+BW, HH+80), 246); B.dh((BX0, HH), (0, HH), 222, "<>*"); B.dv((W, HH), (BX0+BW, HH+80), 253); B.dh((0, 0), (W, 0), 160); B.dh((W, 0), (BX0+BW, HH+80-BR), 160)
S.LY("TEXT"); S.TX((176, 153.5), 2.2, "HEAD 쪽에서 봄. 넓게 나간 쪽이 긴 스커트 쪽.", 0); S.TX((22, 153.5), 2.2, "BKT 아래 끝을 몸체 윗면에 용접.", 0)

# ================= 하곡 이음 (1:4) =================
view(S, "hgjoin", 14, 130, 150, 271, "하곡 이음 (1:4)", 34)
A = V(S, 62, 158, k); f_ = lambda n, t: (o[0]+nu(n, t)[0], o[1]+nu(n, t)[1])
A.poly([(-150, 0), (0, 0), (0, D), (-150, D)], False); A.poly(PNB); A.poly(SKB); A.poly([f_(0, 110), f_(0, 0), f_(D+NK, 0), f_(D+NK, 110)], False); A.line(f_(D, 0), f_(D, 110))
A.poly(arc(CB, RB, -90, -30), False); A.poly([(-150, D+SH_), (0, D+SH_), (0, D)], False)
A.poly([(0, KB[1]), KB, f_(D+NK, 110), f_(D+NK+T, 110), (KB[0]-1.3, KB[1]+T), (0, KB[1]+T)], False)
for y1_, y2_ in ((r1-3.2, r1), (r2-3.2, r2), (r3, r3+3.2)):
    for y in (y1_, y2_): A.line((-150, y), (0, y), "THIN"); A.line(f_(y, 0), f_(y, 110), "THIN")
for q in "ABCD": A.poly(UPL[q], True, "THIN")
A.dh((0, 0), o, 150); A.dv((0, 0), o, 143); A.dv((-150, 0), (-150, D), 20); A.dv((-150, D), (-150, D+SH_), 20)
A.ld(arc(CB, 200, -42, -42, 1)[0], -28, 20, 1, "#7"); A.ld(arc(CB, RB, -72, -72, 1)[0], -62, 4.5, 1, "#8"); A.ld((30, D+30), 118, 30, 0, "#10 하곡 SKIRT"); A.ld(arc(CB, RB-D, -50, -50, 1)[0], 96, 48, 0, "#9 SKIRT 하단");
A.ld(f_(D+NK+T, 60), 150, 12, 0, "#13 덮개"); A.ld((0, D+20), 150, 20, 0, "#18 막음판")
S.LY("TEXT"); S.TX(A(-140, 50), 2.2, "#1 직선", 0); S.TX(A(*f_((r1+r2)/2, 70)), 2.2, "#2", 1); S.TX((20, 135), 2.2, "안쪽 가는 선은 레일(#31A~#31D) 자리. 덮개(#13)는 막음판(#18)에서 끝남.", 0)

# ================= 레일 연결도 (1:10, 이음 1:2.5) =================
k = 10; view(S, "railrun", 14, 142, 406, 271, "테일에서 헤드까지 레일 연결 (1:10, 왼쪽이 헤드)", 116)
A = V(S, 36, 158-YB/10, k)
def pt_(pts, at="B", closed=True, lay="OUTLINE"): A.poly([M(q, at) for q in pts], closed, lay)
pt_([(0, 0), (-LF, 0), (-LF, D), (0, D)], lay="THIN"); pt_(PNB, lay="THIN"); pt_([o, top, (top[0]+nu(D)[0], top[1]+nu(D)[1]), (o[0]+nu(D)[0], o[1]+nu(D)[1])], lay="THIN")
pt_(HEAD, "H", lay="THIN"); pt_(TS, "T", lay="THIN"); pt_(arc((0, RT), RT, 270, 90, 30), "T", False, "THIN")
RSEC = ((r1-3.2, r1), (r2-3.2, r2), (r3, r3+3.2))
for a, b in RSEC:
    pt_([(-LF, a), (0, a), (0, b), (-LF, b)]); pt_([(o[0]+nu(n, t)[0], o[1]+nu(n, t)[1]) for n, t in ((a, 0), (a, LS), (b, LS), (b, 0))])
for q in "ABCD": pt_(UPL[q])
for q in "ABC": pt_(HPL[q], "H")
pt_(P1, "T"); pt_(CP, closed=True, lay="CENTER"); pt_([(XS+x, YS+y) for x, y in SPR], "H", lay="THIN")
for n, (x, y), a_, l_, d_ in ((1, (-LF, D), 110, 14, 0), (2, (0, D), 60, 16, 1), (3, (o[0]+nu(D)[0], o[1]+nu(D)[1]), 50, 26, 1), (4, (top[0]+nu(D)[0], top[1]+nu(D)[1]), 8, 20, 1)):
    A.ld(M((x, y)), a_, l_, d_, "이음 %d" % n)
for t_, q, at, a_, l_, d_ in (("테일 가이드 #41, #42", (-RT, RT), "T", 95, 24, 0), ("직선 레일 #28, #29", (-1300, r3+3), "B", 80, 24, 1), ("하곡 레일 #31A, #31B, #31C, #31D", cb(RB-30, 34), "B", -62, 14, 1), ("경사 레일 #281, #291", (o[0]+nu(r1, 430)[0], o[1]+nu(r1, 430)[1]), "B", 190, 20, 0)):
    A.ld(M(q, at), a_, l_, d_, t_)
ldt(A, M(arc(CH, RU-6, 118, 118, 1)[0], "H"), (105, 254), 1, "헤드 레일 #32C (누름)"); ldt(A, M(arc(CH, HRL["B"][1]-4, 125, 125, 1)[0], "H"), (105, 238), 1, "헤드 레일 #32B (받침)"); ldt(A, M(arc(CH, HRL["A"][0]+3, 60, 60, 1)[0], "H"), (24, 213), 1, "헤드 레일 #32A (아래)")
S.LY("TEXT"); S.TX((250, 262), 2.4, "일점쇄선은 체인 핀이 지나가는 길.", 0); S.TX((250, 257), 2.4, "체인이 닿는 면은 모든 이음에서 높이가 같음.", 0)
def joint(i, name, left, right):
    """이음 하나를 바닥판이 수평이 되게 놓고 그림. left/right: (바닥·윗면 선, 레일들) = 용지 왼쪽(헤드 쪽), 오른쪽(테일 쪽)"""
    x0 = 14+i*68; view(S, "jt%d" % (i+1), x0, 54, x0+68, 140, "이음 %d (1:2.5)" % (i+1), 34)
    A = V(S, x0+38, 73, 2.5)
    clip = PG_([(-48, -20), (48, -20), (48, 130), (-48, 130)])
    for side in (left, right):
        for pts, lay in side:
            g = PG_(pts).intersection(clip)
            for q in getattr(g, "geoms", [g]):
                if not q.is_empty: A.poly(list(q.exterior.coords)[:-1], True, lay)
    A.line((0, -8), (0, D+8), "CENTER")
    for y, x in ((r1, 0), (r2, 7), (r3, 14)): A.dv((0, 0), (0, y), x0+18.5-x*.85)
    S.LY("TEXT"); S.TX((x0+4, 125.5), 2.3, name, 0)
    return A, x0
def box(x1, y1, x2, y2): return [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]
def FLAT(m):
    lo, hi = sorted((0, m*60)); return [(box(lo, a, hi, b), l) for a, b, l in ((0, T, "THIN"), (D-T, D, "THIN"))+tuple(q+("OUTLINE",) for q in RSEC)]
def curve(m, rails, c, body):                     # 곡선 쪽: 이음에서 바닥이 수평, 중심이 위(c>0) 또는 아래(c<0)
    out = []
    for lo, hi, lay, gap in body+[(a, b, "OUTLINE", g) for a, b, g in rails]:
        r = sorted((abs(c-lo), abs(c-hi))); s_ = -90 if c > 0 else 90; e_ = s_+(25*m if c > 0 else -25*m)
        out.append((rr((0, c), r, s_, e_, gap=gap), lay))
    return out
UH = [(RB-b, RB-a, HGAP) for a, b in URL.values()]; HH_ = [(a-e0, b-e0, 0) for a, b in HRL.values()]
UB = [(0, T, "THIN", 0), (D, D+T, "THIN", 0)]; HB1 = [(0, T, "THIN", 0), (D-T, D, "THIN", 0)]
TL_ = [([(x-LT, y) for x, y in P1], "OUTLINE"), ([(x-LT, y) for x, y in TS], "THIN")]
TR_ = [([(-x, y) for x, y in q], l) for q, l in TL_]
A, x0 = joint(0, "직선 | 테일", FLAT(-1), TR_); ldt(A, (12, 8), (50, 63), 1, "#41, #42")
A, x0 = joint(1, "하곡 | 직선", curve(-1, UH, RB, UB), FLAT(1)); A.ld((-.5, 27), 8, 9, 1, "틈 1")
A, x0 = joint(2, "경사 | 하곡", FLAT(-1), curve(1, UH, RB, UB)); A.ld((.5, 27), 8, 9, 1, "틈 1")
A, x0 = joint(3, "헤드 | 경사", curve(-1, HH_, -e0, HB1), FLAT(1))
S.blk("railtab", (288, 54, 406, 140)); S.LY("TEXT"); S.TX((290, 136), 3.2, "구간별 레일 두께 × 폭", 0)
table([("테일", "16 + 16 = 32", "PULLEY가 받음", "16 + 16 = 32"), ("직선", "3.2 × 32", "3.2 × 29", "3.2 × 32"), ("하곡", "16 × 32", "4.5 × 29", "12 × 32"), ("경사", "3.2 × 32", "3.2 × 29", "3.2 × 32"), ("헤드", "6 × 32", "9 × 29", "12 × 32")], 290, 131, (16, 34, 32, 32), ("구간", "아래 (18.3)", "받침 (63.8)", "누름 (87.5)"), 5.6, 2.2)
S.LY("TEXT")
for i, t_ in enumerate(("괄호는 바닥판 밑면에서 체인 닿는 면까지 높이.", "하곡에는 되돌아가는 체인을 누르는", "4.5 × 29 레일 #31B가 하나 더 있음 (높이 42).", "하곡 레일은 PANEL 끝에서 1씩 짧게.", "헤드 레일 A는 헤드 끝 쪽 130에서 폭 32가 20으로.")): S.TX((290, 92-i*4.8), 2.2, t_, 0)

# ================= 헤드 레일 부착·마킹 (1:4) =================
k = 4
def legend(x, y, face):
    S.LY("MARK"); S.L((x, y), (x+16, y)); S.LY("TEXT"); S.TX((x+18, y), 2.4, "마킹선 (절단 아님)", 0); S.TX((x, y-5), 2.4, face, 0)
def hpanel(A, lay="OUTLINE"):
    A.poly(HEAD, True, lay); A.poly([(CH[0], HTP), (XE, HTP), (XE, HH+NK), (CH[0], HH+NK)], True, lay)
def inside(pts, g):                               # 판 안에 들어가는 마킹선만
    q = LineString(pts).intersection(g); return [list(z.coords) for z in getattr(q, "geoms", [q]) if not z.is_empty and z.length > 3]
HG = PG_(HEAD).buffer(-1)
HMK = [arc(CH, HRL["B"][1], 149.7, 90, 30)+[(CH[0]+HRB-3, HBY+9), (CH[0]+HRB, HBY+6), (CH[0]+HRB, HBY)], arc(CH, HRL["A"][1], 149.6, 30, 40)+[arc(CH, HRL["A"][0], 30, 30, 1)[0]], HBAR+HBAR[:1]]
for q in inside(BPSEC+BPSEC[:1], HG): HMK.append(q)
def hmark(A, dims=True):
    for q in HMK: A.poly(q, False, "MARK")
    for c_, r_, a_ in ((CH, HRL["B"][1], 100), (CH, HRL["B"][1], 140), (CH, HRL["A"][1], 140), (CH, HRL["A"][1], 60)):     # 두께가 놓이는 쪽 표시
        a, b = arc(c_, r_, a_, a_, 1)[0], arc(c_, r_-6, a_-1.2, a_-1.2, 1)[0]; A.line(a, b, "MARK")
AEND = arc(CH, HRL["A"][1], 30, 30, 1)[0]
S.cur = S.B["c3"]; hmark(HEADV); S.LY("TEXT"); S.TX((173, 193.5), 2.2, "안쪽 면 마킹 치수는 07장", 0)      # 부품도에도 같은 마킹선
view(S, "hattach", 14, 164, 208, 271, "레일 부착 (1:4, 긴 스커트 쪽 판을 안쪽에서 봄)", 104)
A = V(S, 52, 185, k); hpanel(A, "THIN")
for q in "ABC": A.poly(HPL[q])
A.poly(HBAR); A.poly(BPSEC, True, "HIDDEN"); S.CENTERX(A(XS, YS), 4)
ldt(A, arc(CH, RU-6, 128, 128, 1)[0], (24, 240), 1, "#32C (윗면에 붙임)"); ldt(A, (CH[0]+45, HBY+4), A(290, 50), 1, "#32B"); ldt(A, (HBX+5, HBY-4), A(290, 24), 1, "#15 BAR"); ldt(A, arc(CH, HRL["A"][0]+3, 40, 40, 1)[0], A(230, -28), 1, "#32A"); ldt(A, (BP[1][0]-50, 38), A(10, -28), 1, "#4 BOTTOM")
A.dh((CH[0], CH[1]+HRL["B"][1]), (CH[0]+HRB, CH[1]+HRL["B"][1]), 245); A.dh((CH[0], HTP), (XE, HTP), 252)
def markview(key, y1, title, cls, ox, right, num_=True):
    S.blk(key, right); S.LY("THIN"); S.RECT(*right); S.VT(right[0]+4 if cls is V else right[2]-60, right[3]-7, title, 56, 3.4); A = cls(S, ox, y1, k); hpanel(A); hmark(A); s_ = -1 if cls is VM else 1
    S.CENTERX(A(XS, YS), 3); yt = y1+HTP/k
    A.dh((XE, HBY), (HBX+19, HBY), yt+17); A.dh((HBX+19, HBY), (HBX-19, HBY), yt+17)
    A.dh((XE, HBY+6), (CH[0]+HRB, HBY+6), yt+25); A.dh((CH[0]+HRB, HBY+6), (CH[0], CH[1]+HRL["B"][1]), yt+25)
    xe = A(XE, 0)[0]
    A.dv((XE, 0), (HBX+19, HBY-6), xe+s_*7); A.dv((XE, 0), (CH[0]+HRB, HBY+9), xe+s_*14)
    A.dv((XE, 0), AEND, xe+s_*21); A.dh((XE, 0), AEND, y1-6)
    off = 7 if s_ > 0 else -7
    A.da((0, 0), nu(r2), off*1.4)
    ldt(A, arc(CH, HRL["B"][1], 128, 128, 1)[0], A(-52, 172), 0 if s_ > 0 else 1, "R%.1f" % HRL["B"][1]); ldt(A, arc(CH, HRL["A"][1], 48, 48, 1)[0], A(300, 40), 1 if s_ > 0 else 0, "R%.1f" % HRL["A"][1])
    S.LY("TEXT")
    return A
A = markview("hmkL", 188, "101 마킹 본도 (긴 스커트 쪽)", V, 254, (210, 164, 406, 271))
A = markview("hmkR", 78, "101 마킹 대칭 (모터 쪽)", VM, 164, (14, 54, 208, 162))
view(S, "hsec", 210, 54, 312, 162, "경사 쪽 끝 단면 (1:1.5)", 56)
def wallsec(B, body, rails, x0=0):                # 벽 안쪽 면 x=0, 안쪽이 +x
    for q in body: B.poly(q, False)
    for a, b, w, t_, c3 in rails:
        p = [(0, a), (w, a), (w, b), (0, b)]
        if c3 == 1: p = [(0, a), (w, a), (w, b-3), (w-3, b), (0, b)]
        if c3 == -1: p = [(0, a), (w-3, a), (w, a+3), (w, b), (0, b)]
        B.poly(p)
B = V(S, 246, 64, 1.5)
wallsec(B, [[(0, 0), (-T, 0), (-T, D), (FL, D), (FL, D-T), (0, D-T), (0, 0)]], [(a-e0, b-e0, w, "", 0) for (a, b), w in zip(HRL.values(), (RW, RWB, RW))])
for y0, y1_, x in ((0, r1, 238), (r2, r3, 238), (0, r2, 230), (0, D, 222)): B.dv((-T, y0), (-T, y1_), x)
B.dh((0, D-T), (RW, r3), 139); B.dh((0, D), (FL, D), 146)
for y, t_ in ((r1-3, "#32A 6 × 32"), (r2-4.5, "#32B 9 × 29"), (r3+6, "#32C 12 × 32")): B.ld((26, y), 0, 9, 1, t_)
S.LY("TEXT"); S.TX((264, 116), 2.2, "체인 틈 %.1f" % (r3-r2), 0); S.TX((264, 111.5), 2.2, "(좁아지면 안 됨)", 0)
S.blk("hleg", (314, 54, 406, 162)); S.LY("THIN"); S.RECT(314, 54, 406, 162); legend(318, 155, "마킹면: 판의 안쪽 면 (윗날개를 접는 쪽)")
S.LY("TEXT")
for i, t_ in enumerate(("짧은 빗금이 있는 쪽에 레일 두께가 놓임.", "R%.1f: #32B 윗면 (체인 닿는 면)" % HRL["B"][1], "R%.1f: #32A 윗면 (체인 닿는 면)" % HRL["A"][1], "네모: #15 연결 BAR 38 × 6", "꺾인 선: #4 HEAD BOTTOM 자리", "#32C는 몸체 윗면에 붙이므로 마킹 없음.", "두 원호의 중심은 HEAD 끝에서 %.0f," % (XE-CH[0]), "바닥 선에서 아래로 %.1f." % -CH[1], "바깥에 붙는 BKT는 마킹하지 않음.", "BKT 위치 치수는 04장, 06장.")): S.TX((318, 140-i*6.5), 2.2, t_, 0)
def railcell(x1, x2, no, name, spec): cell(S, x1, 54, x2, 141, no, name, spec)
railcell(14, 138, "32A", "HEAD 레일 A (아래)", "SS400 6t / 본도 1, 대칭 1 (롤 벤딩)")
A = V(S, 75, 84, k); A.poly(rr((0, 0), HRL["A"], 150, 30)); ra, rb = HRL["A"]; LA = math.radians(120)*(ra+rb)/2
LTP = math.radians(math.degrees(math.acos((rb*math.cos(rad(30))-130)/rb))-30)*(ra+rb)/2      # 옆에서 본 130 을 펼친 길이
ldt(A, arc((0, 0), ra, 125, 125, 1)[0], (62, 105), 1, "안쪽 R%.1f" % ra); A.dh((-rb*math.cos(rad(30)), rb/2), (rb*math.cos(rad(30)), rb/2), 97); S.LY("TEXT"); S.TX((18, 118), 2.3, "120%%d", 0)
B = V(S, 36, 71, k); B.poly([(0, 0), (LA, 0), (LA, 20), (LA-LTP, 32), (0, 32)]); B.dh((0, 0), (LA, 0), 65); B.dh((LA-LTP, 32), (LA, 20), 85); B.dv((0, 0), (0, 32), 30); B.dv((LA, 0), (LA, 20), 122)
S.LY("TEXT"); S.TX((18, 89), 2.2, "펼친 모양", 0); S.TX((18, 58), 2.2, "좁은 쪽이 HEAD 끝 (옆에서 보면 끝에서 130)", 0)
railcell(140, 256, "32B", "HEAD 레일 B (받침)", "SS400 9t × 29 / 2EA (롤 벤딩)")
ra, rb = HRL["B"]; A = V(S, 194, 66.5, k); A.poly(rr((0, 0), (ra, rb), 150, 90, HRB, 3)); A.dh((0, rb), (HRB, rb-3), 124); A.ld(arc((0, 0), ra, 118, 118, 1)[0], -55, 7, 1, "안쪽 R%.1f, 60%%%%d" % ra); A.ld((HRB-1.5, rb-1.5), 40, 7, 1, "C3")
S.LY("TEXT"); S.TX((190, 72), 2.3, "펼친 길이 약 %.0f" % (math.pi/3*(ra+rb)/2+HRB), 0); S.TX((190, 66), 2.3, "좌우 같음", 0)
railcell(258, 406, "32C", "HEAD 레일 C (누름)", "SS400 12t × 32 / 2EA (롤 벤딩)")
ra, rb = HRL["C"]; A = V(S, 316, 57.6, k); A.poly(rr((0, 0), (ra, rb), 150, 90, HRC)); A.dh((0, rb), (HRC, rb), 124); A.ld(arc((0, 0), ra, 118, 118, 1)[0], -55, 7, 1, "안쪽 R%.1f, 60%%%%d" % ra)
S.LY("TEXT"); S.TX((312, 72), 2.3, "펼친 길이 약 %.0f" % (math.pi/3*(ra+rb)/2+HRC), 0); S.TX((312, 66), 2.3, "좌우 같음", 0)

# ================= 하곡 레일 부착·마킹 (1:2) =================
k = 2
view(S, "uattach", 14, 154, 144, 271, "레일 부착 (1:2, 안쪽에서 봄)", 70)
A = V(S, 26, 164, k); A.poly(PNB, True, "THIN")
for q in "ABCD": A.poly(UPL[q])
for q, a_, y_ in (("D", -76, 226), ("C", -68, 234), ("B", -61, 242)): ldt(A, arc(CB, sum(URL[q])/2, a_, a_, 1)[0], (52, y_), 0, "#31"+q)
A.ld(arc(CB, sum(URL["A"])/2, -50, -50, 1)[0], -35, 12, 1, "#31A")
ldt(A, (.5, 6), (19, 158.5), 1, "양 끝 틈 1"); S.LY("TEXT"); S.TX((20, 254), 2.2, "왼쪽: 직선 쪽, 오른쪽 위: 경사 쪽", 0)
cell(S, 146, 154, 290, 271, 7, "하곡 PANEL", "SS400 2.3t / 2EA (좌우 같음, 안쪽 면 마킹)")
A = V(S, 172, 168, k); A.poly(PNB)
for r_ in (RB-r3, RB-r2, RB-46.5, RB-r1): A.poly(arc(CB, r_, -90+math.degrees(1/r_), -30-math.degrees(1/r_), 40), False, "MARK")
for r_ in (RB-r2, RB-46.5):
    for a_, s_ in ((-88, 1), (-60, 1), (-32, -1)): A.line(arc(CB, r_, a_, a_, 1)[0], arc(CB, r_+4.5, a_+s_*1.4, a_+s_*1.4, 1)[0], "MARK")
A.dv((0, T), (0, r1), 166)
A.dv((0, T), (0, RB-RI), 153); A.dv((0, r1), (0, 46.5), 166); A.dv((0, 46.5), (0, r2), 159.5); A.dv((0, r2), (0, r3), 166)
ldt(A, arc(CB, RP, -56, -56, 1)[0], (238, 183), 1, "R%.1f" % RP); ldt(A, arc(CB, RB-r1, -47, -47, 1)[0], (250, 191), 1, "마킹 R%.1f" % (RB-r1))
for r_, a_, y_ in ((RI, -76, 226), (RB-r3, -70, 234), (RB-r2, -63, 242), (RB-46.5, -57, 250)): ldt(A, arc(CB, r_, a_, a_, 1)[0], (200, y_), 0, ("R%.1f" if r_ == RI else "마킹 R%.1f") % r_)
A.dh((0, T), cb(RP, 60), 158); S.LY("TEXT"); S.TX((A(*cb(170, 53))[0], 246), 2.3, "60%%d", 0)
legend(226, 174.5, "마킹면: 안쪽 면"); S.LY("TEXT"); S.TX((226, 164.5), 2.2, "짧은 빗금 쪽에 두께, 양 끝은 1 짧게", 0)
view(S, "usec", 292, 154, 406, 271, "단면 (1:1.25)", 34)
B = V(S, 326, 164, 1.25)
wallsec(B, [[(46, 0), (-T, 0), (-T, T), (46, T)], [(-T, T), (-T, RB-RI), (0, RB-RI), (0, T)], [(0, RB-RI), (FL, RB-RI), (FL, RB-RI+T), (0, RB-RI+T), (0, RB-RI)]], [(RB-URL["A"][1], RB-URL["A"][0], RW, "", 1), (RB-URL["B"][1], RB-URL["B"][0], RWB, "", 0), (RB-URL["C"][1], RB-URL["C"][0], RWB, "", 0), (RB-URL["D"][1], RB-URL["D"][0], RW, "", -1)])
for a, b in ((T, r1), (r1, 42.0), (46.5, r2-4.5), (r2, r3), (r3, RB-RI)): B.dv((-T, a), (-T, b), 318)
B.dh((0, RB-RI+T), (FL, RB-RI+T), 251); B.dv((-T, 0), (-T, RB-RI+T), 302)
for y, t_ in ((r1-8, "#31A 16 × 32"), (44.2, "#31B 4.5 × 29"), (r2-2.2, "#31C 4.5 × 29"), (r3+6, "#31D 12 × 32"), (T/2, "#8"), (RB-RI+1.2, "#9")): B.ld((25 if y > T else 40, y), 0, 9 if T < y < RB-RI else 14, 1, t_)
for i, (q, nm, w, sp) in enumerate((("A", "아래", RW, "16t × 32"), ("B", "되돌림 누름", RWB, "4.5t × 29"), ("C", "받침", RWB, "4.5t × 29"), ("D", "누름", RW, "12t × 32"))):
    x1 = 14+i*98; ra, rb = URL[q]; cell(S, x1, 54, x1+98, 152, "31"+q, "하곡 레일 %s (%s)" % (q, nm), "SS400 %s / 2EA (롤 벤딩, 좌우 같음)" % sp)
    A = V(S, x1+22, 78+rb/4*0+rb/3, 3); g_ = rr((0, 0), (ra, rb), -90, -30, gap=HGAP); A.poly(g_)
    A.ld(arc((0, 0), ra, -62, -62, 1)[0], 118, 12, 0, "안쪽 R%.1f" % ra); lo, hi = g_[0], g_[30]; A.dh(lo, hi, 71)
    B = V(S, x1+9, 117, 1.0); a_, b_ = 0, rb-ra
    pp = [(0, 0), (w, 0), (w, b_), (0, b_)]
    if q == "A": pp = [(0, 0), (w, 0), (w, b_-3), (w-3, b_), (0, b_)]
    if q == "D": pp = [(0, 0), (w-3, 0), (w, 3), (w, b_), (0, b_)]
    B.poly(pp); B.dh((0, 0), (w, 0), 111)
    if q in "AD": B.ld((w-1.5, b_-1.5 if q == "A" else 1.5), 15 if q == "A" else 20, 8, 1, "C3")
    S.LY("TEXT"); S.TX((x1+9, 136.8), 2.2, "단면 (1:1)", 0); S.TX((x1+5, 64), 2.3, "60%%%%d, 양 끝 1씩 짧게 / 펼친 길이 약 %.0f" % (math.pi/3*(ra+rb)/2-2), 0); S.TX((x1+5, 59), 2.3, "C3은 체인 쪽 (안쪽) 모서리" if q in "AD" else "PANEL 안쪽 면에 용접", 0)

# ================= 테일 옆판 마킹 (1:4) =================
k = 4; view(S, "mktail", 112, 54, 210, 134, "#11 마킹 (1:4, 안쪽 면)".replace("#11", "501"), 60)
for cls, ox, t_ in ((V, 134, "본도"), (VM, 190, "대칭")):
    A = cls(S, ox, 78, k); A.poly(TS); A.poly([(q[0]-(1 if q[0] > LT-.1 else 0), q[1]) for q in TIN], False, "MARK"); S.LY("TEXT"); S.TX((A(30, 0)[0], 114), 2.4, t_, 1)
S.TX((116, 70), 2.2, "마킹선: 가이드 #41, #42, #43 안쪽 면.", 0); S.TX((116, 65.5), 2.2, "모양 치수는 #43과 같음 (R48.6, R112.9).", 0); S.TX((116, 61), 2.2, "끝에서 높이 18.3, 87.5.", 0)

# ================= 장 배치 =================
def notes(S, rows, y0=47, x=18, dy=5):
    S.LY("TEXT")
    for i, n in enumerate(["NOTE"]+[("%d. " % (i+1))+q for i, q in enumerate(rows)]): S.TX((x, y0-i*dy), 2.4, n, 0)
IDX = [(1, "전체 조립도"), (2, "전체 조립도 (제3각법)"), (3, "레일 연결도"), (4, "헤드-1 조립"), (5, "헤드-2 판금, 앞 문"), (6, "헤드-3 전기박스 BKT, 레일"), (7, "헤드-4 레일 부착, 마킹"), (8, "헤드-5 구동부"), (9, "헤드-6 구동축, 스프라켓"), (10, "경사 프레임, 덮개"), (11, "하곡-1 판금"), (12, "하곡-2 레일, 마킹"), (13, "직선-1 프레임, 레일"), (14, "직선-2 스커트, 드레인"), (15, "테일-1 조립, 판금"), (16, "테일-2 가이드, PULLEY"), (17, "다리발-1 제작도"), (18, "다리발-2 부품")]
if __name__ == "__main__":
    k = 12; S = start(k, "VX6500C sheet 01"); head(S, "VX6500C 전체 조립도", "01장 / 모형 1:1, A3 출력 1:12"); S.place("asm")
    notes(S, ["* 표시는 가정값. 바닥~베어링 센터 1100 기준.", "바닥~몸체 밑면 (%.0f)은 1100과 경사 800에서 계산." % YB, "점선은 연결 BAR, HEAD BOTTOM, 드레인.", "#14와 #17은 보는 쪽 반대편.", "좌우 체인 간격 156.2, 날개 구멍 간격 113.3."], 114, 166, 4.4)
    S.TX((166, 87), 2.8, "장 구성", 0); S.TX((166, 82.5), 2.0, "부품 번호 앞자리: 1 헤드, 2 경사, 3 하곡, 4 직선, 5 테일, 6 다리발", 0)
    for i, (n, t) in enumerate(IDX): S.TX((166, 78-i*3.5), 2.2, "%02d  %s" % (n, t), 0)
    finish(S, 1, "전체 조립도", k)
    ST = "* 표시는 가정값."
    def ztab(zone, x, yt, ws=(10, 44, 32, 20), rh=4.6):
        """그 부위의 부품표"""
        i = [q[1] for q in allr].index("[ %s ]" % zone); j = next((q for q in range(i+1, len(allr)) if allr[q][0] == ""), len(allr))
        S.LY("TEXT"); S.TX((x, yt+3), 2.8, "%s 부품표" % zone, 0); table(allr[i+1:j], x, yt, ws, hd, rh, 2.1)
    def sh(n, k, sub, places, note, extra=None, dy=4.6, mat="SS400"):
        global S
        title = dict(IDX)[n]; S = start(k, "VX6500C sheet %02d" % n); head(S, "VX6500C " + title, "%02d장 / 모형 1:1, A3 출력 1:%d%s" % (n, k, (" / " + sub) if sub else ""))
        for p in places: S.place(*p)
        if extra: extra()
        notes(S, note, dy=dy); finish(S, n, title, k, mat)
    BEND = "치수는 절곡 후 바깥 치수"
    sh(3, 10, "이음은 1:2.5", [(q,) for q in ("railrun", "jt1", "jt2", "jt3", "jt4", "railtab")],
       ["헤드와 하곡은 레일도면, 직선·경사·테일은 수정도면 값.", "이음 4곳 모두 체인 닿는 면 높이가 18.3, 63.8, 87.5로 같음.", "이음은 단차 없이 갈기. 높이는 바닥판 밑면(둥근 곳은 바깥 면)에서 잰 값."])
    sh(4, 5, "옆판을 떼고 안쪽을 본 모양", [("headin", 14, 136, 208, 271), ("bktpos", 210, 136, 406, 271)],
       ["체인 TSUBAKI RF2060R A2, 약 %d링크 × 2열*. 조절 가운데 위치에서 맞춤." % LINKS, "BKT 장공 가운데를 베어링 센터(1100)에 맞춰 용접.", "전기박스 BKT 위치는 06장, 구동부는 08장."], lambda: ztab("헤드", 14, 127, rh=4.15))
    sh(5, 4, BEND, [("c3",), ("c4",), ("c5", 14, 112, 110, 188), ("c6", 112, 112, 222, 188), ("c26", 224, 112, 314, 188)],
       ["#4 모양은 추가건 도면(2060 HEAD BOTTOM PLATE), 폭은 몸체 안쪽 %.1f." % WI, "롤 벤딩 R은 안쪽 기준. #6의 두 날개가 만나는 모서리는 따냄.", "#3의 축 홈은 바닥에서 %.1f. 베어링은 #34 BKT에 조립." % YS, ST])
    sh(6, 4, BEND, [("ebpos", 14, 143, 266, 271), ("c24", 268, 143, 406, 271), ("c32A",), ("c32B",), ("c32C",)],
       ["전기박스 BKT #24는 헤드 끝에서 50 떨어진 자리에 용접. 뒤쪽 끝(330)까지 윗면이 평평함.", "레일 #32A, #32B, #32C 붙이는 자리는 07장.", ST])
    sh(7, 4, "치수는 1:1, 레이저 마킹 포함", [(q,) for q in ("hattach", "hmkL", "hmkR", "hsec", "hleg")],
       ["레일 모양과 치수는 레일도면 그대로 (2060 체인).", "축은 HEAD 끝에서 %d까지만 안쪽으로 밀 것. 더 밀면 스프라켓이 #32B 끝에 닿음." % DLIM, "레일 이음은 체인 닿는 면을 갈아 단차 없게.", "연결 BAR #15 하나는 #32B 밑에 붙임."])
    sh(8, 4, "", [(q,) for q in ("drv1", "drv2", "drv3", "c34", "c35", "c36", "c37", "drvbuy")],
       ["베어링 UCTM205A 치수는 판매처 치수표 값 (볼트 150 × 82, 조절 55).", "모터는 구매품 (참고도면 HM-TECH). 카바는 몸체에, PC판은 카바에 볼트로 조립.", "BKT 장공 가운데를 베어링 센터(1100)에 맞춰 용접.", "카바 위아래 판은 앞판에서 접고 모서리 4곳을 용접해 막음. 몸체 바깥면 M8 용접 볼트로 고정.", "회전 방지 핀은 M12 볼트 + 이중 너트 (약 55 길이, 구매). *는 가정한 크기.", "PC판 볼트는 M5 납작 머리 (모터 쪽 틈 4)."], dy=4.3)
    sh(9, 2, "", [("c38",), ("c39",)],
       ["축 모양과 키는 참고도면 HEAD SHAFT를 UCTM205A와 몸체 폭 215에 맞춤.", "스프라켓은 참고도면과 같은 8T, 체인만 2060으로 바꿈.", "* 표시는 가정값. 스프라켓 두께는 체인 안쪽 폭 12.7에 맞춤. 드릴 자국은 이 맞춤용.", "드릴 자국은 키 홈에서 90%%d 돌린 자리. 두 스프라켓의 이를 똑같이 맞춰 용접.", "S45C라서 용접 전에 예열. 베어링은 멈춤 나사로 축에 고정."], mat="S45C")
    sh(10, 8, BEND, [("c2", 14, 195, 212, 271), ("c281", 14, 124, 212, 193), ("c291", 14, 54, 212, 122), ("c13", 214, 134, 406, 271, True), ("slpsec", 214, 54, 406, 132)],
       ["단면과 레일은 수정도면 값 그대로. 길이 800 지킬 것.", "지시 없는 절곡 바깥 R은 4.5 이하.", "레이저 마킹면은 안쪽 면. 접기 전에 양쪽 벽에 새김.", ST])
    sh(11, 4, BEND, [("hgjoin", 14, 119, 150, 271), ("c8", 152, 201, 278, 271), ("c9", 280, 201, 406, 271), ("c10", 152, 119, 406, 199), ("c18", 14, 54, 150, 117)],
       ["이음 그림: #7 PANEL, #8 BOTTOM PLATE, #2 경사 프레임.", "하곡 스커트 높이는 직선 쪽 50, 경사 쪽 40.", "롤 벤딩 R은 안쪽 기준. PANEL #7과 레일은 12장.", ST])
    sh(12, 2, "", [(q,) for q in ("uattach", "c7", "usec", "c31A", "c31B", "c31C", "c31D")],
       ["레일 모양과 치수는 레일도면 그대로 (2060 체인).", "레일은 PANEL 양 끝에서 1씩 짧게. 이음은 체인 닿는 면을 갈아 단차 없게.", "#7은 좌우 모양이 같음. 마킹한 면을 안쪽으로 놓을 것."])
    sh(13, 8, BEND, [("c1",), ("c28", 14, 152, 406, 194), ("c29", 14, 102, 406, 150), ("railsec", 14, 55, 406, 100)],
       ["레일은 수정도면 단면 그대로.", "폭 215, 높이 101.8.", "레이저 마킹면은 안쪽 면. 접기 전에 양쪽 벽에 새김.", "체인은 RF2060R A2 기준. 날개와 레일 끝 틈 1.45, 핀 끝과 레일 틈 7.3.", ST])
    sh(14, 8, BEND, [("c16",), ("c17",), ("c14", 14, 110, 142, 181), ("c15", 144, 110, 268, 181), ("c27", 14, 54, 142, 108), ("c33", 270, 54, 406, 181)],
       ["#16, #17 스커트 높이 50, 안으로 30, 밖으로 20은 스케치 값.", "볼트 구멍은 현장 가공.", ST])
    sh(15, 4, BEND, [("tailin", 14, 136, 210, 271), ("c11", 212, 205, 332, 271), ("c25", 334, 205, 406, 271), ("c12", 212, 136, 348, 203), ("c19", 350, 136, 406, 203), ("c151", 14, 54, 110, 134), ("mktail",)],
       ["#11, #12 모양과 치수는 수정도면 값.", "#25는 높이 조절용 보조 스커트.", ST], lambda: ztab("테일", 214, 124))
    sh(16, 2, "", [(q,) for q in ("tail2", "tailaa", "c41", "c42", "c43", "c44")],
       ["#41~#44는 수정도면(테일 파트) 그대로이고, #44 축부만 16.3에서 21.3으로 늘림.", "#41, #42, #43은 옆판(#11)에, #44는 #43의 구멍에 끼워 용접.", "#41의 안쪽 면은 직선 쪽 끝에서 아래 레일(18.3), 위 레일 누름면(87.5)과 단차 없이 갈기.", "좌우 PULLEY 머리의 가운데 간격 156.2. 스프라켓 간격과 같음."], mat="S45C")
    sh(17, 8, "", [("leg",)], ["모양과 용접은 참고도면 LEG 제작도, 높이는 바닥에서 800. LEG 치수는 18장.", "캐스터 높이 210은 볼트로 조절해 맞춤. " + ST])
    sh(18, 8, BEND, [("c20", 14, 120, 142, 271), ("c21", 144, 190, 274, 271), ("c22", 276, 190, 340, 271), ("c23", 342, 190, 406, 271)],
       ["LEG 모양은 참고도면, 높이는 스케치의 800에 맞춤.", ST], lambda: ztab("다리발", 146, 178))
    print("안 쓴 묶음:", [q for q in REC.B if q not in USED and REC.B[q]])

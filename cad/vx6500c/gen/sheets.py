# -*- coding: utf-8 -*-
"""VX6500C 부위별 한 장 도면. parts.py 가 기록한 묶음을 줄여서 한 장에 모으고, 용접 기준 그림을 새로 그린다.
사용: python3 sheets.py ..   → vx6500c_01_src.lsp ~ (02 는 assembly3.py)"""
import iso, parts as P_, lib, re, math, place, collections
from parts import *
import numpy as np
from lib import Sheet
lib.DIMTXT = 2.5
MINTX = 1.9                                      # 가장 작은 글자 (출력 mm)
NICE = [1, 1.25, 1.5, 2, 2.5, 3, 4, 5, 6, 7, 8, 10, 12, 15]

def twid(t, h):
    """글자 폭 (AutoCAD 맑은 고딕 기준 어림)"""
    t = re.sub(r"%%[cdp]", "o", str(t).replace("%%%%", "%%")); return sum(h*(1.3 if ord(c) > 0x1100 else .45 if c in " .,:()1" else .8) for c in t)
def tboxes(prims):
    """글자마다 (글자, 상자, 세로 여부)"""
    out = []; H = lib.DIMTXT
    for kind, lay, d in prims:
        if kind in ("dh", "dv"): d = d[:5]
        if kind == "t":
            (x, y), h, s, j = d; w = twid(s, h); x0 = x-(0, w/2, w)[j]; out.append((s, (x0, y-h*.6, x0+w, y+h*.6), "t"))
        elif kind == "dh":
            p, q, y, ov, v = d; s = (ov or "<>").replace("<>", "%g" % round(v, 1)); w = twid(s, H); c = (p[0]+q[0])/2; out.append((s, (c-w/2, y+.5, c+w/2, y+.8+H), "n" if w > abs(p[0]-q[0])-1 else "d"))
        elif kind == "dv":
            p, q, x, ov, v = d; s = (ov or "<>").replace("<>", "%g" % round(v, 1)); w = twid(s, H); c = (p[1]+q[1])/2; out.append((s, (x-.8-H, c-w/2, x-.5, c+w/2), "n" if w > abs(p[1]-q[1])-1 else "d"))
        elif kind == "rt":
            (x, y), h, s, an = d; w = twid(s, h); hx, hy = abs(math.cos(rad(an)))*w/2+abs(math.sin(rad(an)))*h*.6, abs(math.sin(rad(an)))*w/2+abs(math.cos(rad(an)))*h*.6; out.append((s, (x-hx, y-hy, x+hx, y+hy), "t"))
        elif kind == "ld":
            a, p, q, s, dd = d; w = twid(s, H); x = q[0]+(.8 if dd == 1 else -.8-w); out.append((s, (x, q[1]-H*.6, x+w, q[1]+H*.6+.8), "t"))
    return out
def pbox(prims):
    xs, ys = [], []
    for kind, lay, d in prims:
        if kind in "lw": pts = d
        elif kind == "c": pts = [(d[0][0]-d[1], d[0][1]-d[1]), (d[0][0]+d[1], d[0][1]+d[1])]
        elif kind == "a": pts = [(d[0][0]-d[1], d[0][1]-d[1]), (d[0][0]+d[1], d[0][1]+d[1])]
        elif kind == "h": pts = [q for lp in d for q in lp]
        elif kind == "dh": pts = [d[0], d[1], (d[0][0], d[2]+1)]
        elif kind == "dv": pts = [d[0], d[1], (d[2]+1, d[0][1])]
        elif kind == "ld": pts = d[:3]
        else: continue
        xs += [q[0] for q in pts]; ys += [q[1] for q in pts]
    for s, b, z in tboxes(prims): xs += [b[0], b[2]]; ys += [b[1], b[3]]
    return min(xs), min(ys), max(xs), max(ys)

SUB = {"장공 폭 40 (앞쪽 터짐)": "장공 폭 40", "#40 KEY 8 × 7 × 80 (양쪽 둥근 것) 1EA": "#40 KEY 8 × 7 × 80 1EA, 홈 8 P9* 깊이 4", "홈 폭 8 P9*, 깊이 4": "", "점선: 몸체 판, 베어링 자리": "",
       "마킹 치수는 07장": "마킹 치수는 위 용접 1", "KEY #40은 09장에 있음.": "KEY #40은 이 장에 있음.", "BKT 위치 치수는 04장, 06장.": "", "경사 프레임 단면은 10장.": "",
       "TAIL 가이드, 브라켓, PULLEY(#41~#44)는 16장에 크게 그림.": "가이드, 브라켓, PULLEY(#41~#44)는 오른쪽 그림과 A-A 단면.",
       "롤러 바깥지름": "롤러 지름", "이뿌리원 지름": "이뿌리 지름", "긴 쪽이 경사 쪽. 축은 앞(HEAD 끝)에서 끼움.": "긴 쪽이 경사 쪽", "카바를 떼고 축을 앞뒤로 조절. 축 자리는 HEAD 끝에서 80~139.": "축 자리는 HEAD 끝에서 80~139"}
FIX = {("08", "403 위 레일"): ((330.5, 143), (328.5, 143)), ("04", "R20 (홈 폭 40)"): ((82, 159.2), (80.3, 159.2)), ("04", "107C 누름 (윗면에 붙임)"): ((60.5, 251), (57, 251)), ("04", "107B 받침, 윗면 R197.8"): ((63.5, 257), (57, 257)), ("04", "107A 아래, 윗면 R152.3"): ((58.5, 245), (57, 245)),
       ("04", "5 × 25 = 125"): (258, 122.6), ("05", "양쪽 둘레 용접 3 (2곳)"): ((60.65, 126.56), (64.82, 126.56))}
def n0_(old, now): return .3 < now-old < 12
class One(Page):
    """묶음을 줄여(f) 칸에 맞춰 놓는 장"""
    f = 1.0; bx = (0, 0); one = False
    def q(s, p): return ((p[0]-s.bx[0])*s.f+s.dx, (p[1]-s.bx[1])*s.f+s.dy)
    def LFAC(s, k): Sheet.LFAC(s, k/s.f)
    def CIR(s, c, r): Sheet.CIR(s, s.q(c), r*s.f)
    def ARC(s, c, r, a, b): Sheet.ARC(s, s.q(c), r*s.f, a, b)
    def TX(s, p, h, t, j=0, bold=False):
        t = SUB.get(t, t)
        if not t: return
        if s.f != 1:
            h = max(MINTX, h*min(max(s.f, .8), 1)) if h < 3 else h*min(max(s.f, .8), 1)
            t = re.sub(r" ?\(1:([\d.]+)\)", "", t)
        Sheet.TX(s, s.q(p), h, num(t), j, bold); (x, y), h, t, j = s.prims[-1][2]
        s.lab("t", t, (x+(1, 0, -1)[j]*twid(t, h)/2, y), 0, h)
    cell = None; hold = False
    def lab(s, kind, text, c, a, h, span=0):
        """글자 자리 기록 (나중에 겹치면 옮긴다)"""
        if not hasattr(s, "labs"): s.labs = []
        s.labs.append(place.Label(kind, text, c, a, twid(text, h), h, s.cell, s.cell is None or s.hold, (len(s.prims)-1, len(s.out)-1), span))
    lev = {}
    def levels(s, name, gap=4.7):
        """줄인 그림에서 너무 붙는 치수선 줄을 바깥으로 벌린다"""
        s.lev = {}
        for g in ("DIMH", "DIMV"):
            i = 0 if g == "DIMH" else 1; rows = {}
            for f_, a, kw in REC.B[name]:
                if f_ != g: continue
                p, q, y = a[:3]; o = sorted((p[1-i], q[1-i])); side = 1 if y > (o[0]+o[1])/2 else -1; near = o[1] if side > 0 else o[0]
                rows.setdefault((side, round(y, 2)), []).append((min(p[i], q[i])*s.f, max(p[i], q[i])*s.f, near*s.f))
            for side in (1, -1):
                got = []
                for y in sorted((y for sd, y in rows if sd == side), key=lambda v: v*side):
                    n = y*s.f*side; sp = rows[(side, y)]; sv = lambda b: any(a[0] < b[1]-.5 and b[0] < a[1]-.5 for a in sp)
                    es = [b[2]*side for (sd, _), v in rows.items() if sd == side for b in v if sv(b) and n-b[2]*side > .3]; e = max(es) if es else -1e9
                    if n-e < 4.9 and lib.DIMTXT < 3: n = e+4.9
                    for old, new, sq in got:
                        if n0_(old, y*s.f*side) and any(a[0] < b[1]-.5 and b[0] < a[1]-.5 for a in sp for b in sq): n = max(n, new+gap)
                    got.append((y*s.f*side, n, sp)); s.lev[(g, side, y)] = n*side/s.f
    def lv(s, g, a, b, y):
        i = 1 if g == "DIMH" else 0; return s.lev.get((g, 1 if y > (a[i]+b[i])/2 else -1, round(y, 2)), y)
    def DIMH(s, a, b, y, ov=None):
        y = s.lv("DIMH", a, b, y); Sheet.DIMH(s, s.q(a), s.q(b), s.q((0, y))[1], ov); p, q, y, ov, v = s.prims[-1][2]; H = lib.DIMTXT
        s.lab("d", (ov or "<>").replace("<>", "%g" % round(v, 1)), ((p[0]+q[0])/2, y+.8+H/2), 0, H, abs(p[0]-q[0]))
    def DIMV(s, a, b, x, ov=None):
        x = s.lv("DIMV", a, b, x); Sheet.DIMV(s, s.q(a), s.q(b), s.q((x, 0))[0], ov); p, q, x, ov, v = s.prims[-1][2]; H = lib.DIMTXT
        s.lab("d", (ov or "<>").replace("<>", "%g" % round(v, 1)), (x-.8-H/2, (p[1]+q[1])/2), 90, H, abs(p[1]-q[1]))
    def DIMA(s, a, b, off, ov=None):
        Page.DIMA(s, a, b, off*s.f, ov); t = s.prims[-1][2][2]; q1, q2 = s.prims[-2][2]; H = lib.DIMTXT
        an = math.degrees(math.atan2(q2[1]-q1[1], q2[0]-q1[0])); an = an-180 if an > 90.01 else an+180 if an <= -89.99 else an
        c = ((q1[0]+q2[0])/2-math.sin(rad(an))*(.8+H/2), (q1[1]+q2[1])/2+math.cos(rad(an))*(.8+H/2))
        s.prims[-1] = ("rt", "문자", (c, H, t, an)); s.lab("d", t, c, an, H, math.dist(q1, q2))
    def LDR(s, p, ang, ln, d, t):
        Sheet.LDR(s, s.q(p), ang, ln*s.f, d, num(SUB.get(t, t))); p1, p2, p3, t, d = s.prims[-1][2]; H = lib.DIMTXT
        s.lab("l", t, (p3[0]+(1 if d == 1 else -1)*(.8+twid(t, H)/2), p3[1]+.6+H/2), 0, H)
    def BAL(s, pt, ang, ln, n): s.hold = True; Page.BAL(s, pt, ang, ln, n); s.hold = False
    def moved(s, b):
        """옮긴 글자를 미리보기와 LISP 에 반영"""
        i, j = b.ref; c = b.c+b.off; k_, l_, d = s.prims[i]
        if b.kind == "t": p = (c[0]+(-b.w/2, 0, b.w/2)[d[3]], c[1]); s.prims[i] = (k_, l_, (p,)+d[1:]); s.out[j] = re.sub(r"'\([-\d. ]+\)", s.p(p), s.out[j], count=1)
        elif b.kind == "l":
            if not hasattr(b, "org"): b.org = d
            p1, p2, p3, t, dd = b.org; p2, p3 = [(q[0]+b.off[0], q[1]+b.off[1]) for q in (p2, p3)]; s.prims[i] = (k_, l_, (p1, p2, p3, t, dd)); s.out[j] = '(LDR %s %s %s "%s")' % (s.p(p1), s.p(p2), s.p(p3), t)
        else: 
            s.prims[i] = (k_, l_, (tuple(c),)+d[1:]) if k_ == "rt" else (k_, l_, d[:5]+(tuple(c),))
            s.out[j] = s.out[j].split(" (DTE")[0]+" (DTE %s)" % s.p(c)
    def VT(s, x, y, t, w=42, h=4.5): s.LY("TEXT"); s.TX((x, y), h, t, 0); s.LY("THIN"); s.L((x, y-3.4/s.f), (x+w, y-3.4/s.f))
    def body(s, name):
        s.lfac = None
        for g, a, kw in REC.B[name]:
            if g != "HEADER": getattr(s, g)(*a, **kw)
    def true(s, name, k0, cx, cy):
        """실제 크기 외형만 (치수, 글자 없이)"""
        P, lay = [], None
        for g, a, kw in REC.B[name]:
            if g == "LY": lay = a[0]
            elif lay == "OUTLINE" and g in ("L", "PL", "CIR"): P.append((g, a, kw))
        pts = [q for g, a, kw in P for q in (a[0] if g == "PL" else a[:2] if g == "L" else ((a[0][0]-a[1], a[0][1]-a[1]), (a[0][0]+a[1], a[0][1]+a[1])))]
        x, y = zip(*pts); s.f = k0/s.k; s.bx = ((min(x)+max(x))/2, (min(y)+max(y))/2); s.dx, s.dy = cx, cy; s.LY("OUTLINE")
        for g, a, kw in P: getattr(s, g)(*a, **kw)
        h = (max(y)-min(y))/2*s.f; s.f = 1.0; s.bx = (0, 0); s.dx = s.dy = 0.0; s.LY("TEXT"); Sheet.TX(s, (cx, cy-h-2.6), 1.9, "실제 크기 1:1", 1)
    def fit(s, name, x1, y1, x2, y2, k=None, k0=None, frame=True, at=(0, 0), big=False, true=None):
        """묶음을 칸에 실제 크기로 넣는다 (척도 = 장의 척도). at: 가운데에서 옮기는 양
        big: 실제 크기로는 알아보기 어려운 그림. 들어가는 가장 큰 척도로 넣고 확대 그림이라고 적는다
        true: big 일 때 실제 크기 외형을 같이 놓을 자리 (용지 좌표, 외형의 가운데)"""
        k = k or (None if big else s.k); USED.add(name); H = next((a for g, a, kw in REC.B[name] if g == "HEADER"), None)
        cur, cnt = None, collections.Counter()
        for g, a, kw in REC.B[name]:
            if g == "LFAC": cur = a[0]
            elif g[:3] == "DIM": cnt[cur] += 1
        k0 = k0 or (max(cnt, key=lambda q: (cnt[q], q)) if cnt else None) or (H[3] if H and len(H) > 3 else None) or (float(re.search(r"\(1:([\d.]+)", H[1])[1]) if H else None)
        top = 10.0 if H and frame else 1.0; sp2 = []
        if H and frame and H[0]:
            sp_ = re.sub(r"[ ,]*\(?1:[\d.]+\)?", "", H[2]); sp2 = [sp_]
            if twid(sp_+" (확대 0.0배)"*big, 2.0) > x2-x1-12:
                m = [i for i, c in enumerate(sp_) if c in "/(,"]; i = min(m, key=lambda q: abs(twid(sp_[:q], 2)-twid(sp_[q:], 2))) if m else len(sp_); sp2 = [sp_[:i].strip(), sp_[i:].strip(" /,")]
                if not sp_[:i].count("(") == sp_[:i].count(")"): sp2 = [sp_[:i].strip(), sp_[i:].strip(" /,").replace(")", "")]
                sp2 = [q for q in sp2 if q]; top += 3.0*(len(sp2)-1)
        for kk in ([k] if k else NICE):
            T_ = One(); T_.k = s.k; T_.lfac = None; T_.f = k0/kk; T_.bx = (0, 0); T_.levels(name); T_.body(name); b = pbox(T_.prims)
            if b[2]-b[0] <= x2-x1-2 and b[3]-b[1] <= y2-y1-top-3: break
        else: print("  넘침 %s 1:%g: 그림 %.0f x %.0f, 칸 %.0f x %.0f" % (name, kk, b[2]-b[0], b[3]-b[1], x2-x1-2, y2-y1-top-3))
        if k and (b[2]-b[0] > x2-x1-2 or b[3]-b[1] > y2-y1-top-3): print("  넘침 %s 1:%g: 그림 %.0f x %.0f, 칸 %.0f x %.0f" % (name, kk, b[2]-b[0], b[3]-b[1], x2-x1-2, y2-y1-top-3))
        s.f, s.bx = k0/kk, (0, 0); s.dx = (x1+x2-b[0]-b[2])/2+at[0]; s.dy = (y1+1.5+y2-top-b[1]-b[3])/2+at[1]
        s.cell = (x1, y1, x2, y2-(top if frame else 0)); s.levels(name); s.body(name); s.lev = {}; s.cell = None; s.f = 1.0; s.dx = s.dy = 0.0
        s.scales = getattr(s, "scales", []) + [(name, kk)]
        if frame: s.LY("THIN"); Sheet.RECT(s, x1, y1, x2, y2)
        tag = " (확대 %.2g배)" % (s.k/kk) if big else ""
        if true: s.true(name, k0, *true)
        if H and frame:
            no, nm, sp = H[:3]
            if no:
                s.LY("THIN"); s.CIR((x1+5.5, y2-5.3), 3.6); s.LY("TEXT"); n_ = str(NUM[no]); s.TX((x1+5.5, y2-5.3), 2.3 if len(n_) < 4 else 1.9, n_, 1)
                s.TX((x1+10.5, y2-3.7), min(2.7, 2.7*(x2-x1-12)/twid(nm, 2.7)), nm, 0)
                for i, t in enumerate(sp2): s.TX((x1+10.5, y2-7.9-3*i), min(2.0, 2.0*(x2-x1-11.5)/twid(t+" (확대 0.0배)"*big, 2.0)), t+(tag if i == len(sp2)-1 else ""), 0)
            else: nm = re.sub(r"1:[\d.]+", "확대 %.2g배" % (s.k/kk), nm) if big else re.sub(r" ?\(1:[\d.]+\)", "", re.sub(r"\(1:[\d.]+, ", "(", nm)); s.LY("TEXT"); s.TX((x1+3, y2-4.2), min(3.0, 3.0*(x2-x1-5)/twid(nm, 3.0)), nm, 0)
    def check(s, tag):
        """겹치는 글자를 옮기고, 남은 것을 알린다"""
        place.solve(s.labs, s.prims, s.moved)
        for b in s.labs:                                 # 캐드에서 보고 정한 자리
            f = FIX.get((tag[:2], b.text)); i, j = b.ref
            if not f: continue
            k_, l_, d = s.prims[i]
            if b.kind == "l": p2, p3 = f; s.prims[i] = (k_, l_, (d[0], p2, p3, d[3], 1 if p3[0] > p2[0] else 0)); s.out[j] = '(LDR %s %s %s "%s")' % (s.p(d[0]), s.p(p2), s.p(p3), d[3])
            else: b.off = np.array(f, float)-b.c; b.cost = 0; s.moved(b)
        n = sum(1 for b in s.labs if np.hypot(*b.off) > 0); hs = [b.h for b in s.labs]
        print("== %s: 글자 %d, 옮긴 것 %d, 가장 작은 글자 %.1f" % (tag, len(s.labs), n, min(hs)))
        for b in s.labs:
            if b.cost >= 5 and not (b.fixed and b.cell is None): print("   %s %s (%.0f, %.0f) 점수 %.1f" % (b.kind, b.text, b.c[0]+b.off[0], b.c[1]+b.off[1], b.cost))
S = REC

# ================= 헤드 용접 기준 그림 =================
k = P_.k = 4; O_ = CH[1]
view(S, "hweld", 0, 0, 220, 130, "용접 1: 레일, BAR, BOTTOM 자리 (1:4, 모터 쪽 판을 떼고 안쪽을 봄)", 100)
A = V(S, 40, 40, k); hpanel(A)
A.line((CH[0], HH+NK-T), (XE, HH+NK-T), "HIDDEN"); A.poly(SKU[2:4]+[nu(D)]+arc(CH, RU+T, 150, 90)[1:], False, "THIN")
for q in "ABC": A.poly(HPL[q])
A.poly(HBAR); A.poly(BPSEC)
A.poly([(XS-x, YS+y) for x, y in BKO], True, "HIDDEN")
S.CENTERX(A(XS, YS), 6)
# 위: HEAD 끝에서 잰 거리 / 옆: 바닥에서 잰 높이 / 아래: HEAD 끝에서 잰 거리
yt = A(0, HH+NK)[1]; xr = A(XE, 0)[0]
A.dh((CH[0]+HRB, HBY+9), (XE, HTP), yt+5); A.dh((CH[0], HTP), (XE, HTP), yt+11); A.dh((HBX-19, HBY-6), (HBX+19, HBY-6), A(0, 66)[1]); A.dh((HBX+19, HBY-6), (XE, 40), A(0, 66)[1])
A.dh((XS, YS), (XE, 0), A(0, -14)[1]-2); A.dh(BPO[2], (XE, 0), A(0, -14)[1]-8); A.dh(AEND, (XE, 0), A(0, -14)[1]-14); A.dh((0, 0), (XE, 0), A(0, -14)[1]-20)
for (p, d) in ((AEND, 7), ((XS, YS), 13), ((HBX+19, HBY-6), 19), ((CH[0]+HRB, HBY+9), 25)): A.dv((XE, 0), p, xr+d)
A.dv((XE, 0), (XE, HH), xr+31); A.dv((XE, HH), (XE, HH+NK), xr+7)
A.da((0, 0), nu(r1), 5); A.da((0, 0), nu(r2), 11); A.da((0, 0), nu(D), 17)
ldt(A, arc(CH, RU-6, 134, 134, 1)[0], A(-60, 205), 0, "#32C 누름 (윗면에 붙임)"); ldt(A, arc(CH, HRL["B"][1]-4, 122, 122, 1)[0], A(-30, 232), 0, "#32B 받침, 윗면 R%.1f" % HRL["B"][1])
ldt(A, arc(CH, HRL["A"][1]-3, 146, 146, 1)[0], A(-60, 178), 0, "#32A 아래, 윗면 R%.1f" % HRL["A"][1])
ldt(A, (BP[1][0]+40, 46), A(BP[1][0]-30, 14), 0, "#4"); ldt(A, (HBX-10, HBY-3), A(HBX-62, 98), 0, "#15 BAR"); S.LY("TEXT"); S.TX(A(XE-60, HH+18), 2.2, "#13 덮개 자리", 2)

view(S, "hweldo", 0, 0, 120, 130, "용접 2: 바깥 BKT 자리 (1:5, 모터 쪽 바깥에서 봄)", 80)
k = P_.k = 5; A = V(S, 20, 40, k)                 # 오른쪽 = HEAD 끝
A.poly(HEAD); A.poly([(CH[0], HTP), (XE, HTP), (XE, HH+NK), (CH[0], HH+NK)], False); A.poly(SKU, False)
A.poly([(XS-x, YS+y) for x, y in BKO]); XM = XS-WC; A.rect(XM-TW/2, YS-PIN-20, XM+TW/2, YS-TY); A.poly([(XM+x, YS+y) for x, y in slot((0, -PIN), 14, 14+MSL)])
A.poly([(XE-BE0, HH), (XE-BE0, HH+80), (XE-BE1, HH+80), (XE-BE1, HH)])
S.CENTERX(A(XS, YS), 5); A.line((XS, YS-PIN-28), (XS, YS-PIN+12), "CENTER")
yt = A(0, HH+80)[1]; yb = A(0, YS-PIN-20)[1]; xr = A(XE, 0)[0]
A.dh((XE-BE0, HH+80), (XE, HH+NK), yt+5); A.dh((XE-BE1, HH+80), (XE-BE0, HH+80), yt+5)
A.dh((XM+TW/2, YS-PIN-20), (XE, 0), yb-7); A.dh((XM-TW/2, YS-PIN-20), (XM+TW/2, YS-PIN-20), yb-7)
A.dh((XS-BX[0], YS-BH/2), (XE, 0), yb-14); A.dh((XS-BX[1], YS-BH/2), (XS-BX[0], YS-BH/2), yb-14); A.dh((XS, YS-PIN), (XE, 0), yb-21)
A.dv((XE, 0), (XS, YS), xr+7); A.dv((XS, YS), (XE, HH), xr+7); A.dv((XE, HH), (XE-BE0, HH+80), xr+7); A.dv((XM+TW/2, YS-TY), (XS, YS), xr+13); A.dv((XS, YS-PIN), (XS, YS), xr+19); A.dv((XE, 0), (XE, HH), xr+25)
ldt(A, (XS-BX[1]+8, YS+20), A(40, 215), 0, "#34 베어링 BKT"); ldt(A, (XM-TW/2+4, YS-PIN-10), A(20, -32), 0, "#35 모터 BKT"); ldt(A, (XE-BE1+20, HH+50), A(20, 250), 0, "#24 전기박스 BKT")

view(S, "hweldf", 0, 0, 120, 130, "용접 3: 좌우 자리 (1:4, HEAD 쪽)", 80)
k = P_.k = 4; B = V(S, 40, 40, k); hh = T/2
for m in (-1, 1):
    x = lambda d: m*(W/2-d); w = lambda d: m*(WI/2-d)
    B.poly([(x(p), q) for p, q in strip([(hh, 0), (hh, HH-hh), (T+FL-hh, HH-hh), (T+FL-hh, HH+NK-hh), (T+FL-LIP, HH+NK-hh)])])
    for (a, b), w_ in zip(HRL.values(), (RW, RWB, RW)): B.rect(min(w(0), w(w_)), O_+a, max(w(0), w(w_)), O_+b)
    B.rect(min(x(0), x(-BT)), YS-BH/2, max(x(0), x(-BT)), YS+BH/2)
B.rect(-WI/2, HBY-6, WI/2, HBY); B.rect(-WI/2, BP[1][1], WI/2, BP[1][1]+T); B.line((-W/2-20, YS), (W/2+20, YS), "CENTER"); B.line((0, -8), (0, HH+92), "CENTER")
g = -W/2; B.poly([(g, YS-TY), (g-TD, YS-TY), (g-TD, YS-PIN-20), (g-TD+BT, YS-PIN-20), (g-TD+BT, YS-TY-BT), (g, YS-TY-BT)])
B.poly([(p-W/2, HH+q) for p, q in strip(BKT)])
yt = B(0, HH+80)[1]; yb = B(0, YS-PIN-20)[1]
B.dh((-W/2+BX0, HH+80), (-W/2+BX0+BW, HH+80), yt+5); B.dh((-W/2, 0), (W/2, 0), yb-11); B.dh((g-TD, YS-PIN-20), (g, 0), yb-5); B.dh((W/2, 0), (-W/2+BX0+BW, HH+80-BR), yb-11)
B.dh((WI/2-RW, O_+HRL["A"][0]), (WI/2, 0), yb-5); B.dh((-WI/2, O_+HRL["B"][0]), (-WI/2+RWB, O_+HRL["B"][0]), B(0, 104)[1]) if 0 else None
B.dv((WI/2-RW, O_+HRL["B"][1]), (WI/2-RW, O_+HRL["C"][0]), B(WI/2-RW-10, 0)[0])
xr = B(W/2+BT, 0)[0]; B.dv((W/2, 0), (WI/2-RWB, O_+HRL["B"][1]), xr+7); B.dv((W/2, 0), (W/2, HH), xr+13)
B.dh((-W/2, HH), (-W/2+BX0, HH+80), yt+11, "<>*")
for q_, t_ in (("A", "#32A"), ("B", "#32B"), ("C", "#32C")): B.ld((-WI/2+(RWB if q_ == "B" else RW)-4, O_+sum(HRL[q_])/2), {"A": 50, "B": 25, "C": 55}[q_], {"A": 5, "B": 6, "C": 11}[q_], 1, t_)
ldt(B, (-W/2+BX0+3, HH+60), B(-W/2-30, HH+62), 0, "#24"); ldt(B, (g-5, YS+40), B(g-34, YS+50), 0, "#34"); ldt(B, (g-TD+4, YS-PIN), B(g-TD-10, YS-PIN+40), 0, "#35")

k = P_.k = 8
cell(S, 0, 0, 60, 60, 24, "전기박스 BKT", "SS400 2.3t / 1EA (절곡품)", "c24s")
A = V(S, 10, 20, k); A.poly(strip(BKT)); A.dh((BX0, 80), (BX0+BW, 80), A(0, 80)[1]+4); A.dv((BX0, 0), (BX0, 80), A(BX0, 0)[0]-4); A.dv((BX0+BW, 80-BR), (BX0+BW, 80), A(BX0+BW, 0)[0]+7); A.dh((BX0, 0), (W-6, 0), A(0, 0)[1]-6, "<>*")
S.LY("TEXT"); S.TX((A(BX0+BW/2, 34)), 2.2, "길이 280 (곧음)", 1)

# ================= 직선·경사 용접 단면 =================
def secweld(key, title, slope):
    P_.k = 2; view(S, key, 0, 0, 200, 130, title+" (1:2)", 60); B = V(S, 100, 30, 2)
    B.poly(strip(SEC_SLP if slope else SEC_STR))
    if slope: B.rect(-CW/2, D+NK, CW/2, D+NK+T, "THIN")
    for m in (-1, 1):
        for R_ in (RA, RBB): B.poly([(m*(WI/2-p), q) for p, q in strip(R_, 3.2, 5.2)])
        for y, z in ((PL1, -1), (PU1, 1)): chain_section(B, m, y, z, "PHANTOM")
    B.rect(-WI/2, BB, WI/2, BU); B.line((0, -8), (0, D+8), "CENTER"); xr, xl = B(W/2, 0)[0], B(-W/2, 0)[0]
    for y, d in ((r1, 7), (r2, 13), (r3, 19), (D, 25)): B.dv((W/2, 0), (WI/2-RWB+4 if y != D else W/2, y), xr+d)
    B.dv((-W/2, 0), (-WI/2+40, BB), xl-7); B.dv((-WI/2+40, BB), (-WI/2+40, BU), xl-7) if 0 else None
    B.dh((-SPC/2, r1), (SPC/2, r1), B(0, 0)[1]-6); B.dh((-W/2, 0), (W/2, 0), B(0, 0)[1]-12)
    yt = B(0, D+NK+T if slope else D)[1]
    if slope: B.dv((W/2, D), (W/2-T-FL+LIP, D+NK), xr+7); B.dh((-W/2+T+FL, D+NK), (W/2-T-FL, D+NK), yt+5)
    else: B.dh((-W/2+T+FL, D), (W/2-T-FL, D), yt+5)
    B.dh((-WI/2, r3), (-WI/2+RW, r3), B(0, D-6)[1]) if 0 else None
    a, b = ("#281", "#291") if slope else ("#28", "#29")
    B.ld((-WI/2+RW-1.6, 9), 10, 12, 1, a+" 아래 레일"); B.ld((-WI/2+RW-1.6, D-7), -12, 14, 1, b+" 위 레일"); B.ld((-20, BB+3), -55, 9, 1, "#15 연결 BAR"); B.ld((WI/2-FL, D-1), 160, 0.1, 0, "") if 0 else None
secweld("wstr", "용접: 레일과 BAR 높이", False); secweld("wslp", "용접: 레일과 BAR 높이", True)
def railsecs(key, no, name, L_, up):
    P_.k = 2; cell(S, 0, 0, 80, 70, no, name, "SS400 3.2t / 2EA (절곡품)", key); b = r2-3.2 if up else T; B = V(S, 20, 20-b/2, 2); sec = RBB if up else RA
    B.poly(strip(sec, 3.2, 5.2)); x_ = B(0, 0)[0]; B.dh((0, b), (RW, b), B(0, b)[1]-6)
    if up: B.dv((RW, r2-3.2), (RW, D-T), x_+32); B.dv((RWB, r2), (RW, r3), x_+24); B.dh((0, D-T), (RWB, r2-3.2), B(0, D-T)[1]+5)
    else: B.dv((RW, T), (RW, r1), x_+24); B.dv((0, T), (0, r1+22), x_-8)
    S.LY("TEXT"); S.TX((x_+16, B(0, b)[1]-11), 2.6, "길이 %d" % L_, 1)
for a in (("c28s", 28, "직선 아래 레일", LF, 0), ("c29s", 29, "직선 위 레일", LF, 1), ("c281s", 281, "경사 아래 레일", LS, 0), ("c291s", 291, "경사 위 레일", LS, 1)): railsecs(*a)

# ----- 32T 판에서 자르는 레일 (107C, 305A, 305D): 레이저 도면과 부품도를 같게 -----
B_ = REC.B
CUT = "SS400 32T 판 모형절단 / 2EA (%s, 폭 32)"
SUB.update({"SS400 12t × 32 / 2EA (롤 벤딩)": CUT % "12t", "SS400 16t × 32 / 2EA (롤 벤딩, 좌우 같음)": CUT % "16t", "SS400 12t × 32 / 2EA (롤 벤딩, 좌우 같음)": CUT % "12t"})
def retext(name, old, new=None, dx=0, dy=0):
    """묶음 안 글자를 바꾸거나 옮긴다 (묶음 좌표). new 가 "" 이면 지운다"""
    hit = 0
    for i, (g, a, kw) in enumerate(B_[name]):
        if g == "TX" and old in a[2]: hit += 1; B_[name][i] = (g, ((a[0][0]+dx, a[0][1]+dy), a[1], a[2] if new is None else a[2].replace(old, new))+tuple(a[3:]), kw)
    assert hit, (name, old)
def adddim(name, k, g, p, q, at): B_[name] += [("LFAC", (k,), {}), ("LY", ("DIM",), {}), (g, (p, q, at, None), {})]
# 32T 판에서 자르는 레일: 펼친 길이 대신 잘라 낼 모양의 두께와 전체 길이
retext("c32C", "펼친 길이 약 568", "32T 판에서 옆모양대로 절단")
for n_, L_ in (("c31A", "248"), ("c31D", "161")): retext(n_, " / 펼친 길이 약 "+L_, ""); retext(n_, "C3은", "C3은 절단 뒤 가공,"); retext(n_, "체인 쪽 (안쪽) 모서리", {"c31A": "안쪽", "c31D": "바깥"}[n_]+" R 면의 한쪽 모서리")
PL_ = next(a[0] for g, a, kw in B_["c32C"] if g == "PL"); XR = max(p[0] for p in PL_); YR = [p[1] for p in PL_ if abs(p[0]-XR) < 1e-6]
adddim("c32C", 4, "DIMH", min(PL_), (XR, min(YR)), 80); adddim("c32C", 4, "DIMV", (XR, min(YR)), (XR, max(YR)), XR+6)
for n_ in ("c31A", "c31D"):
    P0 = [a[0] for g, a, kw in B_[n_] if g == "PL"][1]; x_, y_ = min(p[0] for p in P0), [p[1] for p in P0]
    adddim(n_, 3, "DIMV", (x_, min(y_)), (x_, max(y_)), x_-5)
def base(n, kk, title, sub):
    s = P_.S; lib.SC = kk; q = One(); q.k = kk; q.lfac = None
    q.e(lisp_header("VX6500C sheet %02d" % n).replace("*SC* 15)", "*SC* %d)" % kk).replace("OT_1-15", "OT_1-%d" % kk))
    q.e('(defun DIMAO (p1 p2 pm ov) (command "_.DIMALIGNED" (S2 p1) (S2 p2) "_T" ov (S2 pm)))')
    q.e('(setvar "DIMTIX" 1) (setvar "DIMSOXD" 0) (setvar "DIMTMOVE" 2)')
    q.e('(defun DTE (p) (command "_.DIMTEDIT" (entlast) (S2 p)))')
    q.LY("TEXT"); q.TX((16, 281.5), 4.6, "VX6500C " + title, 0, True); q.TX((16+twid("VX6500C "+title, 4.6)*1.02+8, 281), 2.4, sub, 0); return q
def ztab(q, zone, x, yt, ws=(9, 36, 26, 15), rh=3.9, h=2.0, cols=1, rows=None):
    i = [r[1] for r in P_.allr].index("[ %s ]" % zone); j = next((t for t in range(i+1, len(P_.allr)) if P_.allr[t][0] == ""), len(P_.allr))
    rr_ = rows or P_.allr[i+1:j]; n = -(-len(rr_)//cols); P_.S = q
    for c in range(cols): P_.table(rr_[c*n:c*n+n], x+c*(sum(ws)+2), yt, ws, hd, rh, h)
    P_.S = REC
def note(q, rows, x, y, dy=4.0, h=2.1):
    q.LY("TEXT")
    for i, t in enumerate(["NOTE"]+["%d. %s" % (i+1, r) for i, r in enumerate(rows)]): q.TX((x, y-i*dy), h, t, 0)
def more(q, rows, x=16, y=20.5, dy=3.8):
    """부품표 밑 여백에 쓰는 설명"""
    q.LY("TEXT")
    for i, t in enumerate(rows): q.TX((x, y-i*dy), 2.1, t, 0)
def done(q, n, title, kk, mat="SS400"): q.check("%02d %s" % (n, title)); finish(q, n, title, kk, mat)

def row(q, y0, y1, *cells):
    for c in cells: q.fit(c[0], c[1], y0, c[2], y1, **(c[3] if len(c) > 3 else {}))
def head1(n=4):
    q = base(n, 7, "헤드-1 용접", "모든 그림 실제 크기 1:1, A3 출력 1:7 / 위는 용접 자리, 아래는 낱개 부품 (절곡 후 바깥 치수). 입체 그림은 05장")
    row(q, 197, 277, ("hweld", 14, 156), ("hweldo", 158, 274), ("hweldf", 276, 342), ("c26", 344, 406))
    row(q, 111, 195.5, ("c3", 14, 134), ("c4", 136, 288), ("c6", 290, 356), ("c5", 358, 406))
    row(q, 54, 109.5, ("c32A", 14, 78), ("c32B", 80, 138), ("c32C", 140, 224), ("c34", 226, 290), ("c35", 292, 348), ("c24s", 350, 406))
    rows = [r for r in P_.allr[1:17] if r[0] not in ("#36", "#37", "#38", "#39", "#40")]
    ztab(q, "헤드", 14, 52, cols=2, rows=rows+[("#15", "연결 BAR", "FB38 × 6t", "1")])
    note(q, ["치수는 HEAD 끝과 바닥에서 잰 값.", "레일은 #3 안쪽 레이저 마킹선에 맞춰 용접.", "좌우 판의 레일 자리는 서로 대칭.", "축은 HEAD 끝에서 %d~%d 안에서만 조절." % (XE-XS-SOUT, DLIM), "전기박스 고정과 앞 문 경첩은 현장 맞춤.", "축, 스프라켓, 카바는 05장. * 표시는 가정값."], 190, 50)
    more(q, ["레일 원호 두 개의 중심: HEAD 끝에서 %.0f, 바닥에서 아래로 %.1f. 레일 사이 체인 틈 %.1f은 좁아지면 안 됨." % (XE-CH[0], -CH[1], r3-r2), "#32C는 몸체 윗면에 붙이므로 마킹 없음. #15 BAR는 #32B 밑에, #24 BKT는 아래 끝을 몸체 윗면에 용접.", "이음은 체인 닿는 면을 갈아 단차 없게. #6의 두 날개가 만나는 모서리는 따냄."])
    done(q, n, "헤드-1 용접", 7)
def head2(n=5):
    q = base(n, 6, "헤드-2 구동부 조립", "모든 그림 실제 크기 1:1, A3 출력 1:6 (키 홈 단면만 확대) / 헤드 몸체에 볼트로 붙는 부품과 축, 스프라켓")
    row(q, 192, 277, ("drv1", 14, 92, {"k0": 4}), ("drv2", 94, 192), ("drv3", 194, 304)); iso.put(q, "헤드", 306, 192, 406, 277, "입체 참고도 (전기박스 뺀 모습)")
    row(q, 124, 190.5, ("c38", 14, 168), ("c38k", 170, 226, {"big": True}), ("brg", 228, 356)); q.fit("drvbuy", 357, 124, 406, 190.5, k=6, k0=4, frame=False)
    row(q, 54, 122.5, ("c39", 14, 106), ("c36", 164, 306), ("c37", 308, 406)); q.fit("c39t", 107, 54, 163, 122.5, k=2.2, k0=1.5, frame=False)
    ztab(q, "헤드", 14, 52, rows=[r for r in P_.allr[1:17] if r[0] in ("#36", "#37", "#38", "#39", "#40")])
    note(q, ["베어링 장공 가운데를 베어링 센터(1100)에 맞춤.", "스프라켓은 두 개의 이를 똑같이 맞춰 용접. 드릴 자국은 키 홈에서 90%%d.", "S45C는 용접 전에 예열. 베어링은 멈춤 나사로 고정.", "카바는 몸체 M8 용접 볼트에, PC판은 카바에 M5로 조립.", "체인 RF2060R A2, 약 %d링크 × 2열*. 축 그림의 점선은 몸체와 베어링 자리." % LINKS, "* 표시는 가정값."], 106, 50)
    more(q, ["카바 위아래 판은 앞판에서 접고 모서리 4곳을 용접해 막음. PC판 볼트는 M5 납작 머리만 사용 (모터 쪽 틈 4).", "회전 방지 핀은 M12 볼트와 이중 너트 (길이 약 55*), 구멍 자리는 현장 맞춤. 모터는 구매품 (참고도면 HM-TECH).", "베어링 볼트는 육각 홈붙이 (자리 두께 17 + BKT 10). 조절 볼트는 축과 같이 움직이고 끝은 축에서 256. 다른 회사 베어링이면 다시 확인."], y=20.5)
    done(q, n, "헤드-2 구동부 조립", 6)
def slope(n=6):
    q = base(n, 8, "경사 용접, 덮개", "모든 그림 실제 크기 1:1, A3 출력 1:8 (확대라고 쓴 그림만 예외) / 위는 용접 자리, 아래는 낱개 부품 (절곡 후 바깥 치수)")
    row(q, 207, 277, ("c2", 14, 232)); iso.put(q, "경사", 234, 207, 406, 277); row(q, 54, 205.5, ("c13", 232, 406))
    row(q, 107, 205.5, ("wslp", 14, 144, {"big": True})); q.LY("THIN"); Sheet.RECT(q, 14, 54, 144, 105.5)
    q.LY("TEXT"); Sheet.TX(q, (17, 101.3), 2.7, "레일 단면 실제 크기 (외주용)", 0)
    row(q, 130.5, 205.5, ("c281s", 146, 230, {"big": True, "true": (45, 82)})); row(q, 54, 129, ("c291s", 146, 230, {"big": True, "true": (105, 82)}))
    for x, i, t in ((45, 281, "경사 아래 레일"), (105, 291, "경사 위 레일")): Sheet.TX(q, (x, 63), 2.2, "%s %s" % (NUM[i], t), 1)
    ztab(q, "경사", 14, 52, rows=[r for r in P_.allr if r[0] in ("#2", "#281", "#291", "#13")]+[("#15", "연결 BAR", "FB38 × 6t", "2")])
    note(q, ["경사 프레임 길이 800은 꼭 지킬 것.", "레일은 안쪽 벽 마킹선에 맞춰 용접 (접기 전에 마킹).", "LEG는 HEAD 쪽 끝에서 240 자리. 치수는 10장.", "지시 없는 절곡 바깥 R은 4.5 이하."], 106, 50)
    more(q, ["#281은 바닥판 위에, #291은 #15 위에 놓고 벽에 용접. #291 위 끝은 몸체 윗날개에 붙임. 레일 틈 23.7은 중요 치수."], y=18)
    done(q, n, "경사 용접, 덮개", 8)
def bend(n=7):
    q = base(n, 4, "하곡 용접", "모든 그림 실제 크기 1:1, A3 출력 1:4 (확대라고 쓴 단면만 예외) / 위는 용접 자리, 아래는 낱개 부품")
    row(q, 134, 277, ("hgjoin", 14, 147)); row(q, 199, 277, ("c18", 149, 308), ("usec", 310, 406, {"big": True}))
    row(q, 134, 197.5, ("c8", 149, 217), ("c10", 219, 282), ("c9", 284, 328)); iso.put(q, "하곡", 330, 134, 406, 197.5)
    row(q, 54, 132.5, ("c7", 14, 118), ("c31A", 120, 192), ("c31B", 194, 264), ("c31C", 266, 335), ("c31D", 337, 406))
    ztab(q, "하곡", 14, 52, cols=2)
    note(q, ["레일은 #7 마킹에 맞춰 용접, 양 끝 1씩 짧음.", "이음은 체인 닿는 면을 갈아 단차 없게.", "스커트 높이는 직선 쪽 50, 경사 쪽 40.", "#7은 좌우 같음. 마킹한 앞면을 몸체 안으로.", "롤 벤딩 R은 안쪽 기준."], 190, 50)
    more(q, ["그림 왼쪽이 직선 쪽, 오른쪽 위가 경사 쪽.", "#7의 노란 짧은 선은 레일 자리 마킹 (절단 아님). 짧은 빗금 쪽에 레일 두께, 양 끝은 1 짧게."], y=18)
    done(q, n, "하곡 용접", 4)
def straight(n=8):
    q = base(n, 10, "직선 용접, 스커트", "모든 그림 실제 크기 1:1, A3 출력 1:10 (확대라고 쓴 그림만 예외) / 위는 용접 자리, 아래는 낱개 부품 (절곡 후 바깥 치수)")
    row(q, 221, 277, ("c1", 14, 306)); row(q, 185, 219.5, ("c16", 14, 306)); row(q, 149, 183.5, ("c17", 14, 306)); row(q, 113, 147.5, ("c27", 14, 306))
    row(q, 54, 111.5, ("c28s", 14, 66, {"big": True, "true": (330, 80)}), ("c29s", 68, 120, {"big": True, "true": (382, 80)}), ("c33", 122, 190), ("c14", 192, 264), ("c15", 266, 306))
    iso.put(q, "직선", 308, 221, 406, 277, lay="ISOTHIN"); row(q, 163, 219.5, ("c45", 308, 406, {"big": True})); row(q, 102, 161.5, ("wstr", 308, 406, {"big": True})); q.LY("THIN"); Sheet.RECT(q, 308, 54, 406, 100.5)
    q.LY("TEXT"); Sheet.TX(q, (311, 96.3), 2.7, "레일 단면 실제 크기 (외주용)", 0)
    for x, i, t in ((330, 28, "직선 아래 레일"), (382, 29, "직선 위 레일")): Sheet.TX(q, (x, 63), 2.2, "%s %s" % (NUM[i], t), 1)
    ztab(q, "직선", 14, 52, cols=2)
    note(q, ["직선 프레임 길이 2300은 꼭 지킬 것.", "레일은 안쪽 벽 마킹선에 맞춰 용접 (접기 전에 마킹).", "#33은 #15 위에 받침 #45을 세워 용접 (TAIL 쪽 3곳).", "스커트 막음판 #18은 하곡 부품 (자리 참고)." if 0 else "볼트 구멍은 현장 가공. * 표시는 가정값."], 190, 50)
    more(q, ["#28은 바닥판 위에, #29는 #15 위에 놓고 벽에 용접. #29 위 끝은 몸체 윗날개에 붙임. 레일 틈 23.7은 중요 치수.", "체인 RF2060R A2 기준: 날개와 레일 끝 틈 1.45, 핀 끝과 레일 틈 7.3.", "#27은 #16 바깥면에 대고 같이 뚫어 M6 × 20* 볼트, 와셔, 너트로 조립 (12곳*). 볼트 머리는 안쪽. #17은 하곡 끝에서 200 떨어져 시작."])
    done(q, n, "직선 용접, 스커트", 10)
def tail(n=9):
    q = base(n, 5, "테일 용접", "모든 그림 실제 크기 1:1, A3 출력 1:5 (509 PULLEY는 확대 그림도 있음) / 위는 용접 자리, 아래는 낱개 부품")
    row(q, 149, 277, ("tailin", 14, 196)); row(q, 214.5, 277, ("tail2", 198, 302), ("tailaa", 304, 368)); iso.put(q, "테일", 370, 214.5, 406, 277)
    row(q, 149, 213, ("c11", 198, 288), ("c41", 290, 347), ("c42", 349, 406))
    row(q, 54, 147.5, ("c43", 14, 100), ("c44", 102, 204, {"big": True, "k": 1.5, "at": (-5, 0), "true": (195, 122)}), ("c12", 206, 344)); row(q, 101.5, 147.5, ("c19", 346, 406)); row(q, 54, 100, ("c151", 346, 406))
    ztab(q, "테일", 14, 52, cols=2)
    note(q, ["#41, #42, #43은 옆판 #11에, #44는 #43 구멍에 끼워 용접.", "#41 안쪽 면은 직선 레일(18.3, 87.5)과 단차 없이 갈기.", "좌우 PULLEY 머리 가운데 간격 156.2.", "#19은 TAIL COVER 위, 좌우 스커트 사이에 용접."], 190, 50)
    done(q, n, "테일 용접", 5)
def leg(n=10):
    q = base(n, 8, "다리발 용접", "모든 그림 실제 크기 1:1, A3 출력 1:8 / 위는 용접 자리, 아래는 낱개 부품")
    q.fit("leg", 14, 98, 316, 277, k0=6, frame=False); q.LY("THIN"); Sheet.RECT(q, 14, 98, 316, 277)
    q.fit("c20", 318, 161, 406, 277); q.fit("c21", 318, 98, 406, 159.5); row(q, 54, 96.5, ("c22", 14, 130), ("c23", 132, 248)); iso.put(q, "다리발", 250, 54, 406, 96.5)
    note(q, ["LEG 위 끝은 경사 프레임 HEAD 쪽 끝에서 240 자리.", "바닥에서 LEG 위 끝까지 800.", "캐스터 높이 210은 볼트로 조절해 맞춤.", "캐스터 종류와 볼트 구멍은 현장 맞춤.", "* 표시는 가정값."], 18, 50)
    done(q, n, "다리발 용접", 8)
IDX = [(1, "전체 조립도"), (2, "전체 조립도 (제3각법)"), (3, "레일 연결도"), (4, "헤드-1 용접"), (5, "헤드-2 구동부 조립"), (6, "경사 용접, 덮개"), (7, "하곡 용접"), (8, "직선 용접, 스커트"), (9, "테일 용접"), (10, "다리발 용접")]
def whole():
    """01 전체 조립도, 03 레일 연결도: 원래 크기 그대로"""
    lib.DIMTXT = 3.0
    k = 12; S = start(k, "VX6500C sheet 01"); head(S, "VX6500C 전체 조립도", "01장 / 실제 크기 1:1, A3 출력 1:12 (프레임 단면만 확대)"); S.place("asm")
    notes(S, ["* 표시는 가정값. 바닥~베어링 센터 1100 기준.", "바닥~몸체 밑면 (%.0f)은 1100과 경사 800에서 계산." % YB, "점선은 연결 BAR, HEAD BOTTOM, 드레인.", "#14와 #17은 보는 쪽 반대편.", "좌우 체인 간격 156.2, 날개 구멍 간격 113.3."], 114, 166, 4.4)
    S.TX((166, 87), 2.8, "장 구성", 0); S.TX((166, 82.5), 2.0, "부품 번호 앞자리: 1 헤드, 2 경사, 3 하곡, 4 직선, 5 테일, 6 다리발", 0)
    for i, (n, t) in enumerate(IDX): S.TX((166, 77-i*4), 2.3, "%02d  %s" % (n, t), 0)
    finish(S, 1, "전체 조립도", k)
    k = 10; S = start(k, "VX6500C sheet 03"); head(S, "VX6500C 레일 연결도", "03장 / 실제 크기 1:1, A3 출력 1:10 (이음 4곳만 확대 4배)")
    for q in ("railrun", "jt1", "jt2", "jt3", "jt4", "railtab"): S.place(q)
    notes(S, ["헤드와 하곡은 레일도면, 직선·경사·테일은 수정도면 값.", "이음 4곳 모두 체인 닿는 면 높이가 18.3, 63.8, 87.5로 같음.", "이음은 단차 없이 갈기. 높이는 바닥판 밑면(둥근 곳은 바깥 면)에서 잰 값."], dy=4.6)
    finish(S, 3, "레일 연결도", k); lib.DIMTXT = 2.5
if __name__ == "__main__":
    whole()
    for f_ in (head1, head2, slope, bend, straight, tail, leg): f_()

# -*- coding: utf-8 -*-
"""절곡도 (한 부품 한 장, 딱 보면 알게): 407, 408, 502, 304, 104, 406. 삼각법 정면도, 평면도, 우측면도 + 전개도(절곡선, 각도, 방향).
확대도 없음 (주원 님). 전개도에는 치수 없음. 긴 407, 408은 가운데를 끊어 그리고, DXF 아래쪽에 온 길이 1:1 전개도를 둔다.  사용: python3 detail.py 출력폴더 (407, 408만)"""
import sys
from skirts import P, T, TA, OUT, F, make, math, os, ezdxf
from shapely.geometry import Polygon, Point
from flat import flat, RI, KF, layer
FL20 = 20.0; KP = 7.5; DS = "OT_1-7.5"
class D_:
    """k: A3 출력 1:k. 좌표는 용지 mm, 모형 = 용지 × k"""
    def __init__(s, doc, x0, k, wd=420, dt=3.5): s.m = doc.modelspace(); s.x0 = x0; s.K = k; s.wd = wd; s.dt = dt; s.az = 2.6
    def p(s, q): return (s.x0+q[0]*s.K, q[1]*s.K)
    def pl(s, pts, closed=False, lay="외형선"): s.m.add_lwpolyline([s.p(q) for q in pts], close=closed, dxfattribs={"layer": lay, "ltscale": s.K})
    def tx(s, q, h, t, a=TA.LEFT, c=None):
        e = s.m.add_text(t, height=h*s.K, dxfattribs={"layer": "문자", "style": "OT_KOR"}).set_placement(s.p(q), align=a)
        if c: e.dxf.color = c
    def title(s, x, y, t, sub=""):
        s.tx((x, y), 4, t); w = sum(5.5 if ord(c) > 255 else 3 for c in t); s.pl([(x, y-1.8), (x+w, y-1.8)], lay="가는선")
        if sub: s.tx((x+w+4, y), 3, sub)
    def _ov(s, lf): return {"dimlfac": lf, "dimscale": s.K, "dimtxt": s.dt, "dimasz": s.az}
    def dim(s, a, b, base, ang=0, lf=1.0, text="<>", loc=None, rot=None):
        d = s.m.add_linear_dim(text_rotation=rot, base=s.p(base), p1=s.p(a), p2=s.p(b), angle=ang, dimstyle=DS, override=s._ov(lf), text=text, dxfattribs={"layer": "치수선"})
        if loc: d.set_location(s.p(loc))
        d.render()
    def dal(s, a, b, off, lf=1.0): s.m.add_aligned_dim(p1=s.p(a), p2=s.p(b), distance=off*s.K, dimstyle=DS, override=s._ov(lf), dxfattribs={"layer": "치수선"}).render()
    def ang(s, c, r, a0, a1, t, at, h=3.5): s.m.add_arc(s.p(c), r*s.K, a0, a1, dxfattribs={"layer": "치수선"}); s.tx(at, h, t, TA.MIDDLE_CENTER, 40)
    def ld(s, a, b, t, right=True, h=3.5):
        c = (b[0]+(3 if right else -3), b[1]); n = math.dist(a, b); u = ((b[0]-a[0])/n, (b[1]-a[1])/n); s.pl([a, b, c], lay="치수선")
        s.m.add_solid([s.p(a), s.p((a[0]+2.6*u[0]-.45*u[1], a[1]+2.6*u[1]+.45*u[0])), s.p((a[0]+2.6*u[0]+.45*u[1], a[1]+2.6*u[1]-.45*u[0]))], dxfattribs={"layer": "치수선"})
        s.tx((c[0]+(1 if right else -1), c[1]-h/2), h, t, TA.LEFT if right else TA.RIGHT, 40)
    def frame(s, no, name, spec, note, wt="미산출", tk="2.3t", qty="1", rows=None):
        """늘 쓰는 원탑 표제란 (lib.title_block_std 와 같은 칸), 부품표, NOTE. 용지 오른쪽 아래에 붙임"""
        w = s.wd; d = w-420; R = lambda a, b, c, e, l: s.pl([(a+d, b), (c+d, b), (c+d, e), (a+d, e)], True, l); tc = lambda x, y, h, t, a=TA.LEFT: s.tx((x+d, y), h, t, a)
        s.pl([(0, 0), (w, 0), (w, 297), (0, 297)], True, "도면틀"); s.pl([(10, 10), (w-10, 10), (w-10, 287), (10, 287)], True, "도면틀_굵게")
        if spec: s.tx((16, 275), 7, "%s  %s" % (no, name)); s.tx((16, 266), 4, spec)
        def cell(a, b, c, e, lab, val, h): R(a, b, c, e, "도면틀"); tc(a+1.5, e-3.1, 1.6, lab); val and tc((a+c)/2, (b+e)/2-1.2, h, val, TA.CENTER)
        R(270, 40, 350, 52, "도면틀"); K = s.K
        st = lambda r: [(*s.p((275+d, 44.6-r)), 0), (*s.p((284+d, 44.6-r)), 1), (*s.p((284+d, 44.6+r)), 0), (*s.p((275+d, 44.6+r)), 1)]
        hs = lambda lay, *ps: [h.paths.add_polyline_path(p, is_closed=True, flags=1 if n == 0 else 16) for h in [s.m.add_hatch(dxfattribs={"layer": lay})] for n, p in enumerate(ps)]
        for r in (2.4, 1.4): s.m.add_lwpolyline(st(r), format="xyb", close=True, dxfattribs={"layer": "로고"})
        hs("로고", st(2.4), st(1.4))
        for a, b, c, e in ((276.2, 47.3, 278.8, 49.8), (279.8, 47.3, 283.2, 50.2)): R(a, b, c, e, "로고2"); hs("로고2", [(*s.p(q), 0) for q in ((a+d, b), (c+d, b), (c+d, e), (a+d, e))])
        tc(289, 46.8, 3.3, "ONE TOP CONVEYOR"); s.m[-1].dxf.style = "OT_KORB"; tc(289, 42.4, 2, "원탑콘베이어")
        cell(350, 40, 410, 52, "도번 DWG NO.", "%s" % no, 3.6); cell(270, 28, 410, 40, "도명 TITLE", "VX6500C %s" % name, 3.6)
        for a, c, l, v, h in ((270, 298, "재질", "SS400", 2.8), (298, 319, "수량", qty, 3), (319, 342, "후처리", "미확정", 2.8), (342, 363, "중량", wt, 2.8), (363, 381, "척도", "1:1", 2.6)): cell(a, 10, c, 28, l, v, h)
        cell(381, 10, 410, 28, "투상법", "", 2); s.pl([(384.5+d, 15.2), (391+d, 16.4), (391+d, 20), (384.5+d, 21.2)], True, "도면틀")
        for r in (3, 1.6): s.m.add_circle(s.p((400+d, 18.2)), r*K, dxfattribs={"layer": "도면틀"})
        tc(395.5, 11.4, 1.6, "제3각법", TA.CENTER); cell(220, 10, 236, 22, "작성", "", 3); cell(236, 10, 252, 22, "검도", "", 3); cell(252, 10, 270, 22, "일자", "2026-12-29", 1.8); R(270, 10, 410, 52, "도면틀_굵게")
        rows = rows or [(no, name, tk, qty)]; x = 270; y = 60+6*len(rows)                                                      # 부품표 (표제란 위)
        for r, row in enumerate((("NO", "품명", "규격", "수량"), *rows)):
            a = x
            for wd, v in zip((20, 66, 32, 22), row): R(a, y-6*r-6, a+wd, y-6*r, "도면틀"); tc(a+wd/2, y-6*r-4, 2.4, str(v), TA.CENTER); a += wd
        s.tx((16, 46), 3.4, "NOTE")
        for i, t in enumerate(note): s.tx((16, 39.5-i*6.5), 3.2, t)
    def iso(s, faces, edges, box, vx=(.80, -.22), vy=(.55, .42), names=()):
        """입체: 면(3차원 다각형)에 가린 선은 빼고 그린다. x 오른쪽, y 뒤쪽, z 위"""
        # 보는 방향 (화면에서 한 점이 되는 방향), 앞쪽 = y가 작은 쪽
        pr = lambda q: (q[0]*vx[0]+q[1]*vy[0], q[0]*vx[1]+q[1]*vy[1]+q[2]); dx, dy = -vy[0]/vx[0], 1.0; dv = (dx, dy, -(dx*vx[1]+dy*vy[1]))
        if dv[1] > 0: dv = tuple(-c for c in dv)
        F_ = []
        for f in faces:
            a = f[0]; best = None
            for i in range(1, len(f)-1):
                u, w = [f[i][j]-a[j] for j in range(3)], [f[i+1][j]-a[j] for j in range(3)]; n = (u[1]*w[2]-u[2]*w[1], u[2]*w[0]-u[0]*w[2], u[0]*w[1]-u[1]*w[0])
                if best is None or math.hypot(*n) > math.hypot(*best): best = n
            nd = sum(best[j]*dv[j] for j in range(3))
            if abs(nd) > 1e-6*math.hypot(*best): F_.append((Polygon([pr(q) for q in f]).buffer(0), a, best, nd))
        def seen(q):
            c = Point(pr(q))
            for pg, a, n, nd in F_:
                t = sum(n[j]*(a[j]-q[j]) for j in range(3))/nd       # q + t*dv 가 면 위
                if t > .5 and pg.contains(c) and pg.exterior.distance(c) > .05: return False
            return True
        B = [pr(q) for f in faces for q in f]; x0, x1 = min(b[0] for b in B), max(b[0] for b in B); y0, y1 = min(b[1] for b in B), max(b[1] for b in B)
        k = min((box[2]-box[0])/(x1-x0), (box[3]-box[1])/(y1-y0)); ox = (box[0]+box[2])/2-(x0+x1)/2*k; oy = (box[1]+box[3])/2-(y0+y1)/2*k; g = lambda q: (ox+pr(q)[0]*k, oy+pr(q)[1]*k)
        for e in edges:
            pts = []
            for a, b in zip(e, e[1:]):
                n = max(2, int(math.dist(a, b)/1.0)); pts += [tuple(a[j]+(b[j]-a[j])*i/n for j in range(3)) for i in range(n)]
            pts.append(e[-1]); run = []
            for q in pts:
                if seen(q): run.append(q)
                else:
                    if len(run) > 2: s.pl(thin([g(r) for r in run]))
                    run = []
            if len(run) > 2: s.pl(thin([g(r) for r in run]))
        return g
def thin(p):
    """한 직선 위의 가운데 점 빼기"""
    o = [p[0]]
    for i in range(1, len(p)-1):
        a, b, c = o[-1], p[i], p[i+1]
        if abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])) > 1e-3*math.dist(a, c): o.append(b)
    return o+[p[-1]]

def bend(be):
    """접는 각 be(라디안) → 바깥 모서리에서 곧은 곳까지, 빠지는 값"""
    ss = (RI+T)*math.tan(be/2); return ss, 2*ss-be*(RI+KF*T)
S90, B90 = bend(math.pi/2); OUT90 = -B90                                   # 바깥 모서리 밖으로 나가는 날개 = 날개폭 + OUT90
ISO = "입체 그림"; FLAT = []                                                # 온 크기 전개도: (번호, 이름, 외형, [(절곡선, 글)], 롤 선)
NT = "안쪽 R%g*, K값 %g*로 펼침 (* 가정값). 업체 절곡기 값이 다르면 업체 값으로." % (RI, KF)
def fold(q): return "절곡 %s" % q
def pair(doc, x0):
    """407, 408 한 장 (A3, 출력 1:7.5): 부품마다 온 길이 1:1 삼면도 + 전개도, 끊지 않음"""
    k = KP; S = D_(doc, x0, k, 420, 2.5); S.az = 1.8; fs = {no: flat(no) for no in (407, 408)}; wt = sum(Polygon(v[0]).area for v in fs.values())*T*7.85e-6
    S.frame("407, 408", "TAIL SKIRT", None, ["치수는 바깥 면 기준.", "전개: 안쪽 R%g*, K %g* (* 가정값, 업체 절곡기 값에 맞춤)" % (RI, KF)], "약 %.1f kg" % wt, qty="1 SET", rows=[(n_, "TAIL SKIRT (%s 쪽)" % t, "2.3t", 1) for n_, t in ((407, "긴"), (408, "짧은"))])
    S.pl([(10, 178), (410, 178)], lay="도면틀"); part(S, 407, *fs[407], 278, 255, 231, 197); part(S, 408, *fs[408], 168, 149, 124.5, 91)
def part(S, no, pts, bl, v, yh, yp, yf, yl):
    """yh 이름, yp 평면도 아래, yf 정면도 아래, yl 전개도 윗변"""
    k = S.K; lg = no == 407; w = P.IN+P.OR if lg else P.IN-P.OL; L = 2389.5 if lg else 2189.5; H = P.SH_; RS, LT = P.RS, P.LT; fl = LT-P.CUT; be = 180-v["안쪽각"]; ox = 34; bx = lambda x: ox+x/k; e = bx(L)
    S.tx((16, yh), 5.5, "%d  TAIL SKIRT (%s)" % (no, "긴 쪽" if lg else "짧은 쪽"))
    def seg(a, b, y, lay="외형선"): S.pl([(bx(a[0]), y+a[1]/k), (bx(b[0]), y+b[1]/k)], lay=lay)
    def loop(P_, y):
        for a, b in zip(P_, P_[1:]+P_[:1]): seg(a, b, y)
    U = (lambda u: u) if lg else (lambda u: w-u); S.title(16, yp+w/k+4, "평면도")
    ic = fl+P.CUT*T/w; seg((LT, U(0)), (L, U(0)), yp); seg((L, U(0)), (L, U(w)), yp); seg((ic, U(w-T)), (LT, U(0)), yp); loop([(0, U(w)), (L, U(w)), (L, U(w-T)), (0, U(w-T))], yp)
    S.dim((e, yp), (e, yp+w/k), (e+5, yp), 90, loc=(e+(10 if lg else 11.5), yp+w/k/2), rot=0)
    f = lambda x, z: (bx(x), yf+z/k); S.title(16, yf+H/k+(4.5 if lg else 6.5), "정면도")
    loop([(LT, 0), (L, 0), (L, H), (0, H)]+([(0, RS), (fl, RS)] if lg else [(0, P.RZ), (LT-P.TL, P.RZ)]), yf); seg((fl, RS), (L, RS), yf); z0 = RS if lg else P.RZ; b1 = fl if lg else LT-P.TL; y1 = yf-7
    S.dim(f(0, z0), f(b1, z0), (ox, y1), loc=(ox-5.5 if lg else ox-5, y1+1.9)); S.dim(f(b1, z0), f(LT, 0), (ox, y1), loc=(bx(LT)+6, y1+1.9) if lg else None)
    S.dim(f(0, z0), f(LT, 0), (ox, yf-14)); S.dim(f(LT, 0), f(L, 0), (ox, yf-14)); S.dim(f(0, z0), f(L, 0), (ox, yf-21))
    S.dim(f(0, z0), f(0, H), (ox-5, yf), 90, text="<>" if lg else "18", loc=(ox-10, yf+(H+z0)/2/k+(0 if lg else .3)), rot=0)
    if not lg: S.dim(f(LT, 0), f(0, z0), (ox-5, yf), 90, text="32", loc=(ox-10, yf+z0/2/k), rot=0)
    # 우측면도: 앞이 왼쪽
    sx = e+(22 if lg else 40); c = lambda q: (sx+(q[0] if lg else w-q[0])/k, yf+q[1]/k); an = math.atan2(RS, w); n = (-math.sin(an), math.cos(an)); S.title(sx-4, yf+H/k+(8 if lg else 4.5), "우측면도")
    S.pl([c(q) for q in [(0, 0), (w, RS), (w, H), (w-T, H), (w-T, (w-T)*math.tan(an)+T/math.cos(an)), (T*n[0], T*n[1])]], True)
    S.dim(c((0, 0)), c((w, 0)), (sx, y1), loc=None if lg else (sx+w/k+9.5, y1), rot=None if lg else 0); sd = 1 if lg else -1; b0 = sx+w/k if lg else sx
    S.dim(c((w, 0)), c((w, RS)), (b0+sd*4, yf), 90, loc=(b0+sd*8.6, yf-2.6), rot=0); S.dim(c((w, 0)), c((w, H)), (b0+sd*13, yf), 90, loc=(b0+sd*16.2, yf+H/2/k), rot=0)
    ci = c((w, RS)); ia = v["안쪽각"]; S.ang(ci, 3, 90 if lg else 90-ia, 90+ia if lg else 90, "%.1f°" % ia, (ci[0]-sd*8.5, ci[1]+3.6), 2.5)
    S.title(16, yl+4, "전개도"); loop(pts, yl); seg(bl[0], bl[1], yl, "절곡선"); q = (bx(L)-30, yl+bl[0][1]/k); how = "%s %.1f° 접음" % ("앞으로" if lg else "뒤로", be)
    S.ld(q, (e+5, q[1]+5), how, h=3.5); FLAT.append((no, "TAIL SKIRT", pts, [(bl, how)], []))
def skirt(doc, x0, no):
    """104, 304: 앞면 + 위쪽 두 변을 뒤로 접은 날개 20"""
    up = no == 104; pts = [tuple(q) for q in (P.SKU if up else P.SKB)]; k = 2.5 if up else 1.75; S = D_(doc, x0, k); R = P.RU+T if up else P.RB-P.D; nm = "상곡 SKIRT" if up else "하곡 SKIRT"
    if up: a, b, c, cd, lo = pts[1], pts[2], pts[3], pts[4], pts[0]
    else: a, b, c, cd, lo = pts[1], pts[2], pts[3], pts[4], pts[0]
    S.frame(no, nm, "SS400 2.3t / 본도 1장, 대칭 1장", ["1. 두 변의 날개를 모두 뒤로 90° 접음.", "2. 대칭은 본도를 좌우로 뒤집은 모양.", "3. "+NT]); xs = [q[0] for q in pts]; ys = [q[1] for q in pts]; X0, X1, Y0, Y1 = min(xs), max(xs), min(ys), max(ys)
    unit = lambda p, q: ((q[0]-p[0])/math.dist(p, q), (q[1]-p[1])/math.dist(p, q)); t1, t2 = unit(b, a), unit(b, c); nn = lambda t, s: (-t[1]*s, t[0]*s)
    n1 = max((nn(t1, 1), nn(t1, -1)), key=lambda q: q[1]); n2 = max((nn(t2, 1), nn(t2, -1)), key=lambda q: q[1]); at = lambda t, n, u, d: (b[0]+t[0]*u+n[0]*d, b[1]+t[1]*u+n[1]*d)
    ou = FL20+OUT90; vs = S90*math.tan(math.pi/6)*(1 if up else -1); ue = vs if up else ou/math.sqrt(3)+1.5; V_ = at(t1, n1, vs, -S90); assert math.dist(V_, at(t2, n2, vs, -S90)) < 1e-6
    out = [lo, (a[0]+n1[0]*ou, a[1]+n1[1]*ou), at(t1, n1, ue, ou), V_, at(t2, n2, ue, ou), (c[0]+n2[0]*ou, c[1]+n2[1]*ou)]+pts[4:]; ub = vs+(S90-B90/2)*(ue-vs)/(S90+ou)
    bl = [(at(t1, n1, ub, -B90/2), (a[0]-n1[0]*B90/2, a[1]-n1[1]*B90/2)), (at(t2, n2, ub, -B90/2), (c[0]-n2[0]*B90/2, c[1]-n2[1]*B90/2))]; assert Polygon(out).is_valid
    # 정면도
    ox, oy = 44, 152 if up else 146; f = lambda q: (ox+(q[0]-X0)/k, oy+(q[1]-Y0)/k); top, bot = f((0, Y1))[1], oy; S.pl([f(q) for q in pts], True)
    I = P.band([a, b, c], 2*T); I = I[:3] if Polygon(pts).buffer(.01).contains(Point(I[1])) else I[3:]; S.pl([f(q) for q in I], lay="숨은선"); S.title(16, top+(7 if up else 9), "정면도")
    r = f((X1, 0))[0]; S.dim(f(a), f(lo), (r+9, oy) if up else (ox-9, oy), 90); S.dim(f((X0, Y0)), f((X1, Y0)), (ox, bot-(17 if up else 9))); S.dim(f((X1, Y0)), f((X1, Y1)), (r+(18 if up else 10), oy), 90)
    m = pts[14]; S.ld(f(m), (f(m)[0]+(10 if up else 6), f(m)[1]-(12 if up else 13)), "R%.1f" % R)
    if up: S.dal(f(c), f(b), 7); S.dal(f(c), f(cd), -8); S.dim(f(b), f(a), (ox, f(a)[1]+8)); S.tx((f(b)[0]+5, f(b)[1]-9), 3.5, "120°", TA.LEFT, 40)
    else: S.dim(f(a), f(b), (ox, f(a)[1]+9)); S.dal(f(b), f(c), 8); S.dal(f(c), f(cd), 7); S.tx((f(b)[0]-1, f(b)[1]-9), 3.5, "120°", TA.CENTER, 40)
    # 평면도 (앞이 아래)
    yp = top+(20 if up else 24); g = lambda x, y: (ox+(x-X0)/k, yp+y/k); S.title(16, yp+FL20/k+5, "평면도"); S.pl([g(X0, 0), g(X1, 0), g(X1, T), g(max(a[0], c[0]) if not up else X1, T)])
    if up: S.pl([g(X0, 0), g(X0, FL20), g(X1, FL20), g(X1, 0)]); S.pl([g(b[0], 0), g(b[0], FL20)])
    else:
        S.pl([g(0, 0), g(0, FL20), g(b[0]-ue, FL20), g(b[0], 1.5), g(b[0]+ue*t2[0], FL20), g(c[0], FL20), g(c[0], 0)])
    S.dim(g(X1, 0), g(X1 if up else c[0], FL20), (r+9, yp), 90, loc=(r+7.2, yp+FL20/k+5) if up else None)
    # 우측면도 (앞이 왼쪽)
    sx = r+(38 if up else 34); z = lambda y, h_: (sx+y/k, oy+(h_-Y0)/k); S.title(sx-6, top+(7 if up else 9), "우측면도")
    S.pl([z(0, Y0), z(T, Y0), z(T, Y1-(T if up else 0)), z(0, Y1)] if 0 else [z(0, Y0), z(T, Y0), z(T, Y1-(T if up else 0))]); S.pl([z(0, Y0), z(0, Y1), z(FL20, Y1)])
    if up: S.pl([z(FL20, Y1), z(FL20, c[1]-T/2), z(T, c[1]-T/2)]); S.pl([z(T, Y1-T), z(FL20, Y1-T)])
    else: S.pl([z(FL20, Y1), z(FL20, b[1]+ue*t2[1]), z(T, b[1])]); S.pl([z(T, b[1]), z(FL20, b[1]), z(FL20, b[1]-T), z(T, b[1]-T)])
    S.dim(z(0, Y0), z(FL20, Y0), (sx, oy-9), loc=(sx+FL20/k+6, oy-7.2) if up else None)
    # 입체 (뒤쪽에서)
    def solid(box):
        w = lambda q, y: (q[0], y, q[1]); fc = [[w(q, 0) for q in pts]]; ed = [[w(q, 0) for q in pts+[pts[0]]]]
        for u, e_, t in ((a, b, t1), (c, b, t2)):
            j = (b[0]+t[0]*(max(ue, 0)), b[1]+t[1]*max(ue, 0)); fc.append([w(u, 0), w(b, 0), w(j, FL20), w(u, FL20)]); ed += [[w(b, 0), w(j, FL20), w(u, FL20), w(u, 0)]]
        S.iso(fc, ed, box, vx=(.92, -.16), vy=(.75, .70))
    S.title(16, 122, ISO); solid((34, 58, 130, 112))
    # 전개도 본도, 대칭
    def fl(ox, oy, sg, t):
        x_ = [q[0] for q in out]; y_ = [q[1] for q in out]; h = lambda q: (ox+((q[0]-min(x_)) if sg > 0 else (max(x_)-q[0]))/k, oy+(q[1]-min(y_))/k); S.pl([h(q) for q in out], True)
        for l in bl: S.pl([h(q) for q in l], lay="절곡선")
        S.title(ox-14, oy+(max(y_)-min(y_))/k+9, t); mid = lambda l, u: (l[0][0]*(1-u)+l[1][0]*u, l[0][1]*(1-u)+l[1][1]*u)
        rt = (sg > 0) != up; q = h(mid(bl[0], .93)); S.ld(q, (q[0]+(3 if rt else -3), q[1]-8), "뒤로 90° 접음", rt, 3.8)
        q = h(mid(bl[1], .6)); s_ = 1 if (sg > 0) != up else -1; e_ = h((max(x_), 0))[0] if s_ == (1 if sg > 0 else 1) else ox
        if up: S.ld(q, (q[0]+sg*20, q[1]-6+0), "뒤로 90° 접음", sg > 0, 3.8) if 0 else S.ld(q, ((q[0]-sg*16), q[1]+9), "뒤로 90° 접음", sg < 0, 3.8)
        else: S.ld(q, (q[0]-sg*20, q[1]+6), "뒤로 90° 접음", sg < 0, 3.8)
    fl(262 if up else 268, 164 if up else 160, 1, "전개도 (본도 1장)"); fl(262 if up else 268, 64 if up else 62, -1, "전개도 (대칭 1장)")
    FLAT.append((no, nm+" 본도", out, [(l, "뒤로 90° 접음") for l in bl], [])); mi = lambda q: (-q[0], q[1]); FLAT.append((no, nm+" 대칭", [mi(q) for q in out], [(tuple(mi(q) for q in l), "뒤로 90° 접음") for l in bl], []))
def chute(doc, x0):
    k = 2.5; S = D_(doc, x0, k); L, H, W = 330.0, 55.0, 30.0; ox = 40
    S.frame(406, "DRAIN CHUTE*", "SS400 2.3t / 1EA*", ["1. 앞과 양 옆을 위로 접음. 위와 몸체 쪽은 뚫림.", "2. 접은 뒤 앞 모서리 두 곳은 용접.", "3. "+NT])
    y1, y2 = 226, 178; S.title(16, y1+W/k+8, "평면도"); q = lambda a, b: (ox+a/k, y1+b/k)
    S.pl([q(0, 0), q(L, 0), q(L, W), q(0, W)], True); S.pl([q(T, W), q(T, T), q(L-T, T), q(L-T, W)]); S.dim(q(L, 0), q(L, W), (ox+L/k+9, y1), 90); S.tx(q(L/2, W+6), 3.2, "몸체 쪽 (뚫림)", TA.CENTER)
    q = lambda a, b: (ox+a/k, y2+b/k); S.title(16, y2+H/k+7, "정면도"); S.pl([q(0, 0), q(L, 0), q(L, H), q(0, H)], True); S.pl([q(T, H), q(T, T), q(L-T, T), q(L-T, H)], lay="숨은선"); S.dim(q(0, 0), q(L, 0), (ox, y2-9)); S.dim(q(0, 0), q(0, H), (ox-9, y2), 90)
    sx = ox+L/k+30; q = lambda a, b: (sx+a/k, y2+b/k); S.title(sx-6, y2+H/k+7, "우측면도"); S.pl([q(0, 0), q(W, 0), q(W, H), q(0, H)], True); S.pl([q(T, H), q(T, T), q(W, T)], lay="숨은선"); S.dim(q(0, 0), q(W, 0), (sx, y2-9)); S.tx(q(W+8, H/2-3), 3, "몸체 쪽")
    d = H+OUT90; z = S90*2-B90-S90; j = T+.2; A = [(0, -d), (0, -z), (S90, S90), (-z, j), (-d, j), (-d, W)]; out = A+[(L-x, y) for x, y in A[::-1]]; b_ = B90/2; assert Polygon(out).is_valid
    bl = [((S90*.8, b_), (L-S90*.8, b_)), ((b_, S90*.8), (b_, W)), ((L-b_, S90*.8), (L-b_, W))]; fx, fy = 62, 118; q = lambda a: (fx+a[0]/k, fy+(a[1]-W)/k); S.title(16, 136, "전개도 (절곡 3곳)")
    S.pl([q(a) for a in out], True); [S.pl([q(a) for a in l], lay="절곡선") for l in bl]; S.tx(q((L/2, W/2-1)), 3.2, "바닥", TA.CENTER); S.tx(q((L/2, -d/2-6)), 3.2, "앞", TA.CENTER)
    p = q((L*.75, b_)); S.ld(p, (p[0]+5, p[1]-26), "위로 90° 접음", h=3.8); p = q((b_, W*.6)); S.ld(p, (p[0]+8, fy+6), "위로 90° 접음", h=3.8); p = q((L-b_, W*.6)); S.ld(p, (p[0]+7, fy+6), "위로 90° 접음", h=3.8); S.tx((16, fy-W/k-8), 3, "보이는 면이 안쪽 면")
    fc = [[(0, 0, 0), (L, 0, 0), (L, 0, H), (0, 0, H)], [(0, 0, 0), (L, 0, 0), (L, W, 0), (0, W, 0)]]+[[(x, 0, 0), (x, W, 0), (x, W, H), (x, 0, H)] for x in (0, L)]
    S.title(276, 252, ISO); S.iso(fc, [[*f, f[0]] for f in fc], (276, 200, 400, 244), vx=(-.88, -.20), vy=(-.5, -.62)); S.tx((276, 194), 3, "몸체 쪽(뚫린 쪽)에서 본 모양"); FLAT.append((406, "DRAIN CHUTE", out, [(l, "위로 90° 접음") for l in bl], []))
def cover(doc, x0):
    k = 2.5; S = D_(doc, x0, k); RT, LT, W = P.RT, P.LT, P.W; B = P.band(P.TC, 2*P.h); n = len(P.TC); o1, o2, i2, i1 = B[n-2], B[n-1], B[n], B[n+1]; be = math.atan2(o1[1]-o2[1], o2[0]-o1[0]); ss, bd = bend(be); an = math.degrees(be)
    S.frame(502, "TAIL COVER", "SS400 2.3t / 1EA (롤 + 절곡)", ["1. 반원은 롤, 위 끝 한 곳만 절곡.", "2. 전개도는 접었을 때 안쪽이 되는 면이 보임.", "3. "+NT, "4. 롤 구간은 판 두께 가운데 길이로 펼침."])
    ox, oy = 62, 88; f = lambda q: (ox+q[0]/k, oy+q[1]/k); h2 = 2*RT; S.title(16, oy+h2/k+13, "정면도"); S.pl([f(q) for q in B], True); S.pl([f((-RT-6, RT)), f((RT*.4, RT))], lay="중심선"); S.pl([f((0, RT*.6)), f((0, RT*1.4))], lay="중심선")
    S.dim(f((0, 0)), f((LT, 0)), (ox, oy-9)); S.dim(f((LT, 0)), f((0, h2)), (ox+LT/k+9, oy), 90); m = ((RT-T)*math.cos(math.radians(205)), RT+(RT-T)*math.sin(math.radians(205))); S.ld(f(m), (f(m)[0]+9, f(m)[1]-5), "안쪽 R%.1f" % (RT-T), h=3.2)
    S.dim(f((0, h2-T)), f(i1), (ox, oy+h2/k-9), loc=(ox-6, oy+h2/k-7.2)); S.dal(f(i1), f(i2), 8); S.tx((f(i1)[0]+5, f(i1)[1]-10), 3.5, "%.1f°" % (180-an), TA.LEFT, 40)
    yp = 164; g = lambda x, y: (ox+x/k, yp+y/k); S.title(16, yp+W/k+4, "평면도"); S.pl([g(-RT, 0), g(LT, 0), g(LT, W), g(-RT, W)], True); [S.pl([g(x, 0), g(x, W)]) for x in (o1[0], o2[0])]; S.dim(g(LT, 0), g(LT, W), (ox+LT/k+9, yp), 90)
    sx = 132; q = lambda a, b: (sx+a/k, oy+b/k); S.title(sx-4, oy+h2/k+13, "우측면도"); S.pl([q(0, 0), q(W, 0), q(W, h2), q(0, h2)], True); [S.pl([q(0, y), q(W, y)]) for y in (T, i2[1], o2[1])]; S.dim(q(0, 0), q(W, 0), (sx, oy-9))
    # 전개도: 아래 끝이 왼쪽
    ro = math.pi*(RT-P.h); A_, B_ = o1[0], math.dist(o1, o2); Lf = LT+ro+A_+B_-bd; yb = LT+ro+A_-bd/2; out = [(0, 0), (Lf, 0), (Lf, W), (0, W)]; bl = ((yb, 0), (yb, W)); rl = [((x, 0), (x, W)) for x in (LT, LT+ro)]
    fx, fy = 256, 158; q = lambda a: (fx+a[0]/k, fy+a[1]/k); S.title(236, 252 if 0 else fy+W/k+9, "전개도 (롤 1곳, 절곡 1곳)"); S.pl([q(a) for a in out], True); S.pl([q(a) for a in bl], lay="절곡선"); [S.pl([q(a) for a in l], lay="숨은선") for l in rl]
    S.tx(q((LT+ro/2, W*.62)), 4.2, "롤 구간", TA.CENTER); S.tx(q((LT+ro/2, W*.62-16)), 3.5, "안쪽 R%.1f, 반원 180°" % (RT-T), TA.CENTER); S.tx(q((LT+ro/2, W*.62-32)), 3.5, "앞으로 말아 올림", TA.CENTER); S.tx(q((LT/2, W*.62)), 3.5, "평평", TA.CENTER)
    for x, t, a in ((LT, "롤 시작", TA.CENTER), (LT+ro, "롤 끝", TA.RIGHT)): S.tx((q((x, 0))[0], fy+W/k+1.8), 3.2, t, a)
    p = q((yb, W*.14)); S.ld(p, (p[0]-13, fy-13), "앞으로 %.1f° 접음" % an, False, 4)
    pr = P.band(P.TC, 0.02)[:n]; fc = [[(a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], W, b[1]), (a[0], W, a[1])] for a, b in zip(pr, pr[1:])]; vx, vy = (.86, -.10), (.50, .42); nn = (-vy[1], vy[0]); v = [(a[0]*vx[0])*nn[0]+(a[0]*vx[1]+a[1])*nn[1] for a in pr]
    ed = [[(a[0], y, a[1]) for a in pr] for y in (0, W)]+[[(a[0], 0, a[1]), (a[0], W, a[1])] for a in (pr[0], pr[-1], pr[-2])]+[[(pr[i][0], 0, pr[i][1]), (pr[i][0], W, pr[i][1])] for i in range(1, n-1) if (v[i]-v[i-1])*(v[i+1]-v[i]) < 0 and pr[i][0] < 0]
    S.title(236, 130, ISO); S.iso(fc, ed, (270, 60, 390, 124), vx=vx, vy=vy); FLAT.append((502, "TAIL COVER", out, [(bl, "앞으로 %.1f° 접음" % an)], rl))
def lays(doc):
    """선 종류는 출력 mm 로 정함: 숨은선 3 / 1.5, 절곡선 5 / 1.2 / 1 / 1.2 (굵게, 빨강), 중심선 7 / 1.2 / 1 / 1.2"""
    doc.header["$LTSCALE"] = 1; doc.styles.add("OT_KORB", font="malgunbd.ttf" if doc.styles.get("OT_KOR").dxf.font == "malgun.ttf" else F)
    doc.dimstyles.duplicate_entry("OT_1-8", DS); doc.dimstyles.remove("OT_1-8"); ds = doc.dimstyles.get(DS); ds.dxf.dimscale = KP; ds.dxf.dimtxt = 2.5; ds.dxf.dimasz = 1.8
    ds.copy_to_header(doc); doc.header["$DIMSTYLE"] = DS; doc.header["$DIMLFAC"] = 1.0; doc.header["$TEXTSTYLE"] = "OT_KOR"   # 업체가 새로 찍는 치수도 실제 값이 나오게
    for n, d, p in (("OT_HIDDEN", "숨은선 _ _ _", (3, -1.5)), ("OT_BEND", "절곡선 ____ _ ____", (5, -1.2, 1, -1.2)), ("OT_CENTER", "중심선 ___ . ___", (7, -1.2, 1, -1.2))): doc.linetypes.add(n, [sum(map(abs, p)), *p], description=d)
    layer(doc); [doc.layers.add(n, color=c, lineweight=w) for n, c, w in (("도면틀_굵게", 253, 50), ("로고", 150, 25), ("로고2", 30, 25))]; doc.layers.add("숨은선", color=93, lineweight=18, linetype="OT_HIDDEN"); b = doc.layers.get("절곡선"); b.dxf.linetype = "OT_BEND"; b.dxf.lineweight = 50; b.dxf.color = 1; doc.layers.get("중심선").dxf.linetype = "OT_CENTER"
W_ = [(pair, KP), (cover, 2.5), (lambda d, x: skirt(d, x, 304), 1.75), (lambda d, x: skirt(d, x, 104), 2.5), (chute, 2.5)]
def ink(doc):
    """PDF 색: 절곡선만 빨강, 나머지는 검정"""
    for l in doc.layers: l.dxf.color = 1 if l.dxf.name == "절곡선" else 7
    for b in doc.blocks:
        for e in b:
            if e.dxf.hasattr("color") and e.dxf.color not in (0, 256): e.dxf.color = 7
def build(font):
    FLAT.clear(); d = make(font); lays(d); x = 0; pos = []
    for f, k in W_: f(d, x); pos.append((x, k)); x += 440*k
    d.set_modelspace_vport(1800, center=(x/2, 0)); return d, pos
if __name__ == "__main__":
    ALL = "all" in sys.argv; W_ = W_ if ALL else W_[:1]; N_ = os.path.join(OUT, "VX6500C_절곡도_6부품" if ALL else "VX6500C_407_408_절곡도"); d, _ = build("malgun.ttf"); print("AUDIT", len(d.audit().errors)); d.saveas(N_+".dxf")
    for no, nm, out, bl, rl in FLAT: print(no, nm, "펼친 크기 %.1f x %.1f" % tuple(max(q[i] for q in out)-min(q[i] for q in out) for i in (0, 1)))
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    from ezdxf.addons.drawing import RenderContext, Frontend
    from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
    from ezdxf.addons.drawing.config import Configuration, ColorPolicy, BackgroundPolicy, LineweightPolicy
    with PdfPages(N_+".pdf") as pdf:
        for i, (f, k) in enumerate(W_):
            wd = 420
            d = make(F); lays(d); f(d, 0); ink(d); fig = plt.figure(figsize=(wd/25.4, 297/25.4)); ax = fig.add_axes([0, 0, 1, 1])
            Frontend(RenderContext(d), MatplotlibBackend(ax), config=Configuration(color_policy=ColorPolicy.COLOR, lineweight_scaling=1.8, background_policy=BackgroundPolicy.WHITE, lineweight_policy=LineweightPolicy.ABSOLUTE)).draw_layout(d.modelspace(), finalize=False)
            ax.set_xlim(0, wd*k); ax.set_ylim(0, 297*k); ax.set_aspect("equal"); ax.axis("off"); pdf.savefig(fig); fig.savefig("/tmp/w/dt%d.png" % i, dpi=190); plt.close(fig)

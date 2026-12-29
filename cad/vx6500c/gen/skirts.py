# -*- coding: utf-8 -*-
"""407, 408 TAIL SKIRT 업체용 상세도: 정면도, 평면도, 우측면도를 한곳에. 끝 따냄을 글이 아니라 치수로.
전체 그림은 실제 크기 1:1, TAIL 끝 상세는 4배 확대 (치수 숫자는 실제 값).  사용: python3 skirts.py 출력폴더"""
import sys, math, os, ezdxf
from ezdxf.enums import TextEntityAlignment as TA
OUT = sys.argv[1]; sys.argv = ["skirts", "."]
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()): import parts as P
K = 8.0                                   # A3 출력 1:8 (용지 1 mm = 모형 8 mm)
T, LT, RS, SH, CUT, RZ, TL = P.T, P.LT, P.RS, P.SH_, P.CUT, P.RZ, P.TL
WL, WS = P.IN+P.OR, P.IN-P.OL             # 날개 폭 66.2, 16.2
FL = LT-CUT                               # 날개가 접는 선에서 시작하는 자리 53.4
deg = math.degrees
def make(font):
    doc = ezdxf.new("R2018", setup=True); doc.units = 4; doc.header["$LTSCALE"] = K*.4
    doc.styles.add("OT_KOR", font=font)
    for n, c, w, lt in (("외형선", 7, 50, "Continuous"), ("중심선", 11, 18, "CENTER2"), ("치수선", 140, 18, "Continuous"), ("문자", 141, 25, "Continuous"), ("가는선", 252, 18, "Continuous"), ("도면틀", 252, 25, "Continuous")): doc.layers.add(n, color=c, lineweight=w, linetype=lt)
    ds = doc.dimstyles.new("OT_1-8")
    for k, v in dict(dimtxt=2.8, dimasz=2.2, dimgap=.8, dimexo=1, dimexe=1.5, dimscale=K, dimtad=1, dimdec=1, dimzin=8, dimlfac=1, dimclrd=140, dimclre=140, dimclrt=40, dimtih=0, dimtoh=0, dimtix=1, dimtofl=1, dimadec=1, dimazin=2, dimdsep=ord(".")).items(): ds.set_dxf_attrib(k, v)
    ds.dxf.dimtxsty = "OT_KOR"; return doc
class Sh:
    """x0: 장을 옆으로 옮기는 양 (용지 mm)"""
    def __init__(s, doc, x0): s.m = doc.modelspace(); s.x0 = x0
    def p(s, q): return ((q[0]+s.x0)*K, q[1]*K)
    def pl(s, pts, closed=False, lay="외형선"): s.m.add_lwpolyline([s.p(q) for q in pts], close=closed, dxfattribs={"layer": lay})
    def tx(s, q, h, t, a=TA.LEFT, lay="문자", rot=0): s.m.add_text(t, height=h*K, rotation=rot, dxfattribs={"layer": lay, "style": "OT_KOR"}).set_placement(s.p(q), align=a)
    def title(s, x, y, t): s.tx((x, y), 3.4, t); s.pl([(x, y-1.6), (x+sum(4.3 if ord(c) > 255 else 2.2 for c in t), y-1.6)], lay="가는선")
    def dim(s, a, b, base, ang=0, lf=1.0, text="<>", loc=None):
        d = s.m.add_linear_dim(base=s.p(base), p1=s.p(a), p2=s.p(b), angle=ang, dimstyle="OT_1-8", override={"dimlfac": lf}, text=text, dxfattribs={"layer": "치수선"})
        if loc: d.set_location(s.p(loc))
        d.render()
    def ang(s, c, r, a0, a1, t, at=None):
        """각도: 호와 글자"""
        c_ = s.p(c); s.m.add_arc(c_, r*K, a0, a1, dxfattribs={"layer": "치수선"}); am = math.radians((a0+a1)/2)
        s.tx(at or (c[0]+(r+4)*math.cos(am), c[1]+(r+4)*math.sin(am)), 2.8, t, TA.MIDDLE_CENTER); s.m[-1].dxf.color = 40
    def ld(s, pts, t, right=True):
        """지시선: pts[0] 화살표 끝"""
        a, b = pts[:2]; n = math.dist(a, b); u = ((b[0]-a[0])/n, (b[1]-a[1])/n)
        s.pl(pts, lay="치수선"); s.m.add_solid([s.p(a), s.p((a[0]+2.2*u[0]-.4*u[1], a[1]+2.2*u[1]+.4*u[0])), s.p((a[0]+2.2*u[0]+.4*u[1], a[1]+2.2*u[1]-.4*u[0]))], dxfattribs={"layer": "치수선"})
        s.tx((pts[-1][0]+(.8 if right else -.8), pts[-1][1]-1.1), 2.6, t, TA.LEFT if right else TA.RIGHT); s.m[-1].dxf.color = 40
def sheet(doc, x0, no):
    S = Sh(doc, x0); long = no == 407; w = WL if long else WS; L = 2389.5 if long else 2189.5
    S.pl([(0, 0), (420, 0), (420, 297), (0, 297)], True, "도면틀"); S.pl([(10, 10), (410, 10), (410, 287), (10, 287)], True, "도면틀")
    S.tx((16, 278), 5, "VX6500C  %d TAIL SKIRT (%s)" % (no, "긴 쪽" if long else "짧은 쪽")); S.tx((16, 272), 2.8, "SS400 2.3t / 1EA (절곡품)   전체 그림은 실제 크기 1:1 (A3 출력 1:8), TAIL 끝 상세는 4배 확대. 치수 숫자는 모두 실제 값")
    # ---- 자리: 정면도 z 위, 평면도 u 위. 407은 날개 끝이 앞(아래), 벽이 뒤(위). 408은 벽이 앞, 날개가 뒤
    U = (lambda u: u) if long else (lambda u: w-u)                         # u: 날개 끝(몸체에 붙는 쪽)에서 벽 쪽으로
    front = [(LT, 0), (L, 0), (L, SH), (0, SH)] + ([(0, RS), (FL, RS)] if long else [(0, RZ), (LT-TL, RZ)])
    def views(ox, yf, yp, k, X, brk):
        """X 까지만 그림 (brk: 끊은 선)"""
        f = lambda x, z: (ox+min(x, X)/k, yf+z/k); g = lambda x, u: (ox+min(x, X)/k, yp+U(u)/k)
        F = [f(*q) for q in front]; G1 = [g(LT, 0), g(L, 0)], [g(FL, w), g(LT, 0)]
        if brk:
            S.pl([F[1], F[0]]+F[:3:-1]+[F[3], F[2]]); zz = lambda a, b: [a, (a[0], a[1]+(b[1]-a[1])*.42), (a[0]-1.2, a[1]+(b[1]-a[1])*.47), (a[0]+1.2, a[1]+(b[1]-a[1])*.53), (a[0], a[1]+(b[1]-a[1])*.58), b]
            S.pl(zz(f(X, -4), f(X, SH+4)), lay="가는선"); S.pl(zz(g(X, -4 if long else w+4), g(X, w+4 if long else -4)), lay="가는선")
        else: S.pl(F, True); S.pl([g(L, 0), g(L, w)])
        S.pl([f(FL, RS), f(L, RS)])                                        # 접는 선
        for q in G1: S.pl(q)
        S.pl([g(L, w), g(0, w), g(0, w-T), g(L, w-T)])                     # 벽 (위에서 본 두께)
        return f, g
    def side(ox, y, k):
        """우측면도: 앞쪽이 왼쪽"""
        c = lambda v, z: (ox+(v if long else w-v)/k, y+z/k); a = math.atan2(RS, w); n = (-math.sin(a), math.cos(a))
        q = [(0, 0), (w, RS), (w, SH), (w-T, SH)]; zi = (w-T)*math.tan(a)+T/math.cos(a); S.pl([c(*p) for p in q+[(w-T, zi), (T*n[0], T*n[1])]], True); return c
    # ---- 전체
    S.title(16, 262, "전체"); f, g = views(44, 206, 236, K, 9e9, False)
    S.tx((16, 239), 2.8, "평면도"); S.tx((16, 208), 2.8, "정면도"); S.tx((44, 252), 2.8, "TAIL 쪽"); S.tx((44+L/K, 252), 2.8, "하곡 쪽", TA.RIGHT)
    S.dim(f(0, RS if long else RZ), f(LT, 0), (0+44, 199)); S.dim(f(LT, 0), f(L, 0), (44, 199)); S.dim(f(0, RS if long else RZ), f(L, 0), (44, 192))
    c = side(368, 206, K); S.tx((372, 216.5), 2.8, "우측면도", TA.CENTER)
    # ---- TAIL 끝 상세
    k = 2.0; ox, yf, yp = 62, 88, 132 if long else 146; S.pl([(14, 183), (406, 183)], lay="가는선"); S.title(16, 176, "TAIL 끝 상세 (확대 4배)")
    f, g = views(ox, yf, yp, k, 134, True); lf = k/K; e = ox+134/k
    S.tx((16, yp+8), 2.8, "평면도"); S.tx((16, yf+4), 2.8, "정면도")
    z0 = RS if long else RZ; up = max(g(0, 0)[1], g(0, w)[1])
    py = yp-8 if long else up+7                                            # 치수 보조선이 날개 위를 지나지 않는 쪽
    S.dim(g(0, w), g(FL, w), (ox, py), lf=lf); S.dim(g(FL, w), g(LT, 0), (ox, py), lf=lf)
    S.dim(g(134, 0), g(134, w), (e+8, yp), 90, lf, loc=None if long else (e+6.4, yp-6.5))
    if long: S.dim(f(0, RS), f(FL, RS), (ox, yf-8), lf=lf); S.dim(f(FL, RS), f(LT, 0), (ox, yf-8), lf=lf)
    else: S.dim(f(0, RZ), f(LT-TL, RZ), (ox, yf-8), lf=lf, loc=(ox-4, yf-6)); S.dim(f(LT-TL, RZ), f(LT, 0), (ox, yf-8), lf=lf)
    S.dim(f(0, z0), f(LT, 0), (ox, yf-15), lf=lf)
    S.dim(f(0, z0), f(0, SH), (ox-7, yf), 90, lf, text="<>" if long else "18", loc=None if long else (ox-8.6, yf+30))
    S.dim(f(134, 0), f(134, RS), (e+8, yf), 90, lf, loc=(e+6.4, yf-6.5)); S.dim(f(134, 0), f(134, SH), (e+15, yf), 90, lf)
    if not long: S.dim(f(LT, 0), f(0, RZ), (ox-14, yf), 90, lf, text="32")
    b = deg(math.atan2(RZ, TL)); r_ = 13; S.pl([f(LT, 0), (f(LT, 0)[0]-r_-2, yf)], lay="치수선"); S.ang(f(LT, 0), r_, 180-b, 180, "%.1f°" % b, (f(LT, 0)[0]-r_-(10.5 if long else 6), yf+2.6))
    # 평면도에서 날개 끝을 자르는 각도 (날개 끝선과 이루는 각)
    pa = deg(math.atan2(w, CUT)); p0 = g(LT, 0); r2 = 9
    if long: S.pl([p0, (p0[0]-r2-2, p0[1])], lay="치수선"); S.ang(p0, r2, 180-pa, 180, "%.1f°" % pa, (p0[0]-r2-4, p0[1]+5))
    else: S.pl([p0, (p0[0]-r_-2, p0[1])], lay="치수선"); S.ang(p0, r_, 180, 180+pa, "%.1f°" % pa, (p0[0]-r_-10.5, p0[1]-2.4))
    S.tx(f(100, 32), 2.4, "벽"); S.tx(f(100, 4.5), 2.4, "날개")
    if long: S.tx(g(95, 28), 2.4, "날개"); S.ld([g(20, w-T/2), (ox+7, yp+38), (ox+9, yp+38)], "벽 (윗면)")
    else: S.ld([g(20, w-T/2), (ox+6, yp-5), (ox+4, yp-5)], "벽 (윗면)", False); S.tx(g(108, 9.5), 2.4, "날개")
    S.ld([f(118, RS), (e-1, yf+30), (e+1, yf+30)], "접는 선")
    # 측면도
    sx = 172; c = side(sx, yf, k); S.tx((sx+w/k/2, yf-24), 2.8, "우측면도 (하곡 쪽에서 봄)", TA.CENTER)
    S.dim(c(0, 0), c(w, 0), (sx, yf-8), lf=lf, loc=None if long else (sx+w/k+7, yf-6.4))
    if long: S.dim(c(w, 0), c(w, RS), (sx+w/k+8, yf), 90, lf, loc=(sx+w/k+6.4, yf-6.5)); S.dim(c(w, 0), c(w, SH), (sx+w/k+15, yf), 90, lf)
    else: S.dim(c(w, 0), c(w, RS), (sx-8, yf), 90, lf, loc=(sx-9.6, yf-6.5)); S.dim(c(w, 0), c(w, SH), (sx-15, yf), 90, lf)
    ia = 90+deg(math.atan2(RS, w)); ci = c(w, RS); a1 = 180+ia-90 if long else -(ia-90)
    if long: S.ang(ci, 9, 90, 90+ia, "%.1f°" % ia, (ci[0]-13, ci[1]+8))
    else: S.ang(ci, 9, 90-ia, 90, "%.1f°" % ia, (ci[0]+15, ci[1]+6))
    S.ld([c(w-T/2, 44), (c(w, 0)[0]+(-9 if long else 9), yf+30), (c(w, 0)[0]+(-11 if long else 11), yf+30)], "2.3t", not long)
    # 입체: TAIL 끝 (407은 앞에서, 408은 뒤쪽에서)
    iz = 1.35; X = 150; ix, iy = (272, 100) if long else (392, 104); sg = 1 if long else -1
    def I(x, u, z): d = u; return (ix+sg*x*.80/iz+d*.62/iz*(1 if long else .9), iy-x*.10*(1 if long else 1)/iz+d*.50/iz+z/iz)
    if long: FLG = [(LT, 0, 0), (X, 0, 0), (X, w, RS), (FL, w, RS)]; WAL = [(0, w, RS), (X, w, RS), (X, w, SH), (0, w, SH)]
    else: FLG = [(LT, 0, 0), (X, 0, 0), (X, w, RS), (FL, w, RS)]; WAL = [(FL, w, RS), (X, w, RS), (X, w, SH), (0, w, SH), (0, w, RZ), (LT-TL, w, RZ)]
    S.pl([I(*q) for q in WAL], True); S.pl([I(*q) for q in FLG], True); a, b_ = I(0, w, SH), I(X, w, SH); t = (0, 1.6)
    ymx = max(I(*q)[1] for q in WAL); S.title(262, 176, "입체 참고도 (TAIL 끝)")
    m = I((FL+LT)/2, w/2, RS/2); S.ld([m, (m[0]-10*sg, m[1]-14), (m[0]-12*sg, m[1]-14)], "날개만 비스듬히 자름" if long else "날개와 벽을 한 번에 비스듬히 자름", sg < 0) if long else S.ld([I(30, w, RS+9), (I(30, w, 0)[0]-6, iy-18), (I(30, w, 0)[0]-8, iy-18)], "날개와 벽을 같은 경사로 자름", False)
    c1 = I(X*.62, w, (RS+SH)/2); S.tx(c1, 2.6, "벽", TA.CENTER); c2 = I(X*.8, w*.45, RS*.45); S.tx(c2, 2.6, "날개", TA.MIDDLE_CENTER)
    v = I(0, w, SH); S.tx((v[0], v[1]+3), 2.6, "TAIL 쪽", TA.LEFT if long else TA.RIGHT); v = I(X, w, SH); S.tx((v[0], v[1]+3), 2.6, "하곡 쪽", TA.RIGHT if long else TA.LEFT)
    # NOTE, 표제란
    N = ["치수는 접은 뒤 바깥 면 기준 (두께 2.3 포함). 전개는 업체에서.", ("벽은 TAIL 끝까지 곧게 남기고, 날개만 %.1f에서 89.5까지 비스듬히 자름." % FL) if long else ("TAIL 끝은 10까지 수평, 그다음 날개 끝 89.5까지 한 경사(%.1f°)로 자름." % b), "하곡 쪽 끝은 직각으로 곧게 자름.", "제3각법. 정면도 왼쪽이 TAIL.", "부품 치수와 모양은 먼저 보낸 도면과 같음 (글로 적은 따냄을 치수로 바꿈)."]
    S.tx((16, 50), 2.6, "NOTE")
    for i, t in enumerate(N): S.tx((16, 44.5-i*5), 2.5, "%d. %s" % (i+1, t))
    for r in ((270, 10, 410, 52), (270, 38, 410, 52), (270, 24, 410, 38)): S.pl([(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])], True, "도면틀")
    S.tx((340, 45), 3.8, "ONE TOP CONVEYOR", TA.MIDDLE_CENTER); S.tx((340, 31), 3.8, "%d TAIL SKIRT (%s)" % (no, "긴 쪽" if long else "짧은 쪽"), TA.MIDDLE_CENTER); S.tx((340, 17), 3, "SS400 2.3t   1EA   1:1 (A3 1:8)   2026-12-29", TA.MIDDLE_CENTER)
def build(font):
    doc = make(font); sheet(doc, 0, 407); sheet(doc, 440, 408); doc.set_modelspace_vport(297*K*1.1, center=(430*K, 148*K)); return doc
N_ = os.path.join(OUT, "VX6500C_407_408_TAIL_SKIRT_상세")
d = build("malgun.ttf"); print("AUDIT", len(d.audit().errors)); d.saveas(N_+".dxf")
for no, L, w in ((407, 2389.5, WL), (408, 2189.5, WS)): print(no, "날개폭 %.1f 경사길이 %.1f 접는 각 %.1f 시작 %.1f" % (w, math.hypot(w, RS), 90+deg(math.atan2(RS, w)), FL))
# PDF
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
from ezdxf.addons.drawing.config import Configuration, ColorPolicy, BackgroundPolicy, LineweightPolicy
from ezdxf.fonts import fonts
F = os.environ.get("KFONT", "NanumGothic.ttf"); d = build(F)
with PdfPages(N_+".pdf") as pdf:
    for i in (0, 1):
        fig = plt.figure(figsize=(420/25.4, 297/25.4)); ax = fig.add_axes([0, 0, 1, 1]); be = MatplotlibBackend(ax)
        Frontend(RenderContext(d), be, config=Configuration(color_policy=ColorPolicy.BLACK, background_policy=BackgroundPolicy.WHITE, lineweight_policy=LineweightPolicy.ABSOLUTE)).draw_layout(d.modelspace(), finalize=False)
        ax.set_xlim(i*440*K, (i*440+420)*K); ax.set_ylim(0, 297*K); ax.set_aspect("equal"); ax.axis("off"); pdf.savefig(fig); fig.savefig("/tmp/w/sk%d.png" % i, dpi=110); plt.close(fig)

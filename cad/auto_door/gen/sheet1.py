# -*- coding: utf-8 -*-
import math, sys
sys.path.insert(0, "/tmp/scr")
from gen import Sheet, lisp_header, title_block, save_plot, preview

S = Sheet()
S.e(lisp_header("자동문 레일 조립도 (A3)"))

# ---------------- model data (mm, floor Y=0, X=0 at left H flange tip) ----------------
W = 2060.0            # clear between H flange tips
HW = 150.0            # H flange width (front view)
HTOP = 3000.0         # existing H height (user confirmed)
PIPE_W, PIPE_H = 50.0, 3300.0
APEX = 50.0 + 21.2    # rail angle apex X
RAIL_L = 2000.0
RC_X = APEX + 22.5    # roller centre X = 93.7
PLATE_O = RC_X + 41.5 # caster plate mount face = bracket web outer 135.2
WEB_I = PLATE_O + 3.2
BR_D = 55.0           # bracket depth (web outer -> flange end)
BR_END = PLATE_O + BR_D   # 190.2
PAN_X0, PAN_X1 = 150.0, W - 150.0
PAN_H = 1000.0
ROLL_Y = (140.0, 860.0)
BR_H = 100.0
SLOT_U = 40.0         # slot centre from web outer
CAP_L, CAP_D, T = 1000.0, 40.0, 3.2
CX = W / 2.0          # 1030
BRG_W, BRG_H, BRG_T = 100.0, 40.0, 6.0
ROD_D = 18.0
CYL_W = 65.0
STROKE = 1000.0
TIP0 = 1003.2 + 25.0          # rod thread tip, door closed
BODY_BOT = TIP0 + STROKE + 55.0  # rod-side cover face 2083.2
CYL_BOT = BODY_BOT - 45.0       # foot outer end
CYL_LEN = 1231.0                # foot outer to outer (maker dwg)
BODY_L = 1141.0
FOOT_OFF = 13.0
XB = 50.0             # crossbeam size
FOOT_Y = (CYL_BOT + FOOT_OFF, CYL_BOT + CYL_LEN - FOOT_OFF)   # 2113, 3318


def mir(x):
    return W - x


# =====================================================================
def front_view(ox, oy, sc, lift, opened_label=False, dims=True, cut=False):
    F = lambda X, Y: (ox + X / sc, oy + Y / sc)
    def R(x1, y1, x2, y2, wipe=False):
        a, b = F(x1, y1), F(x2, y2)
        if wipe: S.WRECT(a[0], a[1], b[0], b[1])
        else: S.RECT(a[0], a[1], b[0], b[1])
    # floor
    S.LY("OUTLINE"); S.L(F(-HW - 150, 0), F(W + HW + 150, 0))
    S.LY("THIN")
    x = -HW - 140
    while x < W + HW + 140:
        S.L(F(x, 0), F(x - 60, -60)); x += 120
    # H beams (existing)
    for s in (0, 1):
        x0, x1 = (-HW, 0) if s == 0 else (W, W + HW)
        S.LY("OUTLINE")
        S.L(F(x0, 0), F(x0, HTOP)); S.L(F(x1, 0), F(x1, HTOP));
        # break line at top (zigzag)
        a, b = F(x0, HTOP), F(x1, HTOP)
        m = (a[0] + b[0]) / 2
        S.L(a, b)
        S.LY("HIDDEN")
        wc = (x0 + x1) / 2
        S.L(F(wc - 4.5, 0), F(wc - 4.5, HTOP)); S.L(F(wc + 4.5, 0), F(wc + 4.5, HTOP))
    # pipes
    for s in (0, 1):
        x0, x1 = (0, PIPE_W) if s == 0 else (W - PIPE_W, W)
        S.LY("OUTLINE"); R(x0, 0, x1, PIPE_H)
    # rails
    for s in (0, 1):
        x0, x1 = (PIPE_W, APEX) if s == 0 else (mir(APEX), mir(PIPE_W))
        S.LY("OUTLINE"); R(x0, 0, x1, RAIL_L)
    # ---- moving door group ----
    dy = lift
    # panel
    S.LY("OUTLINE"); R(PAN_X0, dy, PAN_X1, dy + PAN_H)
    # cap channel (front flange visible)
    S.LY("OUTLINE"); R(CX - CAP_L / 2, dy + PAN_H + T - CAP_D, CX + CAP_L / 2, dy + PAN_H + T, wipe=True)
    for xo in (-400, -150, 150, 400):
        c = F(CX + xo, dy + PAN_H + T - 21.2)
        S.LY("OUTLINE"); S.CIR(c, 5.0 / sc)
    # rod bridge
    by = dy + PAN_H + T
    S.LY("OUTLINE")
    R(CX - BRG_W / 2, by, CX - BRG_W / 2 + BRG_T, by + 24)
    R(CX + BRG_W / 2 - BRG_T, by, CX + BRG_W / 2, by + 24)
    R(CX - BRG_W / 2, by + 24, CX + BRG_W / 2, by + BRG_H)
    # thin lock nut M16x1.5 (h8)
    R(CX - 13.85, by + BRG_H, CX + 13.85, by + BRG_H + 8)
    rod_y0 = by + 50.0               # rod dia starts (thread 25)
    S.LY("HIDDEN"); S.L(F(CX - 8, by + 25), F(CX - 8, by + BRG_H)); S.L(F(CX + 8, by + 25), F(CX + 8, by + BRG_H))
    S.LY("OUTLINE"); S.L(F(CX - 8, by + BRG_H + 8), F(CX - 8, rod_y0)); S.L(F(CX + 8, by + BRG_H + 8), F(CX + 8, rod_y0))
    # rod
    S.LY("OUTLINE"); S.L(F(CX - ROD_D / 2, rod_y0), F(CX - ROD_D / 2, BODY_BOT)); S.L(F(CX + ROD_D / 2, rod_y0), F(CX + ROD_D / 2, BODY_BOT))
    S.L(F(CX - ROD_D / 2, rod_y0), F(CX + ROD_D / 2, rod_y0))
    # brackets + casters
    for ry in ROLL_Y:
        yy = dy + ry
        for s in (0, 1):
            fx = (lambda X: X) if s == 0 else mir
            # bracket front flange (wipe over panel)
            a, b = F(fx(PLATE_O), yy - BR_H / 2), F(fx(BR_END), yy + BR_H / 2)
            S.LY("OUTLINE"); S.WRECT(min(a[0], b[0]), a[1], max(a[0], b[0]), b[1])
            S.LY("HIDDEN"); S.L(F(fx(PAN_X0), yy - BR_H / 2), F(fx(PAN_X0), yy + BR_H / 2))
            for hy in (-25, 25):
                c = F(fx(PLATE_O + SLOT_U), yy + hy)
                S.LY("OUTLINE"); S.SLOT(c[0], c[1], 20 / sc, 10 / sc)
            # caster: plate + legs + wheel
            S.LY("OUTLINE")
            a, b = F(fx(PLATE_O - 3), yy - 40), F(fx(PLATE_O), yy + 40)
            S.RECT(min(a[0], b[0]), a[1], max(a[0], b[0]), b[1])
            leg = [F(fx(PLATE_O - 3), yy - 22), F(fx(PLATE_O - 3), yy + 22)]
            for k in range(0, 181, 30):
                ang = 90 + k
                leg.append(F(fx(RC_X + 10 * math.cos(math.radians(ang))), yy + 10 * math.sin(math.radians(ang))))
            S.WIPE(leg); S.PL(leg)
            S.WIPE([F(fx(RC_X) + 0, 0)] and [ (F(fx(RC_X), yy)[0] + 32.5 / sc * math.cos(math.radians(a2)), F(fx(RC_X), yy)[1] + 32.5 / sc * math.sin(math.radians(a2))) for a2 in range(0, 360, 20)])
            S.CIR(F(fx(RC_X), yy), 32.5 / sc)
            S.LY("HIDDEN"); S.CIR(F(fx(RC_X), yy), 22.5 / sc)
            S.LY("OUTLINE"); S.CIR(F(fx(RC_X), yy), 7.5 / sc)
            S.CENTERX(F(fx(RC_X), yy), 37 / sc)
    # cylinder + mount plates + crossbeams
    S.LY("OUTLINE")
    R(CX - CYL_W / 2, BODY_BOT, CX + CYL_W / 2, BODY_BOT + BODY_L)
    R(CX - 34.5, CYL_BOT, CX + 34.5, BODY_BOT)
    R(CX - 34.5, BODY_BOT + BODY_L, CX + 34.5, CYL_BOT + CYL_LEN)
    S.LY("CENTER"); S.L(F(CX, CYL_BOT - 60), F(CX, CYL_BOT + CYL_LEN + 60))
    for fy in FOOT_Y:
        S.LY("OUTLINE"); R(CX - 60, fy - 40, CX + 60, fy + 40, wipe=True)
        S.LY("OUTLINE"); R(0, fy - XB / 2, W, fy + XB / 2, wipe=True)
        S.LY("HIDDEN")
        for xo in (-23, 23):
            S.CIR(F(CX + xo, fy), 5.5 / sc)
    if cut:
        # section A-A through lower roller
        yy = ROLL_Y[0]
        a, b = F(-HW - 40, yy), F(BR_END + 120, yy)
        S.LY("CENTER"); S.L(a, b)
        S.LY("OUTLINE"); S.L((a[0], a[1]), (a[0] + 4, a[1])); S.L((b[0] - 4, b[1]), (b[0], b[1]))
        S.LY("DIM")
        for p, d in ((a, 1), (b, -1)):
            S.L((p[0], p[1] + 4.5), (p[0], p[1] + 9))
            S.e("(entmake (list '(0 . \"SOLID\") (cons 8 *lay*) (cons 10 '(%.3f %.3f)) (cons 11 '(%.3f %.3f)) (cons 12 '(%.3f %.3f)) (cons 13 '(%.3f %.3f))))" %
                (p[0], p[1] + 0.8, p[0] - 1.3, p[1] + 4.8, p[0] + 1.3, p[1] + 4.8, p[0] + 1.3, p[1] + 4.8))
            S.prims.append(("l", "치수선", [(p[0], p[1] + 0.8), (p[0] - 1.3, p[1] + 4.8), (p[0] + 1.3, p[1] + 4.8), (p[0], p[1] + 0.8)]))
            S.LY("TEXT"); S.TX((p[0] - d * 3.5, p[1] + 7), 4.0, "A", 1); S.LY("DIM")
    return F


# ---------------- header ----------------
S.LY("TEXT")
S.TX((20, 280), 6.0, "유압 승강 자동문 레일 조립도", 0, bold=True)
S.TX((20, 272.5), 2.8, "도번: 자동문 레일 조립도  /  REV 01", 0)

SC = 25.0
# closed front view
OX1, OY = 46.0 + 0.0, 70.0
F1 = front_view(OX1, OY, SC, 0.0, cut=True)
S.VT(30, 222, "정면도 – 닫힘 (1:25)", 52)
# opened front view
OX2 = 176.0
F2 = front_view(OX2, OY, SC, STROKE)
S.VT(160, 222, "정면도 – 열림 (1:25)", 52)

# ---------------- dims closed ----------------
S.LY("DIM"); S.LFAC(SC)
yb1, yb2 = OY - 6.5, OY - 13.5
pts = [0, PAN_X0, PAN_X1]
for i in range(len(pts) - 1):
    S.DIMH(F1(pts[i], 0), F1(pts[i + 1], 0), yb1)
S.DIMH(F1(-HW, 0), F1(W + HW, 0), yb2)
# left heights
S.DIMV(F1(-HW, 0), F1(-HW, PAN_H), F1(-HW, 0)[0] - 4)
S.DIMV(F1(-HW, 0), F1(-HW, RAIL_L), F1(-HW, 0)[0] - 10.5, "<> (레일)")
S.DIMV(F1(-HW, 0), F1(-HW, PIPE_H), F1(-HW, 0)[0] - 17, "<> (각관)")
# right: roller pitch chain
xr = F1(W + HW, 0)[0] + 5
S.DIMV(F1(W + HW, 0), F1(W + HW, ROLL_Y[0]), xr)
S.DIMV(F1(W + HW, ROLL_Y[0]), F1(W + HW, ROLL_Y[1]), xr + 6.5)
S.DIMV(F1(W + HW, ROLL_Y[1]), F1(W + HW, PAN_H), xr)
# cylinder foot heights
S.DIMV(F1(W + HW, 0), F1(W + HW, FOOT_Y[0]), xr + 13)
S.DIMV(F1(W + HW, FOOT_Y[0]), F1(W + HW, FOOT_Y[1]), xr + 13)
S.DIMV(F1(W + HW, 0), F1(W + HW, HTOP), xr + 19.5, "<> (기존 H빔)")

# ---------------- dims opened ----------------
S.DIMV(F2(W + HW, 0), F2(W + HW, STROKE), F2(W + HW, 0)[0] + 5, "<> 스트로크")
S.DIMV(F2(W + HW, STROKE), F2(W + HW, STROKE + PAN_H), F2(W + HW, 0)[0] + 5)

# ---------------- balloons (closed view) ----------------
S.BAL(F1(-HW / 2, 2600), 160, 6, 1)
S.BAL(F1(25, 2800), 20, 12, 2)
S.BAL(F1(60, 1700), 15, 14, 3)
S.BAL(F1(RC_X + 20, ROLL_Y[1] + 20), 40, 10, 4)
S.BAL(F1(BR_END - 8, ROLL_Y[1] - 30), -15, 12, 5)
S.BAL(F1(CX - 300, PAN_H - 10), 70, 9, 6)
S.BAL(F1(CX + 50 - 3, PAN_H + 30), 20, 10, 7)
S.BAL(F1(1500, FOOT_Y[0]), 60, 8, 8)
S.BAL(F1(CX + 60, FOOT_Y[1] + 20), 30, 10, 9)
S.BAL(F1(CX + 30, 2700), 10, 12, 10)
S.BAL(F1(700, 450), 30, 10, 11)
S.BAL(F1(mir(PLATE_O + SLOT_U), ROLL_Y[0] + 25), 150, 14, 12)
S.LY("TEXT")
S.TX(F2(CX, 450), 2.6, "(문 열림: 판넬이 1000 위로)", 1)

# ---------------- plan view (1:25) ----------------
PY = 243.0
P = lambda X, Z: (OX1 + X / SC, PY + Z / SC)
S.VT(30, 266, "평면도 (1:25)", 34)
def PR(x1, z1, x2, z2, wipe=False):
    a, b = P(x1, z1), P(x2, z2)
    if wipe: S.WRECT(a[0], a[1], b[0], b[1])
    else: S.RECT(a[0], a[1], b[0], b[1])
S.LY("OUTLINE")
for s in (0, 1):
    fx = (lambda X: X) if s == 0 else mir
    xs = sorted([fx(-HW), fx(0)])
    # H section (I shape)
    xa, xb = xs
    wc = (xa + xb) / 2
    S.PL([P(xa, 50), P(xb, 50), P(xb, 38), P(wc + 4.5, 38), P(wc + 4.5, -138), P(xb, -138), P(xb, -150), P(xa, -150), P(xa, -138), P(wc - 4.5, -138), P(wc - 4.5, 38), P(xa, 38)])
    xs = sorted([fx(0), fx(PIPE_W)]); PR(xs[0], -50, xs[1], 50)
    S.PL([P(fx(PIPE_W), -21.2), P(fx(APEX), 0), P(fx(PIPE_W), 21.2)], False)
    xs = sorted([fx(PLATE_O), fx(BR_END)]); PR(xs[0], -29.2, xs[1], 29.2)
    xs = sorted([fx(RC_X - 32.5), fx(RC_X + 32.5)]); PR(xs[0], -15, xs[1], 15)
PR(PAN_X0, -25, PAN_X1, 25)
PR(CX - CAP_L / 2, -29.2, CX + CAP_L / 2, 29.2, wipe=True)
PR(CX - 60, -50, CX + 60, -42, wipe=True)
PR(CX - 34.5, -42, CX + 34.5, -34, wipe=True)
PR(CX - CYL_W / 2, 1 - 32.5, CX + CYL_W / 2, 1 + 32.5, wipe=True)
PR(0, -100, W, -50, wipe=True)
S.LY("TEXT"); S.TX(P(CX + 250, -180), 2.2, "가로보 (앞쪽)", 0)
S.LY("DIM"); S.L(P(CX + 245, -170), P(CX + 200, -100))
S.LY("TEXT"); S.TX(P(-HW, 140), 2.2, "기존 H빔", 0)
S.TX(P(W - 80, 140), 2.2, "기존 H빔", 0)
S.LY("DIM"); S.LFAC(SC)
S.DIMH(P(0, 50), P(W, 50), P(0, 50)[1] + 7)

# ---------------- Detail A-A (1:2.5) ----------------
SA = 3.0
AX0, AY0 = 312.0, 236.0
A = lambda X, Z: (AX0 + X / SA, AY0 + Z / SA)
S.VT(278, 278, "A–A 단면 – 레일·롤러 (1:3)", 62)
S.LY("OUTLINE")
# H (partial) : back flange + web, cut
hloop = [A(-110, 50), A(0, 50), A(0, 38), A(-70.5, 38), A(-70.5, -80), A(-79.5, -80), A(-79.5, 38), A(-110, 38)]
S.HATCH([hloop], 0.6, 0)
S.LY("THIN")
S.L(A(-110, 32), A(-110, 56)); S.L(A(-86, -80), A(-64, -80))
# pipe ring
r = lambda x1, z1, x2, z2: [A(x1, z1), A(x2, z1), A(x2, z2), A(x1, z2)]
S.LY("OUTLINE")
S.HATCH([r(0, -50, 50, 50), r(2.3, -47.7, 47.7, 47.7)], 0.6, 0)
# angle L30x30x3 at 45deg (section)
t3 = 3.0 * math.sqrt(2)
ang = [A(50, -21.2), A(APEX, 0), A(50, 21.2), A(50, 21.2 - 3 * math.sqrt(2)), A(APEX - t3, 0), A(50, -21.2 + 3 * math.sqrt(2))]
S.HATCH([ang], 0.4, 90)
# roller profile (not sectioned - purchased)
S.LY("OUTLINE")
rp = [A(RC_X - 32.5 + 10, -15), A(RC_X - 32.5, -15), A(RC_X - 32.5, -10.5), A(APEX, 0), A(RC_X - 32.5, 10.5), A(RC_X - 32.5, 15),
      A(RC_X + 32.5, 15), A(RC_X + 32.5, 10.5), A(RC_X + 22.5, 0), A(RC_X + 32.5, -10.5), A(RC_X + 32.5, -15)]
S.PL(rp)
S.L(A(RC_X - 32.5, -10.5), A(RC_X + 32.5, -10.5)); S.L(A(RC_X - 32.5, 10.5), A(RC_X + 32.5, 10.5))
S.L(A(APEX, 0), A(RC_X + 22.5, 0))
# fork legs, plate, axle bolt
S.RECT(*A(RC_X - 10, 15.5), *A(PLATE_O - 3, 18.5))
S.RECT(*A(RC_X - 10, -18.5), *A(PLATE_O - 3, -15.5))
S.RECT(*A(PLATE_O - 3, -20), *A(PLATE_O, 20))
S.RECT(*A(RC_X - 6.5, -24), *A(RC_X + 6.5, -18.5))
S.RECT(*A(RC_X - 6.5, 18.5), *A(RC_X + 6.5, 25))
S.LY("HIDDEN"); S.L(A(RC_X - 4, -18.5), A(RC_X - 4, 18.5)); S.L(A(RC_X + 4, -18.5), A(RC_X + 4, 18.5))
S.LY("CENTER"); S.L(A(RC_X, -30), A(RC_X, 30)); S.L(A(40, 0), A(BR_END + 25, 0))
# bracket (section, hatched)
S.LY("OUTLINE")
brk = [A(PLATE_O, -29.2), A(BR_END, -29.2), A(BR_END, -26), A(WEB_I, -26), A(WEB_I, 26), A(BR_END, 26), A(BR_END, 29.2), A(PLATE_O, 29.2)]
S.HATCH([brk], 0.4, 0)
# caster bolts M6 (2 shown) : head inside fork, nut in gap
for zb in (-13.5, 13.5):
    S.LY("OUTLINE")
    S.RECT(*A(PLATE_O - 7, zb - 5), *A(PLATE_O - 3, zb + 5))
    S.RECT(*A(WEB_I, zb - 5), *A(WEB_I + 5, zb + 5))
    S.LY("CENTER"); S.L(A(PLATE_O - 9, zb), A(WEB_I + 7, zb))
# panel
S.LY("OUTLINE")
S.PL([A(215, -25), A(PAN_X0, -25), A(PAN_X0, 25), A(215, 25)], False)
S.LY("THIN"); S.L(A(PAN_X0 + 0.6, -24.4), A(215, -24.4)); S.L(A(PAN_X0 + 0.6, 24.4), A(215, 24.4)); S.L(A(PAN_X0 + 0.6, -24.4), A(PAN_X0 + 0.6, 24.4))
zz = [A(215, -32)]
S.PL([A(215, -33), A(215, -3), A(217, -1), A(213, 1), A(215, 3), A(215, 33)], False)
# through bolt (hidden, behind section plane) at slot
S.LY("HIDDEN"); S.L(A(PLATE_O + SLOT_U - 4, -36), A(PLATE_O + SLOT_U - 4, 36)); S.L(A(PLATE_O + SLOT_U + 4, -36), A(PLATE_O + SLOT_U + 4, 36))
# dims
S.LY("DIM"); S.LFAC(SA)
yd1 = A(0, -50)[1] - 7
S.DIMH(A(0, -50), A(PIPE_W, -50), yd1)
S.DIMH(A(PIPE_W, -21.2), A(APEX, 0), yd1 - 7, "21.2")
S.DIMH(A(APEX, 0), A(PLATE_O, -29.2), yd1)
S.DIMH(A(PLATE_O, -29.2), A(BR_END, -29.2), yd1)
S.DIMH(A(0, -50), A(PAN_X0, -25), yd1 - 14)
S.DIMV(A(BR_END, -29.2), A(BR_END, 29.2), A(215, 0)[0] + 6)
S.DIMV(A(0, -50), A(0, 50), A(-110, 0)[0] - 4)
S.LY("DIM")
S.LDR(A(APEX - 2, 8), 110, 18, 0, "L-30×30×3* (45°)")
S.LDR(A(RC_X + 10, 15), 80, 22, 1, "V홈 캐스터 VA-NW65-R")
S.LDR(A(BR_END - 5, -29.2), -60, 6, 1, "⑤ 브라켓")
S.LDR(A(25, 50), 100, 8, 0, "□-100×50×2.3*")
S.LDR(A(WEB_I + 2.5, -18.5), -100, 8, 0, "M6 (4곳)")
S.LDR(A(205, 24.4), 75, 14, 1, "판넬 50T")

# ---------------- parts list ----------------
S.sheet = True; S.e("(setq *SHEET* T)")
PX0, PX1 = 270.0, 410.0
cols = [270, 277, 309, 352, 362, 410]
top = 190.0
rh = 5.0
rows = [("번호", "품명", "규격", "수량", "비고"),
        ("1", "기존 H빔", "H-200×150 추정*", "2", "기존"),
        ("2", "레일 기둥 각관", "□-100×50×2.3*  L3300", "2", "H빔 플랜지에 용접"),
        ("3", "레일 앵글", "L-30×30×3*  L2000", "2", "각관에 45° 용접"),
        ("4", "V홈 휠 캐스터", "VA-NW65-R", "4", "구매품"),
        ("5", "판넬 롤러 브라켓", "t3.2 절곡 (부품도 ①)", "4", "제작"),
        ("6", "판넬 상부 캡 채널", "t3.2 절곡 L1000 (②)", "1", "제작"),
        ("7", "로드 연결 브라켓", "t16+t6 (부품도 ③)", "1", "⑥에 용접"),
        ("8", "가로보", "□-50×50×2.3*  L2060", "2", "각관 앞면 용접"),
        ("9", "실린더 고정판", "t8 120×80 (④)", "2", "⑧에 용접"),
        ("10", "유압 실린더", "DHC-140H-LB40C-B1000-AB", "1", "구매품"),
        ("11", "샌드위치 판넬", "50T  1760×1000*", "1", "현장 재단"),
        ("12", "관통 볼트", "M8×75 + 큰 와셔·너트", "12", "⑤ 8개 + ⑥ 4개"),
        ("13", "캐스터 볼트", "M6×20 + 너트", "16", "④ 고정")]
S.LY("TEXT"); S.TX((272, top + 4.5), 3.0, "부품표", 0)
for i, row in enumerate(rows):
    y2 = top - i * rh; y1 = y2 - rh
    S.LY("THIN")
    for k in range(5):
        S.RECT(cols[k], y1, cols[k + 1], y2)
    S.LY("TEXT")
    for k in range(5):
        h = 2.0 if i == 0 else 2.0
        s = row[k].replace("Ø", "%%c")
        S.TX(((cols[k] + cols[k + 1]) / 2.0, (y1 + y2) / 2.0), h if len(row[k]) < 16 else 1.8, s, 1)
S.sheet = False; S.e("(setq *SHEET* nil)")

# ---------------- NOTE ----------------
notes = [
    "1. 단위 mm. * 표시는 사장님 스케치에서 잰 값 또는 가정값 → 제작 전 확인.",
    "2. 레일 각관(2)은 기존 H빔 뒤쪽 플랜지 끝면에 용접 (단속 50/150*).",
    "3. 레일 앵글(3)은 모서리가 롤러 V홈에 들어가게 45°로 용접, 좌우 평행 ±1.",
    "4. 브라켓(5) 장공 10×20으로 롤러를 레일에 붙인 뒤 M8 관통볼트 고정.",
    "5. 판넬 볼트는 큰 와셔 사용, 판넬 찌그러지지 않게 적당히 조임.",
    "6. 실린더 DHC-140H-LB40C-B1000-AB (스트로크 1000), 릴리프 낮게 설정.",
    "7. 로드 끝 M16×1.5(나사 25)는 ③ 탭에 15 넣고 얇은 너트로 고정.",
    "   (실린더·레일이 어긋나 뻑뻑하면 플로팅 조인트 M16×1.5로 교체)",
    "   풋 Ø11 4곳(46, 1205) → 고정판(9) M10 탭. 실린더 중심 1 앞(무시).",
    "8. 각관(2)은 H빔(3000) 위로 300 올려 위쪽 가로보·실린더 고정.",
    "9. 기준 파일: 자동문 제작건.dwg (사장님 스케치)  /  REV 01",
]
S.LY("TEXT"); S.TX((272, 117), 3.0, "NOTE", 0)
S.LY("THIN"); S.L((270, 114), (410, 114))
S.LY("TEXT")
for i, n in enumerate(notes):
    S.TX((272, 110 - i * 4.9), 2.0, n, 0)

title_block(S, "자동문 레일 조립도", "유압 승강 자동문 / 레일·롤러 조립도", "SS275*", "1 SET", "도장*", "미산출", "1:25 (1:3)")
save_plot(S, "C:/Users/COM/Desktop/작업중/CAD_auto/auto_door/자동문_레일_조립도_R4", "DOOR-ASSY")

open("/tmp/scr/out/door_assy_src.lsp", "w", encoding="utf-8").write("\n".join(S.out) + "\n")
preview(S, "/tmp/scr/out/assy_preview.png")
print("ok", len(S.out))

# -*- coding: utf-8 -*-
import math, sys
sys.path.insert(0, "/tmp/scr")
from gen import Sheet, lisp_header, title_block, save_plot, preview

S = Sheet()
S.e(lisp_header("자동문 제작 부품도 (A3)"))
T = 3.2

S.LY("TEXT")
S.TX((20, 280), 6.0, "유압 승강 자동문 제작 부품도", 0, bold=True)
S.TX((20, 273.5), 2.8, "도번: 자동문 제작 부품도  /  REV 01", 0)

def iso(u, h, z, ox, oy, s):
    return (ox + s * 0.866025 * (u - z), oy + s * (h + 0.5 * (u + z)))

# ======================= ① bracket =======================
BD, BW, BH = 55.0, 58.4, 100.0
SU = 40.0
S.VT(22, 266, "① 판넬 롤러 브라켓 (1:1) – 4EA  (약 0.4 kg)", 92)
# front view (flange face)
B1 = lambda u, h: (34 + u, 156 + h)
S.LY("OUTLINE"); S.RECT(*B1(0, 0), *B1(BD, BH))
S.LY("HIDDEN"); S.L(B1(T, 0), B1(T, BH))
for hy in (25, 75):
    c = B1(SU, hy)
    S.LY("OUTLINE"); S.SLOT(c[0], c[1], 20, 10)
    S.LY("CENTER"); S.L((c[0] - 13, c[1]), (c[0] + 13, c[1])); S.L((c[0], c[1] - 7), (c[0], c[1] + 7))
S.LY("TEXT"); S.TX((B1(BD / 2, 0)[0], 259.5), 2.6, "정면도", 1)
S.LY("DIM"); S.LFAC(1.0)
S.DIMH(B1(0, 0), B1(SU, 25), B1(0, 0)[1] - 7)
S.DIMH(B1(SU, 25), B1(BD, 0), B1(0, 0)[1] - 7)
S.DIMH(B1(0, 0), B1(BD, 0), B1(0, 0)[1] - 14)
S.DIMV(B1(0, 0), B1(SU, 25), B1(0, 0)[0] - 6)
S.DIMV(B1(SU, 25), B1(SU, 75), B1(0, 0)[0] - 6)
S.DIMV(B1(SU, 75), B1(0, BH), B1(0, 0)[0] - 6)
S.DIMV(B1(0, 0), B1(0, BH), B1(0, 0)[0] - 13)
S.LDR(B1(SU + 7, 80), 50, 10, 1, "장공 10×20 (4곳)")
# right side view (web, seen from panel side)
B2 = lambda z, h: (155 + z, 156 + h)
S.LY("OUTLINE"); S.RECT(*B2(-BW / 2, 0), *B2(BW / 2, BH))
S.L(B2(-BW / 2 + T, 0), B2(-BW / 2 + T, BH)); S.L(B2(BW / 2 - T, 0), B2(BW / 2 - T, BH))
for zz in (-13.5, 13.5):
    for hh in (17.5, 82.5):
        S.LY("OUTLINE"); S.CIR(B2(zz, hh), 3.5)
        S.CENTERX(B2(zz, hh), 5.5)
S.LY("HIDDEN")
for hy in (25, 75):
    for zz in (-BW / 2, BW / 2 - T):
        S.L(B2(zz, hy - 5), B2(zz + T, hy - 5)); S.L(B2(zz, hy + 5), B2(zz + T, hy + 5))
S.LY("TEXT"); S.TX((B2(0, 0)[0], 259.5), 2.6, "우측면도 (판넬 쪽에서 봄)", 1)
S.LY("DIM")
S.DIMH(B2(-13.5, 17.5), B2(13.5, 17.5), B2(0, 0)[1] - 7)
S.DIMH(B2(-BW / 2, 0), B2(BW / 2, 0), B2(0, 0)[1] - 14)
S.DIMV(B2(13.5, 17.5), B2(13.5, 82.5), B2(BW / 2, 0)[0] + 6)
S.DIMV(B2(BW / 2, 0), B2(13.5, 17.5), B2(BW / 2, 0)[0] + 6)
S.LDR(B2(-13.5 - 2.5, 17.5 - 2.5), -135, 8, 0, "%%c7 (4곳)")
# section B-B (through slot, seen from top)
B3 = lambda u, z: (205 + u, 206 + z)
S.LY("OUTLINE")
outer = [B3(0, -BW / 2), B3(BD, -BW / 2), B3(BD, -BW / 2 + T), B3(T, -BW / 2 + T), B3(T, BW / 2 - T), B3(BD, BW / 2 - T), B3(BD, BW / 2), B3(0, BW / 2)]
S.HATCH([outer], 0.4, 0)
S.LY("OUTLINE")
for zz in (-BW / 2, BW / 2 - T):
    S.WRECT(*B3(30, zz - 0.01), *B3(50, zz + T + 0.01))
S.LY("CENTER"); S.L(B3(SU, -BW / 2 - 5), B3(SU, BW / 2 + 5))
S.LY("TEXT"); S.TX((B3(BD / 2, 0)[0], 259.5), 2.6, "B–B 단면", 1)
S.LY("DIM")
S.DIMV(B3(BD, -BW / 2), B3(BD, BW / 2), B3(BD, 0)[0] + 12)
S.DIMV(B3(BD, -BW / 2 + T), B3(BD, BW / 2 - T), B3(BD, 0)[0] + 5)
S.DIMH(B3(0, -BW / 2), B3(T, -BW / 2), B3(0, -BW / 2)[1] - 6)
S.LDR(B3(48, BW / 2 - 1), 120, 10, 0, "t3.2 절곡*")
# cutting plane marks on front view (h=25)
S.LY("CENTER"); S.L(B1(-4, 25), B1(BD + 4, 25))
S.LY("TEXT"); S.TX(B1(-8.5, 29), 3.5, "B", 1); S.TX(B1(BD + 8.5, 29), 3.5, "B", 1)

# iso of bracket
ox, oy, s3 = 165.0, 28.0, 0.38
P = lambda u, h, z: iso(u, h, z, ox, oy, s3)
prof = [(0, -BW / 2), (BD, -BW / 2), (BD, -BW / 2 + T), (T, -BW / 2 + T), (T, BW / 2 - T), (BD, BW / 2 - T), (BD, BW / 2), (0, BW / 2)]
pts = [P(u, h, z) for (u, z) in prof for h in (0, BH)]
def hull(points):
    pts2 = sorted(set((round(a, 4), round(b, 4)) for a, b in points))
    def cr(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts2:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts2):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]
S.LY("ISO")
S.WIPE(hull(pts)); S.PL(hull(pts))
S.PL([P(u, BH, z) for (u, z) in prof])
S.L(P(0, 0, -BW / 2), P(0, BH, -BW / 2))
S.L(P(BD, 0, -BW / 2), P(BD, BH, -BW / 2))
# holes on web outer face (u=0)
for zz in (-13.5, 13.5):
    for hh in (17.5, 82.5):
        S.PL([P(0, hh + 3.5 * math.sin(a / 180 * math.pi), zz + 3.5 * math.cos(a / 180 * math.pi)) for a in range(0, 360, 20)])
# slots on front flange (z=-BW/2)
for hy in (25, 75):
    sl = []
    for a in range(-90, 91, 20):
        sl.append(P(45 + 5 * math.cos(a / 180 * math.pi), hy + 5 * math.sin(a / 180 * math.pi), -BW / 2))
    for a in range(90, 271, 20):
        sl.append(P(35 + 5 * math.cos(a / 180 * math.pi), hy + 5 * math.sin(a / 180 * math.pi), -BW / 2))
    S.PL(sl)
S.VT(150, 91, "입체 참고도 ①", 30)
S.LY("DIM")
S.LDR(P(0, 50, 13.5), 150, 10, 0, "캐스터 붙는 면")
S.LDR(P(45, 75, -BW / 2), -20, 12, 1, "판넬 앞·뒤 면에 겹침")

# ======================= ② cap channel =======================
CL, CD = 1000.0, 40.0
S.VT(22, 135, "② 판넬 상부 캡 채널 (1:5) – 1EA  (약 3.3 kg)", 92)
C2 = lambda x, y: (32 + x / 5.0, 112 + y / 5.0)
S.LY("OUTLINE"); S.RECT(*C2(0, 0), *C2(CL, CD))
S.LY("HIDDEN"); S.L(C2(0, CD - T), C2(CL, CD - T))
HX = (100, 350, 650, 900)
for hx in HX:
    S.LY("OUTLINE"); S.CIR(C2(hx, CD - 21.2), 1.0)
    S.CENTERX(C2(hx, CD - 21.2), 2.5)
S.LY("CENTER"); S.L(C2(CL / 2, -15), C2(CL / 2, CD + 15))
S.LY("DIM"); S.LFAC(5.0)
yb = C2(0, 0)[1] - 6
prev = 0
for hx in HX + (CL,):
    S.DIMH(C2(prev, CD - 21.2 if prev else 0), C2(hx, CD - 21.2 if hx != CL else 0), yb)
    prev = hx
S.DIMH(C2(0, 0), C2(CL, 0), yb - 7)
S.LFAC(1.0)
S.LDR(C2(900, CD - 21.2), 50, 8, 1, "%%c10 앞·뒤 관통 (4곳)")
S.LDR(C2(CL / 2, CD), 20, 10, 1, "③ 용접 자리 (중앙)")
S.LY("CENTER"); S.L(C2(250, 0), C2(250, CD + 12))
S.LY("TEXT"); S.TX((C2(250, 0)[0] - 3, C2(0, CD)[1] + 5), 3.5, "C", 1)
# section C-C (1:1)
C3 = lambda z, y: (62 + z, 40 + y)
S.LY("OUTLINE")
sec = [C3(-29.2, 0), C3(-29.2, CD), C3(29.2, CD), C3(29.2, 0), C3(26, 0), C3(26, CD - T), C3(-26, CD - T), C3(-26, 0)]
S.HATCH([sec], 0.4, 0)
S.LY("HIDDEN")
for zz in (-29.2, 26):
    S.L(C3(zz, CD - 21.2 - 5), C3(zz + T, CD - 21.2 - 5)); S.L(C3(zz, CD - 21.2 + 5), C3(zz + T, CD - 21.2 + 5))
S.LY("PHANTOM"); S.RECT(*C3(-25, -8), *C3(25, CD - T))
S.LY("TEXT"); S.TX((C3(0, 0)[0] - 18, 93), 2.6, "C–C 단면 (1:1)", 1)
S.LY("DIM")
S.DIMH(C3(-29.2, CD), C3(29.2, CD), C3(0, CD)[1] + 6)
S.DIMH(C3(-26, 0), C3(26, 0), C3(0, 0)[1] - 6)
S.DIMV(C3(29.2, 0), C3(29.2, CD), C3(29.2, 0)[0] + 12)
S.DIMV(C3(29.2, CD), C3(29.2, CD - 21.2), C3(29.2, 0)[0] + 5)
S.LY("TEXT"); S.TX((C3(0, 0)[0], 26), 2.2, "판넬 50T (가상선)", 1)

# ======================= ③ rod bridge (1:2) =======================
S.VT(282, 277, "③ 로드 연결 브라켓 (1:2)", 48, 3.5)
S.TX((282, 266), 2.2, "t6  약 0.5 kg", 0) if False else None
F3 = lambda x, y: (318 + x / 2.0, 215 + y / 2.0)
S.LY("OUTLINE")
S.RECT(*F3(-50, 24), *F3(50, 40))
S.RECT(*F3(-50, 0), *F3(-44, 24))
S.RECT(*F3(44, 0), *F3(50, 24))
S.LY("HIDDEN"); S.L(F3(-7.25, 24), F3(-7.25, 40)); S.L(F3(7.25, 24), F3(7.25, 40))
S.LY("CENTER"); S.L(F3(0, 28), F3(0, 46))
P3 = lambda x, z: (318 + x / 2.0, 252 + z / 2.0)
S.LY("OUTLINE"); S.RECT(*P3(-50, -29.2), *P3(50, 29.2)); S.CIR(P3(0, 0), 7.25 / 2.0)
S.LY("THIN"); S.ARC(P3(0, 0), 4.0, 0, 270)
S.LY("HIDDEN"); S.L(P3(-44, -29.2), P3(-44, 29.2)); S.L(P3(44, -29.2), P3(44, 29.2))
S.CENTERX(P3(0, 0), 7)
S.LY("DIM"); S.LFAC(2.0)
S.DIMH(F3(-50, 0), F3(50, 0), F3(0, 0)[1] - 6)
S.DIMV(F3(50, 0), F3(50, 40), F3(50, 0)[0] + 10)
S.DIMV(F3(50, 24), F3(50, 40), F3(50, 0)[0] + 4)
S.DIMH(F3(-50, 0), F3(-44, 0), F3(0, 0)[1] - 12)
S.DIMV(P3(-50, -29.2), P3(-50, 29.2), P3(-50, 0)[0] - 5)
S.LFAC(1.0)
S.LDR(P3(3, -3), -15, 26, 1, "M16×1.5 탭 관통")
S.LY("TEXT"); S.TX((342, 277), 2.2, "1EA / t16+t6 / 약 0.9 kg", 0)

# ======================= ④ cylinder mount plate (1:3) =======================
S.VT(290, 196, "④ 실린더 고정판 (1:3)", 44, 3.5)
S.LY("TEXT"); S.TX((290, 187), 2.2, "2EA / t8 / 약 0.6 kg", 0)
F4 = lambda x, y: (370 + x / 3.0, 160 + y / 3.0)
S.LY("OUTLINE"); S.RECT(*F4(-60, -40), *F4(60, 40))
for xo in (-23, 23):
    S.CIR(F4(xo, 0), 4.25 / 3.0 * 1.0 * 1)  # tap drill d8.5
    S.LY("THIN"); S.ARC(F4(xo, 0), 5.0 / 3.0, 0, 270); S.LY("OUTLINE")
    S.CENTERX(F4(xo, 0), 3)
    S.LY("OUTLINE")
P4 = lambda x, z: (370 + x / 3.0, 180 + z / 3.0)
S.RECT(*P4(-60, 0), *P4(60, 8))
S.LY("HIDDEN")
for xo in (-23, 23):
    S.L(P4(xo - 4.25, 0), P4(xo - 4.25, 8)); S.L(P4(xo + 4.25, 0), P4(xo + 4.25, 8))
S.LY("DIM"); S.LFAC(3.0)
S.DIMH(F4(-60, -40), F4(60, -40), F4(0, -40)[1] - 12)
S.DIMH(F4(-23, 0), F4(23, 0), F4(0, -40)[1] - 5)
S.DIMV(F4(60, -40), F4(60, 40), F4(60, 0)[0] + 5)
S.DIMV(P4(60, 0), P4(60, 8), P4(60, 0)[0] + 5)
S.LFAC(1.0)
S.LDR(F4(-23, 0), 210, 8, 0, "M10 탭 관통 (2곳)")

# ======================= NOTE =======================
notes = [
    "1. 재질 SS275*, 단위 mm, 일반 공차 ±0.5 (절곡 ±1).",
    "2. ① 절곡 안쪽 R3.2*, 4EA 모두 같은 모양 (좌우 공용).",
    "3. ① 웹 %%c7 4곳 = VA-NW65-R 설치 구멍(27×65), M6 볼트·너트.",
    "4. ① 장공 10×20 → M8 관통볼트 + 큰 와셔 (판넬은 %%c10 관통).",
    "5. ② 구멍 %%c10 4곳 앞·뒤 관통, 판넬도 같은 위치로 뚫음.",
    "6. ③은 ② 윗면 중앙에 전체 용접 (각장 4*). 로드 M16×1.5를 탭에 15 넣고 얇은 너트 고정.",
    "7. ④는 가로보 뒷면에 용접. 탭 46 = 실린더 풋 구멍 Ø11 간격 (실린더 도면 기준).",
    "8. 후처리: 방청 1회 + 상도 1회*.",
    "9. 기준: 자동문 레일 조립도  /  REV 01",
]
S.LY("TEXT"); S.TX((272, 125), 3.0, "NOTE", 0)
S.LY("THIN"); S.L((270, 122), (410, 122))
S.LY("TEXT")
for i, n in enumerate(notes):
    S.TX((272, 117 - i * 6.5), 2.1, n, 0)

title_block(S, "자동문 제작 부품도", "유압 승강 자동문 / 제작 부품도 ①~④", "SS275*", "부품별", "도장*", "부품별", "1:1~1:5")
save_plot(S, "C:/Users/COM/Desktop/작업중/CAD_auto/auto_door/자동문_제작_부품도_R3", "DOOR-PARTS")
open("/tmp/scr/out/door_parts_src.lsp", "w", encoding="utf-8").write("\n".join(S.out) + "\n")
preview(S, "/tmp/scr/out/parts_preview.png")
print("ok", len(S.out))

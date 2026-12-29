# -*- coding: utf-8 -*-
"""407, 408 전개도 (치수 없음): 펼친 외형과 절곡선. 보이는 면 = 정면도에서 보이는 면, TAIL 왼쪽, 벽 위쪽.
PDF는 A3 한 장, DXF는 실제 크기 1:1 외형과 절곡선만 (업체가 바로 재거나 자르도록).  사용: python3 flat.py 출력폴더"""
from skirts import *
RI, KF = 2.3, .4                          # 안쪽 R*, K값* (가정: 90도로 접으면 4.1 빠짐)
def flat(no):
    """펼친 외형 (x: TAIL 끝에서, y: 벽 윗변에서 아래로 음수), 절곡선 두 점, 값"""
    long = no == 407; w = WL if long else WS; L = 2389.5 if long else 2189.5
    A = SH-RS; B = math.hypot(w, RS); be = math.pi/2-math.atan2(RS, w)
    ss = (RI+T)*math.tan(be/2); ba = be*(RI+KF*T); bd = 2*ss-ba; H = A+B-bd; yb = A-bd/2
    xf = lambda y: LT-CUT*(H-y)/B                                           # 날개 끝을 자르는 선
    if long: pts = [(0, 0), (0, A), (xf(A), A), (LT, H), (L, H), (L, 0)]; xs = xf(A)
    else:
        m = RZ/TL; xw = lambda y: LT-TL+(y-(SH-RZ))/m; y1, y2 = A-ss, H-(B-ss)  # 벽과 날개가 곧은 곳의 끝
        pts = [(0, 0), (0, SH-RZ), (LT-TL, SH-RZ), ((xw(yb)+xf(yb))/2, yb), (LT, H), (L, H), (L, 0)]; xs = (xw(yb)+xf(yb))/2   # 절곡선에서 한 번만 꺾이게 (차이 0.6 안쪽)
    # 검사: 다시 접어서 바깥 치수가 부품도와 같은지
    st = H-(A-ss)-ba; cx, cz = -(RI+T), A-ss                                # 벽 바깥 면 x=0, 아래로 z
    ex = cx+(RI+T)*math.cos(be)-st*math.sin(be); ez = cz+(RI+T)*math.sin(be)+st*math.cos(be)
    assert abs(-ex-w) < .01 and abs(ez-SH) < .01, (no, ex, ez)
    return [(x, -y) for x, y in pts], ((xs, -yb), (L, -yb)), dict(펼친폭=H, 절곡선=yb, 빠짐=bd, 안쪽각=180-math.degrees(be))
NM = {407: "407 TAIL SKIRT (긴 쪽)", 408: "408 TAIL SKIRT (짧은 쪽)"}
def how(no): return "앞으로 접음 (보는 사람 쪽)" if no == 407 else "뒤로 접음 (보는 사람 반대쪽)"
def pdfsheet(doc):
    S = Sh(doc, 0); S.pl([(0, 0), (420, 0), (420, 297), (0, 297)], True, "도면틀"); S.pl([(10, 10), (410, 10), (410, 287), (10, 287)], True, "도면틀")
    S.tx((16, 278), 5, "VX6500C  407, 408 TAIL SKIRT 전개도"); S.tx((16, 272), 2.8, "SS400 2.3t / 각 1EA   전체 그림은 실제 크기 1:1 (A3 출력 1:8)")
    for no, yt in ((407, 246), (408, 146)):
        pts, bl, v = flat(no); long = no == 407; L = pts[-1][0]; ox = 60; a = how(no)
        S.title(16, yt+12, NM[no]); g = lambda q: (ox+q[0]/K, yt+q[1]/K)
        S.pl([g(q) for q in pts], True); S.pl([g(q) for q in bl], lay="절곡선")
        S.tx((ox, yt+2.5), 2.6, "TAIL 쪽"); S.tx((ox+L/K, yt+2.5), 2.6, "하곡 쪽", TA.RIGHT); S.tx((16, yt-7), 2.8, "전체")
        b = g((1500, bl[0][1])); S.ld([b, (b[0]+8, yt+9), (b[0]+11, yt+9)], "절곡선. "+a)
        # TAIL 끝 확대 4배
        k = 2.0; X = 190; oy = yt-22; h = lambda q: (ox+min(q[0], X)/k, oy+q[1]/k); H = v["펼친폭"]
        S.tx((16, oy-12), 2.8, "TAIL 끝"); S.tx((16, oy-16.5), 2.8, "(확대 4배)")
        P_ = [h(q) for q in pts]; S.pl([P_[-1]]+P_[:-1]); r, y1, y2 = ox+X/k, oy+2, oy-H/k-2; ym = (y1+y2)/2
        S.pl([(r, y1), (r, ym+1.5), (r-1.2, ym+.7), (r+1.2, ym-.7), (r, ym-1.5), (r, y2)], lay="가는선"); S.pl([h(q) for q in bl], lay="절곡선")
        S.tx(h((130, -14)), 2.6, "벽"); S.tx(h((130, -72 if long else -48)), 2.6, "날개")
        b = h((X-14, bl[0][1])); S.ld([b, (r+8, b[1]+(5 if long else 5)), (r+11, b[1]+5)], "절곡선. "+a)
        # 접은 모양
        w = WL if long else WS; sx = 300; c = lambda q: (sx+(q[0] if long else w-q[0])/k, oy-H/k/2-12+q[1]/k); an = math.atan2(RS, w); n = (-math.sin(an), math.cos(an))
        S.pl([c(q) for q in [(0, 0), (w, RS), (w, SH), (w-T, SH), (w-T, (w-T)*math.tan(an)+T/math.cos(an)), (T*n[0], T*n[1])]], True)
        S.tx((sx+w/k+8, c((0, 24))[1]), 2.6, "접은 모양 (우측면, 확대 4배)"); S.tx((sx+w/k+8, c((0, 14))[1]), 2.6, "안쪽 각 %.1f°" % v["안쪽각"])
        if long: S.pl([(14, 164), (406, 164)], lay="가는선")
    N = ["보이는 면은 부품도 정면도에서 보이는 면과 같음 (TAIL 왼쪽, 벽 위쪽).", "긴 점선이 절곡선이고, 날개가 있는 구간만 접음.", "안쪽 R2.3*, K값 0.4*로 펼침 (90° 절곡이면 4.1 빠지는 값). 업체 절곡기 값이 다르면 업체 값으로 조정.", "* 표시는 가정값."]
    S.tx((16, 50), 2.6, "NOTE")
    for i, t in enumerate(N): S.tx((16, 44.5-i*5), 2.5, "%d. %s" % (i+1, t))
    for r in ((270, 10, 410, 52), (270, 38, 410, 52), (270, 24, 410, 38)): S.pl([(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])], True, "도면틀")
    S.tx((340, 45), 3.8, "ONE TOP CONVEYOR", TA.MIDDLE_CENTER); S.tx((340, 31), 3.8, "407, 408 TAIL SKIRT 전개도", TA.MIDDLE_CENTER); S.tx((340, 17), 3, "SS400 2.3t   각 1EA   1:1 (A3 1:8)   2026-12-29", TA.MIDDLE_CENTER)
def layer(doc): doc.layers.add("절곡선", color=11, lineweight=25, linetype="CENTER2")
if __name__ == "__main__":
    N_ = os.path.join(OUT, "VX6500C_407_408_TAIL_SKIRT_전개도")
    d = make("malgun.ttf"); layer(d); m = d.modelspace()
    for no, y in ((407, 0), (408, -300)):
        pts, bl, v = flat(no); print(no, {k: round(x, 2) for k, x in v.items()}, [(round(a, 1), round(b, 1)) for a, b in pts])
        m.add_lwpolyline([(a, b+y) for a, b in pts], close=True, dxfattribs={"layer": "외형선"}); m.add_line((bl[0][0], bl[0][1]+y), (bl[1][0], bl[1][1]+y), dxfattribs={"layer": "절곡선"})
        for x, h, t, a in ((0, 25, "%s  SS400 2.3t 1EA  전개도 1:1" % NM[no], TA.LEFT), (1400, 20, "절곡선: %s, 안쪽 각 %.1f°" % (how(no), v["안쪽각"]), TA.LEFT)): m.add_text(t, height=h, dxfattribs={"layer": "문자", "style": "OT_KOR"}).set_placement((x, y+25), align=a)
    m.add_text("TAIL이 왼쪽. 부품도 정면도에서 보이는 면. 안쪽 R2.3*, K 0.4* (가정값)", height=20, dxfattribs={"layer": "문자", "style": "OT_KOR"}).set_placement((0, -440), align=TA.LEFT)
    d.set_modelspace_vport(1400, center=(1200, -180)); print("AUDIT", len(d.audit().errors)); d.saveas(N_+".dxf")
    d = make(F); layer(d); pdfsheet(d); topdf(d, N_+".pdf", 1, "/tmp/w/fl%d.png")

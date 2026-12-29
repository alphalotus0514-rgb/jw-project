# -*- coding: utf-8 -*-
"""보내기 전 검사: 부품마다 정면도와 측면도 방향, 마킹 면, 본도/대칭 수량이 맞는지 본다. 사용: python3 viewcheck.py
제3각법: 오른쪽에 놓은 그림(우측면도)은 정면에서 가까운 쪽이 왼쪽, 왼쪽에 놓은 그림(좌측면도)은 가까운 쪽이 오른쪽.
PLATE: 정면도에 보이는 판(가까운 쪽 또는 먼 쪽)이 측면도 단면에서 어느 쪽에 있어야 하는지. 새 부품을 그리면 여기에 한 줄 더한다."""
import math, re
import sys; sys.argv = [sys.argv[0], ".."]
import sheets as H, parts as P
B = P.REC.B
# 부품: (묶음, 측면도 자리, 정면도에서 큰 판이 가까운가 먼가, 까닭)
PLATE = {101: ("c3", "우", "먼", "목(46.2)이 보는 쪽으로 나옴 = 안쪽 면이 정면"), 110: ("c36", "좌", "가까운", "앞판이 보는 쪽, 몸체가 뒤"), 406: ("c14", "우", "가까운", "앞판이 보는 쪽, 날개 30은 프레임 쪽(뒤)"),
         501: ("c11", "우", "먼", "날개가 보는 쪽으로 접힘 = 안쪽 면이 정면"), 104: ("c6", "우", "가까운", "날개는 뒤로"), 304: ("c10", "좌", "가까운", "날개는 뒤로"), 109: ("c35", "우", "가까운", "윗판은 뒤로")}
bad = 0
def plate_side(pts):
    """단면 띠에서 가장 긴 세로 선이 놓인 쪽"""
    x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts); s = max(zip(pts, pts[1:]+pts[:1]), key=lambda q: abs(q[0][1]-q[1][1])*(abs(q[0][0]-q[1][0]) < .01))
    return "왼" if s[0][0]-x0 < x1-s[0][0] else "오른"
for no, (key, pos, near, why) in PLATE.items():
    pl = [a[0] for g, a, kw in B[key] if g == "PL"]; cx = lambda q: (min(p[0] for p in q)+max(p[0] for p in q))/2
    q = [p for p in pl if len(p) >= 6 and abs(cx(p)-(max if pos == "우" else min)(map(cx, pl))) < 6]
    if no in (101, 501, 406, 104, 304, 109): q = [max(q, key=lambda r: (max(p[0] for p in r)-min(p[0] for p in r)))]
    want = {("우", "가까운"): "왼", ("우", "먼"): "오른", ("좌", "가까운"): "오른", ("좌", "먼"): "왼"}[pos, near]
    got = {plate_side(list(r)) for r in q}; ok = got == {want}; bad += not ok; print("맞음" if ok else "틀림", no, "%s측면도, 판은 %s쪽" % (pos, want), got, why)
for r in P.allr:                                   # 표와 칸 머리의 수량
    if r[0][:1] != "#": continue
    k = "c"+r[0][1:]; sp = next((a[2] for g, a, kw in B.get(k, []) if g == "HEADER"), ""); pair = "대칭 1" in sp or ("짧은 쪽 1EA" in sp)
    if pair != (r[3] == "좌우 각1"): bad += 1; print("틀림 수량", r[0], r[3], sp)
KS = {101: 6, 201: 8, 301: 2, 401: 8, 501: 3, 508: 2}
for no, key in ((101, "c3"), (201, "c2"), (301, "c7"), (401, "c1"), (501, "c11"), (508, "c43")):       # 마킹 부품은 마킹 면을 글로도 밝힘
    t = " ".join(str(a[2]) for g, a, kw in B[key] if g in ("TX", "HEADER")); m = any(g == "LY" and a[0] == "MARK" for g, a, kw in B[key])
    if not (m and ("마킹 면" in t or "면에 마킹" in t)): bad += 1; print("틀림 마킹 면 표시", no)
    if no in (301, 508) and re.search("안쪽 면|\\(안쪽\\)|안쪽 \\(", t): bad += 1; print("틀림 평판에 안쪽이라고 씀", no)       # 평판은 앞면/뒷면뿐: 보이는 면에만 마킹
    lay = ""                                                                                  # 마킹은 짧게 (용지에서 재므로 척도 곱함)
    for g, a, kw in B[key]:
        lay = a[0] if g == "LY" else lay
        if g == "PL" and lay == "MARK" and sum(math.dist(p, q) for p, q in zip(a[0], a[0][1:]))*KS[no] > 100: bad += 1; print("틀림 긴 마킹선", no)
print("틀린 곳 %d" % bad); raise SystemExit(bad > 0)

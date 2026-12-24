# -*- coding: utf-8 -*-
"""글자 자리 잡기: 글자, 치수, 지시선 글자가 서로 겹치거나 선에 걸리면 가까운 빈자리로 옮긴다."""
import math, numpy as np

WEIGHT = {"외형선": 16, "레이저마킹": 4, "숨은선": 3, "가상선": 3, "중심선": 3, "도면틀": 8, "도면틀_굵게": 8, "칸": 8}

class Label:
    """kind: t 글자, d 치수, l 지시선 글자 / c 가운데, a 각도, w h 크기"""
    def __init__(s, kind, text, c, a, w, h, cell=None, fixed=False, ref=None, span=0):
        s.kind, s.text, s.c, s.a, s.w, s.h, s.cell, s.fixed, s.ref, s.span = kind, text, np.array(c, float), a, w, h, cell, fixed, ref, span
        s.r = h*.62; s.off = np.zeros(2); s.cost = 0.0
        n = max(1, math.ceil(w/(h*.7))); L = max(0, w-2*s.r)
        t = np.linspace(-L/2, L/2, n) if n > 1 else np.zeros(1)
        s.dir = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]); s.nrm = np.array([-s.dir[1], s.dir[0]])
        s.pts = t[:, None]*s.dir
        s.hx = abs(s.dir[0])*w/2+abs(s.nrm[0])*h*.6; s.hy = abs(s.dir[1])*w/2+abs(s.nrm[1])*h*.6
    def cand(s):
        if s.kind == "d":
            m = (s.span+s.w)/2+2.2; al = sorted(set(list(np.arange(-m-6, m+6.1, .5))+[0]), key=abs)
            return np.array([a*s.dir+p*s.nrm for a in al for p in ((0,) if abs(a) < 1e-9 else (0, -s.h-1.8, 2.2))]+[-(s.h+1.6)*s.nrm, 2.2*s.nrm, 3.4*s.nrm])
        g = np.arange(-26, 26.1, 1.0) if s.kind == "l" else np.arange(-13, 13.1, 1.0); return np.array([(x, y) for x in g for y in g])

def segs(prims):
    """선 → (시작, 끝, 무게, 묶음 번호)"""
    A, B, W, G = [], [], [], []; g = 0
    def add(pts, w):
        nonlocal g
        for a, b in zip(pts, pts[1:]): A.append(a); B.append(b); W.append(w); G.append(g); g += 1
    def arc(c, r, a, b, w):
        nonlocal g
        if b < a: b += 360
        n = max(4, int((b-a)/8)); P = [(c[0]+r*math.cos(math.radians(a+(b-a)*i/n)), c[1]+r*math.sin(math.radians(a+(b-a)*i/n))) for i in range(n+1)]
        for p, q in zip(P, P[1:]): A.append(p); B.append(q); W.append(w); G.append(g)
        g += 1
    for k, lay, d in prims:
        w = WEIGHT.get(lay, 4)
        if k == "l": add(d, w)
        elif k == "c": arc(d[0], d[1], 0, 360, w)
        elif k == "a": arc(*d, w)
        elif k == "h": [add(list(lp)+[lp[0]], 6) for lp in d]
        elif k == "dh":
            p, q, y = d[:3]; e = 1.5 if y > p[1] else -1.5; add([(p[0], y), (q[0], y)], 4); add([p, (p[0], y+e)], 4); add([q, (q[0], y+e)], 1.5)
        elif k == "dv":
            p, q, x = d[:3]; e = 1.5 if x > p[0] else -1.5; add([(x, p[1]), (x, q[1])], 4); add([p, (x+e, p[1])], 4); add([q, (x+e, q[1])], 1.5)
        elif k == "ld": add([d[0], d[1], d[2]], 1.5)
    return np.array(A, float), np.array(B, float), np.array(W, float), np.array(G)

def cost(s, C, S, others):
    """C: 후보 가운데들 (N,2). 후보마다 (겹침 점수)"""
    A, B, W, G = S; P = C[:, None, :]+s.pts[None]                        # N,n,2
    out = np.zeros(len(C)); lo = C.min(0)-(s.hx+3, s.hy+3); hi = C.max(0)+(s.hx+3, s.hy+3)
    m = (np.minimum(A, B) <= hi).all(1) & (np.maximum(A, B) >= lo).all(1)
    if m.any():
        a, b, w, g = A[m], B[m], W[m], G[m]; ab = b-a; L2 = np.maximum((ab**2).sum(1), 1e-9)
        t = np.clip((((P[:, :, None]-a)*ab).sum(-1))/L2, 0, 1); d = np.sqrt((((a+t[..., None]*ab)-P[:, :, None])**2).sum(-1)).min(1)   # N,seg
        hit = d < np.where(w > 10, s.r+.45, s.r); u, st = np.unique(g, return_index=True)
        out += (np.maximum.reduceat(hit, st, axis=1)*w[st]).sum(1)
    for o in others:
        if (np.abs(o.c+o.off-C.mean(0)) > (o.hx+s.hx+np.ptp(C[:, 0])/2+2, o.hy+s.hy+np.ptp(C[:, 1])/2+2)).any(): continue
        Q = o.c+o.off+o.pts; d = np.sqrt(((P[:, :, None]-Q)**2).sum(-1)).min((1, 2)); out += 30*(d < s.r+o.r+(.45 if "t" in (s.kind, o.kind) and "d" in (s.kind, o.kind) else .12)*min(s.h, o.h))
    if s.cell:
        x1, y1, x2, y2 = s.cell; out += 25*((C[:, 0]-s.hx < x1+.6) | (C[:, 0]+s.hx > x2-.6) | (C[:, 1]-s.hy < y1+.6) | (C[:, 1]+s.hy > y2-.6))
    return out

def solve(labels, prims, update, passes=6):
    """update(label): 지시선처럼 글자를 옮기면 선도 바뀌는 것을 prims 에 반영"""
    for k in range(passes):
        S = segs(prims); moved = 0
        for s in labels:
            if s.fixed: continue
            others = [o for o in labels if o is not s]
            now = cost(s, (s.c+s.off)[None], S, others)[0]; s.cost = now
            if now <= 0: continue
            O = s.cand(); D = np.sqrt((O**2).sum(1));
            if s.kind == "d": D = D+25*(np.abs(O@s.nrm) > .1)+0.0          # 치수는 자기 줄에 두는 것이 먼저
            tot = cost(s, s.c+O, S, others)+(.12 if s.kind == "d" else .22)*D
            i = int(tot.argmin())
            if tot[i] < now+(.12 if s.kind == "d" else .22)*np.hypot(*s.off)-.3: s.off = O[i]; moved += 1; update(s); S = segs(prims) if s.kind == "l" else S
        if not moved: break
    S = segs(prims)
    for s in labels: s.cost = cost(s, (s.c+s.off)[None], S, [o for o in labels if o is not s])[0]

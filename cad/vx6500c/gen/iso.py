# -*- coding: utf-8 -*-
"""3D 모델에서 뽑은 등각 외형선을 도면 칸에 넣는다.
DXF 읽기: python3 iso.py <DXF 폴더>   → iso_lines.json (선 좌표만 저장)"""
import glob, json, os, re, sys
from shapely.geometry import MultiLineString
from shapely.ops import linemerge
JS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "iso_lines.json")

def read_dxf(fn):
    L = open(fn, encoding="utf-8", errors="replace").read().split("\n"); segs, cur = [], None
    for c, v in [(L[i].strip(), L[i+1].strip()) for i in range(0, len(L)-1, 2)]+[("0", "EOF")]:
        if c == "0":
            if cur and len(cur) == 4 and (cur["10"], cur["20"]) != (cur["11"], cur["21"]): segs.append(((cur["10"], cur["20"]), (cur["11"], cur["21"])))
            cur = {} if v == "LINE" else None
        elif cur is not None and c in ("10", "20", "11", "21"): cur[c] = round(float(v), 2)
    return segs
def merged(segs):
    m = linemerge(MultiLineString(sorted({tuple(sorted(s)) for s in segs}))); return list(getattr(m, "geoms", [m]))

def put(S, key, x1, y1, x2, y2, title="입체 참고도", lay="ISO", frame=True, top=8.0):
    """칸 (x1, y1, x2, y2) 에 꽉 차게. 척도 없음, 치수 없음"""
    G = MultiLineString(json.load(open(JS, encoding="utf-8"))[key]); a, b, c, d = G.bounds; top = top if title else 1.5
    f = min((x2-x1-4)/(c-a), (y2-y1-top-2.5)/(d-b)); ox = (x1+x2)/2-f*(a+c)/2; oy = (y1+1+y2-top)/2-f*(b+d)/2
    if frame: S.LY("THIN"); S.RECT(x1, y1, x2, y2)
    S.LY(lay); n = 0
    for g in G.geoms:
        P = [(ox+f*x, oy+f*y) for x, y in g.simplify(.04/f).coords]
        if g.length*f < .15: continue
        for i in range(0, len(P)-1, 30): S.PL(P[i:i+31], False); n += 1
    if title: S.LY("TEXT"); S.TX((x1+3, y2-4.2), 3.0, title, 0)
    print("  입체 %s: %.0f x %.0f mm, 선 %d" % (key, f*(c-a), f*(d-b), n))

if __name__ == "__main__":
    out = {}
    for fn in sorted(glob.glob(os.path.join(sys.argv[1], "*.dxf"))):
        k = re.search(r"_\d\d_(.+)\.dxf$", fn)[1]; out[k] = [[list(p) for p in g.coords] for g in merged(read_dxf(fn))]; print(k, len(out[k]))
    json.dump(out, open(JS, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))

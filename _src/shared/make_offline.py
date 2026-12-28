"""離線街道圖：把 fetch_overture.py 抓的資料壓成 <城市>/offline-map.json（shared/offline.js 畫）。
格式：座標是整數（十萬分之一度，約 1 公尺），從左下角 o 起算，每條線只記跟前一點的差。
w 水、l 陸地（威尼斯的島）、g 綠地、b 建築：多邊形；r 路：[等級 0 小路 1 街 2 大路, 路名編號（-1 沒有）, 座標…]；n 路名（當地原文）。"""
import pickle, json, os, collections, sys, gzip
import shapely
from shapely.geometry import box
from fetch_overture import BOX
from math import cos, radians
repo = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
GREEN = {"park", "garden", "grass", "forest", "wood", "meadow", "cemetery", "village_green", "recreation_ground", "scrub", "grassland", "pitch", "nature_reserve"}
BIG = {"motorway", "trunk", "primary", "secondary", "tertiary"}; MID = {"residential", "unclassified", "living_street", "pedestrian"}
for city, b in BOX.items():
    if len(sys.argv) > 1 and city not in sys.argv[1:]: continue
    L = lambda t: pickle.load(open(f"/tmp/overture/{city}-{t}.pkl", "rb"))
    ox, oy = b[0], b[1]; bb = box(*b); m2 = 1e-10 * 111320 * 111320 * cos(radians(oy))
    def enc(cs):
        q = []
        for x, y in cs:
            p = (round((x - ox) * 1e5), round((y - oy) * 1e5))
            if not q or q[-1] != p: q.append(p)
        out = list(q[0])
        for a, c in zip(q, q[1:]): out += [c[0] - a[0], c[1] - a[1]]
        return out if len(q) > 1 else None
    def polys(rows, area, tol):
        out = []
        for r in rows:
            g = shapely.from_wkb(r["g"])
            if g.geom_type not in ("Polygon", "MultiPolygon"): continue
            if not g.is_valid: g = g.buffer(0)
            g = g.intersection(bb)
            for p in getattr(g, "geoms", [g]):
                if p.geom_type != "Polygon" or p.area * 1e10 * m2 < area: continue
                p = p.simplify(tol)
                rs = [e for e in (enc(list(k.coords)[:-1]) for k in [p.exterior, *p.interiors]) if e and len(e) > 5]
                if rs: out.append(rs)
        return out
    names, idx, roads, by = [], {}, [], collections.defaultdict(list)
    for r in L("segment"):
        if r["s"] != "road": continue
        g = shapely.from_wkb(r["g"]).intersection(bb)
        by[2 if r["c"] in BIG else 1 if r["c"] in MID else 0, r["n"] or ""] += [l for l in getattr(g, "geoms", [g]) if l.geom_type == "LineString" and not l.is_empty]
    for (k, n), ls in sorted(by.items()):
        g = shapely.line_merge(shapely.MultiLineString(ls))   # 同一條路被切成很多小段：接起來，檔案小、路名也才放得下
        for l in getattr(g, "geoms", [g]):
            if k == 0 and not n and l.length * 1e5 < 12: continue
            e = enc(l.simplify(1.2e-5).coords)
            if not e: continue
            if n and n not in idx: idx[n] = len(names); names.append(n)
            roads.append([k, idx[n] if n else -1] + e)
    land = [r for r in L("land") if city == "venice" and r["c"] in ("island", "islet")]
    d = dict(o=[ox, oy], box=b, w=polys(L("water"), 20, 1e-5), l=polys(land, 20, 1e-5),
             g=polys([r for r in L("land_use") + L("land") if r["c"] in GREEN], 60, 1.5e-5), b=polys(L("building"), 25, 1.3e-5), r=roads, n=names)
    s = json.dumps(d, ensure_ascii=False, separators=(",", ":"))
    open(f"{repo}/{city}/offline-map.json", "w", encoding="utf8").write(s)
    print(city, len(s) // 1024, "KB，網路傳輸約", len(gzip.compress(s.encode())) // 1024, "KB", {k: len(v) for k, v in d.items()})

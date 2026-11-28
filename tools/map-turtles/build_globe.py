"""Globe pieces in longitude/latitude, from Natural Earth 1:110m (public domain).
Usage: python3 -I build_globe.py <data_dir> <out.json>"""
import json, math, sys
from shapely.geometry import shape, box, Polygon, MultiPolygon
from shapely.ops import unary_union

data_dir, out = sys.argv[1], sys.argv[2]
ne = json.load(open(f"{data_dir}/ne110.geojson"))

def polys(g):
    if g.is_empty: return []
    if isinstance(g, Polygon): return [g]
    return [p for p in getattr(g, 'geoms', []) if isinstance(p, Polygon)]

def rings(g, tol, min_area):
    g = g.buffer(0).simplify(tol, preserve_topology=True)
    ps = [p for p in polys(g) if p.area >= min_area] or sorted(polys(g), key=lambda p: -p.area)[:1]
    out = []
    for p in ps:
        for r in [p.exterior, *p.interiors]:
            cs = [[round(x, 1), round(y, 1)] for x, y in r.coords[:-1]]
            if len(cs) >= 3: out.append(cs)
    return out, ps

def ortho(lon, lat, lon0, lat0):
    l, p, l0, p0 = map(math.radians, (lon, lat, lon0, lat0))
    cosc = math.sin(p0) * math.sin(p) + math.cos(p0) * math.cos(p) * math.cos(l - l0)
    x = math.cos(p) * math.sin(l - l0)
    y = math.cos(p0) * math.sin(p) - math.sin(p0) * math.cos(p) * math.cos(l - l0)
    if cosc < 0:
        n = math.hypot(x, y) or 1; x, y = x / n, y / n
    return x * 100, -y * 100

def ang(lon1, lat1, lon2, lat2):
    a = list(map(math.radians, (lon1, lat1, lon2, lat2)))
    v = math.sin(a[1]) * math.sin(a[3]) + math.cos(a[1]) * math.cos(a[3]) * math.cos(a[0] - a[2])
    return math.degrees(math.acos(max(-1, min(1, v))))

def piece(pid, g, tol=.35, min_area=.6):
    rs, ps = rings(g, tol, min_area)
    big = max(ps, key=lambda p: p.area)
    c = big.representative_point() if pid != 'antarctica' else None
    cx, cy = (c.x, c.y) if c else (0.0, -82.0)
    if pid == 'russia': cx, cy = 96.0, 62.0
    if pid == 'usa': cx, cy = -99.0, 39.0
    if pid == 'canada': cx, cy = -100.0, 58.0
    r = max(ang(cx, cy, x, y) for ring in rs for x, y in ring)
    # local view of the piece, centred on it, for the tray and the dragged ghost
    d, xs, ys = '', [], []
    for ring in rs:
        pts = [ortho(x, y, cx, cy) for x, y in ring]
        xs += [p[0] for p in pts]; ys += [p[1] for p in pts]
        d += 'M' + 'L'.join(f"{x:.1f} {y:.1f}" for x, y in pts) + 'Z'
    bbox = [round(min(xs), 1), round(min(ys), 1), round(max(xs) - min(xs), 1), round(max(ys) - min(ys), 1)]
    return {'id': pid, 'rings': rs, 'c': [round(cx, 1), round(cy, 1)], 'r': round(r, 1), 'd': d, 'bbox': bbox, 'area': round(sum(p.area for p in ps), 1)}

levels = {}
# continents
parts = {}
for ft in ne['features']:
    p = ft['properties']; cont = p['CONTINENT']; g = shape(ft['geometry']).buffer(0)
    if cont.startswith('Seven'): continue
    for poly in polys(g):
        if p['ADMIN'] == 'Russia':
            parts.setdefault('Europe', []).append(poly.intersection(box(-180, -90, 60, 90)))
            parts.setdefault('Asia', []).append(poly.intersection(box(60, -90, 180, 90))); continue
        c = 'South America' if (p['ADMIN'] == 'France' and poly.centroid.x < -30) else cont
        parts.setdefault(c, []).append(poly)
CONT = {'Asia': 'asia', 'Africa': 'africa', 'Europe': 'europe', 'North America': 'namerica', 'South America': 'samerica', 'Oceania': 'oceania', 'Antarctica': 'antarctica'}
levels['gcont'] = {'bg': [], 'pieces': [piece(CONT[k], unary_union([x.buffer(0) for x in v if not x.is_empty]).buffer(.15).buffer(-.15), .4, .8) for k, v in parts.items()]}

# the world's giants (+ Greenland and Israel)
BIG = {'Russia': 'russia', 'Canada': 'canada', 'China': 'china', 'United States of America': 'usa', 'Brazil': 'brazil', 'Australia': 'australia', 'India': 'india',
       'Argentina': 'argentina', 'Kazakhstan': 'kazakhstan', 'Algeria': 'algeria', 'Democratic Republic of the Congo': 'drc', 'Saudi Arabia': 'saudi', 'Mexico': 'mexico',
       'Indonesia': 'indonesia', 'Sudan': 'sudan', 'Libya': 'libya', 'Iran': 'iran', 'Mongolia': 'mongolia', 'Peru': 'peru', 'Chad': 'chad', 'Greenland': 'greenland', 'Israel': 'israel'}
names = {ft['properties']['ADMIN'] for ft in ne['features']}
missing = [k for k in BIG if k not in names]
if missing: print('MISSING', missing)
pcs, others = [], []
for ft in ne['features']:
    a = ft['properties']['ADMIN']; g = shape(ft['geometry']).buffer(0)
    if a in BIG: pcs.append(piece(BIG[a], g, .3 if a != 'Israel' else .02, .5 if a != 'Israel' else 0))
    elif ft['properties']['CONTINENT'] != 'Seven seas (open ocean)': others.append(g)
bg, _ = rings(unary_union(others), .4, .8)
levels['gbig'] = {'bg': bg, 'pieces': pcs}
json.dump(levels, open(out, 'w'), separators=(',', ':'))
for k, v in levels.items():
    print(k, len(v['pieces']), 'pieces', len(json.dumps(v)) // 1024, 'KB', [(p['id'], p['r']) for p in v['pieces']])

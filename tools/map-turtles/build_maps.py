"""Build simplified SVG puzzle pieces for the map jigsaw.

Usage: python3 -I build_maps.py <data_dir> <out.json>
Sources: geoBoundaries ISR ADM1 (public domain), Natural Earth 1:50m and 1:110m (public domain).
"""
import json, math, sys
from shapely.geometry import shape, box, Polygon, MultiPolygon, mapping
from shapely.ops import transform, unary_union

data_dir, out_path = sys.argv[1], sys.argv[2]
load = lambda n: json.load(open(f"{data_dir}/{n}"))

# ---------- projections ----------
def mercator(lon, lat):
    lat = max(-85, min(85, lat))
    return math.radians(lon), -math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))

A1, A2, A3, A4, M = 1.340264, -0.081106, 0.000893, 0.003796, math.sqrt(3) / 2
def equal_earth(lon, lat):
    lam, phi = math.radians(lon), math.radians(lat)
    th = math.asin(M * math.sin(phi)); t2 = th * th; t6 = t2 ** 3
    x = 2 * math.sqrt(3) * lam * math.cos(th) / (3 * (9 * A4 * t6 * t2 + 7 * A3 * t6 + 3 * A2 * t2 + A1))
    y = th * (A4 * t6 * t2 + A3 * t6 + A2 * t2 + A1)
    return x, -y

def plate(lat0):
    k = math.cos(math.radians(lat0))
    return lambda lon, lat: (lon * k, -lat)

def proj(geom, f):
    return transform(lambda xs, ys, z=None: tuple(zip(*[f(x, y) for x, y in zip(xs, ys)])) if False else _tr(xs, ys, f), geom)
def _tr(xs, ys, f):
    pts = [f(x, y) for x, y in zip(xs, ys)]
    return [p[0] for p in pts], [p[1] for p in pts]

# ---------- helpers ----------
def polys(g):
    if g.is_empty: return []
    if isinstance(g, Polygon): return [g]
    if isinstance(g, MultiPolygon): return list(g.geoms)
    return [p for p in getattr(g, 'geoms', []) if isinstance(p, Polygon)]

def path_d(g, prec=1):
    out = []
    for p in polys(g):
        for ring in [p.exterior, *p.interiors]:
            cs = list(ring.coords)
            if len(cs) < 4: continue
            out.append('M' + 'L'.join(f"{x:.{prec}f} {y:.{prec}f}" for x, y in cs[:-1]) + 'Z')
    return ''.join(out)

def fit(levels_geoms, width=1000, pad=12):
    """Scale every geometry so the union fits a viewBox `width` wide."""
    bs = [g.bounds for g in levels_geoms if not g.is_empty]
    x0, y0 = min(b[0] for b in bs), min(b[1] for b in bs); x1, y1 = max(b[2] for b in bs), max(b[3] for b in bs)
    s = (width - 2 * pad) / (x1 - x0)
    h = (y1 - y0) * s + 2 * pad
    tf = lambda g: transform(lambda xs, ys, z=None: ([(x - x0) * s + pad for x in xs], [(y - y0) * s + pad for y in ys]), g)
    return tf, width, round(h, 1)

def clean(g, tol, min_area):
    g = g.buffer(0).simplify(tol, preserve_topology=True)
    ps = [p for p in polys(g) if p.area >= min_area]
    if not ps:  # keep the largest part of tiny countries
        ps = sorted(polys(g), key=lambda p: -p.area)[:1]
    return MultiPolygon(ps) if len(ps) > 1 else ps[0]

def piece(pid, g):
    b = g.bounds; rp = g.representative_point()
    # put the label on the biggest part
    big = max(polys(g), key=lambda p: p.area); c = big.representative_point()
    return {'id': pid, 'd': path_d(g), 'bbox': [round(v, 1) for v in (b[0], b[1], b[2] - b[0], b[3] - b[1])],
            'label': [round(c.x, 1), round(c.y, 1)], 'area': round(g.area, 1)}

levels = {}

# ---------- 1. Israel districts ----------
isr = load('isr.geojson')
ne50 = load('ne50.geojson')
NAMES_ISR = {'Northern District': 'north', 'Haifa': 'haifa', 'Central District': 'center', 'Tel Aviv': 'telaviv', 'Jerusalem District': 'jerusalem', 'Southern District': 'south'}
f = plate(31.5)
geoms = {NAMES_ISR[ft['properties']['shapeName']]: proj(shape(ft['geometry']), f) for ft in isr['features']}
frame = box(33.9, 29.3, 36.2, 33.5)
ctx = [proj(shape(ft['geometry']).intersection(frame), f) for ft in ne50['features'] if shape(ft['geometry']).intersects(frame)]
tf, W, H = fit(list(geoms.values()), width=600, pad=40)
land = clean(tf(unary_union([c.buffer(0) for c in ctx])), .6, 2)
levels['israel'] = {'w': W, 'h': H, 'bg': path_d(land), 'pieces': [piece(k, clean(tf(g), .5, 1)) for k, g in geoms.items()]}

# ---------- 2. continents ----------
ne110 = load('ne110.geojson')
parts = {}
for ft in ne110['features']:
    p = ft['properties']; cont = p['CONTINENT']; g = shape(ft['geometry'])
    if cont == 'Seven seas (open ocean)': continue
    for poly in polys(g):
        c = cont
        cx = poly.centroid.x
        if p['ADMIN'] == 'Russia':
            west = poly.intersection(box(-180, -90, 60, 90)); east = poly.intersection(box(60, -90, 180, 90))
            parts.setdefault('Europe', []).append(west); parts.setdefault('Asia', []).append(east); continue
        if p['ADMIN'] == 'France' and cx < -30: c = 'South America'
        parts.setdefault(c, []).append(poly)
CONT = {'Asia': 'asia', 'Africa': 'africa', 'Europe': 'europe', 'North America': 'namerica', 'South America': 'samerica', 'Oceania': 'oceania', 'Antarctica': 'antarctica'}
cg = {CONT[k]: proj(unary_union([x.buffer(0) for x in v if not x.is_empty]), equal_earth).buffer(0) for k, v in parts.items()}
tf, W, H = fit(list(cg.values()), width=1000, pad=14)
levels['world'] = {'w': W, 'h': H, 'bg': '', 'pieces': [piece(k, clean(tf(g).buffer(.8).buffer(-.8), 1.0, 6)) for k, g in cg.items()]}

# ---------- 3 & 4: regions of countries ----------
def region(bbox_ll, keep, rename=None, tol=.9, min_area=3, width=1000, merge=None):
    frame = box(*bbox_ll)
    pieces, ctxs = {}, []
    for ft in ne50['features']:
        p = ft['properties']; g = shape(ft['geometry'])
        if not g.intersects(frame): continue
        gi = g.buffer(0).intersection(frame)
        name = p['ADMIN']
        if merge and name in merge: name = merge[name]
        key = keep(name, p, gi)
        if key:
            pieces[key] = unary_union([pieces[key], gi]) if key in pieces else gi
        else:
            ctxs.append(gi)
    pg = {k: proj(v, mercator).buffer(0) for k, v in pieces.items()}
    tf, W, H = fit([proj(frame, mercator)], width=width, pad=0)
    bg = clean(tf(unary_union([proj(c.buffer(0), mercator).buffer(0) for c in ctxs])), tol, min_area) if ctxs else None
    out = []
    for k, g in pg.items():
        gg = clean(tf(g), tol * .8, min_area)
        out.append(piece(k, gg))
    return {'w': W, 'h': H, 'bg': path_d(bg) if bg else '', 'pieces': out}

SA = {'Argentina','Bolivia','Brazil','Chile','Colombia','Ecuador','Guyana','Paraguay','Peru','Suriname','Uruguay','Venezuela'}
def sa_keep(name, p, g):
    if name in SA: return name
    if name == 'France' and g.area > .5: return 'French Guiana'
    return None
levels['samerica'] = region((-92, -56.5, -33, 13.5), sa_keep, tol=1.0, min_area=4, width=760)

EU_EXTRA = {'Turkey', 'Cyprus'}
SKIP = {'Kazakhstan', 'Georgia', 'Armenia', 'Azerbaijan', 'Greenland', 'Andorra', 'Monaco', 'San Marino', 'Vatican', 'Liechtenstein', 'Faroe Islands', 'Isle of Man', 'Jersey', 'Guernsey', 'Aland', 'Gibraltar'}
def eu_keep(name, p, g):
    if name in SKIP: return None
    if p['CONTINENT'] == 'Europe' or name in EU_EXTRA:
        if g.area < .05 and name != 'Luxembourg': return None
        return name
    return None
levels['europe'] = region((-25, 34.5, 45, 71.5), eu_keep, merge={'Northern Cyprus': 'Cyprus'}, tol=.75, min_area=2.5, width=1000)

json.dump(levels, open(out_path, 'w'), ensure_ascii=False)
for k, v in levels.items():
    print(k, v['w'], v['h'], len(v['pieces']), 'pieces', sum(len(p['d']) for p in v['pieces']) + len(v['bg']), 'chars')
    print('   ', sorted((p['id'], p['area']) for p in v['pieces']))

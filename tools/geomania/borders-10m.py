"""Natural Earth 1:10m borders, coastline and lakes for GeoMania, cut into 10° squares so a zoomed-in globe fetches only
the squares on screen. Usage: python3 -I tiles.py <src dir with ne/> <out dir>"""
import sys, json, os, struct
from shapely.geometry import LineString, box
src, out = sys.argv[1], sys.argv[2]
STEP, TOL, ND = 10, .002, 3            # square size in degrees, simplify tolerance (~200 m), decimals kept (~100 m)

def shp_parts(path):
    d = open(path, 'rb').read(); i = 100
    while i < len(d):
        n = struct.unpack('>i', d[i + 4:i + 8])[0] * 2; rec = d[i + 8:i + 8 + n]; i += 8 + n
        if struct.unpack('<i', rec[:4])[0] not in (3, 5): continue
        nparts, npts = struct.unpack('<ii', rec[36:44]); parts = list(struct.unpack('<%di' % nparts, rec[44:44 + 4 * nparts])) + [npts]
        base = 44 + 4 * nparts; pts = [struct.unpack('<dd', rec[base + 16 * k:base + 16 * k + 16]) for k in range(npts)]
        for a, b in zip(parts, parts[1:]): yield pts[a:b]

layers = {'b': 'ne_10m_admin_0_boundary_lines_land', 'c': 'ne_10m_coastline', 'l': 'ne_10m_lakes'}
tiles = {}
for key, name in layers.items():
    for part in shp_parts(f'{src}/ne/{name}/{name}.shp'):
        if len(part) < 2: continue
        line = LineString(part).simplify(TOL, preserve_topology=False)
        x0, y0, x1, y1 = line.bounds
        for tx in range(int((x0 + 180) // STEP), int((x1 + 180) // STEP) + 1):
            for ty in range(int((y0 + 90) // STEP), int((y1 + 90) // STEP) + 1):
                g = line.intersection(box(tx * STEP - 180, ty * STEP - 90, tx * STEP - 180 + STEP, ty * STEP - 90 + STEP))
                for seg in getattr(g, 'geoms', [g]):
                    if seg.is_empty or seg.geom_type != 'LineString': continue
                    pts = [[round(x, ND), round(y, ND)] for x, y in seg.coords]
                    if len(pts) > 1: tiles.setdefault((tx, ty), {'b': [], 'c': [], 'l': []})[key].append(pts)
os.makedirs(out, exist_ok=True); total = 0
for (tx, ty), t in tiles.items():
    s = json.dumps(t, separators=(',', ':')); total += len(s)
    open(f'{out}/{tx}_{ty}.json', 'w').write(s)
json.dump(sorted(f'{tx}_{ty}' for tx, ty in tiles), open(f'{out}/index.json', 'w'), separators=(',', ':'))
print('tiles', len(tiles), 'bytes', total, 'largest', max(len(json.dumps(t, separators=(',', ':'))) for t in tiles.values()))

"""Cut the Israel close-up for GeoMania: a 240 px/degree crop of NASA Blue Marble, and Natural Earth 1:10m
borders, coastline and lakes clipped to the same box. Usage: python3 -I cut.py <src dir> <out dir>"""
import sys, json, struct
from PIL import Image
from shapely.geometry import LineString, box
src, out = sys.argv[1], sys.argv[2]
LON0, LON1, LAT0, LAT1 = 30.5, 39.5, 26.5, 36.5          # the close-up box, degrees
PPD = 240                                               # Blue Marble 500 m tiles: 240 pixels per degree

def shp_parts(path):
    """every part of every polyline or polygon record in a .shp file, as lists of (lon, lat)"""
    d = open(path, 'rb').read(); i = 100
    while i < len(d):
        n = struct.unpack('>i', d[i + 4:i + 8])[0] * 2; rec = d[i + 8:i + 8 + n]; i += 8 + n
        t = struct.unpack('<i', rec[:4])[0]
        if t not in (3, 5): continue
        nparts, npts = struct.unpack('<ii', rec[36:44]); parts = list(struct.unpack('<%di' % nparts, rec[44:44 + 4 * nparts])) + [npts]
        base = 44 + 4 * nparts; pts = [struct.unpack('<dd', rec[base + 16 * k:base + 16 * k + 16]) for k in range(npts)]
        for a, b in zip(parts, parts[1:]): yield pts[a:b]

clip = box(LON0, LAT0, LON1, LAT1)
def lines(path):
    out = []
    for part in shp_parts(path):
        if len(part) < 2: continue
        g = LineString(part).intersection(clip)
        for seg in getattr(g, 'geoms', [g]):
            if seg.is_empty or seg.geom_type != 'LineString': continue
            out.append([[round(x, 4), round(y, 4)] for x, y in seg.coords])
    return out
data = {'box': [LON0, LAT0, LON1, LAT1],
        'borders': lines(src + '/ne/ne_10m_admin_0_boundary_lines_land/ne_10m_admin_0_boundary_lines_land.shp'),
        'coast': lines(src + '/ne/ne_10m_coastline/ne_10m_coastline.shp'),
        'lakes': lines(src + '/ne/ne_10m_lakes/ne_10m_lakes.shp')}
json.dump(data, open(out + '/israel-10m.json', 'w'), separators=(',', ':'))
print('lines', {k: len(v) for k, v in data.items() if k != 'box'})

Image.MAX_IMAGE_PIXELS = None
img = Image.open(src + '/C1.jpg')                        # tile C1: longitude 0..90 E, latitude 90..0 N
x0, x1, y0, y1 = int(LON0 * PPD), int(LON1 * PPD), int((90 - LAT1) * PPD), int((90 - LAT0) * PPD)
crop = img.crop((x0, y0, x1, y1)); crop.save(out + '/israel-day.jpg', quality=84, optimize=True, progressive=True)
print('image', crop.size)

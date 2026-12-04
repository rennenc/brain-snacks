# Building GeoMania (גאו-מאניה)

`site/games/geomania/index.html` is `geomania.template.html` with the map data inlined at `__GEODATA__`:
`{"countries":[{"c":<MAPCOLOR7>,"r":[rings of [lon,lat]]}], "lights":[[lon,lat,weight]]}`, built with shapely from
Natural Earth `ne_110m_admin_0_countries` (simplified 0.25°) and `ne_50m_populated_places_simple` (public domain).

## Israel close-up (`israel-day.jpg`, `israel-10m.json`)

When the globe zooms in on Israel, the game paints from a sharper picture and draws finer lines inside the box
30.5–39.5° E, 26.5–36.5° N, and fetches them only then:

- `israel-day.jpg`: a 240 pixels-a-degree (500 m) crop of NASA Blue Marble Next Generation, July 2004, topography and
  bathymetry, tile C1 (`world.topo.bathy.200407.3x21600x21600.C1.jpg`, public domain, from assets.science.nasa.gov).
- `israel-10m.json`: Natural Earth 1:10m land borders, coastline and lakes (public domain, naciscdn.org), clipped to the
  same box: `{"box":[lon0,lat0,lon1,lat1],"borders":[[[lon,lat],...]],"coast":[...],"lakes":[...]}`.

To rebuild them, put the tile at `<src>/C1.jpg` and the three unzipped Natural Earth folders under `<src>/ne/`, then run
`python3 -I tools/geomania/israel-closeup.py <src> site/games/geomania` (needs Pillow and shapely).

# Building GeoMania (גאו-מאניה)

`site/games/geomania/index.html` is `geomania.template.html` with the map data inlined at `__GEODATA__`:
`{"countries":[{"c":<MAPCOLOR7>,"r":[rings of [lon,lat]]}], "lights":[[lon,lat,weight]]}`, built with shapely from
Natural Earth `ne_110m_admin_0_countries` (simplified 0.25°) and `ne_50m_populated_places_simple` (public domain).

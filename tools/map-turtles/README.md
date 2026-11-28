# Building Map Turtles (צבי המפות)

`site/games/map-turtles/index.html` is generated from `map-turtles.template.html` with the map data inlined.

1. Download the public-domain sources into a folder, e.g. `mapdata/`:
   - `isr.geojson`: geoBoundaries ISR ADM1, simplified (https://www.geoboundaries.org/api/current/gbOpen/ISR/ADM1/)
   - `ne50.geojson`, `ne110.geojson`: Natural Earth admin-0 countries 1:50m and 1:110m (github.com/nvkelso/natural-earth-vector, `geojson/`)
2. `python3 build_maps.py mapdata maps.json` (flat levels) and `python3 build_globe.py mapdata globe.json` (globe levels). Needs `shapely`.
3. Inline `maps.json`, `globe.json` and `info.js` into the template at `__MAPS__`, `__GLOBE__` and `__INFO__`.

`info.js` holds the Hebrew name, capital and fact for every piece; every piece id in the data must have an entry.

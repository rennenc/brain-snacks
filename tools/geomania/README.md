# Building GeoMania (גאו-מאניה)

`site/games/geomania/index.html` is `geomania.template.html` with the map data inlined at `__GEODATA__`:
`{"countries":[{"c":<MAPCOLOR7>,"r":[rings of [lon,lat]]}], "lights":[[lon,lat,weight]]}`, built with shapely from
Natural Earth `ne_110m_admin_0_countries` (simplified 0.25°) and `ne_50m_populated_places_simple` (public domain).

## Israel close-up (`israel-day.jpg`)

When the globe zooms in on Israel, the game paints from a sharper picture inside the box 30.5–39.5° E, 26.5–36.5° N,
and fetches it only then: a 240 pixels-a-degree (500 m) crop of NASA Blue Marble Next Generation, July 2004, topography
and bathymetry, tile C1 (`world.topo.bathy.200407.3x21600x21600.C1.jpg`, public domain, from assets.science.nasa.gov).
To rebuild it, put the tile at `<src>/C1.jpg` and run `python3 -I tools/geomania/israel-closeup.py <src> site/games/geomania`
(needs Pillow and shapely; the script also writes an `israel-10m.json` the game no longer uses).

## Detailed borders (`lines10/`)

Zoomed in anywhere (and while the globe is still), the game draws Natural Earth 1:10m land borders (every class,
disputed lines included), coastline and lakes instead of the 1:50m outlines. They are cut into 10° squares,
`lines10/<x>_<y>.json` = `{"b":[lines],"c":[lines],"l":[lines]}` with `x = (lon + 180) / 10`, `y = (lat + 90) / 10`, listed
in `lines10/index.json`, and only the squares on screen are fetched. Rebuild with the three unzipped Natural Earth
folders under `<src>/ne/`: `python3 -I tools/geomania/borders-10m.py <src> site/games/geomania/lines10`.

## Facts and space secrets

`FACTS` in the template holds, for every place by its English name, a short description shown with the question
(`dh`/`de`) and a fact shown with the result (`fh`/`fe`). A new place needs an entry there. `EGGS` and `CONST` hold the
space secrets: constellations, the Moon, the space station, shooting stars, Halley's comet and a rare UFO.

The secret night-sky stage lives in the block that starts with `SKY_STARS`: star positions (right ascension, declination,
magnitude, colour), `SKY_LINES` for the constellation figures, `SKY_Q` for the questions (one star, a group of stars whose
centre is the target, or a deep-sky object), and their clues and facts added to `FACTS`. A sky position becomes a globe
position as lat = declination and lon = minus right ascension, so the patterns look as they do from the ground.

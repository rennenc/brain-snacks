# צבי המפות · Map Turtles

A map jigsaw in Hebrew for ages 8–14. A turtle explorer is the guide: drag each district,
continent or country into its place on the map, and a card shows its name, capital and a fun
fact. Two of the levels are on a 3D globe that spins, so the world is seen in its true, round
shape.

Play: https://brainsnacks.pages.dev/games/map-turtles/ · Code: [`site/games/map-turtles/index.html`](../../site/games/map-turtles/index.html) (generated, see [`tools/map-turtles/`](../../tools/map-turtles/README.md))

## Levels

| Level | Pieces | Board |
|---|---|---|
| מחוזות ישראל | 6 districts | flat map |
| יבשות העולם | 7 continents | flat world map (Equal Earth projection) |
| יבשות על הגלובוס | 7 continents | spinning globe |
| דרום אמריקה | 12 countries + French Guiana | flat map |
| אירופה | 41 countries | flat map, zoom and pan |
| ענקיות העולם | the 20 largest countries + Greenland + Israel | spinning globe |

**Modes:** קל (easy) shows every border as a dashed outline; מאתגר (challenge) shows only the
coastline. Best stars and time are saved per level and mode.

## How it plays

- Drag a piece from the tray onto the map. It snaps in when it is close to its real place; on
  phones the dragged piece floats above the finger so it stays visible.
- Or tap a piece in the tray, then tap its place on the map.
- A wrong drop shakes the piece. In easy mode the turtle says whose place it was dropped on
  ("כאן נמצא המקום של צרפת"); after two misses the right place flashes.
- The hint button flashes a place (the selected piece, or one of the big ones left).
- Every placed piece shows a fact card; tapping it again later reopens the card.
- Stars: 3 for (wrong drops + 2 × hints) ≤ 10% of the pieces, 2 for ≤ 50%, otherwise 1.

## The globe

An orthographic projection drawn on a canvas: drag to spin (with momentum), +/− or the mouse
wheel to zoom. The parts of a country that are behind the globe are clipped along the edge.
Placing a piece turns the globe to face it. Drops are checked in real longitude and latitude
(inside the country, or within a few degrees of its centre), so it is the true position that
counts. Pieces in the tray are drawn as seen from straight above them.

**Performance:** the globe is redrawn only when something changes (spinning, an animation, a
new piece); the sea, glow and round shading are drawn once into cached layers; the canvas is
capped at about 1.6 million pixels. Only one drawing loop ever runs, however many times a level
is restarted. The dragged piece moves with a GPU transform and carries its shadow inside its
own SVG (a CSS `drop-shadow` filter on a big moving piece made dragging lag on tablets).

## Data and accuracy

- Israel's districts: geoBoundaries ISR ADM1 (public domain). The Golan Heights are part of
  the Northern District.
- Everything else: Natural Earth 1:50m and 1:110m (public domain). Russia is split at 60°E
  for the continents; French Guiana is counted with South America; Northern Cyprus is merged
  into Cyprus; Malta, Andorra, Monaco, San Marino, Vatican and Liechtenstein are too small to
  drag and are left out.
- Every name, capital and fact is in `tools/map-turtles/info.js`.

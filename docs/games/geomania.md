# גאו-מאניה · GeoMania

A web remake of **GeoMania**, the Hebrew iPhone geography trivia game by **Tritap** (Ran Chacham,
Tomer Shitrit and Guy Pesach) that won first place in Pelephone and iLoop's Hebrew iPhone app
contest in December 2009 (App Store id 343634525). The original code is lost, so this version is
rebuilt from how the game was described at the time (Mako, January 2010): each round asks about a
different place; you spin the Earth and put the target exactly on it; accuracy and speed earn the
most points; zoom for precision; political, night-satellite and borderless maps; stages, a
high-score table and the rank "הגיאוגרף המטורף".

Play: https://brainsnacks.pages.dev/games/geomania/ · Code: [`site/games/geomania/index.html`](../../site/games/geomania/index.html) (generated, see [`tools/geomania/`](../../tools/geomania/README.md))

## How it plays

- A question: "איפה טימבוקטו?" / "Where is Timbuktu?", with a 20-second timer.
- Drag to spin the globe (with momentum), pinch, the wheel or + / − to zoom; arrow keys work too.
- The crosshair stays in the middle. Press **כאן! / Here!** (or Enter) to drop the target.
- The globe flies to show your mark (yellow), the right place (green) and a dashed great-circle
  line between them, with the distance in km.
- **Points:** accuracy up to 1000 (full within 25 km, falling to 0 at the stage's range: 2500 km
  for capitals down to 1000 km for the last stage) plus speed up to 300 (time left, scaled by
  accuracy). Time running out scores 0.
- **Stages:** 15 stages, each a pool of 23–29 places (393 in all). A round draws 10 at random;
  up to 3 places the child was far off on before come back first. Stages: ישראל (180 km range),
  big capitals, famous landmarks, European capitals, mountains/rivers/deserts, world cities, Africa
  and the Middle East, Asia and the Pacific, the Americas, "for crazy geographers", islands, seas
  and straits, ancient sites, extremes and wonders (the poles, Point Nemo, the Challenger Deep…),
  and tricky capitals. Half of a round's maximum unlocks the next stage.
- **Level up:** fireworks, the globe flies to the stage just finished and a plane flies along the
  great circle to the next stage's region, with the new stage's name and, if earned, the new rank.
- **Facts:** every place has a short description under the question ("the capital of South Korea", "a port city in
  northern Israel") and a "Did you know?" fact in the result card, in Hebrew and English.
- **Space secrets:** the sky around the globe hides six things to tap: real constellations (the Big Dipper, Cassiopeia,
  Orion, the Southern Cross), the Moon, the space station orbiting the globe, shooting stars (a caught one is worth
  50 points), Halley's comet and, very rarely, a UFO. Each shows a fact; the menu counts how many were found. The
  stars, constellations and Moon sit on a sky sphere, so they turn with the globe.
- **Secret stage, the night sky:** finding all six space secrets opens a hidden stage. The globe turns into the sky,
  with about 140 real stars, constellation lines, the Milky Way and two fuzzy wonders, laid out as seen from the ground.
  Each question asks for a bright star (Sirius, Betelgeuse, Polaris), a star pattern (Orion's Belt, the Big Dipper, the
  Pleiades) or a deep-sky object (the Andromeda Galaxy, the Orion Nebula). A clue under the question tells how to find it
  ("follow Orion's Belt down and to the left"), and a fact follows the answer. Distances are in degrees: full points within
  1.5°, none beyond 35°, 30 seconds a question. The best score is kept on the menu card.
- **Detailed borders:** zoomed in, the globe draws Natural Earth 1:10m borders, coastline and lakes, fetched in 10°
  squares for the area on screen.
- **Close-up stages:** a stage confined to one area opens every question already centred and zoomed on it, fitted to the screen (Israel at up to 32×, European capitals on Europe); world-wide stages start from a wide view. Close up, the satellite photo is blended smoothly instead of showing blocks, and phones fetch the sharper 4096 image in the background. Around Israel the game switches to a 500 m NASA image and lets players zoom in to 64×.
- **Zoom after a drop:** the globe flies to show both marks. A close guess zooms in, a far one
  zooms out; the next question goes back to a wide view.
- **Ranks** (from the best score of every stage): תייר מתחיל, מטייל, נווט, חוקר עולמות, and
  **הגיאוגרף המטורף** (all stages open and 70% of the maximum).
- **High-score table:** top 10 on this device, with a name.
- **Map styles:** satellite (NASA Blue Marble with borders, the default), political (coloured
  countries), night (NASA Black Marble, the Earth's lights) and satellite without borders. Hebrew or
  English, switchable in the menu.

Imagery: NASA Blue Marble and Black Marble (public domain), 4096×2048 on large screens and
2048×1024 on phones (`day-*.jpg`, `night-*.jpg`), painted onto the globe pixel by pixel: about
3 ms a frame while spinning (reduced resolution) and 12–18 ms for the full-quality frame when it
stops. Borders: Natural Earth 1:110m while moving and 1:50m (`countries-50m.json`) when still.

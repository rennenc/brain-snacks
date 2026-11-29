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
- **Stages:** 10 stages, each a pool of 24–29 places (264 in all). A round draws 10 at random, so
  rounds differ; up to 3 places the child was far off on before (under 500 accuracy points) come
  back first, and a good answer clears them. Stages: ישראל (180 km range), big capitals, famous
  landmarks, European capitals, mountains/rivers/deserts, world cities, Africa and the Middle East,
  Asia and the Pacific, the Americas, and "for crazy geographers" (the Falklands, Tristan da Cunha,
  Nauru…). Half of a round's maximum unlocks the next stage; stars at 50/65/80%.
- **Zoom after a drop:** the globe flies to show both marks. A close guess zooms in, a far one
  zooms out; the next question goes back to a wide view.
- **Ranks** (from the best score of every stage): תייר מתחיל, מטייל, נווט, חוקר עולמות, and
  **הגיאוגרף המטורף** (all stages open and 70% of the maximum).
- **High-score table:** top 10 on this device, with a name.
- **Map styles:** political (coloured countries), night satellite (dark Earth with 1,251 city
  lights) and no borders. Hebrew or English, switchable in the menu.

Map data: Natural Earth (public domain).

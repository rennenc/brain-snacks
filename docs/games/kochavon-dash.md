# מרוץ כוכבון · Kochavon Dash

A three-lane runner in Hebrew for ages 6–12. Kochavon, a little star, runs toward gates that
hold three answers; the child steers into the lane with the right one. The questions come from
the settings: arithmetic, the times table, parts of speech or English words.

Play: https://brainsnacks.pages.dev/games/kochavon-dash/ · Code: [`site/games/kochavon-dash/index.html`](../../site/games/kochavon-dash/index.html)

## How it plays

- **Steer:** tap a lane, or swipe left and right (arrow keys on a computer).
- **Jump:** swipe up, tap the yellow "קפיצה" button, or press Space / ↑.
- **Gates:** each one asks the question shown at the top. The right lane scores 10 points ×
  the streak (up to ×5) and speeds the run up a little; a wrong lane costs one of three hearts and
  shows the right answer.
- **Stars:** a row of stars follows each gate (+1 each).
- **Obstacles:** one or two per stretch, drawn to match the world (a candy block, a log, a rock,
  an ice block, a meteor). Jumping over one gives +2; bumping into one costs 5 points but never a
  heart.
- **Worlds:** every 6 right answers the world changes, with its own sky, hills, roadside
  decorations, falling particles and music loop: ארץ הממתקים, יער הפטריות הזוהרות, מתחת לים,
  ממלכת הקרח, מסע בחלל, then round again. The menu shows which worlds the child has reached.
- **End of run:** score, right answers, longest streak, stars, and up to five questions to
  review.

## Settings (saved in the browser)

| Setting | Choices |
|---|---|
| Question types (mix any) | חשבון, לוח הכפל, חלקי דיבור, אנגלית |
| Arithmetic operations | חיבור, חיסור, כפל, חילוק |
| Number range | up to 10, 20 or 100 (multiplication and division factors stay up to 5 or 10) |
| Speed | רגוע, רגיל, מהיר |

Wrong answers are near misses (±1, ±2, ±10, or the next multiple), so the child has to really
calculate. No operand is ever 0. Parts-of-speech and English words were chosen to be unambiguous
without nikud (no שקט, שם, אל, אולם, קרה, פרח, חכמים, בשקט, טעימה, ענקית, מקרר, שוב, עבור: each can also
be another part of speech; גם is left out because textbooks classify it differently). The parts-of-speech bank
has 116 words: 20 each of nouns, adjectives, verbs, adverbs and prepositions, and 16 conjunctions.

## Design

Everything is drawn on one canvas in pseudo-3D: a road vanishing to the horizon, sorted
back-to-front so gates, stars, obstacles and decorations pass the hero correctly. World changes
cross-fade the colours over about two seconds while new decorations stream in. Sounds and music
are synthesised with the Web Audio API, so there are no audio files and no spoken lines. The HUD
and cards use the Brain Snacks look: white pills and cards with solid shadows, Rubik and Fredoka.
The best score, worlds reached, settings and the mute setting are kept in `localStorage`.

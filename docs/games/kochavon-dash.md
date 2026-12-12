# מרוץ כוכבון · Kochavon Dash

A three-lane runner in Hebrew for ages 6–12. Kochavon, a little star, runs toward gates that
hold three answers; the child steers into the lane with the right one. The questions come from
the settings: arithmetic, the times table, parts of speech or English words.

Play: https://brainsnacks.pages.dev/games/kochavon-dash/ · Code: [`site/games/kochavon-dash/index.html`](../../site/games/kochavon-dash/index.html)

## How it plays

- **Steer:** tap a lane, or swipe left and right. On a computer: ← → or A / D.
- **Keyboard:** the arrows and W A S D both work. Letters are read by their position on the keyboard, so they work with a Hebrew layout or Caps Lock on. P or Esc pauses.
- **Jump:** swipe up, tap the yellow "קפיצה" button, or press Space / ↑ / W.
- **Duck:** swipe down, tap the blue "התכופפות" button, or press ↓ / S. A tap ducks for 0.9 s;
  holding the button (or ↓) stays down for as long as it is held. Ducking also cancels a jump.
  Until the child has ducked under a high obstacle once, the first three high obstacles in a run
  in Kochavon's lane bring a "⤵ התכופפו!" hint and the duck button bounces.
- **Gates:** each one asks the question shown at the top. The right lane scores 10 points ×
  the streak (up to ×5) and speeds the run up a little; a wrong lane costs one of three hearts and
  shows the right answer.
- **Stars:** a row of stars follows each gate (+1 each).
- **Obstacles:** low ones to jump over (a candy block, a log, a rock, an ice block, a meteor) and,
  from level 1, high ones at head height to duck under (a candy-cane bar, a mossy beam, a coral
  pipe, an icicle beam, a red laser), each marked with a ⬇ sign. Jumping into a high one or ducking
  into a low one is a bump. Clearing one gives +2; a bump costs 5 points but never a heart.
- **Levels:** every 6 right answers is a new level, with a banner that says what is new. Ten levels,
  then bonus levels that keep speeding up. Each level also changes the world (ארץ הממתקים, יער
  הפטריות הזוהרות, מתחת לים, ממלכת הקרח, מסע בחלל, then round again).

  | Level | Speed | Obstacles | New |
  |---|---|---|---|
  | 1 | ×1.0 | 1 row, 1 obstacle | |
  | 2 | ×1.1 | 1 row, 1–2 | |
  | 3 | ×1.2 | 1 row, 2 | stars in the air: jump to collect them |
  | 4 | ×1.3 | 2 rows | |
  | 5 | ×1.4 | 2 rows | obstacles that slide between lanes |
  | 6 | ×1.5 | 2 rows, 2 each | |
  | 7 | ×1.6 | 3 rows | |
  | 8–10 | ×1.7–1.9 | 3 rows, 2 each, more sliding | |

  Every row leaves at least one lane free. Within a level the speed also creeps up 1.5% per right
  answer. Spelling words get harder at levels 4 and 7 (see "Correct spelling" below).
- **Extra hearts:** every 1,000 points is an extra heart, up to 5. During the run the next heart slot (right after the full hearts) fills up
  with the points, and a small label under it says how many are left ("עוד 340 ללב"); it pulses in the last 150. A new
  heart pops in with a "❤️ לב נוסף!" toast. At 5 hearts the faded heart and the label go away.
- **Rainbow mode (🌈 מצב קשת):** 10 right answers in a row (and every 10 after) turn Kochavon into
  a colour-changing rainbow star for 15 seconds: it smashes through every obstacle (+4), and
  answers and stars count double. A wrong answer ends it. The streak pill counts down to it
  ("עוד 3 לקשת") and then shows the seconds left.
- **End of run:** score, right answers, longest streak, stars, and up to five questions to
  review.

## Kochavon's moods

Kochavon's face and body react to what happens in the run (`heroMood()` picks the mood, `drawFace()` draws it).
The first mood that fits wins, in this order:

| Mood | When | Look |
|---|---|---|
| dizzy | no hearts left | X eyes, open mouth, stars circling |
| ouch | bumped an obstacle | > < eyes, gritted teeth, little stars |
| sad | about 2 s after a wrong answer | droopy eyes, worried brows, frown, a tear; slumps and tilts |
| love | about 1.5 s after earning a heart | heart eyes, hearts floating up, sways |
| cool | rainbow mode | sunglasses and a smirk |
| proud | right answer with a streak of 5+ | ^ ^ eyes, big smile, raised brows, sparkles circling; puffs up |
| happy | right answer | ^ ^ eyes, open smile, sparkles; puffs up |
| whee | in the air (jump) | wide eyes, raised brows, "o" mouth |
| squint | ducking | > < eyes, flat mouth |
| yum | just picked up a star | a smile with the tongue out |
| worried | only 1 heart left | shifty eyes, wobbly brows and mouth, a sweat drop; trembles |
| focus | a gate is about 1.4 s away | determined brows, eyes up on the question, tongue out a little |
| idle | otherwise | the usual friendly face, blinking |

Cheeks get rosier when happy and paler when sad or worried.

## Settings (saved in the browser)

| Setting | Choices |
|---|---|
| Question types (mix any) | חשבון, לוח הכפל, חלקי דיבור, אנגלית, כתיב נכון, קריאה |
| Reading time | מסתגל (default) or בלי הגבלה |
| Read aloud (🎤) | off by default; see below |
| Arithmetic operations | חיבור, חיסור, כפל, חילוק, חזקות |
| Number range | up to 10, 20, 100 or 1000 (multiplication and division factors stay up to 5 or 10; at 1000 they are a one-digit number times a two-digit one, or a round ten times a one-digit number, such as 7 × 46 or 60 × 8) |
| Negative numbers | בלי (default) or גם שליליים: operands and answers can be negative, such as 4 − 9, −6 + (−3), (−3) × 5. A negative second operand or power base is shown in brackets. One wrong answer is often the same number with the opposite sign. |
| Speed | רגוע, רגיל, מהיר |

Wrong answers are near misses (±1, ±2, ±10, or the next multiple), so the child has to really
calculate. No operand is ever 0. Parts-of-speech words carry nikud wherever a reader could hesitate (מַהֵר, עַל, אֶל, שָׁם, מִיָּד…),
and pairs that differ only in nikud are in the bank on purpose: פֶּרַח (noun) and פָּרַח (verb), שֶׁקֶט
(noun) and שָׁקֵט (adjective). Words that stay ambiguous even with nikud (מורה, חכמים, קרה, טעימה,
ענקית, מקרר, שוב, אולם) are left out, and so is גם, which textbooks classify differently. The bank has
141 words, 34 of them conjunctions. The harder parts of speech come up more often (about 29% conjunctions,
21% prepositions, 22% adverbs, 14% adjectives, 7% nouns, 6% verbs), and one wrong answer is always the
classic confusion: a conjunction against מילת יחס (בגלל ש... / בגלל, אחרי ש... / אחרי), a preposition
against מילת קישור, an adverb against שם תואר.

## Design

Everything is drawn on one canvas in pseudo-3D: a road vanishing to the horizon, sorted
back-to-front so gates, stars, obstacles and decorations pass the hero correctly. World changes
cross-fade the colours over about two seconds while new decorations stream in. Sounds and music
are synthesised with the Web Audio API, so there are no audio files and no spoken lines. The HUD
and cards use the Brain Snacks look: white pills and cards with solid shadows, Rubik and Fredoka.
The best score, worlds reached, settings and the mute setting are kept in `localStorage`.

## Correct spelling (כתיב נכון)

The gate shows three spellings of one word; only one is right. Each misspelling swaps letters kids
really confuse: ט/ת, כ/ח, ק/כ, א/ע, ס/ש, a regular letter instead of a final letter, or ה/א at the end.
No misspelling only adds or drops a ו or י (full and defective spelling are both legitimate), and
none is a real word or another word of the bank (so not טחנה for תחנה, not שבט for שבת, not דרכון
for דרקון). The end-of-run review shows "כותבים X (ולא Y)".

**469 words in five tiers:**

| Tier | Ages | Words | Examples |
|---|---|---|---|
| 1 | 7–8 | 96 | חתול, סבתא, שולחן, עגבנייה |
| 2 | 8–9 | 98 | מטרייה, תחנה, מכשפה, כדורסל |
| 3 | 9–10 | 80 | עטלף, שקיעה, חיפשתי, התעטשות |
| 4 | 10–11 | 85 | משוואה, אוכלוסייה, התחשבתי, תפאורה |
| 5 | 11–12 | 110 | אטמוספרה, סטטיסטיקה, מחלוקת, ארכיאולוגיה |

**How hard.** A setting (כתיב נכון: לאיזה גיל?, 7–8 / 9–10 / 11–12, default 9–10) sets the starting
tier, and the run's level climbs from it: one tier up at level 4 and another at level 7. Only 30% of
the words are at that tier; 50% are one tier up and 20% two tiers up (capped at tier 5). From tier 3
up, both misspellings swap a confusable letter inside the word; the easier final-letter and ה/א
endings are used only when a word has no other trap.

**No repeats.** Each tier is a deck: a word comes back only after every other word of its tier was
asked. The deck is saved in the browser, so this holds across visits. Words missed in earlier runs
still come back on purpose (see below).

**How the words were made.** The misspellings were generated by swapping one confusable letter at a
time, then every one was checked by hand; about 90 that are real words (מיתה, אותו, קרית, שירה,
נשיכה, השתפרתי…) were blocked.

## Learning between runs

The game keeps, in the browser, how each word has gone: right and wrong answers and the current
streak, for spelling, parts of speech and English (not arithmetic).

- A word is **to practise** when it has been missed and not yet answered right twice in a row
  since; it is **known** once it has two right in a row and at least twice as many right as wrong.
- A word missed in a run comes back three gates later in the same run.
- In a normal run about a third of the questions are words to practise (only from the question
  types turned on in the settings). They are marked "🔁 מילה לתרגול".
- The menu lists the words to practise (with how many times each was missed) and how many words
  are known. **תרגול ממוקד** starts a run that asks only the words to practise until each has two
  right in a row; the results screen offers it too, and shows which words were learned in the run
  ("✅ למדתם").
- "איפוס המעקב" in the menu clears it (tap twice).

## Reading (קריאה)

Three kinds of question, all aimed at real reading rather than recognising a word's shape:

| Kind | On screen | Gates |
|---|---|---|
| קראו ובחרו (45) | a picture: 🐴 | three real words one letter apart: סוס / סוף / סוד. With nikud up to level 3, without from level 4 |
| קראו והבינו (46) | a short sentence: "בעל חיים שיש לו כנפיים אבל הוא אינו עף" | פינגווין / פרפר / פיל (look-alike distractors) |
| השלימו את המשפט (47) | "הילד ? את הכדור לחבר" | זרק / זרח / זרע (only one fits) |

Each has three tiers. Levels 1–2 lean on pictures, 3–6 mix evenly, 7+ lean on sentences. The banks
are in `tools/kochavon-dash/` (`similar.json`, `comprehension.json`, `completion.json`) and are inlined
into the page; every item has exactly one right answer and two real-word distractors.

## Reading speed

For reading-type questions (reading, spelling, parts of speech, English) the game measures the time
from the moment the question appears to the last lane change before the gate (or the spoken word),
on right answers only.

- **Adaptive reading time** (default): the question is hidden ("👀 מתכוננים לקרוא…") until a few
  seconds before the gate, with a bar that runs out. The window starts at 4.5 s and moves toward
  1.5 × the child's reading time + 0.5 s (between 1.6 and 6 s); a wrong answer adds 0.35 s. It is kept
  between runs, so the challenge grows as reading gets faster. "בלי הגבלה" shows every question at once.
- The results screen shows the run's average reading time, compared with the previous run and the
  record, with a small chart. The menu shows the latest, the best, the improvement since the first
  run and the current reading time per question.

## Read aloud (🎤 קריאה בקול)

Off by default. When it is on, each gate listens for its three words: reading the word aloud moves
Kochavon to that lane (tapping and swiping still work). Built from Rotem's Sky Letters recognisers,
in `tools/kochavon-dash/readaloud.js` (notes in `readaloud-NOTES.md`):

- Whisper (`Xenova/whisper-tiny`, transformers.js 3.0.2) in the browser: audio stays on the device.
  About 67 MB downloaded on first use (WASM; WebGPU is not used here to keep the download small).
- Chrome's built-in speech recognition (he-IL) also runs while a gate is listening; that one sends
  the audio to Google (to Apple in Safari).
- It only fires when one word is clearly ahead; gates whose words sound alike (spelling gates, ט/ת,
  כ/ק/ח…) and number or English gates are not listened to.
- Not yet tuned with a real child's voice; the thresholds are a first guess (see the notes).

## Powers (חזקות)

Squares, cubes, and powers of 2, 3 and 10 whose value fits the number range (up to 10: 2², 2³, 3²; up to 1000:
squares up to 15², cubes up to 10³, 2⁹, 3⁶, 10³). From range 20, about one question in eight is a power of 0 or 1.
With negative numbers on, the base is sometimes negative: (−2)³ = −8, (−3)² = 9. One wrong answer is usually the
classic mistake of multiplying base by exponent (3² → 6).

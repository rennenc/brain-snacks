# תרגול חלקי דיבור · Parts of Speech Practice

Hebrew grammar practice for grade 7 (ages 12–13), built to prepare for a unit test on parts of
speech. It follows the unit "חלקי דיבור" in CET's *עכשיו עברית* course for grade 7: noun,
definiteness, adjective, verb, benoni forms, prepositions and conjunctions.

Play: https://brainsnacks.pages.dev/lessons/parts-of-speech/ · Code: [`site/lessons/parts-of-speech/index.html`](../../site/lessons/parts-of-speech/index.html)

**Design:** the Brain Snacks house look, like the games: the sunny sky gradient, white rounded
cards with solid drop shadows, chunky pill buttons that press down, and the fixed home pill at the
top. The practice page itself is a notebook page with a red margin line. Each of the six parts of
speech has its own highlighter colour, used everywhere: the palette, the marked words, the quiz
options, the review cards and the game. Rubik for text, Fredoka for numbers. Light only.

## Three tabs, plus one secret

| Tab | What the child does |
|---|---|
| סימון במשפט | Picks a colour (or presses 1–6) and taps every word in a sentence. Prefixes such as ב, ל, מ, ו are separate words to tag; ה׳ הידיעה and personal pronouns are grey and not tagged. "בדיקה" marks right and wrong words, shows the right answer under each mistake, and explains the tricky words. 10 sentences. |
| חידון | 10 random questions from a bank of 28: which part of speech is the marked word, the four ways to make a noun definite, adjective agreement, verb tense, person and root, benoni as verb, noun or adjective, and preposition vs. conjunction (בגלל הגשם / כי ירד גשם). Every answer gets an explanation, and the round ends with a list of what to review. |
| תזכורת | A card per part of speech with its identifying question (מי? מה? / איזה? / מה עושה? / איך? מתי? איפה?), plus boxes on definiteness, benoni forms, and preposition vs. conjunction. |
| משחק סודי | Appears only after a perfect 10/10 quiz round (fanfare and confetti). **מטר מילים** (Word Rain): a word falls, and the child taps its part of speech before it lands. Three hearts, a combo bonus, speed rises every 5 correct words, best score saved. |

## Notes

- Sounds are synthesised with the Web Audio API (no audio files) and can be muted from the
  speaker button; the setting is remembered.
- The unlock, the mute setting and the best score are saved in `localStorage` only.
- Game words carry nikud wherever a reader could hesitate, and include pairs that differ only in nikud (פֶּרַח / פָּרַח, שֶׁקֶט / שָׁקֵט).
- Respects `prefers-reduced-motion`: no confetti or animations.

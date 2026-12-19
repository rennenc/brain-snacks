# שיירת האותיות · The Letter Caravan

Beginner Arabic for Hebrew-speaking kids in grade 7 (ages 11–13), the first year of
compulsory Arabic in Israeli schools. Jamil the camel (جَمِيل, "beautiful") leads a caravan
through 15 desert stations. Each finished station adds a camel to the caravan.

Play: https://brainsnacks.pages.dev/games/arabic-caravan/ · Code: [`site/games/arabic-caravan/index.html`](../../site/games/arabic-caravan/index.html)

**Design:** a desert at dusk. An indigo sky fades into apricot dunes, with parchment cards,
turquoise oases for stations and gold for stars. Arabic is set in Noto Naskh Arabic, the
textbook style, so the vowel marks sit clearly.

## What it teaches, and where that comes from

The content follows the Ministry of Education's Arabic curriculum for Hebrew-speaking schools
(2025, [`tochnitlimudim2025.pdf`](https://meyda.education.gov.il/files/Mazkirut_Pedagogit/ArabSafa//tochnitlimudim2025.pdf),
appendix 1, "שנה ראשונה – כיתה ז׳", p. 71). For grade 7 it lists:

- all the letters, printed and handwritten, in every form by position in the word;
- the short and long vowels and sukun;
- the writing signs: hamza, wasla, shadda, ta marbuta, alif maqsura, small alif, madda, and tanwin fatha;
- the digits ٠–٩;
- grammar in context: the article ال, ta marbuta, singular possessive suffixes, هٰذَا / هٰذِهِ,
  and the singular past tense;
- spoken Arabic topics: greetings, politeness, introductions, the family, the house, days, numbers.

The game covers the reading foundations (letters, vowels, signs, digits) and the first
vocabulary. Not covered yet: wasla, alif maqsura, madda, handwriting, the past tense, and days
of the week.

## The stations

| # | Station | Content |
|---|---|---|
| 1 | האותיות הראשונות | ا ب ت ث, plus an intro: right to left, Hebrew cousins (بيت = בית), 4 forms, dots matter, the geresh in transliteration |
| 2 | התנועות הקצרות | fatha, kasra, damma, sukun on the letters learned so far |
| 3–8 | letter families | ج ح خ · د ذ ر ز (the 6 non-connecting letters) · س ش ص ض · ط ظ ع غ · ف ق ك ل · م ن ه و ي |
| 9 | התנועות הארוכות | ا و ي as long vowels; short vs long; real words (بَاب, كِتَاب) |
| 10 | סימני הכתב | shadda, sukun, ة, tanwin ـًا, hamza, ال |
| 11 | הספרות הערביות | ٠–٩, two-digit numbers (read left to right), counting camels |
| 12–14 | words | greetings and politeness · family and pronouns (and ي = "my") · colors and the house |
| 15 | השוק הגדול | 15 questions mixed from everything |

Letters are grouped the way teachers often group them: families that share one skeleton and
differ only in dots.

## How a station works

1. **Learn:** short pages, one per letter, with the letter's name, its Hebrew equivalent, how to
   say it, its forms (ـبـ), and an example word with an emoji. Non-connecting letters show two
   forms. Word stations show a word list instead. On a second visit the pages can be skipped.
2. **Practice:** 10 questions with 3 answers (4 for meanings). From the second station on, 3 of
   the 10 come from finished stations.
3. **Stars:** no mistakes earns 3, one or two earns 2, more earns 1. A wrong answer explains the
   right one, and the question comes back once at the end of the round.

Question types:

- sound → letter, and letter → sound, sometimes showing the letter inside a word;
- which letter a word starts with;
- what a letter looks like at the start, middle or end of a word, and the reverse. Look-alike
  letters are chosen as distractors, for example ـبـ ـتـ ـنـ;
- **dots:** a bare skeleton (ٮ) and "what turns it into ת?";
- reading syllables and two-syllable pairs with vowels, naming the vowel sign, short vs long;
- reading words with signs, and concept questions ("what does shadda do?");
- digits both ways, two-digit numbers, counting camels;
- word meaning (with a "how do you read it?" hint), Hebrew to Arabic, and **building a word**
  from letter tiles. The tiles join and change shape as they are tapped, which shows the forms
  at work.

## Transliteration

Arabic sounds are written in Hebrew letters with nikud, as Israeli schools do: ج = ג׳,
خ = ח׳, ث = ת׳, ذ = ד׳, ض = צ׳, ظ = ט׳, غ = ע׳, ص = צ, ط = ט, ق = ק, ك = כ. In syllables ب and
ك get a dagesh (בּ, כּ) so they are not read as v or kh. Fatha = patah, kasra = hiriq, damma =
kubutz, sukun = shva.

Words come from the grade 7 word bank and its spoken topics. Two words are spoken-only
(كيفك, منيح) and are tagged "מדוברת".

## Notes

- **Voice:** 111 recorded Arabic clips: the 28 letter names, the digits ٠–٩, every example word
  and every vocabulary word. The list is generated from the game's own data into
  `tools/voice-lines.json` (section `arabic-caravan`, `"_lang": "ar"`) and recorded with
  `ONLY=arabic-caravan node tools/generate-voice.mjs` with Cartesia (sonic-3, Arabic voice "Alia",
  set by `"_voice"`), so the other games keep their voice. Each line is spoken with a period after it
  (`"_suffix": "."`): without it the voice added a stray sound before short words. The clips were
  checked by transcribing them back with Cartesia's speech-to-text. Clips are
  found by their Arabic text. A letter page says the letter's name when it opens. "Which letter
  makes this sound?" and "what does this word mean?" play first, with a 🔊 button. Every other
  question says the answer after it is chosen, so the clip never gives it away. If clips are
  missing the game is silent and shows no 🔊 buttons.
- **Saved in the browser:** stars, which learn pages were seen, and a per-item miss count
  (`caravan-*` keys).
- **Any station can be opened**, so a child whose class has already covered some letters can
  start further along. The next unfinished station glows, and Jamil stands there.

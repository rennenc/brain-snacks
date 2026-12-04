# סוכני הכתיב · Spelling Agents

Hebrew spelling for ages 10–11, as a spy game. "Doctor Shibush" plants spelling errors in
intercepted messages; the agent taps the wrong word, then picks its correct spelling.

Play: https://brainsnacks.pages.dev/games/spelling-agents/ · Code: [`site/games/spelling-agents/index.html`](../../site/games/spelling-agents/index.html)

**Design:** a field agent's desk at night. Messages arrive as paper files with an interception
stamp; headings are stencilled (Karantina), messages are set in a book face (Frank Ruhl Libre).

## How it plays

The game is a chase after Doctor Shibush, a raccoon with a monocle, told in **8 cases**. Zikki the
chameleon, the agent's partner, reacts to every tap: a lick when an error is caught, a droop on a
miss, and the raccoon pops up to laugh at wrong taps.

1. **Briefing.** Each case opens with a short story scene that says where the raccoon was seen.
2. **Messages, one per letter.** The case's code word (רכבת, מגדלור, צוללת, מערה, קרקס, מוזיאון, טירה,
   מעבדה) has one message per letter, so a mission is 4–7 messages. Most hide one error, some are clean.
   Fixing a message correctly earns that letter, which flies into the evidence strip above the file.
   A message the agent could not fix "burns" its letter: the raccoon grabs it.
3. **The puzzle.** With a riddle from Zikki, the agent arranges the earned letters into the code
   word. Each burned letter hides among two grey decoys, so the agent has to work out which one fits.
   In cases 3, 6 and 8 the letters arrive encrypted in Atbash (א↔ת, ב↔ש...), and the agent decodes
   them first on an Atbash board.
4. **Outro.** The story continues: the raccoon escapes and leaves a clue to the next case. Stars: 3,
   minus one per burned letter, minus one if Zikki's hint was used (at least 1).

**Gadgets.** Cases 2, 4 and 6 leave behind a gadget, usable once per mission: a magnifying glass
(marks three words, one of them wrong), a letter scanner (removes one wrong correction option), and
night goggles (say how many errors the message hides).

**The look.** The first time a player opens the updated game, a "what's new" screen shows the raccoon running
off with letters and Zikki chasing him, plus the four new things. The HQ opens with a swaying WANTED poster of the
raccoon (stamped "נתפס!" after case 8), the case panel with the chase map, and the long explanation folded under
"איך משחקים?".

**After case 8** the raccoon is caged. Endless special cases follow (his little helpers), with code
words such as חללית and ספרייה, every other one encrypted.

The HQ shows the chase map with stars per case, the gadget kit, and the button to the next case.
A wrong tap shakes the word; too many wrong tries and the game shows the error. After every
message the fixed letter is highlighted and a short tip explains the trick.

## How it learns

- **The errors are generated, not stored.** About 100 correct sentences hold some 420 words. For
  each word the game knows which tricks can break it: ת/ט, א/ע, כ/ח, ק/כ, a regular letter at the
  end instead of a final one, and ה/א at the end of a word. A misspelling that would be another
  real word (עבודה→אבודה, בחלל→בכלל) is blocked by a list of real words.
- **A watchlist, with spaced repetition.** A missed word goes on the watchlist and comes back after
  2, then 5, then 9 messages. Caught three times in a row, it is released. At most every other
  message is a review, so new words keep coming.
- **More of what is hard.** Each trick has an accuracy score. The weaker it is, the more often the
  next messages use it, with new words that share the same trick, not the same list again.
- **It gets harder as the agent gets better.** Five clearance levels. A perfect message (every error caught on the
  first try, no hint) adds a quarter of a level and a miss takes away three quarters, so each player settles where about
  three messages in four come out perfect. Players who already had 16+ messages at 85%+ start at level 2.
  1. **שמור:** one error, three correction options.
  2. **סודי:** longer words, 40 harder sentences (rarer words such as קברניט, טקטיקה, ארכיטקטית), four options.
  3. **סודי ביותר:** sometimes two errors in one message; after fixing one, HQ says another is hiding.
  4. **לעיניך בלבד:** up to three errors, and HQ no longer says how many: the agent presses "אין עוד שיבושים"
     when they think the message is clean, and pressing it too early counts as a mistake.
  5. **צופן אדום:** as level 4, but one wrong tap ends the message, and one option is the error plus a second wrong
     letter.
  Simulated players: one catching 95% of errors reaches level 5 in about 15 messages, 85% settles around level 4,
  70% around level 2.
- The agent can see all of it: a profile bar per trick, the watchlist with its progress dots, and
  a line before each mission saying what the next one will focus on.

## Notes

- Everything is saved in the browser, per device, including the case progress (`camp`: the current case and its stars).
- Every misspelling the harder sentences can produce was checked by hand; about 35 that are real words
  (נפתרה→נפטרה, במחבת→במחבט, רובוט→רובות) were added to the list of blocked words.
- The engine is one DOM-free block at the top of the script. Simulated players were run against
  it: a player weak on ת/ט gets about 55–60% ת/ט messages, half of them new words, and each missed
  word returns about three times before it is released.
- Missing vowel letters (ו/י) and ס/ש were left out on purpose: dropping a letter often makes another
  correct word or a correct unvowelled spelling, and ס/ש needs to know which ש is a sin.

# סוכני הכתיב · Spelling Agents

Hebrew spelling for ages 10–11, as a spy game. "Doctor Shibush" plants spelling errors in
intercepted messages; the agent taps the wrong word, then picks its correct spelling.

Play: https://brainsnacks.pages.dev/games/spelling-agents/ · Code: [`site/games/spelling-agents/index.html`](../../site/games/spelling-agents/index.html)

**Design:** a field agent's desk at night. Messages arrive as paper files with an interception
stamp; headings are stencilled (Karantina), messages are set in a book face (Frank Ruhl Libre).

## How it plays

A mission is 8 messages. Most hide exactly one error; some are clean, and the agent has to say so.
A wrong tap shakes the word; two wrong tries and the game shows the error. After every message the
fixed letter is highlighted and a short tip explains the trick.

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
- The agent can see all of it: a profile bar per trick, the watchlist with its progress dots, and
  a line before each mission saying what the next one will focus on.

## Notes

- Everything is saved in the browser, per device.
- The engine is one DOM-free block at the top of the script. Simulated players were run against
  it: a player weak on ת/ט gets about 55–60% ת/ט messages, half of them new words, and each missed
  word returns about three times before it is released.
- Missing vowel letters (ו/י) and ס/ש were left out on purpose: dropping a letter often makes another
  correct word or a correct unvowelled spelling, and ס/ש needs to know which ש is a sin.

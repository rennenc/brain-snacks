# שוגי הדינוזאור · Shugi the Dinosaur

A silly toy for Rotem (6.5), in Hebrew, starring Shugi, the baby dinosaur from her stories. **Funny
first, numbers later**: she has to want to play before she'll count anything.

Play: https://brainsnacks.pages.dev/games/shugi/ · Code: [`site/games/shugi/index.html`](../../site/games/shugi/index.html)

## The running gag

Whatever Shugi eats, on purpose or by mistake, he swells up like a balloon and blows bubbles in the
colour of what he ate, until it all ends with **"גְרַאווו-פּוּק!"**. A wrong number sets off the same
gag, so a mistake is a joke and never a punishment.

## Three places

| Place | The fun | Where numbers slip in |
|---|---|---|
| שוגי רעב! (kitchen) | Tap or throw food into his mouth. 12 crazy foods each do something else: pepper = dragon, beans = rocket, salt = a sneeze that covers the screen in flour to wipe off with a finger… Press the full belly for a mega-pook | "בא לי 3 🍓": count food into the belly, then press פּוּק. Too much? Press the belly and food pops back out |
| שוגי רץ! (fair) | Tap to jump, again in the air for a somersault. Banana peels, trampolines, a duck on his head, a crash into giant cotton candy | Three balloons with numbers; the right one carries him through the sky |
| איפה שוגי? (backpacks) | Peekaboo: tickle him when he pops out. Sometimes it's a duck, sometimes he throws a sock at the screen | Four Shugis hold numbers: "לא אני!" says the wrong one |

On the start screen he is a toy too: tap to tickle, drag to stretch. Every round ends with a present
to tap open: something new for his head (14). The crazy foods fill the "אלבום השטויות".

## How numbers come in

- The **first round in each place has no numbers at all**. Then one exercise in the second round, two in
  the third, three in the fourth and four from the fifth on (rounds get a little longer; the backpacks go 0, 2, 3, 4). Every round
  still opens with pure silliness.
- Nine levels, shared by the three places: 1–5, counting to 5, to 10, before and after, adding to 5,
  adding to 10, subtracting to 10, numbers to 20, adding to 20. Three first-try answers in a row move
  up; three misses with no success between them move down. She is never told.
- In a "2 cupcakes + 3 strawberries" order only the total is checked.
- Grown-up settings (press and hold the sliders button): numbers gradually, right away or never; the
  level; voice; sounds; start over.

## Pictures

Shugi is cut out of the family's own story pictures, so he looks exactly like himself. The scripts are
in [`tools/shugi/`](../../tools/shugi): `seg.py` cuts him out (BiRefNet), `art.py` makes the faces by
bending the picture (open mouth, big eyes, closed eyes, a pout), empties the backpack and blurs the
backgrounds. The source pictures are not in the repo. In the game he is drawn in thin strips, which is
how his belly can swell. Food and hats are Microsoft's
[Fluent Emoji](https://github.com/microsoft/fluentui-emoji) (MIT licence).

## Voice

Every line is Shugi's own, written in [`tools/voice-lines.json`](../../tools/voice-lines.json) for
ElevenLabs v3, with tags such as `[offended]` for the ten ways he says "גראווו-פוק". To record:
`ONLY=shugi ELEVENLABS_API_KEY=... node tools/generate-voice.mjs`. The voice
(`_voice_elevenlabs`) was designed for him in ElevenLabs: a goofy, squeaky cartoon creature, and a he.
"גראוו" is written `Grrra…` in Latin letters so that the R is rolled, as in Spanish; in Hebrew letters it
disappears. Some numbers are spelled with ס so they are not read with a "sh". v3 reads a line a little differently
every time, so a few clips are the best of several takes: don't use `FORCE=1` without listening again.
"אופס" is written without niqqud on purpose; with it the last sound gets lost. A number is always
said to its end before a "גראווו-פוק" starts. If a clip is missing, the catchphrase and laughs are
synthesized sounds and the rest is shown as text.

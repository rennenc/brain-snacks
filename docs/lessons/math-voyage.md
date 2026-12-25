# ההפלגה של ארכימדס · Archimedes' Voyage

Preparation for a grade 7 maths test (ages 12–13): a sea map and seven lessons, one per topic.
The topics follow the test list of the textbook *בכיוון הנכון עם ארכימדס*, grade 7, volume 1, and
each lesson names the pages. The questions are original; none is copied from the book.

Play: https://brainsnacks.pages.dev/lessons/math-voyage/ · Shared code: [`site/shared/archimedes/`](../../site/shared/archimedes/)

**Design:** Archimedes sails in his bathtub between islands. Each island has a landmark and its own
colours, used by its lesson. Secular One for headings, Rubik for text. Light and dark.

## The lessons

| Lesson | Topic | The hands-on part |
|---|---|---|
| [מגדל הפעולות](../../site/lessons/operations-tower/index.html) | Powers, roots, order of operations | Tap the operation that can be solved now, pick its result, and the expression shrinks line by line. |
| [מכונת המשתנים](../../site/lessons/variable-machine/index.html) | Variables and expressions | Feed numbers to a machine and find its hidden `ax + b`. A guess that fits the data but isn't the rule is told to test another number. |
| [הר הזוויות](../../site/lessons/angle-mountain/index.html) | Angle sum of triangles and quadrilaterals | Drag the corners; the angles are laid side by side into a half or full circle. One challenge is impossible on purpose. |
| [מגדלורים תאומים](../../site/lessons/twin-lighthouses/index.html) | Congruent shapes | Find pairs among turned and flipped five-square shapes. All have the same area, so area alone is no proof. |
| [טחנת התנועות](../../site/lessons/windmill-moves/index.html) | Translation, reflection, rotation | Bring a shape onto its shadow in few operations. Consecutive slides count as one translation. |
| [חלקות השדה](../../site/lessons/field-plots/index.html) | Area and perimeter | Paint a field with a given area and perimeter; slide a triangle's apex and see the area stay the same. |
| [אוהל שווה שוקיים](../../site/lessons/isosceles-tent/index.html) | Isosceles and equilateral triangles | Calculate the apex angle that gives the base angles asked for, set it, check. |

Every lesson then has a rules card and a six-question quiz.

## Quiz and practice test

- Questions come from generators in `topics.js`, so the numbers change every round.
- A quiz gives a hint and a second try. A missed question returns later with new numbers. Five right
  on the first try earn three stars, three earn two, anything less one.
- The practice test on the map asks two questions per topic, one try, no hints. It ends with a mark,
  the topics to revisit, and a worked solution for each mistake.

## Notes

- Stars, finished labs and the best mark are kept in `localStorage` under `archimedes-1`, shared by the
  map and the seven lessons.
- To add a question, add a generator to its topic's `g` list. Number answers must be positive whole numbers.
- Everything works by touch, mouse and keyboard. Respects `prefers-reduced-motion`. No sound.

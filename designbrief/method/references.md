# References

The product's own approved examples are references too. For capture, extraction,
problem-based retrieval and comparison of reusable visual patterns, use `reuse.md`.
The teardown below applies to a new idea from an external source.

"Make it like X" names a source, not a problem. Copying what the source looks
like gives a worse copy; what transfers is why it works. This is the way from
one to the other. It holds for a screen, an effect, a sound, a flow or a feel.

## The method

Each step has an output that goes on the reference's card. A step with no
output is not done; do not start a step before the one before it has its
output.

| # | Step | Question | Output on the card |
|---|---|---|---|
| 1 | Frame | What problem here is this for, or what feeling is wanted? | `problem:` in one sentence. If the request names only a source, give three readings of what the owner might want from it and ask them to pick. Stop until they answer |
| 2 | Observe | What does it actually do? | What is on screen at rest, what happens on input, what happens over time (with durations), what it sounds like. From the real thing |
| 3 | Explain | Why does it work there? | Which part of that product's purpose, loop or limits it serves. Checked against something (its makers' words, its users'), a guess marked as a guess |
| 4 | Abstract | What is the idea without that product? | The principle, in one sentence that does not name the source |
| 5 | Fit | Does the principle belong here? | The project's compass table, and the verdict: take, adapt or reject |
| 6 | Translate | What is it in this product's own terms? | Three versions that differ in kind, not in size, for one named screen or system; one picked, and why |
| 7 | Prove | What is the cheapest way to find out? | The test, what result would drop it, and the result once run |
| 8 | Record | | The card, and its row in the index, whatever the verdict |

Rules:

- **Seen first-hand, or it cannot be taken.** A card whose evidence is an
  article, a review or memory is `seen: second-hand`, and its verdict stays
  `parked` until someone has looked at the real thing. Never describe a screen
  you did not see as if you had.
- **A layout can be seen through the DOM.** Where no one can look at a
  screen, drive the real thing in a browser as its guest and read its DOM:
  the boxes, the labels, the test ids, what a tap opens. That is first-hand
  for a question of layout, and a card parked for want of a look can move on
  it. What the DOM cannot show (colour on the eye, motion, sound) still waits
  for frames or the owner's own look, and so does a flow behind a sign-in.
- **Motion needs frames.** A still cannot show it. Ask the owner for a clip,
  cut frames from it, read a run of them, and count frames for durations.
- **The source's name stays out of the principle.** If the sentence only makes
  sense with the name in it, it is still a description.
- **A reject is a result.** It is kept, with its reason, so the same idea is
  not tried twice. Say what would have to be true for it to fit.
- **One idea a card.** A source's sounds and its layout are two cards.
- **Three versions first.** One version refined for rounds is how a look gets
  copied. If all three look like the source, step 4 was skipped.
- **The owner decides at step 7,** from the running product, before and after.
  Motion and feel are tested in the running product, never as stills.

## Evidence

| Grade | What it is | Good for |
|---|---|---|
| First-hand | The real thing used, or screens and footage looked at directly | Any verdict |
| Second-hand | Articles, reviews, talks read as text, memory | Framing, and why it works; never `take` or `adapt` |

A product's own published words about why it changed something are the best
second-hand evidence there is for step 3, and are quoted, with the link.
Third-party images and clips stay out of the repository.

## The card

One file per idea in the project's references folder,
`ref-NNN-<source>-<idea>.md`. `design-brief card` writes it with the next
number and adds its row to the index; `design-brief check` reads it.

```markdown
---
id: REF-000
source: Product — the screen or feature
asked: the owner's words, or the capture tag
problem: one sentence about this product
seen: first-hand | second-hand
evidence: links or local paths, comma-separated
verdict: take | adapt | reject | parked
target: the screen or system it is for
status: proposed | proven | kept | dropped
---

# REF-000 — Source: the idea

## What it does
## Why it works there
## The principle
## Fit
## Here
## Proof
```

`status` moves `proposed` → `proven` (the test ran) → `kept` or `dropped` (the
owner decided).

## The short answer

"How do others do this?" is a question, not a borrowing, and gets an answer
in the same reply: three products that solve the problem, for each what it
does and why that works there, and which fits here by the compass. Say what
was seen and what is from memory. No card is written unless the owner then
wants one of them; that one starts the method above at step 1.

## What to tell the owner

Four lines, then the card's path: what you looked at, the principle, the
verdict with the compass line that decided it, and the version you would try
with its test.

## Mistakes this exists to stop

- Listing the source's features and calling it research.
- Describing a product from memory as though you had seen it.
- Translating the look: their colours, shapes and motion, in this palette.
- Building it because the owner named the source. They named a feeling; find
  out which.

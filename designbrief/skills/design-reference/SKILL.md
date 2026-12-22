---
name: design-reference
description: Use when the owner names another product as inspiration ("like X", "I like how X does this", "take elements from X's UI"), asks how others solve something, or before proposing any design borrowed from elsewhere — for an interface, an effect, a sound, a flow or a feel. Tears the reference down to why it works, tests the idea against this project's compass, and translates it into the project's own terms instead of copying the look.
---

# Design reference

A reference is a question, not an asset. The source's look does not transfer;
the reason it works might. Find that reason, test it against this project, and
bring back something this project would have made.

## Sources

- **Primary:** `.design-brief/method/references.md` (the method, the evidence
  grades, the card) and the project's compass, whose path is in
  `.design-brief/config.json`. Read both before step 1; they are short.
- **Primary:** `design-brief context "<the idea>"` for the cards already
  written: a rejected idea is not tried twice.
- **Fallback:** `webfetch` the source's own words about the feature (its
  makers' blog, manual or talk) for step 3.
- **Last resort:** general knowledge, marked as second-hand.

## Steps

For reuse of the product's own approved work, follow `method/reuse.md`: retrieve
the scoped pattern and images, compare the new result, and append supported
relationships to the existing card. Source approval does not approve an inferred
pattern. Use the teardown below for a new external idea.

In order. Each ends with something written on the card.

1. **Frame and open the card.** Write the problem here in one sentence. If
   the owner named only a source, do not guess: give three readings of what
   they might want from it and ask them to pick. Stop until they answer.
   Once the problem is clear, write the card now with `design-brief card`
   (`--seen second-hand --verdict parked` until you have looked) and fill
   `problem:`, `asked:` and `target:`; later steps update the same card.
2. **Observe.** Look at the real thing: use it, or read screenshots as images,
   not the page's text. You cannot watch video: for motion, ask the owner for
   a clip, cut frames (`ffmpeg -i clip.mp4 -vf fps=12 f_%03d.png`), read a run
   of them, and count frames for durations. If you could not look, set
   `seen: second-hand` and `verdict: parked`, say so, and stop after step 4.
3. **Explain.** Why it works there: which part of that product's purpose,
   loop or limits it serves. Check it against something; mark a guess.
4. **Abstract.** The principle, in one sentence that does not name the source.
   If you cannot, go back to step 3.
5. **Fit.** Fill the compass table, a line a question. Verdict: `take`,
   `adapt` or `reject`. A reject is a finished card.
6. **Translate.** For one named screen or system, three versions that differ
   in kind, in this project's own terms. Pick one and say why.
7. **Prove.** The cheapest test that could kill it, and what result would.
   Size the implementation normally from its difference list (`ui-design`
   skill); a new pattern or a borrowed look takes an owner stop. Do not build
   past the test without the owner's keep.
8. **Record and verify.**

   Update the card's front matter (`seen`, `evidence`, `verdict`, `target`,
   `status`, `owner_decision`, `reject_if`) and fill its six headings, then
   run:

   ```bash
   design-brief check
   ```

   If the owner's words started this, log them with `design-brief remark …
   --landed "<the card's path>"`. If step 2 stopped you second-hand, the card
   is complete as `seen: second-hand`, `verdict: parked`, with its headings
    filled as far as you got.

    When the card yields a reusable visual relationship, record its scope,
    evidence, applicability, implementation and dependencies with `record-pattern`
    (`method/reuse.md`). External images remain inspiration until the adapted
    result is accepted. Retain rejected treatments as retrievable counterexamples.

## What to tell the owner

Four lines, then the card's path: what you looked at, the principle, the
verdict with the compass line that decided it, and the version you would try
with its test. For a reject, what would have to be true for it to fit.

## When the principle is not only this project's

If step 4 gave a principle any project would keep, send it to the kernel with
`design-brief learn --layer method "<the principle>"`: the sentence already
names no source, and it must name no project either.

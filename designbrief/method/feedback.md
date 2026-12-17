# Feedback loop

Every remark the owner makes about the design changes something that lasts: a
doc, a rule, a check or a skill. A remark answered with a code change alone is
lost by the next session.

## The loop

1. **Capture** it word for word, in the project's capture file for the day,
   with `Tags: ui.` on its `Recorded` line.
2. **Classify** it:

   | Kind | Sounds like | Lands in |
   |---|---|---|
   | Direction | "it should feel like…" | The brief: pillars, is / is not, references |
   | Rule | "these always go behind…" | While the screen is in rounds, its spec, as a relation without a number; the project's rules, with the value, at its sign-off or freeze (`process.md` step 6) |
   | Checkable | "no outlines on…" | An automated check |
   | Workflow | "always show me a before/after" | The project's design skill, or its agent instructions, as an instruction only (below) |
   | One-off | "this row is cramped" | That screen's spec, or the backlog |

3. **Check** it against the pillars, the rules and the decisions. Do what was
   asked; where it conflicts with something written, name the conflict,
   recommend a way through and settle it with the owner.
4. **Land** it in the same task, in the place its kind names.
5. **Log** it: one row in the project's feedback log, saying where it landed
   as a link or a path. `design-brief remark` writes the row, and the capture
   entry when there is none yet.
6. **Report** it at the next review stop, with the other remarks since the
   last one.

`design-brief check` fails when a capture entry tagged `ui` has no row in the
log, or when a row does not say where it landed.

**A pick is not a remark.** An answer to options the agent showed ("the
second", "yes", a letter) is recorded where the question was: one line in
the round's row, and the owner's words in one capture entry for the whole
stop, not one each. It gets no decision of its own; a decision records a
sign-off, a freeze or a rule. A pick that comes with a reason ("the second,
the first is too loud") carries a remark, and the reason goes through the
loop.

## A skill says what to do now

A remark that lands in a skill, or in the agent's instructions, lands as the
instruction and nothing else. No capture tag, date, round number, quote of
the owner or story of what went wrong: the log row and the decision keep
those, and are where a reader who wants the reason looks.

An agent reads a skill as a list of things to do. A tag it cannot open, an
anecdote about an earlier round or a rule's whole history reads as more
things to do, or as doubt about the rule, and a weaker agent trips on it.
The test for a line in a skill: would the agent act differently without it?
If not, it belongs in the log.

When a skill has grown this way, move the skill as it stands to the
project's archive, then rewrite it as instructions. `design-brief check`
fails on a skill with a capture tag in it.

## When the owner names something they like

"I like how X does this" is a reference, not an instruction: run
`references.md` before changing anything. The capture and the log row are
still written; the row lands on the reference's card.

## What goes back to the kernel

A lesson that would hold in another project is not only this project's. When
one is found (a remark that became a rule any project would want, a platform
caveat that cost a round), send it with `design-brief learn`, written so that
nothing in it says which project it came from. It waits in the kernel's inbox;
it joins the method or a pack once a second project hits it, or the kernel's
owner approves it.

Sending a lesson changes nothing yet, and the report says so: "sent, waiting
in the inbox", never "the kernel now does this". When the owner of the
kernel is the one asking, promote it in the same task: the edit in the
kernel, the inbox file deleted, the version bumped, and `design-brief
upgrade` here.

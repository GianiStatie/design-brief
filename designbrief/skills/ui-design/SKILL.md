---
name: ui-design
description: Use when designing, changing or reviewing this project's interface — a screen, menu, HUD, component, theme, copy or flow — and for any remark the owner makes about how it looks or feels. Sizes the change, reads the project's direction and rules, shows the owner mockups or a before/after, and lands every remark in the docs. When the owner names another product as inspiration, use `design-reference` first. A project's own UI skill, if it has one, adds its specifics on top of this one.
---

# UI design

The owner decides what and why, and has the last word on taste. You decide
how, build, and check your work before showing it.

## Never skipped

Whatever the size of the task and however sure you are:

1. Read the screen's spec and the project's rules before changing anything.
2. Use the screen before and after: press through it, do not look at a still.
3. Write the difference list, and say which differences you are leaving.
4. A remark from the owner lands in a doc, a rule or a check, not only in code.
5. Say what you did not do or could not judge. Never report a look you did
   not take as passed (`method/validation.md` § When the agent cannot judge
   an image).

## Sources

- **Primary:** `design-brief context "<the task>"` (or the `design_context`
  tool): the pillars, rules, screen spec and reference cards that bear on it.
- **Fallback:** read `.design-brief/config.json` for where the project keeps
  its compass, direction, rules, screens, references and feedback log, then
  read those; the method is in `.design-brief/method/`, the platform packs in
  `.design-brief/packs/`.
- **Last resort:** general knowledge, with anything unsure flagged.

Files under `.design-brief/method/` and `.design-brief/packs/` belong to the
kernel: never edit them here. The project's own docs win a conflict with them.

## Workflow

1. **Retrieve.** Read the project's pillars (direction), the rules, and the
   screen's spec. If the project has no ranked pillars yet, stop and write the
   brief with the owner first (`method/process.md` § Direction before rules):
   rules without a direction converge on nothing.
2. **Use the screen, then size the change** (`method/process.md` § Change
   sizes). Press through it as the pack's "Seeing and using a screen" says.
   Write the difference list against the rules. Small, medium or large is the
   size of the largest difference you fix.
3. **Design what the size asks for.** Large: spec and wireframe, three
   mockups shown side by side and merged by the owner; any two share at most
   one of layout, type, colour and key image. Put nothing on a screen that
   nobody decided (M-20): a price, a rule, a number or a claim you would have
   to make up goes in the spec's "Not decided" with the question for the
   owner, and stays off the screen.
   Between stops, work in rounds (`method/process.md` § Rounds): show only
   what the remarks are about, turn each "it's off" into a check.
4. **Build in the system.** The theme or kit before the screen; content
   before decoration (`method/principles.md`, M-17 and M-18, and the pack).
   A project with no spacing scale, type sizes or palette roles yet builds
   them first (`method/system.md`).
5. **Check before showing.** Take off what the screen does not need. Run
   `design-brief scan` where the pack calls for it, then the checklist
   (`method/validation.md` § The checklist) and each pack's "Before a screen
   ships". Write what you find as findings (§ Findings): each names the rule
   it breaks; one that names none is a question for the owner or a missing
   rule. Fix broken rules; a taste call that would change something the
   owner has seen is a question, not a change.
6. **Report:** the size, the pillars touched, what using the screen showed
   before and after, the differences left with their sizes, and any conflict
   as a numbered list with a recommendation. At a review stop, give each
   image's path and the command that runs the build (`method/process.md`
   § Review stops).
7. **Update the docs:** the screen's spec (its round table, and its Record
   for a medium or large change), the rules if one was set, and run
   `design-brief check`.

## When the owner comments on the interface

Run the loop in `method/feedback.md`. In short: capture the words, classify
the remark, check it against the pillars and rules, land it in a doc, a rule,
a check or this project's skill, then

```bash
design-brief remark --quote "<their words>" --title "<short title>" \
  --kind rule --landed "<link or path where it landed>" [--screen <name>]
```

which writes the capture entry (pass `--tag C-…` if one exists already) and
the feedback-log row. Never answer a remark with a code change alone. Say
back an ambiguous remark before acting on it.

When a remark lands in a skill, write the instruction and nothing else: no
capture tag, date, round number or story. The log row keeps the reason.

## New things

```bash
design-brief screen "<name>"     # a spec from the template, and its row in the screen map
design-brief check               # cards, screens, the feedback log, kernel files
design-brief scan contrast "<text color>" "<ground color>"
design-brief scan css <file.css>          # every color pair the stylesheet states, and how it is typed
design-brief scan page <url or file>      # a page in a browser, at phone and desk widths
design-brief scan godot [dir] --ground "<color>"   # a Godot project's themes and scenes, read as text
```

## What you learn here that is not about here

A lesson another project would want (a remark that became a rule anyone
would keep, a platform caveat that cost a round) goes back to the kernel:

```bash
design-brief learn --layer method|<pack> "<the lesson, by what went wrong>"
```

Write it so nothing says which project it came from: no names, paths, tags or
domain words. The command refuses the ones it can detect; the rest is on you.

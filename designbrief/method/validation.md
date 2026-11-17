# Validation

What each way of checking a screen catches, and what it costs. A pack says how
each is done on its platform.

| Method | Catches | When |
|---|---|---|
| Use it: press through every control and back, reach every state, and write down what each input changed | What only shows in use: something that appears on focus, focus that does not move, two marks at once, a screen that opens with nothing current | Before sizing any change, and again after it |
| Squint and greyscale | No focal point; everything equally loud; meaning carried by colour alone | Every mockup and before/after |
| Before/after pair, same state, same size | Regressions; whether a change helps | Every medium or large change |
| Side by side with the north stars | A gap in quality or identity | Each mockup, the finished screen |
| 5-second look: show it, hide it, ask what they remember and what they would press | A weak first impression | Directions, the finished screen. With the owner alone it checks look and hierarchy, not learnability |
| The checklist below | Missing feedback, inconsistency, lost focus, an unreachable control | Every screen |
| First-click test | Wrong placement or labels | Wireframes, the finished screen. Needs people who have not seen it |
| Task test, thinking aloud | Confusion, dead ends | Each validation round |
| Usage data | Where real users hesitate or leave | Once there is a build in other hands |
| Arithmetic, no model: `design-brief scan` | A grey that fails 4.5:1, a target under its size, a page wider than the screen, a picture or a control with no name | Any screen, on request and in CI (exit 1 on a finding). What it could not read it lists as not checked, and those are still looked at by eye. The core is standard library; the page pass needs the `browser` extra |

- **"It looks amateur"** is caught by the squint, the 5-second look, the side
  by side and before/after pairs.
- **"It is confusing or slow"** is caught by using it, first-click and task
  tests, and usage data.
- **Asking testers:** never "do you like it?"; a handful of people give no
  reliable opinion. Ask what they remember and what they would press.
- **Numbers from five people guide; they do not decide.**

## The checklist

By eye, in this order, on any medium or large change, against the before and
the after, as a stranger to the work would. Each line names its principle.

1. **Identity.** It reads as this product and no other (M-19).
2. **One current thing.** Use each input in turn: exactly one item is marked
   each time (M-01, M-10).
3. **Purpose.** The screen says what it is and what to do next: one primary,
   already where the hand is (M-02).
4. **Hierarchy.** It survives the squint: the thing the screen is for leads
   (M-03, M-12).
5. **Alignment and space.** One edge per column, one spacing scale, related
   things closer than unrelated ones; nothing a little off.
6. **States.** Empty, loading, failed, locked, disabled: each looked at, none
   shifting what is around it (M-05, M-08).
7. **Reach.** Every control by every input, in reading order; the way back
   where it always is (M-06, M-09).
8. **Text.** It fits, it is short, the same action has the same name
   everywhere, nothing is said by colour alone (M-12 to M-16).
9. **Motion.** Nothing swallows a press; it reads with motion off (M-11).
10. **System.** Nothing on the screen that the theme or kit does not have
    (M-18).

Then the lines of each pack the project uses.

## Findings

A review returns findings, and a finding names its rule. One row each, in
this shape, ordered by severity, then in the checklist's order above:
hierarchy is settled before spacing, since what counts as a spacing problem
depends on it.

| Severity | Rule | What is there now | What to do |
|---|---|---|---|
| **P0** | the principle or pillar it breaks | | |
| **P1** | the rule it breaks | | |
| **P2** | the polish it is short of | | |

- **A finding that names no rule is not a finding.** It is either a taste
  question for the owner, or a rule the project is missing: record which.
  A missing rule is a candidate to learn.
- **A review ends with a Systemic section**, for the whole rather than a part
  — a missing spacing scale, a token typed by hand everywhere — and names the
  rule that would stop it coming back.

## A playtest script (20 to 30 minutes)

1. "We are testing the product, not you." Say what is unfinished.
2. Warm-up: what do you use, and on what?
3. 5-second look at the first screen: what is this, what stood out, what would
   you press first?
4. Tasks phrased as goals, without the interface's words.
5. Probe blandly ("What is happening now?"). Do not help, confirm or deny.
6. Debrief: describe it to a friend; what was hardest. No prediction questions
   ("would you pay for it?").

One row per event: time, screen, task, what they did or said word for word,
what was expected, severity, the pillar or principle, a fix idea.

## Where these come from

Read the source when a method's use is in doubt; flag what you take from
memory instead.

- Three designs, merged: https://www.nngroup.com/articles/parallel-and-iterative-design/
- The squint test: https://www.lukew.com/ff/2013/evaluating-user-interfaces-with-the-squint-test
- Text size, contrast and focus in games: https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/112
- Findings that cite a rule, severity, and the fixed order: https://github.com/edisonmbli/refactoring-ui-skill
- Nothing invented, the state list, and scanning that fails CI: https://github.com/ryuxdsgn/design-intelligence/blob/main/docs/design-rules.md
- WCAG limits the scan uses: https://www.w3.org/TR/WCAG22/#contrast-minimum
- Directions that really differ, and the subtraction pass: https://github.com/oil-oil/oil-ui

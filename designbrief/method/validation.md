# Validation

What each way of checking a screen catches, and what it costs. A pack says how
each is done on its platform.

| Method | Catches | When |
|---|---|---|
| Use it: press through every control and back, reach every state, and write down what each input changed | What only shows in use: something that appears on focus, focus that does not move, two marks at once, a screen that opens with nothing current | Before sizing any change, and again after it |
| Squint and greyscale, with the loudest real content in place | No focal point; everything equally loud; meaning carried by colour alone | Every mockup and before/after |
| Reaction words: people pick three to five words, from about 25 that mix the brief's feel words with their opposites and neutral ones | Whether it comes across as the feel words say | Directions, the finished screen. Needs people who have not seen it |
| Before/after pair, same state, same size | Regressions; whether a change helps | Every medium or large change |
| Side by side with the north stars | A gap in quality or identity | Each mockup, the finished screen |
| Every screen on one sheet, captured from the running product | Screens that pass one by one and do not belong together: two kinds of panel, type that changes character, an effect on one screen and missing on the next | Before the rollout, every few screens during it, before a release |
| 5-second look: show it, hide it, ask what they remember and what they would press | A weak first impression | Directions, the finished screen. With the owner alone it checks look and hierarchy, not learnability |
| The checklist below | Missing feedback, inconsistency, lost focus, an unreachable control | Every screen |
| First-click test | Wrong placement or labels | Wireframes, the finished screen. Needs people who have not seen it; one is far better than none |
| Cold-start walk: a helper with only the goal, and no context, tries the task | Dead ends and a wrong first press, as a stand-in | Before a human test, to set its tasks. Never reported as evidence from people |
| Task test, thinking aloud | Confusion, dead ends | Each validation round |
| Usage data | Where real users hesitate or leave | Once there is a build in other hands |
| Arithmetic, no model: `design-brief scan` | A grey that fails 4.5:1, a target under its size, a page wider than the screen, a picture or a control with no name, a stylesheet typed against its pack (a hover or a motion outside its query, text in px), an engine project's themes and scenes read as text (a text colour against its ground, a font size off the grid, a scale that is not whole, a negative gap) | Any screen, on request and in CI (exit 1 on a finding). What it could not read it lists as not checked, and those are still looked at by eye. The core is standard library; the page pass needs the `browser` extra |

- **"It looks amateur"** is caught by the squint, the 5-second look, the side
  by side and before/after pairs, and across screens by the sheet of all of
  them.
- **A stand-in is judged as a stand-in.** A mockup, a screen opened on its
  own or an enlarged crop shows a difference; it does not show the product.
  What only the running product has (the layers over every screen, the real
  size, what sits behind a sheet) is judged there, and a look is settled
  there (`process.md` § Review stops).
- **"It is confusing or slow"** is caught by using it, first-click and task
  tests, and usage data.
- **Asking testers:** never "do you like it?"; a handful of people give no
  reliable opinion. Ask what they remember and what they would press.
- **A good look hides problems.** People forgive, and fail to report, flaws
  in something that looks finished, and whoever made it sees what they meant
  rather than what is there. Polish is never evidence that a screen is
  usable; using it, and a task test with strangers, are.
- **Numbers from five people guide; they do not decide.**

## The checklist

By eye, in this order, on any medium or large change, against the before and
the after, as a stranger to the work would. Each line names its principle.

1. **Identity.** It reads as this product and no other (M-19).
2. **One current thing.** Use each input in turn: exactly one item is marked
   each time, apart from the chosen one, and seen at 3:1; a mode in force is
   named (M-01, M-10, M-32, M-33, M-35).
3. **Purpose.** The screen says what it is, where it sits and what to do
   next: one primary, already where the hand is (M-02, M-36).
4. **Hierarchy.** It survives the squint: the thing the screen is for leads;
   every control is known as one at rest, and nothing quiet looks disabled
   (M-03, M-12, M-22).
5. **Alignment and space.** One edge per column, one spacing scale, related
   things closer than unrelated ones, alike things alike, the whole screen
   balanced; nothing a little off (M-21, M-22, M-31).
6. **States.** Empty, loading, failed, locked, disabled: each looked at, none
   shifting what is around it; an error sits by its cause and says what to
   do (M-05, M-08, M-34).
7. **Reach.** Every control by every input, in reading order, each with a
   single-press way; the way back where it always is, and it lands on the
   item that opened the screen (M-06, M-09).
8. **Text.** It fits, it is short, the same action has the same name
   everywhere, in the person's words, nothing is said by colour or sound
   alone, every number says what it counts (M-12 to M-16, M-24).
9. **Motion and answers.** Nothing swallows a press; it reads with motion
   off; every motion has a job and nothing moves while idle; what an input
   changes shows where the eye is; a notice that needs no answer takes no
   focus (M-11, M-38, M-39, M-41).
10. **System.** Nothing on the screen that the theme or kit does not have
    (M-18).
11. **Choosing.** Few choices at once, the common ones first and at the ends;
    nothing to remember from elsewhere; every control works the way its
    platform's people expect; a setting applies at once or on one confirm,
    not both; a frequent action has a fast way (M-23 to M-26, M-40, M-42).
12. **Journey.** Progress and what is left are shown; the flow ends on an
    answer and a next step; no step it does not need; nothing must be read
    before starting (M-27 to M-30).
13. **Honesty.** No is as easy as yes, nothing optional is pre-chosen, no
    made-up urgency, no hidden cost (M-20, M-37).

Then the lines of each pack the project uses.

### When the agent cannot judge an image

The checklist is written for an agent that can look at a render and be
trusted on what it sees. One that cannot, or a small model that says "looks
fine" to everything, answers each by-eye line from something measured, and
says which lines it could not judge. A line is never reported as passed on
a look that did not happen.

| Line | Measured instead |
|---|---|
| One current thing | The walk's log: how many controls carry a current style after each input |
| Motion and answers | The walk's log: every rect an input changed; a change far from focus with no cue is a finding |
| Hierarchy, the squint | The largest text, the highest contrast and the largest filled area on the screen, and whether all three belong to what the screen is for |
| Alignment and space | The layout dump: left edges per column, gaps against the spacing scale |
| States | The dump taken in each state, compared: no rect moves but the one that changed |
| Text | `design-brief scan`: contrast, sizes, clipping from the dump |
| Identity, and whether it looks right | Not judged. It goes to the owner as a question, with the image |

### A check that cannot fail

A check that has never been seen failing proves nothing: it may be too weak
to refuse anything, and work then passes it whatever its state.

- When a check is added (a test, a scan rule, a line of the bookkeeping),
  break what it guards on purpose and see it refuse. Put the breakage back.
- When a screen passed every check and the owner still found it wrong, ask
  of each check that passed what it would have refused. One that would have
  refused nothing is a finding against the checks.
- A check too weak to fail is strengthened or removed, never left to count.
- What no check can refuse (identity, whether it looks right) is the
  owner's, and is not reported as checked.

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

- **Severity weighs what it costs people,** not only the kind of rule: how
  often it is met, how hard it is to get past, and whether it keeps coming
  back. A P0 is "do not ship with it"; a frequent blocker on the main path
  outranks a broken pillar on a screen rarely seen. A P0 from one rater gets
  a second, the owner or another helper.

- **A finding that names no rule is not a finding.** It is either a taste
  question for the owner, or a rule the project is missing: record which.
  A missing rule is a candidate to learn.
- **A doc that disagrees with the product is a finding,** against M-20: a
  spec that describes what was never built, a rule the screens stopped
  following. It says which of the two is right, or asks.
- **A finding that breaks a rule the owner chose to break is not one.** Look
  for the decision first; if it does not name the rule it breaks, the fix is
  to the decision. A decision that breaks a principle (an M-, not a taste
  rule) stays marked unverified until someone who has not seen the screen
  gets through it.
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
- One tester, and why early: https://www.nngroup.com/articles/why-you-only-need-to-test-with-5-users/
- Independent reviewers: https://www.nngroup.com/articles/how-to-conduct-a-heuristic-evaluation/
- Severity: https://www.nngroup.com/articles/how-to-rate-the-severity-of-usability-problems/
- Reaction words: https://www.nngroup.com/articles/microsoft-desirability-toolkit/
- The squint test: https://www.lukew.com/ff/2013/evaluating-user-interfaces-with-the-squint-test
- Text size, contrast and focus in games: https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/112
- Findings that cite a rule, severity, and the fixed order: https://github.com/edisonmbli/refactoring-ui-skill
- Nothing invented, the state list, and scanning that fails CI: https://github.com/ryuxdsgn/design-intelligence/blob/main/docs/design-rules.md
- WCAG limits the scan uses: https://www.w3.org/TR/WCAG22/#contrast-minimum
- Directions that really differ, and the subtraction pass: https://github.com/oil-oil/oil-ui

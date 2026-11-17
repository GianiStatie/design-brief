# Templates

What the project's own design docs hold. `design-brief init` writes each as a
starting file the project then owns.

## Where a project's design lives

| File | Job | Changes |
|---|---|---|
| The front door (`index.md`) | A short version, and what lives where | When a file moves |
| The compass | What the product is, and the ordered questions a design answers | Rarely, with the owner |
| The direction | The brief: who, jobs, feel, ranked pillars, references, constraints, measures | Rarely, with the owner |
| The rules | Numbered rules every screen follows, each naming its pillar and where it came from | With a decision |
| Screens (`screens/index.md` and one file a screen) | The screen map, and each screen's spec | With each screen |
| References (`references/index.md` and one card an idea) | What was taken from elsewhere, and what was not | Append only |
| The feedback log | One row per owner remark, saying where it landed | Append only |

A fact lives in one of them. The others link to it.

## The compass

- **The product:** what it is, the loop, a session, who the user is in it, the
  tone. Each line names the doc it comes from.
- **The test:** five to seven questions, in order, each answered in one line.
  The earlier question wins a clash. A "no" has three ways out: redesign it,
  drop it, or bring it to the owner as a numbered conflict.
- **Not yet confirmed by the owner:** every line the agent inferred.

A design reports the compass as a table (question, answer, passes), where each
row says what could have failed and why it did not. A small fix that touches
no question says so in one line instead.

## The brief (one page)

Who uses it, where, on what, for how long. The interface's jobs, ranked. Three
feel words and three "it is / it is not" pairs. Three or four ranked pillars
and the tie-break. Three north stars and two anti-references, each with what
is taken. Constraints (sizes, inputs, palette, type, the kit). Success
measures. Out of scope.

## A rule

```markdown
N. **The rule, as one sentence.** What it means on a screen, and its one
   exception if it has one. *P2 · where it came from · the check, if any.*
```

A rule names its pillar, and its source: a capture tag, a decision or a
reference card. A rule with a check says which.

## A screen spec

- Purpose, in one sentence; how you get here and how you leave.
- One primary action; the secondary ones.
- Hierarchy: first, second, third (what should win the squint).
- States: first visit, empty, loading, failed, locked; per control: rest,
  current, pressed, disabled.
- Input: for each supported input, what is current on open, the order, the way
  back.
- Motion and sound: enter, leave, move, confirm, error.
- Copy, with its maximum length.
- Not decided: the facts a screen needs that nobody has fixed yet, each with
  the question for the owner. Until one is answered, the screen does not say it.
- Acceptance: the squint, the 5-second questions, the first-click tasks.
- Rounds: a table of round, date, the remark, what changed, kept or dropped.

## A feedback-log row

```markdown
| Date | Capture | Remark | Kind | Landed in |
```

`Landed in` is a link or a path, never a promise.

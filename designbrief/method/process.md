# Process

How a design change is sized, designed, shown and settled with an owner. The
owner decides what and why, and has the last word on taste. The agent decides
how, builds, and checks its own work against the rules before showing it.

## Direction before rules

Rules record decisions; they do not make them. A pass that starts from tokens,
palettes and contrast checks can pass every check and still have no direction.
Before the first mockup the project has, in its own docs:

- **A compass:** what the product is, its loop, a session, the tone, and a
  short ordered list of questions any design answers before it is built. When
  two answers clash, the earlier question wins.
- **A brief:** who uses it, on what, for how long; the interface's jobs,
  ranked; three feel words and three "it is / it is not" pairs; three or four
  **ranked** pillars, so a clash has a winner; north stars and anti-references,
  each with what is taken from it; constraints; success measures.

The brief is done when the owner can reject a mockup by naming the pillar it
breaks.

The spacing scale, the type sizes and the palette are built once, from that
direction, before the first screen is finished (`system.md`).

## Change sizes

Size a change before starting it, from a difference list, not from the
request: use the screen as it is today, check it against each rule, and write
down every difference. The change takes the size of the largest difference it
fixes. Differences left out are reported with the size each would need.

| Size | What | Needs |
|---|---|---|
| **Small** | A fix inside the rules: copy, a wrong colour role, an element a little off, a missing focus step | The checks, and the checklist |
| **Medium** | A layout or flow change on one screen: reordering, adding a control, changing what has focus | The screen's spec updated, the checklist, a before/after pair in the report |
| **Large** | A new pattern: a new component, interaction, screen or look; anything no rule covers | The whole process below, with an owner review stop |

A large change squeezed into a small path is the commonest way a pass goes
wrong. "Polish this screen" answered with one small fix and no list is not
done.

**Use it, don't look at it.** A screen is used before it is changed and after:
every control pressed, every state reached. A still hides what only shows on
focus, on hover or on failure. The report of a change carries what using it
showed, before and after.

**A step skipped is said, not hidden.** A medium or large change leaves its
difference list, what using the screen showed, its before/after pair and its
findings in the spec's Record (`templates.md`), each as a path, or as "not
done" with the reason. `design-brief check` fails a Record with an empty
line and lists the ones not done.

**When a request breaks a rule,** name the pillar or rule and offer a version
that fits. If the owner keeps the request, it becomes a dated decision and the
rule changes in the same task, so the docs never disagree with the product.

## The steps

A step is done when its "done when" holds.

| Step | Do | Done when |
|---|---|---|
| 1. Brief | The brief above. A distinct area gets its own short one | The owner can reject a mockup by naming a pillar |
| 2. References | Tear down what the owner pointed at, and what else solves the same problem (`references.md`) | Every pillar has a reference, and each reference has a card |
| 3. Flow, wireframe, spec | List the states; map every flow, the way back included; greyscale boxes at real size; the screen spec (`templates.md`), with nothing invented: what nobody fixed is "not decided", and the wireframe does not say it either | The spec answers every heading, nothing on it is invented, and the checklist passes on the wireframe |
| 4. Explore | Three mockups, shown side by side, that really differ: between any two, at most one of the layout, the type, the colour and the key image is shared, checked with the squint. The owner picks one or merges parts; merging usually beats picking a winner | One merged direction, and its reason written in the spec |
| 5. One screen, finished | Build one screen to shipping quality: every state, motion and sound. Then a subtraction pass: take off everything the screen does not need | It passes the checks, and the owner has used it |
| 6. Extract the rules | Take the rules and tokens from that screen into the project's rules; each new rule names its pillar | The finished screen needs no exception to its own rules |
| 7. Roll out | Screen by screen from the specs, the theme or kit before the screen | The checklist passes, and the owner has seen a before/after of each |
| 8. Polish | Motion and sound, each with its off switch | A before/after justifies each effect, and none delays input |
| 9. Validate | People who have not seen it, in rounds of three to five; fix between rounds (`validation.md`) | Core tasks succeed unaided, and a round finds nothing new that blocks |

While the owner is the only reviewer, step 9 stays unverified, and the docs
say so wherever they rely on it.

## Rounds

Between review stops a screen moves in rounds, each answering the owner's
remarks since the last.

- **A round shows what its remarks are about:** the changed screen, a
  before/after of the changed region, and its squint. Every other variant
  (states, sizes, alternatives) waits for a stop, or for a remark about one.
  Rendering every variant every round buries the owner in images.
- **Every "it's off" becomes a check** on the next render, and the check
  measures what the owner looked at. A check that measures something nearby
  lets the same remark come back.
- **A new layer, background or motion gets two rounds, its riskiest form
  first:** in motion, in the running product, at real size. Then the owner
  keeps or drops it.
- **Two rounds that stall on taste call for research.** A round stalls when
  its remark is about the same part as the round before and the round table
  shows neither kept. At the second, stop changing the screen: find how the
  real thing works, write it down as rules, and bring two or three options
  side by side instead of a third guess.
- **A set of rounds that ends in a revert is recorded,** as one row saying
  what was tried and what it showed. Before reverting, ask which parts the
  owner would keep; a revert of everything loses the ones they liked.
- **Freeze when what is left can only be judged in use:** real size, motion,
  sound, a real device. After the freeze, changes come from before/after pairs
  of the built screen, not from another mockup.
- **A round is not a decision.** It goes in the screen's round table (round,
  date, the remark, what changed, kept or dropped). A dated decision records a
  sign-off, a freeze or a rule.
- **Small rounds converge.** One or two remarks a round, each keeping almost
  everything the last had.
- **Keep final versions and milestones,** not every round. Version control
  keeps the rest.

## Review stops

A stop is where the owner judges. Show at most six images, alternatives side
by side in one image. Say what has changed in the product itself; at a mockup
stop, nothing yet. Report the remarks since the last stop, where each landed,
and the conflicts found.

A stop reaches the owner in a form they can open: each image at a path the
message states, or attached; rendered from the tree as it is now, with the
commit named; and for anything to be used, not looked at, the one command
that runs it. A stop that points at a stale build or a file the owner cannot
find has not happened.

## With the owner

- **Say back an ambiguous remark** before acting on it, naming the image and
  the part.
- **Ask in their words,** naming what they see, not what the docs call it.
- **Never change what they have seen on your own taste.** A taste call of
  yours that would change it is a question for the stop.
- **Bring conflicts as a numbered list,** each with the ask, the rule it meets
  and a recommendation, so they can answer by number. Check a request against
  earlier instructions before acting on it.
- **A reviewer that rules on taste adds noise.** Use the checklist, then the
  owner.
- **When the owner hands the taste call over** ("do what you think is best"),
  it covers what they named: a round, a screen, a pass. Pick by the pillars,
  write each pick as one line with the pillar that decided it, and show the
  result as a before/after so any pick can be reversed. It does not lift a
  review stop for a large change, and it ends with the thing it was given
  for.
- **A question about how others do it is not a borrowing.** Answer it short
  (`references.md` § The short answer); the full teardown starts when
  something is to be taken.

## Roles

| Who | Does | Does not |
|---|---|---|
| Owner | Sets the direction; approves pillars, references and mockups at stops; has the last word on taste | — |
| Agent | Holds the owner's intent; writes the docs; builds, as the only writer; runs the checks; runs the feedback loop | Treat its own review as the last check; change what the owner has seen on a taste call |
| Helpers (subagents) | Research and audit in parallel, read-only | Edit the product. Their claims are checked against the diff, the checks and the images before use |

A helper starts with no memory: its brief carries the owner's words and the
rules it needs, in full.

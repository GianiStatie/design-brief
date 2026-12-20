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
  each with what is taken from it; constraints; success measures. It ranks
  which quality leads (the first session, daily use, coming back after a
  break) and names any distinct groups of people (by input, new or
  returning), so checks and tests are weighted to match. It places the voice
  on four scales (funny or serious, formal or casual, respectful or
  irreverent, enthusiastic or matter-of-fact), says where it shifts (a
  failure seen often is calmer), and the same voice carries outside the
  product: its store page, posts and mail.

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

**No spec, no edit.** A screen with no spec gets one before its first
change, started from the nearest signed-off screen like it. Where the docs
and a signed-off build disagree, the build wins and the docs are fixed
first; a rule the agent missed becomes a check.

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
| 3. Flow, wireframe, spec | List the states; map every flow, the way back included; greyscale boxes at real size; the screen spec (`templates.md`), with nothing invented: what nobody fixed is "not decided", and the wireframe does not say it either | The spec answers every heading, nothing on it is invented, the checklist passes on the wireframe, and at least one person who has not seen it has had a first-click or task test on it |
| 4. Explore | Three mockups, shown side by side, that really differ: between any two, at most one of the layout, the type, the colour and the key image is shared, checked with the squint. The owner picks one or merges parts; merging usually beats picking a winner | One merged direction, and its reason written in the spec |
| 5. One screen, finished | Build one screen to shipping quality: every state, motion and sound. Then a subtraction pass: take off everything the screen does not need; what a ranked job needs is put a step away, not removed, and removing a capability is a question for the owner | It passes the checks, and the owner has used it and called it done |
| 6. Extract the rules | Take the rules and tokens from that screen into the project's rules; each new rule names its pillar | The finished screen needs no exception to its own rules |
| 7. Roll out | Screen by screen from the specs, the theme or kit before the screen; every few screens, all of them together on one sheet | The checklist passes, the owner has seen a before/after of each, and the sheet reads as one product |
| 8. Polish | Motion and sound, each with its off switch | A before/after justifies each effect, and none delays input |
| 9. Validate | People who have not seen it, in rounds of three to five; fix between rounds (`validation.md`) | Core tasks succeed unaided, and a round finds nothing new that blocks |

Testing with people starts early, not at step 9: a finding on a wireframe
still changes the structure, cheaply, and rough work draws franker answers.

While the owner is the only reviewer, step 9 stays unverified, and the docs
say so wherever they rely on it. One person who has not seen it (a friend, a
stranger) is far better than none and finds about a third of the problems;
the result is recorded as one person's. A finding from one person may be
fixed, but becomes a rule only when a second shows the same. A helper given
only the goal, in words that are not the interface's, and no other context,
is a cheaper stand-in: its first press and dead ends are logged, reported as
a stand-in and never as evidence from people, and become the next human
test's tasks.

### A screen's status

A screen's spec carries its status, and the screen map shows it, so progress
is counted in screens and not in changes.

| Status | Means |
|---|---|
| proposed | It has a row or a spec; the work has not started |
| in work | It is being designed or built |
| used | Every state is built, and the owner has used that build in the running product; what is left comes from their remarks on it |
| done | The owner has used it since its last change and has said it is done |

- **Only the owner's word makes a screen done,** given after using it. A yes
  to an image leaves the status where it was.
- **A change reopens a done screen:** it is in work until the owner has used
  it again.
- **The spec comes first.** A screen is in work once its spec lists its
  states and says when it is done ("Done when", `templates.md`): lines the
  owner can tick while using it. They are written before it is built and
  changed only with the owner.
- **The spec and the map agree.** `design-brief check` fails a done whose
  Record does not say the owner has used it or whose "Done when" has a line
  not ticked, a map row that names another status than its spec, and a row
  past proposed that links no spec.

### The whole product, together

Screens that each pass their own checklist can still fail to belong together:
two kinds of panel, type that changes character, an effect present on one
screen and missing on the next. Before the rollout and again every few
screens, every screen is captured from the running product onto one sheet and
judged as a set (`validation.md`). What does not belong is a finding against
the system (`system.md`), and is fixed there, not screen by screen.

## Rounds

Between review stops a screen moves in rounds, each answering the owner's
remarks since the last.

- **A round shows what its remarks are about:** the changed screen, a
  before/after of the changed region, and its squint. The check before it is
  sent looks at the whole screen's balance (M-31), not only the region.
  Every other variant (states, sizes, alternatives) waits for a stop, or for
  a remark about one.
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
  side by side instead of a third guess. At least one of them is a different
  structure, not the current one re-tuned.
- **The third remark about one part calls for its rule,** even when every
  round was kept. Count remarks per part, not rounds kept: at the third,
  stop changing values, find and write down the relation that decides the
  part (how far, how strong, against what), and fix it in one pass.
- **A remark about an amount gets a range.** "Too big", "more room",
  "stronger": show less, as asked and more, side by side in one image, and
  let the owner pick. One new value tends to overshoot and costs a round.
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

- **Each option carries its label** on the image, in the letters the
  question uses, and the difference between options is checked to be
  visible at the size shown before it is sent.
- **A stop shows work that matches the approved look.** Slices on the way
  there are tested and committed, not shown.
- **A stop names its question.** It opens with the pillar or goal the work
  answers, what is being judged and what is not ready yet ("colour not
  yet"), and asks what to keep as well as what is off.
- **A look is settled on the running product.** A mockup, a screen opened on
  its own or an enlarged crop can explore and compare. The yes that settles
  how something looks is given on the product running as it ships: the whole
  frame, at the size it is used, with every layer that is on by default. A
  yes given on a crop is a yes to the crop.
- **A stop carries the agent's findings.** With what it shows, the agent
  lists what it still finds short of the direction and the north stars,
  ranked (`validation.md` § Findings), a taste question marked as one. The
  owner answers each by number: fix, leave, or not a problem. The agent lists
  and does not apply (§ With the owner).

## With the owner

- **Say back an ambiguous remark** before acting on it, naming the image and
  the part.
- **Ask in their words,** naming what they see, not what the docs call it.
- **A remark that names a fix is about a problem.** Say back the problem it
  is meant to solve, and offer their fix beside one that removes the cause.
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

## Checks

A check stands in for the owner between stops, so it is worth what it can
refuse.

- **A check is seen failing before it counts.** Whoever adds one breaks what
  it guards, on purpose, and sees it refuse; a check never seen failing may
  be passing everything (`validation.md` § A check that cannot fail).
- **Never pass by weakening the rule.** A check that fails is answered by
  changing the work. Not by editing the check, raising an allowance, adding
  a waiver, moving a status, ticking a line that does not hold, or writing a
  Record line that says more than was done, unless the owner asked for that.
  When the work cannot be made to pass, say which check is open and why.
- **A failure says what to do next:** the file, what is wrong, and the line
  or command that mends it. A project's own checks are written the same way,
  so nobody guesses at a fix.
- **A passing check is not a look.** It says the bookkeeping is true; the
  owner using the screen says it is finished.

## Roles

| Who | Does | Does not |
|---|---|---|
| Owner | Sets the direction; approves pillars, references and mockups at stops; has the last word on taste | — |
| Agent | Holds the owner's intent; writes the docs; builds, as the only writer; runs the checks; brings its findings to each stop; runs the feedback loop | Treat its own review as the last check; change what the owner has seen on a taste call; weaken a check to pass it |
| Helpers (subagents) | Research and audit in parallel, read-only | Edit the product. Their claims are checked against the diff, the checks and the images before use |

A helper starts with no memory: its brief carries the owner's words and the
rules it needs, in full. Several helpers auditing one screen each review
it blind to the others and to the agent's findings; the lists are merged
after, with how many found each.

## Where these come from

Seven rules here are assumptions: a look is settled on the running product, a
screen has a status, the whole product is put on one sheet, the agent
brings its findings to a stop, a spec says when its screen is done before it
is built, a check is seen failing before it counts, and a check is never
passed by weakening it. They answer work that passed every check, was
approved image by image, and still did not read as a finished product. They
are not proven by a blind run of this method, and a project's owner may
overrule them.

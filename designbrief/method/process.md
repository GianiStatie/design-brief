# Process

The owner sets direction and has the last word on taste. The agent diagnoses,
builds and verifies. A method is useful when it improves the result or reduces
correction effort, not when it produces more paperwork.

## Direction before rules

Before the first screen, agree on a compass (the product, its loop, audience,
tone and ordered tradeoffs) and a brief: ranked jobs and feel pillars,
references with what is taken, constraints, content sources and owners,
success measures and their baselines. Include supported inputs, sizes, locales
and accessibility needs. Label exploring placeholders; never ship them as facts.
The owner should be able to explain why a direction fits or misses the brief.

Draft the spacing scale, type roles and palette from that direction. The first
finished screen settles them at step 6 (`system.md`); do not reopen the whole
system for an unrelated screen fix.

## Working brief

At the start of a change, put this compact block in the existing spec or Record,
not a new planning document. Link settled decisions instead of restating them.

- **Objective:** the user-visible problem and the desired result.
- **Reference:** an accessible approved frame/build, its revision, size/state,
  and exactly what was approved. If absent, name the gap; the current build is
  a comparison baseline, not automatically an approved target.
- **Fixed:** the settled choices and hard requirements relevant to this task.
- **Open:** the decisions this pass can change, with a size and a stopping point.
- **Hypothesis:** what causes the visual problem and what comparison could
  disprove that explanation. For a purely functional change, say it is not needed.
- **Evidence:** the smallest checks, interactions and frames that can decide
  whether the objective was met; who judges the remaining subjective question.

Read only the method sections and platform rules those decisions need. A fixed
choice stays fixed across alternatives; novelty is not evidence of a useful option.
Retrieve the relevant visual patterns and open their images (`reuse.md`). Name
reused IDs, intentional deviations and reference gaps in this same brief/Record.

## Change sizes

Inspect the current screen and make a short difference list against the relevant
rules and approved reference. Size the largest difference being fixed. Report
other findings without silently expanding the task.

| Size | What | Evidence |
|---|---|---|
| **Small** | Copy or a wrong colour role within an established pattern; a local state/focus fix | Inspect the affected result, focused checks and one Record line. Exercise changed input/state behavior before and after. No full walk or frame pair for copy/colour alone |
| **Medium** | Layout or flow changes on one screen | Updated spec, relevant checklist, before/after interaction evidence and same-state full-frame pair |
| **Large** | New screen, pattern, shared look or a decision no rule covers | Applicable steps below and an owner review stop; explicit fixed/open choices |

**Use it, don't only look at it.** Interaction changes require exercising the
affected controls and states. Medium/large changes walk the screen before and
after. Copy/colour-only small changes need inspection, not an unrelated input
tour. A project's size table may add requirements; do not impose a universal
walk elsewhere that contradicts this exception.

**No spec, no edit.** Start a missing spec before the first edit, using the
nearest approved screen as a reference. If docs and build disagree, establish
which is right or ask; neither wins simply by existing. For medium/large work,
the Record links the difference list, use evidence, frame pair and findings.
Write "not done: reason" for unavailable evidence, never an empty field or a
false pass. Small work records just the relevant evidence and the light path.

## The steps

Use these for a large change; reuse settled work. Validation is selected by the
question being answered (`validation.md` § By step), not repeated as ceremony.

| Step | Do | Done when |
|---|---|---|
| 1. Brief | Direction and working brief | Goal, fixed/open choices and judging criteria are clear |
| 2. References | Teardown of relevant references (`references.md`) | Each borrowed idea has a card and a reason it fits |
| 3. Flow, wireframe, spec | States, flows and way back; real-size boxes; observable Done when criteria | Spec and applicable checklist are covered; a first-click/task pass is recorded, with stand-ins labelled |
| 4. Explore | Compare two or three meaningful alternatives to the open question. A layout comparison may keep type, colour and imagery identical. For a new direction, vary more dimensions only when useful | Owner picks or merges; reason and updated spec/states precede building |
| 5. One screen, finished | Every applicable state, motion and sound; subtraction pass without removing needed capabilities | Checks pass and owner has used the build and called it done |
| 6. Extract and settle the rules | Update draft tokens and rules; record reusable relationships, scoped evidence and dependencies in existing reference cards (`reuse.md`) | Theme, rules and screen agree; inferred patterns are distinguished from approved scopes |
| 7. Roll out | Screen by screen, kit before scene; periodic whole-product sheet | Each screen verified and the set reviewed for consistency |
| 8. Polish | Purposeful motion/sound with off switches | Before/after justifies effects and input remains immediate |
| 9. Validate | Tasks with people unfamiliar with the screen; fix between rounds | Core tasks succeed unaided and no new blocking finding remains |

Test cheaply early. An independent agent's first click, task attempt or checklist
audit can reveal dead ends, but is a **stand-in**, never evidence from people.
With only the owner, learnability and external validation remain unverified.

### A screen's status

| Status | Means |
|---|---|
| proposed | Not started |
| in work | Being designed or built |
| used | Every applicable state built; owner has used this build; remarks remain |
| done | Owner used it since the last change and explicitly called it done |

Write nonempty, observable `## Done when` checkboxes before building; change
their meaning with the owner, not to make a failing screen pass. Done needs
every line checked, recorded owner use and no open floor failure (`principles.md`
§ The floor). `check` verifies criteria presence/completion, owner-use records,
map/spec agreement and specs for started rows. It does not verify the truth of
a visual claim. A mockup approval is not a running-product sign-off.

Changes reopen affected done screens. A shared look area blocks only work that
depends on its unresolved choice; name the baseline used. Unrelated pending
areas are not a global completion gate. Start the next screen once the current
one is done or the owner parks it.

### The whole product, together

Before rollout and periodically after it, compare full running-product frames
on one sheet. Fix cross-screen inconsistencies in the system, not by local
patches. Approved references need a recoverable source revision, capture command,
size/state and approval scope. If renders are ignored, regenerate before relying
on them. A current-build regeneration does not inherit an older approval.

## Rounds

Each round answers an explicit question, with the changed screen in its full
context. Crops and squints may diagnose a detail; they do not replace the frame.

- **Diagnose before tuning.** Translate "it's off" into a visual hypothesis:
  the observation, suspected cause, fixed constraints and a discriminating
  comparison. Distinguish glyph ink, layout footprint, grouping and hierarchy
  rather than assuming they are the same measurement.
- **Compare the unresolved variable.** For an ambiguous amount, show a useful
  range side by side. For an exact owner-requested value, apply it and compare
  before/after unless a conflict needs resolving. Keep settled dimensions fixed.
- **Checks follow agreed invariants.** Add a regression check when a requirement
  has an observable failure and a meaningful oracle. Subjective balance/identity
  stays a visual comparison and owner judgment. Do not turn every remark into
  an arbitrary spacing threshold or snapshot of unfinished work.
- **Escalate a stalled hypothesis.** If the same issue survives two comparisons,
  reconsider its cause or research it, then offer a structural alternative.
  Do not continue one-value-per-round guessing. These thresholds are defaults,
  not measured guarantees or reasons to ignore an explicit owner instruction.
- **Record what was learned.** Keep the hypothesis, comparison, result and
  kept/dropped decision in the screen's round table. A rule or freeze gets a
  dated decision; a one-off preference need not become a permanent rule.
- **Freeze when only use can decide.** Motion, sound and real-device questions
  move to the running build, not another static mockup. Ask what worked before
  reverting a set of changes. Keep milestones and recoverable evidence.

## Review stops

Open with the question and your recommendation. Show at most six images,
alternatives labelled and composed side by side, at the same state and size.
State each path, source revision and command to run the build. Verify files
exist and the difference is visible before sending them. A missing file is not
a review stop.

A look is approved on the running product: full frame, real size and default
layers. Label exploratory mockups and partial references honestly. Bring a short,
ranked list of remaining issues, separating broken requirements from taste
questions. Ask what to keep as well as what is off; do not silently apply your
own taste changes to work the owner has seen.

## With the owner

Clarify ambiguous remarks by naming the visible part. For a conflict, name the
rule, the goal and a recommendation. A retained exception to a non-floor rule
gets a dated decision and the canonical rule changes in the same task.
Delegated taste authority covers only the scope named, uses the pillars and
ends with a reversible before/after. It does not silently waive a large-change
stop. A question about other products gets a short answer; borrowing an idea
starts the reference method. Land remarks through `feedback.md`.

## Checks

See each new check reject a deliberate relevant failure before relying on it.
Never obtain green by weakening a test, raising an allowance, changing status
or claiming work not done. An intentional non-floor rule change needs an owner
decision naming it; a comment waiver alone does not count. Report a blocked
check with the next action. A passing check certifies only what it measured,
never the look or owner approval (`validation.md` § A check that cannot fail).

## Roles

The owner sets direction and approves taste. The agent owns implementation,
evidence and records. Helpers research or audit read-only and label stand-in
results. Isolated evaluation runs may write only their experiment outputs;
they never edit the product. Give each helper the needed context and verify
its claims against evidence.

## Where these come from

The workflow, working brief, comparison sizes, diagnostic loop and review gates
are assumptions, not demonstrated improvements to visual quality. The floor
is a normative choice, not an experiment result. Project owners may adapt the
workflow while preserving truthful evidence and their stated requirements.
Use `evaluation.md` to compare revisions under the same task, model and budget,
then repeat across models. Unit tests prove tooling behavior, not better design.

# Principles

What holds on any screen, on any platform. Each has an ID. A pack never restates
one: it names the ID and says how that platform does it, and what goes wrong
there. A project's own rules may tighten a principle. An owner may change a
non-floor rule with a dated decision naming the ID and the risk accepted.

## The floor

The protected outcomes of M-07, M-09, M-10, M-11, M-12, M-14, M-20, M-32,
M-34 and M-37 are not waivable: safe recovery from loss, usable supported
inputs and focus, controllable motion, readable content and state, alternatives
to pictures, truthful content, and honest choices. An open failure against
these outcomes blocks done and shipping. Fix it or drop the affected feature.

Implementation advice is not itself a protected outcome. A text-size count,
layout recipe or number of mockups is a heuristic, not an accessibility test.
Where a principle mixes an outcome and a recipe, judge the outcome and explain
an alternative implementation against it; do not report a numeric proxy as
proof. The project's supported inputs, target standard and measured contrast
requirements remain explicit constraints. Other principles are defaults the
owner can adapt; they do not become floor requirements by being in a checklist.

## One thing at a time

- **M-01** One current thing. Exactly one item is marked as current, whichever
  input was used last. Moving a pointer and then pressing a key never leaves
  two marks.
- **M-02** One primary action a screen. It is where the hand already is, and
  it is the default. A screen that needs two primaries is two screens. A
  screen with nothing to do has no primary, only the way back.
- **M-03** One loudest thing. With the eyes half shut, one element leads, and
  it is the one the screen is for. Decoration recedes; disabled things recede
  further. What looks like decoration is skipped, so nothing the screen needs
  is dressed as decoration, and the one thing made different is the one that
  matters. Quiet is not disabled: what is available but less important
  recedes by size, weight or place first, and never sits at the disabled
  strength.
- **M-33** Chosen and current are two states. The value picked in a set and
  the item that has focus can both show at once, and each has a mark of its
  own that is never mistaken for the other. Options not picked stay readable
  at full strength; only what is disabled fades.
- **M-35** Modes are shown, or avoided. Where the same input does different
  things in different states (an edit mode, a "press a key to bind" wait),
  the state is named and shown by at least two cues. A slip in the wrong mode
  never destroys anything; that gets a control of its own. A mode that lasts
  while an input is held beats one that stays on.

## Answers

- **M-04** Every input gets an answer, at once, in the same place every time:
  move, confirm, back and error. No silent dead end. "At once" is within a
  tenth of a second. Work slower than about a second shows that it is
  working, and that sign never flashes too briefly to read. A wait of about
  ten seconds or more shows how much is done and what is left, says what it
  waits on, and can be stopped. A change the product makes by itself is
  announced, and what was there is not silently removed.
- **M-39** A change is seen where the eye already is. What an input changes
  appears at or next to the control that caused it; a prompt, a hint, a
  status or a press's feedback sits beside what it concerns. A change
  anywhere else is grouped with the main one or given motion or strong
  contrast, and two changes never compete at once: one goes unseen.
- **M-05** Nothing shifts when state changes. Room is kept for what comes and
  goes (a marker, a badge, a longer value), so becoming current, loading or
  failing never moves the things around it.
- **M-06** One way back, the same on every screen, and it is always there.
  Back goes one step, to the screen and the item that opened this one, with
  its scroll, focus and entries as they were; only when that item is gone or
  the list changed does it fall back to the screen's default. A flow of
  several steps can be left in one action without losing its work.
- **M-07** Confirm only what destroys: a deletion, or leaving with work or
  progress that would be lost. A confirm opens on the safe choice. Everything
  else is undone by going back. A change that can be undone is undone, not
  confirmed, and the undo is visible where the change was made. A confirm
  names the exact thing and what happens to it, and its buttons are named
  for their results ("Delete", "Keep"), never "Yes" and "No". A change whose
  effect is hard to judge before it is made (a display mode) shows a
  preview, or reverts by itself unless kept.
- **M-08** A screen has all its states before it ships: first visit, empty,
  loading, failed, locked, and each control at rest, current, pressed and
  disabled. A state the screen can never be in is written as "does not
  apply", with the reason, not left out. A failure says so and keeps what it
  can. Every state looks different from every other: two that share a look
  read as the wrong one. An empty state says it is empty, not loading or
  failed, says what will appear there, and offers the step that fills it.
- **M-34** An error is explained where it happens. It sits next to what
  caused it, says what went wrong in the person's words, never a code, and
  what to do next. What they entered stays. It is as loud as what it costs:
  a note for a warning, a stop only for what blocks. It never blames, and it
  never shows before they have finished.
- **M-40** A setting applies at once or on one confirm, never both on one
  screen. Either each change applies as it is made and shows its effect, or
  all apply on one confirm and back throws them away. A switch always
  applies at once. Picking a value never also acts or moves on.
- **M-41** An interruption matches its weight. Only what needs an answer to
  go on (a loss of work, a missing input) takes focus and blocks. A passive
  notice (an unlock, a save, news) never takes focus or swallows a press.
  Nothing that must be read or acted on disappears on a timer, and a notice
  the person did not cause says what it is about. A question never hides
  what it asks about.

## Reach

- **M-09** Every control can be reached and used with every input the product
  supports, in reading order, and is big enough for that input: the pack
  gives the size, and the project's rules state it as a number. The primary
  and the most used targets are the biggest and the nearest to where the hand
  already is; one that destroys never sits next to the primary. Sizes are set
  for the least able person the product is for, not the average one, and a
  hold, a chord, a drag or a fast double press always has a single-press
  way.
- **M-10** Focus is always visible to someone using keys or a pad, and never
  lands on something disabled.
- **M-11** Motion never blocks input: a press during a transition finishes it
  and acts. Motion can be turned off, and the screen still reads without it.
  A press during a change of screen acts only on the screen that remains;
  on the one being left it only finishes the change. Text that must be read
  holds still while it is read.
- **M-38** Every motion has a job: to explain a change (where a thing came
  from or went, what caused what) or to call for an action. Nothing moves
  while idle, since motion outpulls any still emphasis. What must not
  interrupt fades in without moving. Motion seen many times a session is the
  shortest and quietest. Nothing flashes more than three times a second, and
  flashes, shake and loud sounds can each be turned down.
- **M-43** What is dragged or placed shows its result before it lands. The
  held thing looks held, the result is previewed where it will go, it snaps
  to valid places and invalid ones are marked, and the same edit can be
  done without dragging (pick up, move, put down). What can be grabbed shows
  that it can.

## Reading

- **M-12** Text is legible: 4.5:1 against its ground,
  no smaller than the pack's minimum, and it fits at the smallest
  supported size without clipping. A disabled control's text is outside the
  ratio, as long as nothing needed is said only there. Over a ground that
  changes (a picture, a live scene, a see-through panel) it is checked
  against the worst that can show behind it, and gets a solid plate if that
  fails.
- **M-32** A state shown without words is seen. A mark that alone says a
  control is current, pressed or chosen (an outline, a fill) is 3:1 against
  what is next to it, and a change of state alters more than one thing:
  outline, face or text, not a fill alone.
- **M-13** Every colour has one meaning, and nothing is said by colour or by
  sound alone. An accent that marks where to act (the current item, the
  primary action, a link) has one meaning; the same accent used for a status
  as well has two. What a sound tells is also shown, and each sound can be
  turned down without losing what it said.
- **M-14** What a picture says is said another way too: a label, a name, a
  text alternative.
- **M-15** The same thing has the same name, look and place on every screen.
- **M-16** Copy is short, says what the control does, and has a maximum length
  in the spec. New words are drafts until the owner has read them. It uses
  the words of the people who use the product, never the build's, in one
  voice everywhere, errors included. A place is named for what is there, a
  plain noun; a command starts with the verb for its result, with a noun
  when the verb alone is unclear, never "OK"; one that asks for more before
  it acts ends in "…". The first word sets a label apart from its
  neighbours. Copy names the action, not the device ("click", "tap"), where
  more than one input works. An on/off label names what is on. When tone and
  clarity clash, clarity wins.

## Grouping

- **M-21** Space says what belongs together. Related things sit closer than
  unrelated ones, the space between groups is larger than the space inside
  one, and a heading sits closer to what it introduces than to what comes
  before it. A shared ground or frame, or a line joining them, groups more
  strongly than space; use one only where space is not enough.
- **M-22** What looks alike is read as alike. Things that do the same look the
  same, things that act differently look different, and each shape is the
  simplest one that says what it is. A control is known as one at rest, with
  no focus or hover, and nothing inert wears a control's shape. An item that
  opens more is marked apart from one that acts at once.
- **M-31** The screen balances as a whole. Each thing placed says what it
  balances against; size, darkness and decoration are spread so no side or
  corner pulls the eye unless the screen is for it.

## Choosing

- **M-23** Few choices at once. A screen shows the choices that matter now,
  the common few first, and the rest one plain step away. A long set is split
  into small groups with a name each. There is no fixed count: the test is
  that the choice is quick, not that a number stays under seven. Groups do
  not overlap, so each item has one home; what is put away is at most two
  levels deep and the way to it is named for what is behind it. A frequent
  action is never only in a menu.
- **M-24** Nothing has to be remembered. What a choice needs is on the screen
  where it is made: the options, the current values, the input that does
  each thing. A person recognises; they are never asked to recall. A number
  says what it counts, and against its goal where there is one ("2/3"). A
  setting shows its value beside it and its default, which is one step
  away. Options that look alike say how they differ. What is needed is never
  only in a tip.
- **M-25** The ends of a list are seen most. The first and last places carry
  what matters most; the middle holds what is looked for, not what should be
  found by chance.
- **M-26** Conventions first. A control works the way people already expect
  from the platform and from products like this one. The product breaks a
  convention only by an owner's decision that names it. A control is laid
  out like what it changes: up or right is more, it sits next to what it
  acts on, and things come in the order of the task.
- **M-42** A fast way for the practised. A frequent action has a quicker way
  (a shortcut, a remembered last choice) shown beside the slow way, which
  always works and is never in a newcomer's way. A shortcut follows the
  platform's conventions, one key never means two things on screens that
  look alike, and what a shortcut does can be undone.

## The journey

- **M-27** Progress shows. Wherever a goal takes more than one step, how far
  along it is and what is left are visible. Unfinished work looks unfinished
  and is picked up where it was left.
- **M-36** Where am I. Every screen shows its name, and one inside another
  shows where it sits. What leads to it marks it as current, and sibling
  screens are reached sideways, without going up and back down.
- **M-28** The peak and the end are designed. Each flow has a best moment and
  an ending, and both get the most care. A flow ends on an answer and the
  next step, never a dead end; a failure is short and leads straight back to
  trying.
- **M-29** The product carries the complexity. Every step a task does not
  need is taken out; what can have a sensible default has one, the value
  most people want, not the first in the list. Input is accepted in every
  form that plainly means the same thing, and what the product shows back is
  exact and reads one way only: digits with their unit, a month by its name.
- **M-30** Taught in use. People start without reading anything first. Each
  thing is taught when it is first needed, where it is used, and the lesson
  can be skipped, and found again where it applies.

## Honesty

- **M-20** Nothing is made up. A screen says only what the product has
  decided; every number, name, rule and claim on it comes from the owner, the
  product or the spec. What is not decided is listed in the spec as "not
  decided", with the question for the owner, and the screen goes without it.
  A clearly labelled placeholder may stand in a mockup or wireframe; it never
  ships as a fact. The same holds for the docs: a spec that says what the
  product does not do is wrong, and is fixed or flagged like a screen.
- **M-37** No tricks. The screen never steers someone against their own
  interest. Saying no is as easy to find, as large and as plainly worded as
  saying yes; an ask turned down does not come back unasked; nothing
  optional is chosen for them; leaving takes no more steps than joining;
  there is no made-up urgency; a cost or condition is never hidden.

## Building

- **M-17** Layout first, decoration second. Content is laid out and approved
  by itself; decoration goes in the room it leaves and never moves, narrows or
  pushes content. If none fits, the screen goes without. Decoration may
  cover a picture, never a word or the room a word may grow into, and it is
  fixed to what it belongs to, so it moves with it.
- **M-18** One system. A style exists in the theme or the kit before it is
  used on a screen; a one-off on a screen is a debt with a name.
- **M-19** The look belongs to the product. A change that is cleaner but less
  like the product is a regression.

## Where these come from

M-21 to M-30, and the last sentences of M-03, M-04 and M-09, put the laws
collected at https://lawsofux.com/ in this method's words. They are taken on
the strength of that research, not proven by a blind run of this method.
M-32 is WCAG 2.2's non-text contrast:
https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html, and the
three flashes a second in M-38 is its 2.3.1.

| Law | Principle |
|---|---|
| Aesthetic-Usability Effect, Cognitive Bias | `validation.md`, "A good look hides problems" |
| Choice Overload, Hick's Law, Chunking, Miller's Law, Cognitive Load, Pareto Principle | M-23 |
| Doherty Threshold | M-04 |
| Fitts's Law | M-09 |
| Flow, Occam's Razor, Parkinson's Law, Postel's Law, Tesler's Law | M-29, M-11 |
| Goal-Gradient Effect, Zeigarnik Effect | M-27 |
| Jakob's Law, Mental Model | M-26 |
| Law of Common Region, Law of Proximity, Law of Uniform Connectedness | M-21 |
| Law of Prägnanz, Law of Similarity | M-22 |
| Paradox of the Active User | M-30 |
| Peak-End Rule | M-28 |
| Selective Attention, Von Restorff Effect | M-03 |
| Serial Position Effect | M-25 |
| Working Memory | M-24 |

M-34 to M-43 and the sentences added to M-03, M-04, M-06 to M-09, M-11 to
M-13, M-16, M-22 to M-24, M-26, M-29, M-30 and M-33 come from the Nielsen
Norman Group's articles (https://www.nngroup.com/articles/), on the same
terms. M-04 takes their one second for a working sign over the Doherty
threshold's 0.4 s, since a sign that shows for less than that only flickers.

| Heuristic | Principle |
|---|---|
| Visibility of system status | M-04, M-08, M-27, M-39, M-41 |
| Match between the system and the real world | M-16, M-26 |
| User control and freedom | M-06, M-07, M-40 |
| Consistency and standards | M-15, M-18, M-26 |
| Error prevention | M-07, M-09, M-29, M-35 |
| Recognition rather than recall | M-24, M-36 |
| Flexibility and efficiency of use | M-42 |
| Aesthetic and minimalist design | M-03, M-17, M-22, M-23, M-38 |
| Help users recognise, diagnose and recover from errors | M-34 |
| Help and documentation | M-30 |

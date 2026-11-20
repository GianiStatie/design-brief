# Principles

What holds on any screen, on any platform. Each has an ID. A pack never restates
one: it names the ID and says how that platform does it, and what goes wrong
there. A project's own rules may tighten a principle, and an owner's decision
may break one; the decision then says which.

## One thing at a time

- **M-01** One current thing. Exactly one item is marked as current, whichever
  input was used last. Moving a pointer and then pressing a key never leaves
  two marks.
- **M-02** One primary action a screen. It is where the hand already is, and
  it is the default. A screen that needs two primaries is two screens. A
  screen with nothing to do has no primary, only the way back.
- **M-03** One loudest thing. With the eyes half shut, one element leads, and
  it is the one the screen is for. Decoration recedes; disabled things recede
  further.

## Answers

- **M-04** Every input gets an answer, at once, in the same place every time:
  move, confirm, back and error. No silent dead end.
- **M-05** Nothing shifts when state changes. Room is kept for what comes and
  goes (a marker, a badge, a longer value), so becoming current, loading or
  failing never moves the things around it.
- **M-06** One way back, the same on every screen, and it is always there.
- **M-07** Confirm only what destroys: a deletion, or leaving with work or
  progress that would be lost. A confirm opens on the safe choice. Everything
  else is undone by going back.
- **M-08** A screen has all its states before it ships: first visit, empty,
  loading, failed, locked, and each control at rest, current, pressed and
  disabled. A state the screen can never be in is written as "does not
  apply", with the reason, not left out. A failure says so and keeps what it
  can.

## Reach

- **M-09** Every control can be reached and used with every input the product
  supports, in reading order, and is big enough for that input: the pack
  gives the size, and the project's rules state it as a number.
- **M-10** Focus is always visible to someone using keys or a pad, and never
  lands on something disabled.
- **M-11** Motion never blocks input: a press during a transition finishes it
  and acts. Motion can be turned off, and the screen still reads without it.

## Reading

- **M-12** Text is legible: 4.5:1 against its ground, at most three sizes on a
  screen, no smaller than the pack's minimum, and it fits at the smallest
  supported size without clipping. A disabled control's text is outside the
  ratio, as long as nothing needed is said only there.
- **M-13** Every colour has one meaning, and nothing is said by colour alone.
  An accent that marks where to act (the current item, the primary action, a
  link) has one meaning; the same accent used for a status as well has two.
- **M-14** What a picture says is said another way too: a label, a name, a
  text alternative.
- **M-15** The same thing has the same name, look and place on every screen.
- **M-16** Copy is short, says what the control does, and has a maximum length
  in the spec. New words are drafts until the owner has read them.

## Honesty

- **M-20** Nothing is made up. A screen says only what the product has
  decided; every number, name, rule and claim on it comes from the owner, the
  product or the spec. What is not decided is listed in the spec as "not
  decided", with the question for the owner, and the screen goes without it.
  The same holds for the docs: a spec that says what the product does not do
  is wrong, and is fixed or flagged like a screen.

## Building

- **M-17** Layout first, decoration second. Content is laid out and approved
  by itself; decoration goes in the room it leaves and never moves, narrows or
  pushes content. If none fits, the screen goes without.
- **M-18** One system. A style exists in the theme or the kit before it is
  used on a screen; a one-off on a screen is a debt with a name.
- **M-19** The look belongs to the product. A change that is cleaner but less
  like the product is a regression.

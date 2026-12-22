# The system

The scale, the type and the palette a screen is built from. They are drafted
from the direction before the first screen, settled by the first finished
screen (`process.md` step 6), and written in the project's rules as numbers.
After that, a screen that needs a value they do not have changes them first
(M-18).

## Spacing

- **One base, and steps from it.** Pick the base from the medium: the grid
  of the art, a quarter of the body text's line. Each step is the one before
  doubled, or the two before added. Five to seven steps cover an interface.
- **A step has a job,** and the rules name it: inside a control, between
  related items, between groups, the screen's edge. A gap is chosen by its
  job, not by what looks right on the day.
- **Related things are closer than unrelated ones,** by a whole step. Two
  gaps one unit apart read as a mistake.
- **A measured offset is not a step.** Where the art decides (a frame's
  printed edge, a glyph's inked pixels), the value is a named constant that
  says what was measured.

## Type

- **Start with a small role-based type scale:** title, body and small print
  often suffice. Three sizes is a heuristic, not M-12's legibility requirement.
  Add a distinct size when hierarchy or content needs it, and compare at the
  target size. Keep an already approved scale fixed for unrelated work.
- **Sizes differ enough to be seen:** each at least a quarter larger than
  the one below, or the next whole multiple on a pixel grid.
- **One family for what is acted on.** A second is for display or for
  decoration, and the rules say where.
- **The smallest size is the pack's minimum or larger,** and is checked at
  the smallest supported screen. It is for stats, captions and hints, never
  the label of something acted on.
- **Copy that does not fit is shortened,** never set a size smaller; a size
  off the scale breaks it for every screen.
- **Room for translation.** If the product may be translated, a label's room
  is its longest translation, or one and a half times the source until there
  is one; short labels grow by more. In a right-to-left language, placement
  mirrors as a whole.

## Controls

- **A few tiers of emphasis:** primary, secondary and quiet, each drawn in
  every state. A control has one tier, and its state never changes it.

## Motion

- **Durations and curves are named values,** like colours, given in
  milliseconds in the rules: about 100 ms for a control's own answer, 200 to
  300 ms for a large change (a panel, a screen), 400 ms only for the
  largest moves. Entering takes a little longer than leaving; ease out on
  the way in, ease in on the way out, ease in-out for what moves while it
  stays on screen, never linear.

## Sound and haptics

- **Every sound and haptic has a job:** confirm, answer, error, reward or
  ambience. It is a named value in the rules with its length and strength.
- **Sound never carries meaning alone (M-13):** what it says is also on
  screen, and each sound, ambient layer and haptic can be turned down or off
  without losing it. Ambient and idle sound are layers with their own switch.

## Colour

- **Roles, then values.** Name what colour does before choosing any: the
  grounds, the text ink and its quieter form, one accent for where to act,
  one each for good, warning and bad, and the lines. A value belongs to one
  role (M-13). The quieter ink and the disabled strength are two roles, and
  the quieter one passes 4.5:1 (M-03).
- **The palette says what kind of product it is** before any word is read,
  so it comes from the brief's feel words and carries outside the product.
- **Every ink is checked on every ground it sits on** (`design-brief scan
  contrast`), and the pairs that pass are the ones the rules allow. Disabled
  text is its role, at the strength the pack gives.
- **Take values from the product:** its art, its logo, its world. A palette
  from a generator is a starting point to be replaced.
- **A new colour is a new role first.** If it has no job the others lack, it
  is one of the others.

## Checks

The rules give each of these as numbers, so a check can hold them: the
steps of the scale, the sizes of the type, each role's value and the pairs
allowed, and the durations and curves. `design-brief scan` reads contrast
and, where the pack has a reader, sizes and gaps from the project's own
files.

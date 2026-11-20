# The system

The scale, the type and the palette a screen is built from. They are made
once, from the direction, and written in the project's rules as numbers. A
screen that needs a value they do not have changes them first (M-18).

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

- **Three sizes at most on a screen (M-12),** each with a job: the title,
  the body, the small print. A fourth job is weight, colour or place, not
  another size.
- **Sizes differ enough to be seen:** each at least a quarter larger than
  the one below, or the next whole multiple on a pixel grid.
- **One family for what is acted on.** A second is for display or for
  decoration, and the rules say where.
- **The smallest size is the pack's minimum or larger,** and is checked at
  the smallest supported screen.

## Colour

- **Roles, then values.** Name what colour does before choosing any: the
  grounds, the text ink and its quieter form, one accent for where to act,
  one each for good, warning and bad, and the lines. A value belongs to one
  role (M-13).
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
allowed. `design-brief scan` reads contrast and, where the pack has a
reader, sizes and gaps from the project's own files.

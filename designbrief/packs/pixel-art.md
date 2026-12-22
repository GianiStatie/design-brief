# Pack: pixel-art

What pixel art asks of an interface, on any engine. Each line names the
principle it serves, or `platform-only` when it is about the medium and
nothing else. The project's own rules win.

## Rules

- **P-01** (platform-only) One pixel size. All art is drawn at one size, 1:1;
  a sprite or an icon scaled beside 1:1 art is a mixel, at 2× as much as at
  1.5×. Text follows P-04. Scale the whole canvas by whole numbers.
- **P-02** (platform-only) A preview of the game shrinks by a whole factor of
  its tile, so every tile stays whole. Render it at 1:1 first, then shrink
  by a factor that divides the tile; check that thin outlines survive (block
  mode or most-common-colour can drop a 1 px outline; nearest or area
  downsampling may keep it better).
- **P-03** (platform-only) Panel art is drawn at 1:1 or 9-sliced with tiling
  edges, never one image stretched to the panel. Art with transparent
  padding, a drop shadow or a slanted edge cannot be sliced: crop or redraw
  it, never make up for it with negative margins or offsets.
- **P-04** (M-12) Text is a pixel font on its own grid, at its native size or
  a whole multiple, placed on a solid plate where its worst-case contrast
  fails. An outline on a busy ground is not a measured contrast fix. The
  project's type roles name the sizes; a title at a multiple is a useful
  starting point, not the only allowed second size. Judge hierarchy and
  legibility at the target size, keeping the approved pixel grid.
- **P-05** (M-17) Align by ink, not by pen: glyphs carry side bearings, so
  measure the inked pixels. Columns share one inked left edge; nothing sits 1
  to 3 px off. A line has one baseline, set by the capitals' ink row, not
  each string's own ink top, or digits and capitals drift by a row.
- **P-06** (M-05) Centre a frame's content by the content alone, sides within
  1 px, with room kept for marks that come and go. A value that changes gets a
  slot as wide as its widest value.
- **P-07** (M-03, M-12) The current item leads; decoration recedes by a
  role-named strength checked against its ground. Locked text stays readable
  and visibly distinct from disabled; only nonessential disabled copy may go
  below 4.5:1. Strength is a set of contrast-tested roles in the rules, not
  fixed percentages.
- **P-08** (M-18) A ground repeats a tone already used as a ground on the
  screen; a tone that appears only in a detail never becomes one.
- **P-09** (M-19) Frames are made of the game's own materials, not a generic
  box system, rounded vector corners or smooth gradients.
- **P-10** (M-12) Text that is acted on is printed type on a flat ground;
  handwriting is for short notes and decoration.
- **P-11** (platform-only) Hand-made marks are drawn as strokes at two to four
  times their size and reduced, never plotted pixel by pixel.
- **P-12** (M-17) At least half of each decoration shows, and what it depicts
  still reads; a decoration with only a sliver in view is dropped.
- **P-13** (M-38) Moves land on whole pixels. Wobble and boil belong to
  decoration only. Nothing scales by a fraction in motion either: a hover or
  press pop moves or fades, or grows by a whole multiple.
- **P-14** (platform-only) A pixel font's grid is read from its outlines
  (units per em and the common coordinate step), not from its name: a font
  named for one size can be drawn on another.
- **P-15** (platform-only) A 1:1 frame with no slices is fitted by taking
  out repeated columns, and repeated rows in multiples of the dither's
  period so its pattern holds. When the repeats cannot give the cut, it
  fails rather than squashing.

## Mockups

- **P-20** (platform-only) Draw mockups in code, at the game's canvas, with
  its fonts, palette and art, so every round is reproducible.
- **P-21** (platform-only) Audit each render: content centred in its frame,
  nothing crossing the frame's ornaments, no column moving between states. A
  failed audit fails the render.
- **P-22** (platform-only) Show mockups at 2× and the squint as a blurred
  greyscale copy.

## Before showing a round

- [ ] One pixel size for all art; text only at the sizes the rules name; no
      fractional scaling (P-01, P-04)
- [ ] The audit passes: centring, ornaments, fixed columns (P-21)
- [ ] The squint: the current item leads; decoration recedes (P-07)
- [ ] Decoration only on an approved base, at least half of each in view (P-12)

## Sources

- One pixel size: https://saint11.art/blog/consistency/ and https://pixor.art/learn/mixels/

# Pack: web

How the principles are met in a web app, used on a phone and at a desk, and
what goes wrong there. Each line names the principle it serves, or
`platform-only` when it is about browsers and nothing else. The project's own
rules win.

## Rules

- **W-01** (M-02) On a phone the primary sits where the thumb reaches, at the
  bottom; a secondary sits beside it, quieter. Nothing to read sits under the
  hand that is acting.
- **W-02** (M-06) The browser's back is a way back too: it does what the
  on-screen one does, including asking first where that one asks.
- **W-03** (M-08) A request that fails says so on the screen and keeps what
  the user had typed or done. Loading has a state of its own that does not
  shift the layout when it ends.
- **W-04** (M-09) Tap targets are 44 CSS px or more each way. A surface the
  finger draws or drags on sets `touch-action: none`, so the page stays still.
  A control that looks smaller grows its target without moving its
  neighbours: a `::after` with `inset: min(0px, (100% - 44px) / 2)`, the
  control `position: relative`. Not on a control that clips its overflow, nor
  on an `<input>`, which has no pseudo-elements.
- **W-05** (M-10) Focus shows with `:focus-visible`, so it appears for keys
  and not for taps. `outline: none` without a replacement is a bug. A control
  that shows focus another way (a border's colour, a `box-shadow`) keeps
  `outline: 2px solid transparent`, so a forced-colours mode can still draw
  the ring. Enter does the primary thing.
- **W-06** (M-11) Honour `prefers-reduced-motion`: the moment still reads, it
  just does not move. Write motion as opt-in: the state change comes first
  and works still, and whatever moves or scales goes inside
  `@media (prefers-reduced-motion: no-preference)`. A `reduce` block that
  strips motion from a list of selectors misses every animation added after
  it. A fade of opacity or colour is not motion and stays outside.
- **W-07** (M-12) Text is sized in `rem` and survives 200% zoom. A box typed
  into uses 16px text or more, or iOS zooms the page on focus.
- **W-08** (M-13) Colours come from the theme's tokens, each named for its
  meaning; a raw colour value in a component is a one-off.
- **W-09** (M-14) A picture, icon or drawn tile has a text alternative
  (`alt`, `aria-label`), and a control is the element it behaves as (a button
  is a `<button>`). Listen to the screen with a screen reader once.
- **W-10** (M-18) A component comes from the kit, styled through its tokens
  and recipes; a hand-rolled copy of something the kit has is a one-off.
- **W-11** (platform-only) At 375×667 and 390×844 nothing is wider than the
  screen, and nothing sits under a bar fixed to the bottom.
- **W-12** (platform-only) The edges clear the notch and the home bar:
  `viewport-fit=cover` with `env(safe-area-inset-*)` padding.
- **W-13** (platform-only) Size full-height layouts with `dvh`, not `vh`: the
  browser's own bars come and go. The on-screen keyboard covers whatever is
  fixed to the bottom while a box has focus.
- **W-14** (platform-only) Saved to a phone's home screen, the page has no
  browser bar: no back button and no reload. Every screen needs its own way
  back, and a way to recover from a stale state.
- **W-15** (M-04) A hover style goes inside
  `@media (hover: hover) and (pointer: fine)`: `hover: hover` alone lets in
  touch devices that claim a hover, where a tap leaves it stuck. A press is
  answered with `:active`, when the finger lands. Where
  `-webkit-tap-highlight-color` is made transparent, every pressable control
  needs an `:active` state of its own, or a tap gets no answer at all.
- **W-16** (M-18) Easing curves and durations are theme tokens, like colours:
  an ease-out for what enters, leaves or answers a press, an ease-in-out for
  what moves while it stays on screen. Never `ease-in`, which starts slow and
  reads as lag; never `transition: all`. A transition between two states of
  the interface takes 300ms or less. A stylesheet with many unrelated
  durations is the sign that the tokens are missing.
- **W-17** (platform-only) Cut what sticks out with `overflow: clip`.
  `overflow: hidden` makes a scroll container of the element, which breaks
  `position: sticky` inside it and can bring a stray scrollbar; keep `hidden`
  and `auto` for what scrolls or is scrolled by a script.

## Seeing and using a screen

- **W-20** (platform-only) Screenshot at the two phone sizes and one desk
  size, the same state before and after.
- **W-21** (platform-only) A layout question is answered from the DOM (the
  element's box, the accessibility tree), not from pixels.
- **W-22** (platform-only) Using a screen is scripted where a browser can be
  driven: tab through every control, press each, and log what changed (the
  focused element, what appeared, what the request returned).
- **W-23** (platform-only) An emulated phone does not show the focus zoom, the
  home bar, the keyboard or how a thumb reaches. What depends on those is
  unverified until it is tried on a phone, and the report says so.
- **W-24** (M-12) The numbers are checked by arithmetic, not by eye:
  `design-brief scan css` on each stylesheet, and `scan page` at the three
  sizes where a browser can be driven. Tap targets are judged at phone
  widths, and a link inside a line of text is left out. A line marked `?` was
  not judged (a colour set in another file, text over a picture): look at
  those. The stylesheet pass also reads how the file is typed: a `:hover`
  outside its query (W-15), motion outside `no-preference` (W-06),
  `outline: none` (W-05), `transition: all` and `ease-in` (W-16), text in
  `px` (W-07), a tap highlight taken off with no `:active` (W-15). Where the
  project's own rule differs, a comment in or just above the rule,
  `/* design-brief: allow W-07 — the reason */`, takes the finding off; the
  reason is required. The stylesheet pass reads what was typed, not what the
  browser paints, so neither pass replaces the checklist.

## Before a screen ships

- [ ] Both phone sizes: nothing too wide, nothing under the bottom bar (W-11)
- [ ] One primary at the bottom; targets 44px or more (W-01, W-04)
- [ ] Typed-in boxes at 16px or more (W-07)
- [ ] Safe areas clear (W-12)
- [ ] Tab shows focus, and no `outline: none`; Enter does the primary thing (W-05)
- [ ] Reduced motion still reads, and what moves is inside `no-preference` (W-06)
- [ ] Every control answers a press; hover only where a mouse is (W-15)
- [ ] No duration or curve outside the theme's tokens (W-16)
- [ ] Every picture has a text alternative (W-09)
- [ ] A failed request says so and keeps what it can (W-03)
- [ ] `design-brief scan css` passes; `scan page` at 375, 390, 1280 where a browser serves (W-24)
- [ ] The browser's back does what the screen's does (W-02)

## Sources

- Opt-in motion, the hover query, press feedback, the transparent outline,
  motion tokens, `overflow: clip` and the hit area larger than the visual:
  good-css, a list of CSS techniques with their conditions and browser
  support (https://good-css.com/). Read its entry before writing one of these
  for the first time.

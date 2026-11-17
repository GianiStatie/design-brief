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
- **W-05** (M-10) Focus shows with `:focus-visible`, so it appears for keys
  and not for taps. `outline: none` without a replacement is a bug. Enter does
  the primary thing.
- **W-06** (M-11) Honour `prefers-reduced-motion`: the moment still reads, it
  just does not move.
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
  those. The stylesheet pass reads what was typed, not what the browser
  paints, so neither pass replaces the checklist.

## Before a screen ships

- [ ] Both phone sizes: nothing too wide, nothing under the bottom bar (W-11)
- [ ] One primary at the bottom; targets 44px or more (W-01, W-04)
- [ ] Typed-in boxes at 16px or more (W-07)
- [ ] Safe areas clear (W-12)
- [ ] Tab shows focus; Enter does the primary thing (W-05)
- [ ] Reduced motion still reads (W-06)
- [ ] Every picture has a text alternative (W-09)
- [ ] A failed request says so and keeps what it can (W-03)
- [ ] `design-brief scan css` passes; `scan page` at 375, 390, 1280 where a browser serves (W-24)
- [ ] The browser's back does what the screen's does (W-02)

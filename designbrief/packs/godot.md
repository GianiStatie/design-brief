# Pack: godot

How the principles are met in a Godot 4 project, and what goes wrong there.
Each line names the principle it serves, or `platform-only` when it is about
the engine and nothing else. The project's own rules and style guide win.

## Rules

- **G-01** (M-01) Hover and focus are two states in the engine, so a mouse and
  a pad can mark two controls at once. Track the input used last and draw one
  highlight from it.
- **G-02** (M-10) Call `grab_focus()` on the primary when a screen opens, with
  a named fallback when it is unavailable. Wire `focus_neighbor_*` where
  reading order and the tree's order differ, and set `focus_mode` to none on
  what must never take focus.
- **G-03** (M-10) Give every control type in use a `focus` style of its own. A
  type without one falls back to the project theme, then to the engine's
  default box, which is where a stray outline usually comes from.
- **G-04** (M-05) A Button draws its state style, then its focus style, then
  its text: an opaque focus texture hides the label. Make the focus style an
  overlay, or the state style itself.
- **G-05** (M-06) The way back is the `ui_cancel` action, bound for keys, the
  pad and the mouse, with a visible control for touch.
- **G-06** (M-09) Sizes are in canvas pixels, at the project's base resolution
  and stretch mode, not screen pixels. Decide target sizes at that canvas, for
  the pad and the pointer both.
- **G-07** (M-11) A tween that is running when a press arrives is finished at
  once, then the press acts. The reduce-motion switch is a setting the game
  owns; the engine does not read the system's.
- **G-08** (M-14) There is no screen reader to rely on in practice: pair every
  icon with a word, and show a legend of the device's own glyphs for the
  actions on screen.
- **G-09** (M-17) Lay out with containers and theme constants: one margin
  container at the screen edge, one spacing scale. No negative margins,
  hand-tuned offsets or spacers sized by eye.
- **G-10** (M-18) Change the theme before the scene: a missing style is a new
  role-named type variation, a new colour a new palette role first.
  `theme_override_*` in a scene is for a true one-off; count them in a test
  whose baseline only goes down.
- **G-11** (platform-only) A `StyleBoxTexture` with no 9-slice margins is
  drawn as one image at the panel's size, which stretches it by a fraction.
  Set the margins, or draw it at 1:1.
- **G-12** (platform-only) Unique names (`%Name`) survive a restructure; node
  paths do not. Before moving a screen's nodes, search its parents, its
  signals' connections and the tests for paths into it.
- **G-13** (platform-only) Generated art is changed in its generator and
  re-imported headless (`--headless --import`), never edited as output.
- **G-14** (platform-only) A theme that code rewrites at runtime is shared by
  every user of that resource. A test that inspects one loads a fresh copy
  (`ResourceLoader.CACHE_MODE_IGNORE`) or duplicates it.

## Seeing and using a screen

- **G-20** (platform-only) A layout question is answered with a node dump
  (each visible control's rect), not with pixels.
- **G-21** (platform-only) Using a screen is scripted: a tool script opens the
  scene, sends `ui_down` through every control and back, hovers each one, and
  logs what each input changed (focus owner, visible nodes, styles), with one
  contact sheet of the states. Its log, before and after, is the evidence a
  report carries.
- **G-22** (platform-only) One screen is rendered without playing to it by
  instancing its scene on a `CanvasLayer` above the running game.
- **G-23** (platform-only) In a background or hidden-window run no frames are
  drawn, so a `SubViewport` can come out black in a screenshot: call
  `RenderingServer.force_draw()` a few times first.
- **G-24** (platform-only) Judge legibility with the game's own post-process
  on (a CRT filter, a palette shader), at the window size players use.
- **G-25** (platform-only) Under the compatibility renderer, check any
  `CanvasGroup` fade against a real render before relying on it; layers that
  must fade as one may need pre-blending over a known ground.

## Before a screen ships

- [ ] Opens with the primary focused; never focus on a disabled control (G-02)
- [ ] Mouse, then key: one highlight each time (G-01)
- [ ] No engine-default focus box anywhere (G-03)
- [ ] `ui_cancel` goes back from every control (G-05)
- [ ] No new `theme_override_*`; no hand-tuned offset (G-09, G-10)
- [ ] The scripted walk's log, before and after, is in the report (G-21)

## Sources

- Whole-number scaling and stretch modes: the engine's docs,
  `tutorials/rendering/multiple_resolutions`
  (https://docs.godotengine.org/en/stable/tutorials/rendering/multiple_resolutions.html)
- Focus and keyboard or pad navigation: `tutorials/ui/gui_navigation`

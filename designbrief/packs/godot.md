# Pack: godot

How the principles are met in a Godot 4 project, and what goes wrong there.
Each line names the principle it serves, or `platform-only` when it is about
the engine and nothing else. The project's own rules and style guide win.

## Rules

- **G-01** (M-01) Hover and focus are two states in the engine, so a mouse and
  a pad can mark two controls at once. Track the input used last and draw one
  highlight from it. Count only deliberate input as a switch: a pointer moved
  several pixels, a click or a touch, a stick past its dead zone; never a
  button's release or a resting stick. Hover never calls `grab_focus()` or
  `release_focus()`: only the `ui_*` actions and clicks move focus.
- **G-02** (M-10) Call `grab_focus()` on the primary when a screen opens, with
  a named fallback when it is unavailable. Wire `focus_neighbor_*` where
  reading order and the tree's order differ, and set `focus_mode` to none on
  what must never take focus. `disabled` alone leaves a control in the focus
  chain: a locked row also gets `focus_mode` none, and `FOCUS_ALL` back when
  enabled. `grab_focus()` succeeds inside a hidden parent and the control
  stays the focus owner, so a screen built hidden takes focus when it opens
  (`is_visible_in_tree()`), and a "focus the default unless something has
  focus" check counts only a visible owner. Sliders and checkboxes get their
  focus mode set explicitly, and a full-screen modal's root takes focus so
  it leaves the controls behind.
- **G-03** (M-10) Give every control type in use a `focus` style of its own. A
  type without one falls back to the project theme, then to the engine's
  default box, which is where a stray outline usually comes from. Where hover
  is drawn through a style of its own, every type needs that one too, or the
  pointer looks dead while the keys work.
- **G-04** (M-10) A Button draws its state style, then its focus style, then
  its text: an opaque focus texture hides the label. Make the focus style an
  overlay, or the state style itself.
- **G-05** (M-06) The way back is the `ui_cancel` action for keys and the pad,
  handled on every screen, sheets and overlays included. A pointer has no
  button for it: the mouse and touch get a visible control.
- **G-06** (M-09) Sizes are in canvas pixels, at the project's base resolution
  and stretch mode, not screen pixels. Decide target sizes at that canvas and
  write them in the project's rules. As a start, to be overruled by the
  project: a touch target is 9 mm on the smallest supported screen, worked
  back to canvas pixels; a pointer target is as tall as a line of body text
  and its padding; text is at least 1/40 of the canvas height where it is
  read from a couch and 1/60 at a desk.
- **G-07** (M-11) A tween that is running when a press arrives is finished at
  once, then the press acts. The reduce-motion switch is a setting the game
  owns; the engine does not read the system's. The system's durations live
  as named constants, and its curves map onto `Tween` by setting both the
  transition and the ease: `set_trans(Tween.TRANS_CUBIC)` with
  `set_ease(Tween.EASE_OUT)` in, `EASE_IN` out, and an ease-in-out
  transition for moving in place; never `TRANS_LINEAR` for a move.
- **G-08** (M-14) Pair every icon with a word, on the control or in a legend
  on screen with it, and show the glyphs of the device used last for the
  actions on screen. Godot 4.5+ exposes native accessibility (`Control`'s
  `accessibility_name`, `accessibility_description`, `accessibility_live` and
  the `FOCUS_ACCESSIBILITY` mode, experimental on desktop): name controls,
  announce changes that matter, and test with a real screen reader; a tool
  whose controls are icons alone names each one where the pointer or focus
  is.
- **G-09** (M-17) Lay out with containers and theme constants: one margin
  container at the screen edge, one spacing scale. No negative margins,
  hand-tuned offsets or spacers sized by eye. An offset measured from the art
  (its inked pixels, a frame's printed edge) is allowed as a named constant
  that says what was measured.
- **G-10** (M-18) Change the theme before the scene: a missing style is a new
  role-named type variation, a new colour a new palette role first.
  `theme_override_*` in a scene is for a true one-off; count them in a test
  whose baseline only goes down.
- **G-11** (platform-only) A `StyleBoxTexture` with no 9-slice margins is
  drawn as one image at the panel's size, which stretches it by a fraction.
  Set the margins, or draw it at 1:1. `texture_margin_*` keeps that many
  pixels of the source, so transparent padding in the art stays as a gap and
  content spills past the drawn frame: crop it, or inset the content by it.
  Tile the middle (`axis_stretch` `TILE`); `TILE_FIT` and `STRETCH` scale by
  fractions. A `Panel` does not size to its children; a `PanelContainer`
  does.
- **G-12** (platform-only) Unique names (`%Name`) survive a restructure; node
  paths do not. Before moving a screen's nodes, search its parents, its
  signals' connections and the tests for paths into it.
- **G-13** (platform-only) Generated art is changed in its generator and
  re-imported headless (`--headless --import`), never edited as output.
- **G-14** (platform-only) A theme that code rewrites at runtime is shared by
  every user of that resource. A test that inspects one loads a fresh copy
  (`ResourceLoader.CACHE_MODE_IGNORE`) or duplicates it. The same holds for a
  scene's sub-resources (a material, a `StyleBox`, a gradient): one object
  for every instance, so a widget that writes into one at runtime marks it
  `resource_local_to_scene` or duplicates it.
- **G-15** (platform-only) For pixel art set the project's default texture
  filter to Nearest (Godot 4 defaults to Linear, and SubViewports default to
  Linear too), stretch the window by whole numbers (`scale_mode` integer),
  and import pixel fonts with no antialiasing and no subpixel positioning.
  Check `.import` files and each SubViewport as well.
- **G-16** (M-08) A layer that is not a screen of its own still has a spec: a
  HUD, on-screen controls, a sheet over the game, a first-time guide. Its
  states are the game states it shows through (playing, paused, won, lost).
- **G-17** (M-12) A theme item no type in the chain sets falls back to the
  engine's default, not to a sibling state. Set all six of a Button's
  `font_*_color` on the base type, test that each type resolves them from the
  theme, and check each against its own state's face, not only the resting
  one.
- **G-18** (M-18) A Button's `font_*_color` does not reach a child `Label`,
  and `modulate` can only darken. A row whose text is a child Label switches
  it to a named Label variation per state (locked, disabled).
- **G-19** (M-09) Pad buttons never repeat, and key repeat runs at the
  system's rate. The game owns a held direction's repeat: one timer reading
  the action's state for keys and pad alike, a first delay, a ramp to a top
  speed, and a stop at a list's ends with no wrap while held.
- **G-26** (platform-only) In `_input` and `_unhandled_input`,
  `event.position` is in viewport space and a control's offsets in its
  parent's. A widened hit area is derived from the control at click time
  (`get_global_transform_with_canvas()`, `make_input_local()`), never a
  constant.
- **G-27** (M-04) A `top_level` control ignores its parent's `z_index`, so an
  overlay inside a raised screen draws underneath while `visible` and focus
  look right. Give it its own z or a `CanvasLayer`, and check a modal by its
  pixels or its absolute z, not by `visible`.
- **G-28** (M-10) A `ScrollContainer` clips its children, so an edge row's
  focus border is cut. Inset the scrolled content by the border's width.
- **G-29** (M-12) For pixel text, `get_string_size()`, `TextServer` glyph
  boxes and a centred Label measure advances or padded boxes, about a pixel
  off the ink. Read ink bounds from the glyph bitmaps in the font's cache,
  which works headless. A bitmap font takes the theme's `font_color` tint
  only when its glyphs sit in alpha with RGB at one.

## Seeing and using a screen

- **G-20** (platform-only) A layout question is answered with a node dump
  (each visible control's rect), not with pixels.
- **G-21** (platform-only) Using a screen is scripted: a tool script opens the
  scene, sends `ui_down` through every control and back, hovers each one, and
  logs what each input changed (focus owner, visible nodes, styles), with one
  contact sheet of the states. Its before/after logs are evidence when the
  change-size table requires interaction checks; copy/colour-only small fixes
  use inspection instead (`process.md` § Change sizes).
- **G-22** (platform-only) One screen is rendered without playing to it by
  instancing its scene on a `CanvasLayer` above the running game.
- **G-23** (platform-only) Under `--headless` Godot draws with a dummy
  renderer, so screenshots come out blank and `force_draw()` cannot fix them.
  Use headless for node-tree and layout checks; take a screenshot with a real
  rendering driver and window (a display or a virtual framebuffer).
- **G-24** (platform-only) Judge legibility with the game's own post-process
  on (a CRT filter, a palette shader), at the window size players use.
- **G-25** (platform-only) Under the compatibility renderer, check any
  `CanvasGroup` fade against a real render before relying on it; layers that
  must fade as one may need pre-blending over a known ground.
- **G-30** (platform-only) When a real window is available, a UI render can
  be built in a `SubViewport` at the canvas size with
  `snap_2d_transforms_to_pixel`, `snap_2d_vertices_to_pixel` and nearest
  filtering, then read back after a few frames. Without a rendering driver
  (headless), do not attempt pixel captures.
- **G-31** (platform-only) A `SubViewport` preview in a keep-aspect
  `TextureRect` can stay black on first open: give the rect the viewport's
  exact aspect with `STRETCH_SCALE`, or `queue_redraw()` it after the content
  changes.
- **G-32** (M-06) A screen keeps the control that opened the next one and
  calls `grab_focus()` on it when back returns, falling back to the primary
  when that control is gone, hidden or disabled. G-02's primary is for a
  screen opened fresh.
- **G-33** (M-24) `tooltip_text` shows on pointer hover only. What a pad or
  key user needs from it goes in a description area tied to the focused
  control, and nothing needed lives only in a tooltip.

`design-brief scan godot` reads the themes, scenes and project file with no
engine: text colours against a ground, font sizes, override counts, negative
spacing and, with `--pixel`, fractional scales and the stretch mode.

## Before a screen ships

- [ ] Opens with the primary focused; never focus on a disabled control (G-02)
- [ ] Back lands on the control that opened the screen (G-32)
- [ ] Mouse, then key: one highlight each time; hover never moves focus
      (G-01)
- [ ] Every state's text colour set in the theme and readable on its own
      face (G-17)
- [ ] Holding a direction repeats, for keys and pad alike (G-19)
- [ ] No engine-default focus box anywhere (G-03)
- [ ] `ui_cancel` goes back from every control, and a pointer has a visible
      way back (G-05)
- [ ] No new `theme_override_*`; no hand-tuned offset (G-09, G-10)
- [ ] Required interaction evidence is in the report, sized to the change (G-21)

## Sources

- Whole-number scaling and stretch modes: the engine's docs,
  `tutorials/rendering/multiple_resolutions`
  (https://docs.godotengine.org/en/stable/tutorials/rendering/multiple_resolutions.html)
- Focus and keyboard or pad navigation: `tutorials/ui/gui_navigation`

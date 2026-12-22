# design-brief

A way to design an interface with an agent, kept in one place and carried
between projects: a method, platform packs, and the bookkeeping that makes a
design session leave something behind.

It is a CLI, and one MCP server per repo. It runs no model of its own, and it
never commits. The core is standard library only, Python 3.9+.

```bash
design-brief init --packs web
design-brief context "the bottom bar on the home screen"
design-brief check
```

## Three layers

| Layer | Holds | Lives in | Owned by |
|---|---|---|---|
| **Method** | How to design with an owner: direction before rules, change sizes, rounds, the feedback loop, tearing down a reference, validation. The principles (`M-NN`) any screen answers to | `designbrief/method/` | The kernel |
| **Packs** | How a platform or medium meets the principles, and what goes wrong there: `godot`, `web`, `pixel-art` | `designbrief/packs/` | The kernel |
| **Project** | The compass, the brief and ranked pillars, the rules, screen specs, reference cards, the feedback log | The project's own docs | The project |

A project picks its packs: a pixel-art game made in Godot takes `godot` and
`pixel-art`; a web app takes `web`.

A principle is written once, in the method. A pack never restates it: each
pack rule names the principle it serves, `(M-10)`, or says `(platform-only)`,
and adds only what that platform does about it. `check --kernel` fails a pack
rule that names no principle, or that repeats one word for word.

## In a project

`init` writes, and `upgrade` refreshes, the files the kernel owns:

| Path | What |
|---|---|
| `.design-brief/method/*.md` | the method, as text an agent reads |
| `.design-brief/packs/<pack>.md` | the packs the project chose |
| `.claude/skills/ui-design/`, `.claude/skills/design-reference/` | the two skills |
| `.design-brief/manifest.json` | what was written, so a local edit and an upgrade can be told apart |

`init` also writes the settings, `.design-brief/config.json` (the packs, and
where the project keeps each design doc), and a starting file for each design
doc the project does not have. Those are the project's from then on: nothing
here writes over them. A project with docs already points the settings at
them.

A kernel file edited in a project is left alone and reported: the edit is
either a rule for the project's own docs or a lesson for the kernel.
Everything is committed with the project, so an upgrade is a diff to review.

## Commands

| Command | What it does |
|---|---|
| `init [--packs a,b] [--design-dir D] [--docs-root D]` | set a project up, or add a pack |
| `upgrade [--check] [--force]` | refresh kernel files and version metadata; `--check` writes nothing; an older executable is refused, even with `--force` |
| `context "<task>"` | the pillars and the compass test, then the rules, specs, cards, method and pack sections the task touches, as a read plan |
| `library "<problem>" [--html meta/references/round-1.html]` | scoped visual patterns and images, candidates, rejected treatments and revalidation gaps; optional self-contained visual pack |
| `record-pattern <card.md> --data <input.json>` | append a versioned pattern to an existing reference card and freeze image/dependency hashes; schema in `method/reuse.md` |
| `affected <changed-path> ...` | references and consuming screens to revalidate after a shared change |
| `remark --title T --kind K [--quote Q \| --tag C-…] [--landed L]` | log an owner remark: the capture entry and the feedback-log row |
| `card --source S --idea I …` | a reference card with the next number, and its index row |
| `screen "<name>"` | a screen spec from the template, and its row on the screen map |
| `scan contrast A B` | the contrast ratio of color A laid over color B, with the text, large-text and AAA verdicts |
| `scan css <file.css>…` | every color/background pair each file states, against 4.5:1 and 3:1, and how the file is typed against the web pack: hover and motion inside their queries, the outline, `transition: all` and `ease-in`, text in px, a tap highlight taken off with no press state; exit 1 on a finding |
| `scan page <url\|file> [--widths 375,390,1280] [--channel chrome]` | a page in a browser: sideways scroll, tap targets, contrast, names, at each width; exit 1 on a finding; needs `design-brief[browser]` |
| `scan godot [dir] [--ground C…] [--font-sizes 8,16,32] [--pixel] [--max-overrides N]` | a Godot project's themes, scenes and project file, read as text with no engine: text colours against each ground, font sizes, override counts, negative spacing, and with `--pixel` fractional scales and the stretch mode; exit 1 on a finding |
| `check [--kernel]` | is the bookkeeping still true? |
| `learn --layer method\|<pack> "<lesson>"` | send a lesson to the kernel's inbox |
| `inbox` | the lessons waiting in the kernel |
| `serve` / `connect` | the MCP server over stdio, and how to register it |

`check` fails when kernel versions or files differ or a file was edited, a reference card
lacks a field or a section or its index row, a second-hand reference is
marked `take` or `adapt`, a screen spec is off the screen map or has no
States section (a heading, or a line that opens with it in bold), a spec's
Record has a line with nothing on it (a line that says "not done:" is listed
with a `?` and does not fail), a screen is done (in its spec's `**Status:**`
line or on its row of the screen map) while its Record does not say the owner
has used it or its "Done when" is absent, empty or has a line not ticked, the spec and the map name
two statuses, a row of the map is past proposed and links no spec (a started
spec with no "Done when" lines is listed with a `?`), a capture entry tagged `ui` has no feedback-log row saying where it
landed, or a skill carries a capture tag: a skill says what to do now, and
the log keeps why.

The server offers the same as tools: `design_context`, `design_check`,
`design_remark`, `design_card`, `design_screen`, `design_learn`,
`design_scan`, `design_upgrade_check`, `design_library`, `design_record_pattern`,
`design_affected`. Needs `design-brief[mcp]`.

`scan` prints a finding as `- ` and what it could not judge as `? `: a color
set in another file, a color format it does not read, text over a picture.
It reads hex, `rgb()`, `hsl()` and the basic color names. A finding about how
a stylesheet is typed names its line and the pack rule it is held to; where
the project's own rule differs, a comment in or just above the rule,
`/* design-brief: allow W-07 — the reason */`, takes that one off, and a
comment with no reason does not. `scan contrast` and
`scan css` are standard library alone. `scan page` needs
`design-brief[browser]`, which installs the free playwright package, and a
Chrome on the machine; without one, `playwright install chromium` downloads a
browser to drive. Nothing in it is paid or needs an account, and
`pip download playwright` keeps a copy of the package.

Each problem ends with what to do about it, and the kernel's tests break a
sound project once for every check, so a check that could not fail does not
ship.

A project can ask more of its screen specs: `"spec_sections": ["Input",
"Not decided"]` in `.design-brief/config.json` makes `check` fail a spec
without those sections.

## A compact working brief

Start a change with six items in its existing spec or Record: objective,
accessible reference and approval scope, fixed constraints, open choices,
visual hypothesis, required evidence. The skill is the entry point; load
method sections only as the decision needs them. Small copy/colour fixes use
inspection and focused checks, not a full interaction tour. Compare unresolved
choices while keeping approved type and palette fixed.

The protected accessibility, functional and honesty outcomes are separated from
design heuristics. A fourth type size is not itself an accessibility failure;
an arbitrary count of changed dimensions does not make a mockup useful.
Subjective remarks get a hypothesis and a discriminating visual comparison;
only agreed observable invariants become automated regression checks.

These workflow changes are assumptions, not proof of better designs. The
repeatable old/revised-brief comparison and blind-rating protocol are in
`designbrief/method/evaluation.md`; cases live beside the UI skill in `evals/`.
Tooling unit tests do not rate design quality.

## Reusing visual evidence

The reference cards also hold versioned `design-pattern` blocks. `context` returns
a compact pack by problem and applicability; `library --html` embeds matching
images in a portable visual sheet. Image approval and pattern approval have
independent scopes. Missing/changed evidence and shared dependencies are flagged,
not silently accepted. `check` validates structure, not the truth of a taste claim.
Read `designbrief/method/reuse.md` for the schema and the capture/reuse/compare loop.
The first version uses explicit tags and lexical matching, not semantic search.
Its benefit to visual quality and correction effort remains unproven.

## Carrying a lesson back

What one project learns, the next should start with. `learn` writes a lesson
to this repository's `inbox/`, uncommitted, with a hash in place of the
project's name. The kernel is written as if public, so `learn` refuses a
lesson that has a path, a link, a tag or the project's name in it.

A lesson joins the method or a pack when a second project sends the same
one, or when the kernel's owner approves it: an edit here, a version bump,
and each project picks it up with `upgrade`. See [inbox/README.md](inbox/README.md).

The kernel's checkout is found from an editable install, or from
`DESIGN_BRIEF_HOME`. Without one, a lesson waits in the project's
`.design-brief/outbox/`.

## Install

```bash
uv tool install --editable "/path/to/design-brief[mcp]"
```

Editable, so `learn` can find the inbox and an edit to the method is live.

## With repo-brief

design-brief leans on two conventions [repo-brief](https://github.com/GianiStatie/repo-brief)
sets and does not need it installed: the capture file
(`docs/meta/capture/YYYY-MM-DD.md`, entries headed `## C-YYYY-MM-DD-NN — …`)
and wikilinks from the docs root. Where repo-brief's `document` skill has
already written a capture entry, pass its tag to `remark`.

## Tests

```bash
python -m unittest discover -s tests -t .
```

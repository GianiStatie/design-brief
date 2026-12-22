---
name: ui-design
description: Use when designing, changing or reviewing an interface, including screens, menus, HUDs, components, themes, copy, flow, or owner remarks about look and feel. Builds a compact working brief, sizes the evidence to the change, compares unresolved visual choices and lands feedback. Use design-reference first for inspiration from another product; a project's own UI skill adds its specifics.
---

# UI design

The owner sets direction and judges taste. Diagnose, build and verify before
showing work. Start with the task, not the entire method.

## Start here

1. Run `design-brief context "<task>"`; read the relevant project rules and
   screen spec. Use `.design-brief/config.json` to find them if retrieval fails.
   Open the relevant images in its visual reference pack; use `design-brief
   library "<problem>" --html meta/references/round-1.html` for a visual sheet.
   Approved scopes are fixed; candidates, rejections and stale evidence are labelled.
   Project docs own product choices. Kernel method, packs and this skill are
   updated upstream and installed with `upgrade`, not edited in a project.
2. Put six short items in the existing spec or Record: **objective, reference,
   fixed constraints, open choices, visual hypothesis, required evidence**.
   Link the reference's approval scope and source revision. Missing images
   must be recovered or named as a gap; the current build is not automatically
   an approved visual target (`method/process.md` § Working brief).
3. Inspect the screen, list the relevant differences and size the largest one
   being fixed. Use the project's size table or the one below. Do not silently
   expand a local task into a redesign.

| Size | Evidence |
|---|---|
| Small copy/colour within existing rules | Inspect result, focused checks, one Record line; no full walk or frame pair |
| Small input/state/focus fix | Also exercise affected behavior before/after |
| Medium layout/flow on one screen | Updated spec, before/after interaction evidence and full-frame pair |
| Large screen/pattern/shared-look decision | Relevant process steps, meaningful alternatives and owner review stop |

## Work the question

- Write observable Done when criteria before building. Retrieve only the
  method sections and pack rules needed for the current decision.
- For "it's off", state the suspected cause and compare alternatives that
  distinguish it. Keep settled type, palette and other choices fixed. Explore
  two or three meaningful options, not an arbitrary amount of divergence.
  Ambiguous amounts benefit from a range; an exact requested value can go
  straight to before/after (`method/process.md` § Rounds).
- Build in the shared theme/kit, content before decoration. Do not invent
  product facts; labelled placeholders are only for exploration (M-20).
- Reuse the retrieved patterns and their implementations. Before presenting,
  compare against their images and record reused IDs, intentional deviations,
  unresolved choices and contradictions. Follow `method/reuse.md` to capture
  scoped approvals or candidates in existing cards; use `design-brief affected
  <paths>` after shared changes to identify references and consumers to revalidate.
- Check function with focused checks and changed interactions. Check appearance
  on full running-product frames at the same state and size with default layers.
  Inspect the whole composition before reporting; a node dump cannot certify it.
- Accessibility, functional and honesty outcomes are hard requirements
  (`method/principles.md` § The floor). Type-size counts and layout recipes are
  advice. Automate agreed observable invariants, not every subjective remark.
  See a new check fail on a relevant defect; never weaken checks to pass.
- At a stop, state the question, recommendation and ranked remaining findings;
  show labelled comparisons with paths and a run command. Mockups explore,
  they do not approve a shipped look. Owner approval after use closes a screen,
  together with checked criteria and no floor failure; edits reopen it.
- Land remarks using `method/feedback.md`, update spec/Record and run
  `design-brief check`. Record gaps honestly. Never substitute a passing check
  or an agent stand-in for visual judgment, owner approval or human testing.

## Read only when needed

| Situation | Section |
|---|---|
| No direction; new screen or pattern | `method/process.md`: Direction before rules, The steps |
| Missing criteria, completion or shared dependency | `method/process.md`: A screen's status |
| Repeated visual correction | `method/process.md`: Rounds |
| Choosing evidence or reporting findings | `method/validation.md`: table, The checklist, Findings |
| Cannot inspect a render | `method/validation.md`: When the agent cannot judge an image |
| New theme/system | `method/system.md` |
| Reuse, capture or revalidate a visual pattern | `method/reuse.md` |
| Owner names a product | `design-reference` skill; `method/references.md` |
| Capturing feedback | `method/feedback.md` |
| Testing whether the method helps | `method/evaluation.md` |

Use `design-brief screen "<name>"` for a new spec and `design-brief scan` for
the arithmetic checks relevant to the platform. A portable lesson goes upstream
with `design-brief learn`; describe the behavior without private project details.

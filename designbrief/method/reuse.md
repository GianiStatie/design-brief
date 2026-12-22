# Reuse from visual evidence

A design starts from relevant accumulated evidence. A source image, an approval
and an extracted relationship are different claims. Keep them together without
turning one into the others. This workflow is an assumption to evaluate through
live reuse and correction effort, not proven improvement in visual quality.

## Before designing

`design-brief context "<problem>"` includes a compact pattern pack. Use
`design-brief library "<problem>" --html meta/references/round-1.html` for a
self-contained visual sheet. Open its images, not just its text. Search by the
job and content structure (grouped controls, dense attributes, list/detail),
not only the screen name. Retrieval matches explicit problem words, tags and
applicability; it has no model or semantic embeddings. Add useful synonyms to
cards instead of claiming retrieval understands an unseen concept.

Prefer relevant, current approved scopes. Candidates can suggest a comparison;
external examples supply inspiration; rejections say what to avoid and why.
Missing matches and stale evidence are gaps. Read existing source cards when
the structured library has a gap; do not silently invent a reference.

Put the selected IDs and fixed/open choices in the existing working brief.
Reuse the named shared implementation before creating another component. No
extra mockup round is needed just to reuse a settled choice.

## Capture and extract

Extend an existing reference card, one idea per card. For an internal reference,
the source is the product's own screen; the existing six headings explain its
behavior, rationale, principle, fit, implementation and proof. A source's
approval applies only to its named scope, state and revision. An external
example follows `references.md` before adoption.

Describe relationships: grouping, alignment, density, hierarchy, content limits
and state behavior. A screenshot alone cannot prove interaction or motion.
Record applicability and counterexamples as carefully as the positive example.
An agent's causal explanation starts `candidate`, even if its source was approved.
An `approved` pattern requires an explicit owner decision or a documented reuse
result accepted by the owner. A file path cannot prove the claim is true; the
agent reads the record and checks its scope before recording it.

Save this input as project-local JSON, then run:

```bash
design-brief record-pattern docs/design/references/ref-001-stand-roster.md --data meta/pattern.json
```

The command appends a `design-pattern` JSON fence to the card and freezes image
and dependency SHA-256 hashes. It runs no capture commands and grants no approval.
Existing IDs cannot be overwritten. To correct, promote or revalidate a record,
append a new ID with `supersedes` naming the prior ID. Historical records remain
in the card; retrieval uses only the latest version.

```json
{
  "id": "stand-attributes-v1",
  "status": "candidate",
  "problem": "Scan dense attributes without losing label/value pairing",
  "tags": ["attributes", "stats", "label value", "dense information"],
  "relationship": "Labels share one edge; values share a second; related rows form a block.",
  "applies": "Stand roster detail panels with short labels and comparable values",
  "avoid": "Long prose, or treating this as approval of the surrounding panel",
  "scope": "Attribute grouping only",
  "rationale": "Inferred from the roster; effectiveness on another screen is unverified.",
  "decision": "",
  "evidence": [{
    "path": "meta/roster.png",
    "kind": "current",
    "scope": "Current-build illustration, not an approved layout",
    "revision": "source revision or external URL and capture date",
    "recipe": "command or documented steps, with revision and fixture prerequisites",
    "state": "Star Platinum selected; default layers",
    "viewport": "1280x720"
  }],
  "implementation": ["src/attribute-list.css"],
  "dependencies": {"src/attribute-list.css": ""},
  "consumers": ["docs/design/screens/roster.md"]
}
```

Statuses are `candidate`, `approved`, `rejected`, `retired`. For `approved`,
`decision` is a project-relative record path, optionally with an anchor. Image
`kind` is independently `approved`, `current` or `external`; an approved image
also needs its own `approval` record path. A current illustration may accompany
an approved rule without approving its full composition. The relationship must
not claim more than the record supports. `rationale` also records rejection
reasons; rejected patterns remain retrievable as counterexamples.

Paths are project-relative; evidence is PNG/JPEG/WebP. Keep third-party images
local according to project policy. Input hashes are filled by `record-pattern`.
Dependencies include implementations and any shared tokens, art, fonts or
decision files whose changes could invalidate the pattern. Consumers name the
existing screen specs that rely on it. Seed narrowly; an empty implementation
list is honest for a visual idea not yet built.

## Compare and close the loop

Before presentation, compare the implementation with the retrieved full-frame
references at the relevant state and size. Record in the existing screen Record:
**reused IDs; intentional deviations and reasons; unresolved choices; remaining
contradictions; comparison evidence.** Keep fixed choices fixed. Inspect whole
composition and content extremes, not merely compliance with token values.
Scale evidence to the change using `process.md`; this adds no global approval gate.

After owner feedback, update the card's proof and consuming screen record. Promote
only the supported scope; preserve rejections and their conditions. A repeated
relationship belongs in the shared implementation, linked from the card.

## Revalidate dependencies

`design-brief affected <changed-path> ...` names active patterns and consumers
to revisit. `check` fails malformed metadata; missing or changed images and
dependencies are explicit revalidation notices. Retrieval labels affected
patterns REVALIDATE, and never presents changed image bytes as the frozen image.
Recover an absent image from the recorded revision/recipe or record the gap.
Do not refresh hashes just to silence notices: inspect the changed scope and
append a new version with the evidence supporting continued use. Historical
approval remains true of its old revision, not automatically of the new one.

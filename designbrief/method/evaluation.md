# Evaluate the method

Unit tests verify tooling, not whether a brief improves a design. Keep workflow
changes labelled as assumptions until a controlled comparison supports them.

## Before a run

Freeze an old and a candidate method/skill snapshot. Use the same task, input
assets, product constraints, tool access and effort budget for both. Record the
snapshot revision/hash, model ID and variant, harness, run ID, timestamps and
any unavailable resource. Use isolated output directories and fresh sessions;
no run sees its counterpart's work or the experiment's preferred outcome.

Use at least two realistic tasks: a visual decision under fixed constraints,
and a small maintenance change that should stay small. To separate model from
brief effects, run both briefs on each of two models. Repeat cells before
generalizing; a single task/run is a diagnostic pilot, not a model ranking.

## Fix the judging criteria first

- **Hard requirements:** content retained, fixed choices respected, usable
  supported inputs, truthful evidence. Grade from artifacts/trace, not claims.
- **Visual quality:** blind owner ratings for hierarchy/readability, composition
  and fit to the stated direction (1–5 each), plus a preference or tie.
- **Correction effort:** number of clarification/correction turns and active
  correction time needed to meet the original goal, including unsuccessful runs.
- **Cost:** wall time and reported tokens/cost when available; otherwise unknown.

Generate stable randomly assigned labels for the outputs; keep the label key
out of the review. Render at the same size, state and environment. Remove model
and method labels, not defects or stylistic differences. Present complete frames
and give the rater only the task and criteria, not the author's explanation.
Collect ratings before revealing the key. An agent can assist with objective
grading but cannot supply the owner's taste ratings.

## Record and interpret

Keep the prompts, outputs, review sheet, label key, grades and timing together
outside the product. A failed or blocked run remains in the result. Record
external limitations separately from requirement failures. Publish paired
results by task and model, with repetitions and spread; do not report one
aggregate preference as proof of a universal improvement. Correction effort
stays unmeasured until the correction phase actually happens.

The kernel checkout's `designbrief/skills/ui-design/evals/` contains reusable
pilot cases (not copied into consuming projects). Run old and revised versions
in parallel, render their outputs, and use the skill-creator review viewer when
available. A review awaiting owner ratings is **pending**, not a success claim.

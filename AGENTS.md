# Working on design-brief

Write everything here as if it were public: code, tests, the method, the
packs, the inbox and commit messages alike. That holds when you work on it
from a project that uses it, too.

- design-brief is a generic tool. Describe a rule by what it does, never by
  whose project it is for or where it was learned.
- Nothing comes in from another repository: no names from it, no paths,
  classes, tags or tickets, no counts that describe it, none of its domain's
  words. A lesson says what went wrong and what to do instead.
- Examples, fixtures and placeholders are JoJo's Bizarre Adventure references:
  Stands, the Joestars, the Speedwagon Foundation.
- **A principle lives once, in `designbrief/method/principles.md`.** A pack
  rule names the principle it serves, `(M-NN)`, or `(platform-only)`, and
  says only what the platform adds. Never renumber an id: projects cite them.
- **Prove a method change, or label it.** A claim that a change to the
  method, a pack or a template makes output better is tested: same brief,
  with and without the change, the judging criteria fixed before the run, and
  the runs rated by someone who does not know which side used the method.
  Such runs cost several times a run without the method. Without that test,
  land the change as an assumption the owner can overrule, not as proof.
- **Promotion.** `inbox/` is where lessons wait. One moves into the method or
  a pack when a second project has sent it or the owner approves it. The
  approval may be standing: a project whose agent instructions say its
  lessons are approved has them folded in by the session that sent them,
  left uncommitted for the owner to read. The
  inbox file is deleted in the same change, and the version is bumped in
  `pyproject.toml` and `designbrief/__init__.py`.
- A new pack needs a second project that wants it without the pack it would
  split from.
- Never write over a project's own docs. The kernel owns `.design-brief/`
  and the two skills, and nothing else in a project.
- Run `python -m unittest discover -s tests -t .` and
  `python -m designbrief.cli check --kernel` before saying a change is done.

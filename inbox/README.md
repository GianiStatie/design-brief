# Inbox

Lessons sent by `design-brief learn`, one file each, waiting for the kernel's
owner. A file has the layer it is for, the date, a hash standing in for the
project, and the lesson.

- A lesson joins `designbrief/method/` or a pack when a second project has
  sent the same one (`design-brief inbox` counts the projects per layer), or
  when the owner approves it. The approval may be standing: a project whose
  agent instructions say its lessons are approved has them folded in by the
  session that sent them, left uncommitted for the owner to read.
- Promoting one is an edit to the method or the pack in the kernel's own
  words, the inbox file deleted in the same change, and a version bump.
- A lesson that turns out to be one project's taste is deleted.
- `design-brief check --kernel` fails if a file here has a path, a link or a
  tag in it.

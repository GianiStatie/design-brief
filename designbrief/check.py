"""`check`: is the design bookkeeping still true?

For a project: its kernel files are the kernel's, every reference card is
whole and indexed, every screen spec is on the screen map, a screen past
proposed has a spec, a screen marked done says the owner has used it and has
every "Done when" line ticked, and every owner remark tagged `ui` has a row
saying where it landed. Each problem ends with what to do about it. For the
kernel itself: every pack rule names a
principle that exists and does not repeat it.
"""
from __future__ import annotations

import re
from pathlib import Path

from . import learn, library
from .install import sync
from .project import PACKAGE, SKILL_REL, DesignBriefError, Project
from .records import SEEN, STATUSES, TAG, VERDICTS, cells

CARD_FIELDS = ("id", "source", "asked", "problem", "seen", "evidence", "verdict", "target", "status")
ENTRY = re.compile(r"^## (C-\d{4}-\d{2}-\d{2}-\d{2})\b.*$", re.M)
FENCE = re.compile(r"^```.*?^```", re.M | re.S)
LANDED = re.compile(r"\[\[|`[^`]+`|\]\(")
PRINCIPLE = re.compile(r"^- \*\*(M-\d{2})\*\* (.*)$")
PACK_RULE = re.compile(r"^- \*\*([A-Z]-\d{2})\*\* \(([^)]*)\) (.*)$")


def front_matter(text: str) -> dict:
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---", 4)
    if end < 0:
        return {}
    fields = {}
    for line in text[4:end].splitlines():
        key, sep, value = line.partition(":")
        if sep and key.strip() and not key.startswith(" "):
            fields[key.strip()] = value.strip()
    return fields


def check_kernel_files(project: Project) -> list[str]:
    try:
        result = sync(project, write=False)
    except DesignBriefError as error:
        return [str(error)]
    problems = [
        "%s differs from running kernel: run `design-brief upgrade`" % rel
        for rel in result.added + result.changed + result.removed
    ]
    if result.version_changed:
        problems.append("kernel version metadata differs: run `design-brief upgrade`")
    problems += [
        "%s was edited here; it is the kernel's. Move the change to the project's own docs, "
        "or send it with `design-brief learn`, then `design-brief upgrade --force`" % rel
        for rel in result.edited
    ]
    return problems


def check_cards(project: Project) -> list[str]:
    folder = project.path("references")
    index = project.references_index.read_text(encoding="utf-8") if project.references_index.exists() else ""
    problems = []
    seen_ids = {}
    for path in sorted(folder.glob("ref-*.md")):
        rel = project.relative(path)
        text = path.read_text(encoding="utf-8")
        fields = front_matter(text)
        for field in CARD_FIELDS:
            if field not in fields:
                problems.append("%s: no `%s:` in its front matter; add the line between the `---` marks at its top" % (rel, field))
        for field, allowed in (("seen", SEEN), ("verdict", VERDICTS), ("status", STATUSES)):
            if field in fields and fields[field] not in allowed:
                problems.append("%s: `%s: %s` is not allowed; write one of %s" % (rel, field, fields[field], ", ".join(allowed)))
        if fields.get("seen") == "second-hand" and fields.get("verdict") in ("take", "adapt"):
            problems.append("%s: a second-hand reference cannot be `%s`; look at the real thing or park it" % (rel, fields["verdict"]))
        for field in ("source", "problem"):
            if field in fields and not fields[field]:
                problems.append("%s: `%s:` is empty; write it, in the front matter at its top" % (rel, field))
        ident = fields.get("id", "")
        if ident in seen_ids:
            problems.append("%s: %s is also %s; give this card the next free number" % (rel, ident, seen_ids[ident]))
        seen_ids[ident] = rel
        headings = set(re.findall(r"^## (.+?)\s*$", text, flags=re.M))
        for heading in project.card_headings:
            if heading not in headings:
                problems.append("%s: no `## %s` section; add the heading and what it asks for" % (rel, heading))
        if path.stem not in index:
            problems.append("%s: no row in %s; add one that links %s" % (rel, project.relative(project.references_index), project.link(rel)))
    return problems


def _has_section(text: str, name: str) -> bool:
    """A heading of that name, or a line that opens with it in bold."""
    return bool(re.search(r"^#{1,6}\s*%s\s*$|^\s*[-*]?\s*\*\*%s[:.\s*]" % (name, name), text, flags=re.M | re.I))


RECORD_LINE = re.compile(r"^\s*[-*]\s*(?:\*\*)?([^:*\n]+?)(?:\*\*)?:(?:\*\*)?[ \t]*(.*)$", re.M)
NOT_DONE = re.compile(r"^not done\b", re.I)


def record_lines(spec: str) -> list[tuple]:
    """Each `- Name: value` line of a spec's Record section."""
    section = re.search(r"^#{1,6}\s*Record\s*$(.*?)(?=^#{1,6}\s|\Z)", spec, flags=re.M | re.S)
    return RECORD_LINE.findall(section.group(1)) if section else []


def open_records(project: Project) -> list[str]:
    """Record lines that say a step was not done: listed, not failed."""
    notes = []
    folder = project.path("screens")
    for path in sorted(folder.glob("*.md")) if folder.exists() else []:
        for name, value in record_lines(path.read_text(encoding="utf-8")):
            if NOT_DONE.match(value.strip()):
                notes.append("%s: %s — %s" % (project.relative(path), name.strip(), value.strip()))
    return notes


SCREEN_STATUSES = ("proposed", "in work", "used", "done")
STATUS_LINE = re.compile(r"^\s*(?:[-*]\s*)?\*\*Status[:.]?\*\*:?[ \t]*(.+?)[ \t]*$", re.M | re.I)
OWNER_USED = re.compile(
    r"^\s*[-*]\s*(?:\*\*)?(?:that\s+)?(?:the\s+)?owner has used it(?:\*\*)?:(?:\*\*)?[ \t]*(.*)$", re.M | re.I
)
NOT_USED = re.compile(r"^(?:not done|does not apply)\b", re.I)


DONE_WHEN = re.compile(r"^#{1,6}\s*Done when\s*$(.*?)(?=^#{1,6}\s|\Z)", re.M | re.S | re.I)
BOX = re.compile(r"^[ \t]*[-*][ \t]*\[([ xX])\][ \t]*(\S[^\n]*?)[ \t]*$", re.M)
STARTED = ("in work", "used", "done")


def done_when(spec: str) -> list[tuple]:
    """Each line of a spec's "Done when" section: whether it is ticked, and its text."""
    section = DONE_WHEN.search(spec)
    return [(mark != " ", text) for mark, text in BOX.findall(section.group(1))] if section else []


def open_specs(project: Project) -> list[str]:
    """Started screens whose spec does not yet say when it is done: listed, not failed."""
    notes = []
    folder = project.path("screens")
    index = project.screens_index.read_text(encoding="utf-8") if project.screens_index.exists() else ""
    on_map = map_statuses(project, index)
    for path in sorted(folder.glob("*.md")) if folder.exists() else []:
        if path.name == "index.md":
            continue
        spec = path.read_text(encoding="utf-8")
        status = spec_status(spec)
        started = status in STARTED or (status not in SCREEN_STATUSES and on_map.get(path.stem, set()) & set(STARTED))
        if started and not done_when(spec):
            notes.append(
                "%s: it is started and does not say when it is done; add `## Done when` with "
                "`- [ ] ...` lines the owner can tick while using it" % project.relative(path)
            )
    return notes


def unspecced_rows(project: Project, index: str) -> list[str]:
    """Map rows past proposed that link no spec: the screen was started before it was written down."""
    problems = []
    for line in index.splitlines():
        if not line.lstrip().startswith("|") or linked_specs(project, line):
            continue
        row = cells(line)
        named = [cell.lower() for cell in row[1:] if cell.lower() in STARTED]
        if len(named) == 1 and row[0].strip():
            problems.append(
                "%s: `%s` is %s and links no spec; run `design-brief screen \"%s\"` and write the spec "
                "before building, or link the spec it lives in"
                % (project.relative(project.screens_index), row[0], named[0], row[0])
            )
    return problems


def spec_status(spec: str) -> str:
    """The spec's own status line, in lower case; empty when it has none."""
    match = STATUS_LINE.search(spec)
    return " ".join(match.group(1).lower().split()).rstrip(".") if match else ""


def owner_used(spec: str) -> str:
    """What the spec's "Owner has used it" line says, or nothing if it says it has not."""
    said = [value.strip() for value in OWNER_USED.findall(spec)]
    last = said[-1] if said else ""
    return "" if NOT_USED.match(last) else last


def linked_specs(project: Project, text: str) -> list[str]:
    """The stems of the specs a piece of text links to."""
    link = project.link("%s/x.md" % project.rel("screens"))
    if link.startswith("[["):
        return re.findall(r"\[\[%s([\w-]+)[\]|#]" % re.escape(link[2:-3]), text)
    return re.findall(r"%s/([\w-]+)\.md" % re.escape(project.rel("screens")), text)


def map_statuses(project: Project, index: str) -> dict:
    """The status the screen map gives a spec: a row that links one spec and has one status cell."""
    found = {}
    for line in index.splitlines():
        if not line.lstrip().startswith("|"):
            continue
        stems = set(linked_specs(project, line))
        named = [cell.lower() for cell in cells(line) if cell.lower() in SCREEN_STATUSES]
        if len(stems) == 1 and len(named) == 1:
            found.setdefault(stems.pop(), set()).add(named[0])
    return found


def check_screens(project: Project) -> list[str]:
    folder = project.path("screens")
    if not folder.exists():
        return []
    index_path = project.screens_index
    if not index_path.exists():
        return ["%s is missing: the screen map; `design-brief init` writes a starting one" % project.relative(index_path)]
    index = index_path.read_text(encoding="utf-8")
    on_map = map_statuses(project, index)
    problems = []
    stems = set()
    for path in sorted(folder.glob("*.md")):
        if path.name == "index.md":
            continue
        stems.add(path.stem)
        spec = path.read_text(encoding="utf-8")
        if not re.search(r"(?<![\w-])%s(?![\w-])" % re.escape(path.stem), index):
            problems.append(
                "%s: not on the screen map in %s; add the row `| <name> | %s | <purpose> | <status> |`"
                % (project.relative(path), project.relative(index_path), project.link(project.relative(path)))
            )
        if not _has_section(spec, "States?"):
            problems.append("%s: no States section; first visit, empty, loading, failed, locked, "
                            "and each control's rest, current, pressed, disabled; add a `## States` heading that lists them" % project.relative(path))
        for heading in project.spec_sections:
            if not _has_section(spec, re.escape(heading)):
                problems.append(
                    "%s: no `%s` section; add a `## %s` heading, with \"Does not apply:\" and why if it does not"
                    % (project.relative(path), heading, heading)
                )
        for name, value in record_lines(spec):
            if not value.strip():
                problems.append(
                    "%s: Record has nothing for `%s`; a path, \"does not apply: why\" or \"not done: why\""
                    % (project.relative(path), name.strip())
                )
        own = spec_status(spec)
        mapped = on_map.get(path.stem, set())
        for other in sorted(mapped - {own}) if own in SCREEN_STATUSES else []:
            problems.append(
                "%s: its status is %s, and the screen map says %s; change the one that is wrong, the spec's "
                "`**Status:**` line or the row in %s" % (project.relative(path), own, other, project.relative(index_path))
            )
        if "done" in mapped | {own} and not owner_used(spec):
            problems.append(
                "%s: it is done, and its Record does not say the owner has used it; "
                "the date and what they said, or a status short of done" % project.relative(path)
            )
        open_lines = [text for ticked, text in done_when(spec) if not ticked]
        if "done" in mapped | {own} and not done_when(spec):
            problems.append(
                "%s: it is done with no nonempty `Done when` criteria; write observable "
                "`- [ ] ...` criteria and verify them with the owner before marking it done"
                % project.relative(path)
            )
        if "done" in mapped | {own} and open_lines:
            problems.append(
                "%s: it is done, and %d `Done when` line(s) are not ticked (first: \"%s\"); tick each once "
                "it holds in the running product, or set the status to used"
                % (project.relative(path), len(open_lines), open_lines[0])
            )
    problems += unspecced_rows(project, index)
    link = project.link("%s/x.md" % project.rel("screens"))
    if link.startswith("[["):
        for stem in re.findall(r"\[\[%s([\w-]+)[\]|#]" % re.escape(link[2:-3]), index):
            if stem not in stems and stem != "index":
                problems.append(
                    "%s links to a spec that does not exist: %s; write it with `design-brief screen`, "
                    "or take the link off the row" % (project.relative(index_path), stem)
                )
    return problems


def ui_entries(project: Project) -> list[tuple]:
    """Capture entries tagged `ui`, from the day the loop began here."""
    folder = project.path("capture")
    since = project.config.get("feedback_since", "")
    found = []
    if not folder.exists():
        return found
    for path in sorted(folder.glob("*.md")):
        if path.stem < since:
            continue
        text = path.read_text(encoding="utf-8")
        marks = list(ENTRY.finditer(text))
        for i, mark in enumerate(marks):
            body = text[mark.end(): marks[i + 1].start() if i + 1 < len(marks) else len(text)]
            tags = re.search(r"\bTags:\s*([^.\n]*)", body)
            if tags and "ui" in [tag.strip().lower() for tag in tags.group(1).split(",")]:
                found.append((mark.group(1), project.relative(path)))
    return found


def check_feedback(project: Project) -> list[str]:
    path = project.path("feedback_log")
    rel = project.rel("feedback_log")
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    problems = []
    logged = set()
    for line in text.splitlines():
        if not line.lstrip().startswith("|"):
            continue
        tags = TAG.findall(line)
        if not tags:
            continue
        logged.update(tags)
        row = cells(line)
        if not LANDED.search(row[-1]):
            problems.append(
                "%s: the row for %s does not say where it landed (a link or a path); land the remark in a "
                "doc, a rule, a check or a skill, and put that in the row's last cell" % (rel, tags[0])
            )
    for tag, source in ui_entries(project):
        if tag not in logged:
            problems.append(
                "%s in %s is tagged ui and has no row in %s; land it, then run `design-brief remark --tag %s "
                "--title \"<short title>\" --kind <kind> --landed \"<link or path>\"`" % (tag, source, rel, tag)
            )
    return problems


def check_skills(project: Project) -> list[str]:
    """A skill is instructions: a capture tag in one is history that belongs in the log."""
    problems = []
    for path in sorted((project.root / SKILL_REL).glob("*/SKILL.md")):
        prose = FENCE.sub("", path.read_text(encoding="utf-8"))
        tags = TAG.findall(prose)
        if tags:
            problems.append(
                "%s carries %d capture tag(s) (%s…): a skill says what to do now; the reason "
                "stays in the feedback log (.design-brief/method/feedback.md)"
                % (project.relative(path), len(tags), tags[0])
            )
    return problems


def check_project(project: Project) -> list[str]:
    problems = []
    for key in ("compass", "direction", "rules", "feedback_log"):
        if not project.path(key).exists():
            problems.append(
                "%s is missing (%s in the settings); `design-brief init` writes a starting one, or point "
                "the setting at where it lives" % (project.rel(key), key)
            )
    problems += check_kernel_files(project)
    problems += check_cards(project)
    problems += check_screens(project)
    problems += check_feedback(project)
    problems += check_skills(project)
    try:
        library.load(project)
    except DesignBriefError as error:
        problems.append('%s; repair the design-pattern record using method/reuse.md' % error)
    return problems


def principles(package: Path = PACKAGE) -> dict:
    """Each principle's id and its text, joined over its wrapped lines."""
    return _rules(package / "method" / "principles.md", PRINCIPLE, text_group=2)


def _rules(path: Path, pattern, text_group: int) -> dict:
    found = {}
    current = None
    for line in path.read_text(encoding="utf-8").splitlines():
        match = pattern.match(line)
        if match:
            current = match.group(1)
            found[current] = {"refs": match.group(2) if text_group == 3 else "", "text": match.group(text_group)}
        elif current and line.startswith("  ") and line.strip():
            found[current]["text"] += " " + line.strip()
        else:
            current = None
    return found


def _plain(text: str) -> str:
    return re.sub(r"[^a-z0-9 ]+", "", text.lower())


def check_kernel(package: Path = PACKAGE, inbox: Path = None) -> list[str]:
    problems = []
    known = principles(package)
    if not known:
        problems.append("method/principles.md has no `- **M-NN**` lines; each principle starts `- **M-01** ...`")
    sentences = {
        ident: [_plain(s) for s in re.split(r"(?<=[.!?])\s+", rule["text"]) if len(s.split()) >= 6]
        for ident, rule in known.items()
    }
    owners = {}
    for path in sorted((package / "packs").glob("*.md")):
        for line in path.read_text(encoding="utf-8").splitlines():
            if re.match(r"^- \*\*[A-Z]-\d{2}\*\*", line) and not PACK_RULE.match(line):
                problems.append("packs/%s: `%s` names no principle; write (M-NN) or (platform-only)" % (path.name, line[:40]))
        for ident, rule in _rules(path, PACK_RULE, text_group=3).items():
            where = "packs/%s %s" % (path.name, ident)
            if ident in owners:
                problems.append("%s: the id is also in %s; give the newer rule the next free id" % (where, owners[ident]))
            owners[ident] = "packs/%s" % path.name
            refs = [ref.strip() for ref in rule["refs"].split(",")]
            if refs == ["platform-only"]:
                continue
            for ref in refs:
                if ref not in known:
                    problems.append("%s: (%s) is not a principle, nor `platform-only`; name an id from method/principles.md" % (where, ref))
                    continue
                plain = _plain(rule["text"])
                if any(sentence in plain for sentence in sentences[ref]):
                    problems.append("%s repeats %s word for word; say only what this platform adds" % (where, ref))
    if inbox and inbox.is_dir():
        for path in sorted(inbox.glob("*.md")):
            if path.name == "README.md":
                continue
            for reason in learn.leaks(path.read_text(encoding="utf-8").split("\n---", 1)[-1]):
                problems.append("inbox/%s: %s; rewrite the lesson without it" % (path.name, reason))
    return problems
